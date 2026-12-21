-- Lifecycle events of all jobs, one row per source row (no dedupe: row counts must reconcile with the raw tables).
-- Within-player order = Time_utc (local Time shifts with DST/timezone), ties broken S < R < X < C, then job, Time, mode, lvl.
CREATE OR REPLACE TABLE ev AS
SELECT pid, CurrentJobName AS job, 'S' AS kind, 1 AS rk, Time_utc AS ts, "Time" AS lt, CurrentGameMode AS mode,
       NULL::DOUBLE AS lvl, CurrentSessionLength AS sess FROM src.job_started
UNION ALL
SELECT pid, CurrentJobName, 'R', 2, Time_utc, "Time", CurrentGameMode, LevelProgressionAmount, CurrentSessionLength FROM src.job_resumed
UNION ALL
SELECT pid, CurrentJobName, 'X', 3, Time_utc, "Time", CurrentGameMode, LevelProgressionAmount, CurrentSessionLength FROM src.job_exited
UNION ALL
SELECT pid, LastJobCompleted, 'C', 4, Time_utc, "Time", CurrentGameMode, NULL, CurrentSessionLength FROM src.job_completed;

-- job_exited has 0.106% null CurrentJobName; such rows cannot be linked to a job
CREATE OR REPLACE TABLE ev_nojob AS SELECT * FROM ev WHERE job IS NULL;
DELETE FROM ev WHERE job IS NULL;

CREATE OR REPLACE TABLE ev1 AS
SELECT *, row_number() OVER (ORDER BY pid, job, ts, rk, lt, mode, lvl, sess) AS rid,
       sum((kind = 'S')::INT) OVER w AS an
FROM ev
WINDOW w AS (PARTITION BY pid, job ORDER BY ts, rk, lt, mode, lvl, sess ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW);

-- c_before within the same attempt number.
-- pseudo = exit logged <= pseudo_sec seconds after the latest start/resume of the same pid x job (profiling: 140k exits sit at 0-1 s with
-- progress 0 in 91%, then a gap: 215 at 2 s, <50 per second after; they are level-transition artifacts, not player exits)
CREATE OR REPLACE TABLE ev2 AS
SELECT *, coalesce(sum((kind = 'C')::INT) OVER (PARTITION BY pid, job, an ORDER BY rid
                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS c_before,
       max(CASE WHEN kind IN ('S', 'R') THEN ts END) OVER (PARTITION BY pid, job ORDER BY rid
                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS last_sr_ts
FROM ev1;

-- cls: attempt_start | in_attempt | attempt_end | no_prior_start | after_completion
CREATE OR REPLACE TABLE ev3 AS
SELECT *, (kind = 'X' AND datediff('second', last_sr_ts, ts) <= {pseudo_sec}) AS pseudo,
       CASE WHEN kind = 'S' THEN 'attempt_start'
               WHEN an = 0 THEN 'no_prior_start'
               WHEN c_before > 0 THEN 'after_completion'
               WHEN kind = 'C' THEN 'attempt_end'
               ELSE 'in_attempt' END AS cls
FROM ev2;

CREATE OR REPLACE TABLE attempts AS
SELECT row_number() OVER (ORDER BY pid, job, an) AS aid, pid, job, an,
  min(ts) FILTER (WHERE kind = 'S') AS t_start,
  min(lt) FILTER (WHERE kind = 'S') AS lt_start,
  any_value(mode) FILTER (WHERE kind = 'S') AS mode,
  min(ts) FILTER (WHERE cls = 'attempt_end') AS t_end,
  count(*) FILTER (WHERE cls = 'attempt_end') AS completed,
  count(*) FILTER (WHERE kind = 'X' AND cls = 'in_attempt') AS n_exit_raw,
  count(*) FILTER (WHERE kind = 'X' AND cls = 'in_attempt' AND NOT pseudo) AS n_exit,
  count(*) FILTER (WHERE kind = 'R' AND cls = 'in_attempt') AS n_resume,
  max(ts) FILTER (WHERE cls <> 'after_completion' AND cls <> 'no_prior_start') AS t_last,
  min(ts) FILTER (WHERE kind = 'X' AND cls = 'in_attempt' AND NOT pseudo) AS t_first_exit,
  count(*) FILTER (WHERE cls = 'attempt_start') AS n_start_rows,
  count(*) FILTER (WHERE cls = 'attempt_end') AS n_end_rows
FROM ev3 WHERE an > 0 GROUP BY pid, job, an;

-- restart = a later attempt of the same pid x job exists and this one never completed
ALTER TABLE attempts ADD COLUMN restarted BOOLEAN;
UPDATE attempts a SET restarted = (completed = 0 AND EXISTS (SELECT 1 FROM attempts b WHERE b.pid = a.pid AND b.job = a.job AND b.an = a.an + 1));

ALTER TABLE attempts ADD COLUMN t_restart TIMESTAMP;
UPDATE attempts a SET t_restart = (SELECT b.t_start FROM attempts b WHERE b.pid = a.pid AND b.job = a.job AND b.an = a.an + 1) WHERE a.restarted;
