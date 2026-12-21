-- Within-attempt features known strictly before a prediction moment (rows with ts < moment, attributed to the attempt)
CREATE OR REPLACE TABLE f_sub3 AS SELECT s.aid, count(*) AS n, max(s.lvl) AS lvl FROM attr_subtask s JOIN att a USING (aid) WHERE s.ts < a.m3 GROUP BY s.aid;
CREATE OR REPLACE TABLE f_st3 AS SELECT s.aid, count(*) AS n FROM attr_state s JOIN att a USING (aid) WHERE s.ts < a.m3 GROUP BY s.aid;
CREATE OR REPLACE TABLE f_sub1 AS SELECT s.aid, count(*) AS n, max(s.lvl) AS lvl FROM attr_subtask s JOIN att a USING (aid) WHERE a.t_first_exit IS NOT NULL AND s.ts < a.t_first_exit GROUP BY s.aid;
CREATE OR REPLACE TABLE f_st1 AS SELECT s.aid, count(*) AS n FROM attr_state s JOIN att a USING (aid) WHERE a.t_first_exit IS NOT NULL AND s.ts < a.t_first_exit GROUP BY s.aid;
-- events of the attempt before the moment (resumes / genuine exits)
CREATE OR REPLACE TABLE f_ev3 AS
SELECT a.aid, count(*) FILTER (WHERE e.kind = 'X') AS n_x, count(*) FILTER (WHERE e.kind = 'R') AS n_r
FROM att a JOIN ev3 e ON e.pid = a.pid AND e.job = a.job AND e.an = a.an
WHERE e.cls = 'in_attempt' AND NOT e.pseudo AND e.kind IN ('X', 'R') AND e.ts < a.m3 GROUP BY a.aid;
