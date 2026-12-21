-- Template ({name}): attribution (a) by name prefix, compared with (b) by time window.
-- a_ok = prefix maps to one dominant job (share >= 0.95) in the map learned from the other player half.
-- a_aid = latest attempt of that pid x a_job that started at or before the row and has not completed before it.
CREATE OR REPLACE TABLE a_{name} AS
SELECT x.cls, x.aid AS b_aid, x.job AS b_job, x.prefix IS NOT NULL AS has_prefix, x.a_ok, x.a_job,
       CASE WHEN a_ok AND ta.t_start IS NOT NULL AND (ta.t_end IS NULL OR x.ts <= ta.t_end) THEN ta.aid END AS a_aid
FROM (
  SELECT r.pid, r.ts, r.prefix, r.cls, r.aid, r.job, coalesce(m.share >= 0.95, FALSE) AS a_ok,
         CASE WHEN m.share >= 0.95 THEN m.a_job END AS a_job
  FROM attr_{name} r LEFT JOIN pmap m ON m.prefix = r.prefix AND m.h = 1 - hash(r.pid) % 2
) x
ASOF LEFT JOIN attempts ta ON x.pid = ta.pid AND x.a_job = ta.job AND x.ts >= ta.t_start;
