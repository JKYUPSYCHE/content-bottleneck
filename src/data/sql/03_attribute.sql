-- Template: python replaces {name}, {table}, {prefix_expr}, {lvl_expr}.
-- cls: no_window | outside | ambiguous | orphan_window | strict (closed window, unique) | weak (unclosed window, unique)
CREATE OR REPLACE TABLE attr_{name} AS
SELECT pid, ts, prefix, lvl, cls,
       CASE WHEN cls IN ('strict', 'weak') THEN aid END AS aid,
       CASE WHEN cls IN ('strict', 'weak') THEN job END AS job
FROM (
  SELECT r.pid, r.Time_utc AS ts, {prefix_expr} AS prefix, {lvl_expr} AS lvl, w.aid, w.job,
    CASE WHEN w.t0 IS NULL THEN 'no_window'
         WHEN r.Time_utc > w.t_end_eff THEN 'outside'
         WHEN w.n_same > 1 OR w.prev_max_end >= r.Time_utc THEN 'ambiguous'
         WHEN w.aid IS NULL THEN 'orphan_window'
         WHEN w.closed THEN 'strict'
         ELSE 'weak' END AS cls
  FROM src.{table} r ASOF LEFT JOIN g w ON r.pid = w.pid AND r.Time_utc >= w.t0
);
