-- Active windows (segments): start = job_started/job_resumed; end = next job_completed or genuine job_exited of the same
-- pid x job before that pid x job starts/resumes again. No such end -> "unclosed": end = next non-pseudo lifecycle event of the
-- pid (any job) or open-ended at the data end.
CREATE OR REPLACE TABLE ev4 AS
SELECT *, sum((kind IN ('S', 'R'))::INT) OVER (PARTITION BY pid, job ORDER BY rid) AS seg FROM ev3;

CREATE OR REPLACE TABLE seg1 AS
SELECT pid, job, seg, any_value(an) AS an,
  min(ts) FILTER (WHERE kind IN ('S', 'R')) AS t0,
  min(cls) FILTER (WHERE kind IN ('S', 'R')) AS cls0,
  min(ts) FILTER (WHERE kind = 'C' OR (kind = 'X' AND NOT pseudo)) AS t_close
FROM ev4 WHERE seg > 0 GROUP BY pid, job, seg;

CREATE OR REPLACE TABLE ptimes AS
SELECT pid, ts, lead(ts) OVER (PARTITION BY pid ORDER BY ts) AS next_ts
FROM (SELECT DISTINCT pid, ts FROM ev4 WHERE NOT coalesce(pseudo, FALSE));

CREATE OR REPLACE TABLE seg2 AS
SELECT s.pid, s.job, s.seg, s.t0, s.t_close IS NOT NULL AS closed,
  CASE WHEN s.cls0 IN ('attempt_start', 'in_attempt') THEN a.aid END AS aid,
  coalesce(s.t_close, p.next_ts, TIMESTAMP '2100-01-01') AS t_end_eff,
  CASE WHEN s.t_close IS NOT NULL THEN 'closed' WHEN p.next_ts IS NOT NULL THEN 'next_event' ELSE 'tail' END AS end_kind
FROM seg1 s LEFT JOIN attempts a ON a.pid = s.pid AND a.job = s.job AND a.an = s.an
LEFT JOIN ptimes p ON p.pid = s.pid AND p.ts = s.t0;

-- one row per (pid, start time) so the as-of join is deterministic; n_same > 1 marks simultaneous windows (ambiguous)
CREATE OR REPLACE TABLE g0 AS
SELECT pid, t0, count(*) AS n_same, max(t_end_eff) AS t_end_eff,
  arg_min(aid, (job, seg)) AS aid, arg_min(job, (job, seg)) AS job, arg_min(closed, (job, seg)) AS closed
FROM seg2 GROUP BY pid, t0;

CREATE OR REPLACE TABLE g AS
SELECT *, max(t_end_eff) OVER (PARTITION BY pid ORDER BY t0 ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prev_max_end
FROM g0;
