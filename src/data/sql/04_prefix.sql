-- Name-prefix -> job map, learned from time-window-attributed task/subtask rows, cross-fitted by player half:
-- rows of half h are mapped with a map learned only from half 1-h (hash(pid) % 2).
CREATE OR REPLACE TABLE pev AS
SELECT prefix, job, h, count(*) AS n FROM (
  SELECT prefix, job, hash(pid) % 2 AS h FROM attr_task WHERE cls = 'strict' AND prefix IS NOT NULL
  UNION ALL
  SELECT prefix, job, hash(pid) % 2 FROM attr_subtask WHERE cls = 'strict' AND prefix IS NOT NULL) GROUP BY ALL;

CREATE OR REPLACE TABLE pmap AS
SELECT h, prefix, arg_max(job, n) AS a_job, max(n)::DOUBLE / sum(n) AS share, count(*) AS n_jobs, sum(n) AS n
FROM pev GROUP BY h, prefix;

-- same, on all players (for the Q1 table)
CREATE OR REPLACE TABLE pmap_all AS
SELECT prefix, arg_max(job, n) AS a_job, max(n)::DOUBLE / sum(n) AS share, count(*) AS n_jobs, sum(n) AS n
FROM (SELECT prefix, job, sum(n) AS n FROM pev GROUP BY ALL) GROUP BY prefix;
