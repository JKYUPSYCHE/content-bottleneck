-- player-level last activity (lifecycle of any job, logins, exited_game)
CREATE OR REPLACE TABLE pact AS
SELECT pid, max(ts) AS p_last FROM (
  SELECT pid, ts FROM ev3 UNION ALL SELECT pid, ts FROM ev_nojob
  UNION ALL SELECT pid, Time_utc FROM src.player_logged_in UNION ALL SELECT pid, Time_utc FROM src.exited_game) GROUP BY pid;

-- cumulative history series for as-of joins (strictly-before lookups)
CREATE OR REPLACE TABLE cum_done AS
SELECT pid, t_end AS ts, row_number() OVER (PARTITION BY pid ORDER BY t_end, aid) AS cum FROM attempts WHERE completed = 1;
CREATE OR REPLACE TABLE cum_prompt AS
SELECT pid, Time_utc AS ts, row_number() OVER (PARTITION BY pid ORDER BY Time_utc, "Time") AS cum FROM src.study_prompt_answered;
CREATE OR REPLACE TABLE cum_login AS
SELECT pid, Time_utc AS ts, row_number() OVER (PARTITION BY pid ORDER BY Time_utc, "Time") AS cum FROM src.player_logged_in;

-- subtask-based progress per attempt (attributed rows only): count, monotonicity violations, first/last value
CREATE OR REPLACE TABLE sub_prog AS
SELECT aid, count(*) AS n, count(*) FILTER (WHERE lvl < prev - 1e-9) AS viol, min(ts) AS t_first, max(ts) AS t_last,
       arg_max(lvl, (ts, lvl)) AS lvl_last, max(lvl) AS lvl_max
FROM (SELECT aid, ts, lvl, lag(lvl) OVER (PARTITION BY aid ORDER BY ts, lvl) AS prev FROM attr_subtask WHERE aid IS NOT NULL)
GROUP BY aid;

-- exit/resume progress points per attempt (genuine exits and resumes)
CREATE OR REPLACE TABLE pt_prog AS
SELECT aid, count(*) AS n, count(*) FILTER (WHERE lvl < prev - 1e-9) AS viol, arg_max(lvl, rid) AS lvl_last
FROM (SELECT a.aid, e.lvl, e.rid, lag(e.lvl) OVER (PARTITION BY a.aid ORDER BY e.rid) AS prev
      FROM ev3 e JOIN attempts a ON a.pid = e.pid AND a.job = e.job AND a.an = e.an
      WHERE e.cls = 'in_attempt' AND e.kind IN ('R', 'X') AND NOT e.pseudo AND e.lvl IS NOT NULL)
GROUP BY aid;

CREATE OR REPLACE TABLE att AS
SELECT a.*, p.p_last, p.p_last > a.t_last AS later_act,
  CASE WHEN a.completed = 1 THEN 'completed' WHEN a.restarted THEN 'restarted'
       WHEN p.p_last > a.t_last THEN 'open_later' ELSE 'open_end' END AS status,
  datediff('second', a.t_start, a.t_end) AS dur_s,
  a.t_start + INTERVAL {m3_min} MINUTE AS m3,
  row_number() OVER (PARTITION BY a.pid ORDER BY a.t_start, a.aid) - 1 AS n_prior_att,
  d.cum AS n_prior_done, sp.cum AS n_prior_prompt, lg.cum AS n_prior_login,
  s.sess AS sess_start, s.lt AS lt_start_ts
FROM attempts a
JOIN pact p USING (pid)
LEFT JOIN (SELECT pid, job, an, sess, lt FROM ev3 WHERE kind = 'S') s USING (pid, job, an)
ASOF LEFT JOIN cum_done d ON a.pid = d.pid AND a.t_start > d.ts
ASOF LEFT JOIN cum_prompt sp ON a.pid = sp.pid AND a.t_start > sp.ts
ASOF LEFT JOIN cum_login lg ON a.pid = lg.pid AND a.t_start > lg.ts;
