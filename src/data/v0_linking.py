"""v0: rebuild per-player attempt history per content (job), attribute state rows, and measure point-in-time feasibility.

Run from the repo root:  python src/data/v0_linking.py
Reads data/content.duckdb (read only), builds scratch tables in data/v0_work.duckdb (gitignored, rebuilt every run),
writes docs/v0/validation.md and data/v0_numbers.json (every number the document uses; identical on re-runs).
SQL steps live in src/data/sql/*.sql.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "src" / "data" / "sql"
SRC_DB = ROOT / "data" / "content.duckdb"
WORK_DB = ROOT / "data" / "v0_work.duckdb"
DOC = ROOT / "docs" / "v0" / "validation.md"
NUMS = ROOT / "data" / "v0_numbers.json"
RAW = {"job_started": 176_824, "job_exited": 240_417, "job_resumed": 67_682, "job_completed": 155_100,
       "subtask_completed": 14_376_699, "update_current_state": 12_710_590, "game_saved": 8_482_454,
       "task_completed": 212_818}
PSEUDO_SEC = 2   # exit within this many seconds of the latest start/resume of the same pid x job = pseudo exit
M3_MIN = 15      # prediction moment M3 = start + this many minutes
THR = dict(c1_wellformed=95.0, c1_orphan=5.0, c2_test_share=20.0, c2_neg=1000, c3_cov=50.0, c3_groups=3, usable_cov=50.0)  # criteria fixed by Jarvis
CREDIT_CUT = 1e8
T0 = time.time()
R: dict = {}  # all numbers used by the document


def fail(check, detail, look):
    sys.exit(f"ASSERT FAILED: {check}\n  numbers: {detail}\n  look at: {look}")


def need(cond, check, detail, look):
    if not cond:
        fail(check, detail, look)


def pct(a, b, what=""):
    need(b > 0 and 0 <= a <= b, f"percentage {what} within 0-100", f"{a} of {b}", "numerator/denominator of this table")
    return round(100.0 * a / b, 2)


def n(x):
    return "-" if x is None else f"{x:,}"


def f(x, d=2):
    return "-" if x is None else f"{x:,.{d}f}"


def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join("-" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def cap(rows, k=20):
    rows = list(rows)
    return rows[:k], f"cap hit: {'yes' if len(rows) > k else 'no'}, {max(0, len(rows) - k)} more"


if not SRC_DB.exists():
    sys.exit(f"ASSERT FAILED: {SRC_DB} not found\n  look at: build it first with `python src/data/load.py`")
if WORK_DB.exists():
    WORK_DB.unlink()
con = duckdb.connect(str(WORK_DB))
con.execute(f"ATTACH '{SRC_DB.as_posix()}' AS src (READ_ONLY)")


def q(sql):
    return con.execute(sql).fetchall()


def one(sql):
    return con.execute(sql).fetchone()


def run_sql(fname, **kw):
    s = (SQL / fname).read_text(encoding="utf-8")
    con.execute(s.format(**kw) if kw else s)


# ---------------------------------------------------------------- build
t = time.time()
run_sql("01_attempts.sql", pseudo_sec=PSEUDO_SEC)
run_sql("02_segments.sql")
ATTR = [("task", "task_completed", "LastTaskCompleted"),
        ("subtask", "subtask_completed", "CASE WHEN LastSubtaskCompleted LIKE '%.%' THEN split_part(LastSubtaskCompleted, '.', 1) END"),
        ("state", "update_current_state", "NULL::VARCHAR"),
        ("saved", "game_saved", "LastTaskCompleted")]
for name, table, pe in ATTR:
    run_sql("03_attribute.sql", name=name, table=table, prefix_expr=pe, lvl_expr="LevelProgressionAmount")
run_sql("04_prefix.sql")
for name in ("task", "subtask", "saved"):
    run_sql("05_prefix_attr.sql", name=name)
run_sql("06_features.sql", m3_min=M3_MIN)
run_sql("07_moments.sql")
R["build_seconds"] = round(time.time() - t, 1)

G = one("SELECT max(ts) FROM ev3")[0]  # end of lifecycle data
T_STATE0 = one("SELECT min(Time_utc) FROM src.update_current_state")[0]
R["G"] = str(G)
R["T_STATE0"] = str(T_STATE0)
N_ATT = one("SELECT count(*) FROM att")[0]
GS = f"TIMESTAMP '{G}'"
n_demo_max = one("SELECT max(n_demographics) FROM src.demographics")[0]

# ---------------------------------------------------------------- reconciliation asserts
src_cnt = {k: one(f"SELECT count(*) FROM src.{k}")[0] for k in RAW}
for k, v in RAW.items():
    need(src_cnt[k] == v, f"raw row count of {k}", f"{src_cnt[k]} vs expected {v}", "data/content.duckdb (rebuild with src/data/load.py)")
nojob = one("SELECT count(*) FROM ev_nojob")[0]
cls_rows = {(k, c): m for k, c, m in q("SELECT kind, cls, count(*) FROM ev3 GROUP BY ALL")}
S_rows = cls_rows.get(("S", "attempt_start"), 0)
need(S_rows == 176_824 == N_ATT == one("SELECT sum(n_start_rows) FROM attempts")[0] and
     one("SELECT count(*) FROM attempts WHERE n_start_rows <> 1")[0] == 0,
     "every job_started row is in exactly one attempt", f"start rows {S_rows}, attempts {N_ATT}", "src/data/sql/01_attempts.sql (attempts grouping)")
C_end = cls_rows.get(("C", "attempt_end"), 0)
C_o1 = cls_rows.get(("C", "no_prior_start"), 0)
C_o2 = cls_rows.get(("C", "after_completion"), 0)
need(C_end + C_o1 + C_o2 == 155_100, "job_completed = attempt ends + orphans", f"{C_end}+{C_o1}+{C_o2} vs 155100", "01_attempts.sql cls column")
need(one("SELECT count(*) FROM attempts WHERE n_end_rows > 1")[0] == 0, "at most one completion per attempt", "n_end_rows>1 exists", "01_attempts.sql")
for k in ("R", "X"):
    tot = sum(m for (kk, _), m in cls_rows.items() if kk == k)
    exp = RAW["job_resumed"] if k == "R" else RAW["job_exited"] - nojob
    need(tot == exp, f"job_{'resumed' if k == 'R' else 'exited'} rows all classified", f"{tot} vs {exp}", "01_attempts.sql cls column")
R["events"] = {"nojob_exit_rows": nojob, **{f"{k}|{c}": m for (k, c), m in cls_rows.items()}}

# ================================================================= Q1
codebook = pd.read_excel(ROOT / "data" / "raw" / "codebook.xlsx", sheet_name="Levels")["Level Names"].dropna().astype(str).tolist()
cb = set(codebook)
voc = {}
for tname, col in (("job_started", "CurrentJobName"), ("job_exited", "CurrentJobName"), ("job_resumed", "CurrentJobName"), ("job_completed", "LastJobCompleted")):
    voc[tname] = {r[0]: r[1] for r in q(f"SELECT {col}, count(*) FROM src.{tname} WHERE {col} IS NOT NULL GROUP BY 1")}
db_all = set().union(*[set(v) for v in voc.values()])
q1_rows = []
for tname, v in voc.items():
    tot = sum(v.values())
    inn = sum(m for k, m in v.items() if k in cb)
    q1_rows.append([tname, len(v), len([k for k in v if k in cb]), len([k for k in v if k not in cb]), n(tot), n(inn), f"{pct(inn, tot, tname)}%"])
R["q1_codebook"] = {"codebook_names": len(cb), "db_names": len(db_all), "db_not_in_codebook": sorted(db_all - cb), "codebook_not_in_db": sorted(cb - db_all)}
R["q1_codebook_rows"] = q1_rows

pm = q("SELECT prefix, a_job, share, n_jobs, n FROM pmap_all ORDER BY n DESC, prefix")
pev_all = q("SELECT prefix, job, sum(n) FROM pev GROUP BY ALL ORDER BY 1, 3 DESC, 2")
n_pref = len(pm)
n_single = sum(1 for p in pm if p[3] == 1)
n_dom95 = sum(1 for p in pm if p[2] >= 0.95)
tot_ev = sum(p[4] for p in pm)
ev_single = sum(p[4] for p in pm if p[3] == 1)
ev_dom95 = sum(p[4] for p in pm if p[2] >= 0.95)
ev_dom95_base = 0
base = lambda j: j.split("_", 1)[1] if j.startswith(("TIME_", "WATER_")) else j  # noqa: E731
by_pref = {}
for pr, jb, m in pev_all:
    by_pref.setdefault(pr, []).append((jb, m))
base_single_pref = 0
base_single_ev = 0
conf = []
for pr, js in by_pref.items():
    tot = sum(m for _, m in js)
    bases = {}
    for jb, m in js:
        bases[base(jb)] = bases.get(base(jb), 0) + m
    if len(bases) == 1:
        base_single_pref += 1
        base_single_ev += tot
    if len(js) > 1:
        conf.append((tot, pr, len(js), js[0][0], round(js[0][1] / tot, 3), "; ".join(f"{a}={b}" for a, b in js[1:4])))
conf.sort(key=lambda x: (-x[0], x[1]))
conf_rows, conf_cap = cap([[p, k, a, f"{s:.3f}", o, n(t_)] for t_, p, k, a, s, o in conf])
jobs_covered = len({p[1] for p in pm if p[2] >= 0.95})
R["q1_conflict_base_single"] = base_single_pref - n_single
R["q1_prefix"] = dict(prefixes=n_pref, single_job=n_single, dominant95=n_dom95, ev_total=tot_ev, ev_single=ev_single, ev_dom95=ev_dom95,
                      base_single_pref=base_single_pref, base_single_ev=base_single_ev, jobs_covered_by_dominant95=jobs_covered,
                      conflicts=len(conf), conflict_cap=conf_cap)

# job_completed direct check (no time windows): LastTaskCompleted vs LastJobCompleted
jc = one("""SELECT count(*), count(*) FILTER (WHERE LastTaskCompleted IS NOT NULL) FROM src.job_completed""")
jc_pairs = q("SELECT LastTaskCompleted, count(DISTINCT LastJobCompleted) k, count(*) FROM src.job_completed WHERE LastTaskCompleted IS NOT NULL GROUP BY 1")
jc_single_rows = sum(r[2] for r in jc_pairs if r[1] == 1)
jc_base = q("""SELECT LastTaskCompleted, count(DISTINCT regexp_replace(LastJobCompleted, '^(TIME|WATER)_', '')) k, count(*)
               FROM src.job_completed WHERE LastTaskCompleted IS NOT NULL GROUP BY 1""")
jc_base_rows = sum(r[2] for r in jc_base if r[1] == 1)
R["q1_job_completed"] = dict(rows=jc[0], with_task=jc[1], task_names=len(jc_pairs), single_job_names=sum(1 for r in jc_pairs if r[1] == 1),
                             rows_single=jc_single_rows, base_single_names=sum(1 for r in jc_base if r[1] == 1), rows_base_single=jc_base_rows)

# ================================================================= Q2
st = {k: v for k, v in q("SELECT status, count(*) FROM att GROUP BY 1")}
need(sum(st.values()) == N_ATT, "attempt statuses partition attempts", f"{st}", "06_features.sql att.status")
near_end = one(f"SELECT count(*) FROM att WHERE status = 'open_end' AND t_last >= {GS} - INTERVAL 7 DAY")[0]
open_end_last = {k: v for k, v in q("SELECT status, count(*) FROM att WHERE status IN ('open_later','open_end') GROUP BY 1")}
lastkind = q("""SELECT a.status, coalesce(e.kind, '-'), count(*) FROM att a LEFT JOIN
  (SELECT pid, job, an, arg_max(kind, rid) AS kind FROM ev3 WHERE cls IN ('attempt_start', 'in_attempt') AND NOT pseudo GROUP BY ALL) e
  USING (pid, job, an) WHERE a.status IN ('open_later', 'open_end') GROUP BY ALL ORDER BY 1, 2""")
R["q2_status"] = st
R["q2_open_end_near_G"] = near_end
R["q2_open_lastkind"] = lastkind
q2a = []
for k, lab in (("completed", "완료 (job_completed로 종료)"), ("restarted", "재시작 (완료 없이 같은 pid x job의 새 job_started가 뒤따름)"),
               ("open_later", "미완료, 이후 활동 있음 (플레이어는 다른 활동을 계속함)"), ("open_end", "미완료, 이후 활동 없음 (플레이어의 데이터가 거기서 끝남)")):
    q2a.append([lab, n(st[k]), f"{pct(st[k], N_ATT, k)}%"])
q2a.append(["합계 (= job_started 행)", n(N_ATT), "100%"])

ev_tbl = []
for k, lab, src_t in (("S", "job_started", "job_started"), ("R", "job_resumed", "job_resumed"), ("X", "job_exited", "job_exited"), ("C", "job_completed", "job_completed")):
    tot = RAW[src_t]
    nj = nojob if k == "X" else 0
    a_ = cls_rows.get((k, "attempt_start"), 0) + cls_rows.get((k, "in_attempt"), 0) + cls_rows.get((k, "attempt_end"), 0)
    o1 = cls_rows.get((k, "no_prior_start"), 0)
    o2 = cls_rows.get((k, "after_completion"), 0)
    need(a_ + o1 + o2 + nj == tot, f"{lab} partition", f"{a_}+{o1}+{o2}+{nj} vs {tot}", "01_attempts.sql")
    ev_tbl.append([lab, n(tot), n(a_), n(o1), n(o2), n(nj), f"{pct(o1 + o2 + nj, tot, lab)}%"])
pseudo_n = one("SELECT count(*) FROM ev3 WHERE pseudo")[0]
pseudo_in = one("SELECT count(*) FROM ev3 WHERE pseudo AND cls = 'in_attempt'")[0]
R["q2_event_table"] = ev_tbl
R["pseudo_exits"] = pseudo_n
R["pseudo_in_attempt"] = pseudo_in

same_ts = q("""WITH s AS (SELECT kind, cls, lag(kind) OVER w AS pk, ts = lag(ts) OVER w AS same FROM ev3 WINDOW w AS (PARTITION BY pid, job ORDER BY rid))
  SELECT pk || ' -> ' || kind, cls, count(*) FROM s WHERE same GROUP BY ALL ORDER BY 3 DESC, 1""")
inv = q("""WITH s AS (SELECT lt, lag(lt) OVER (PARTITION BY pid, job ORDER BY rid) AS plt FROM ev3)
  SELECT count(*) FILTER (WHERE lt < plt), count(*) FILTER (WHERE plt IS NOT NULL) FROM s""")[0]
zero_dur = one("SELECT count(*) FROM att WHERE completed = 1 AND dur_s <= 0")[0]
dupS = one("""SELECT count(*) FROM (SELECT ts = lag(ts) OVER (PARTITION BY pid, job ORDER BY rid) AS same FROM ev3 WHERE kind = 'S') WHERE same""")[0]
negS = one("SELECT count(*) FROM att WHERE sess_start < 0")[0]
dup_ids = """SELECT pid, job, an FROM (SELECT pid, job, an, ts = lag(ts) OVER (PARTITION BY pid, job ORDER BY rid) AS same FROM ev3 WHERE kind = 'S') WHERE same"""
# (a) exits/resumes attributed to an attempt must lie between its start and end (Time_utc); local-Time variant measured separately
viol_ids = """SELECT DISTINCT a.aid FROM att a JOIN ev3 e ON e.pid = a.pid AND e.job = a.job AND e.an = a.an
   WHERE e.cls = 'in_attempt' AND e.kind IN ('X', 'R') AND (e.ts < a.t_start OR (a.t_end IS NOT NULL AND e.ts > a.t_end))"""
viol_local = """SELECT DISTINCT a.aid FROM att a JOIN ev3 e ON e.pid = a.pid AND e.job = a.job AND e.an = a.an
   WHERE e.cls = 'in_attempt' AND e.kind IN ('X', 'R') AND (e.lt < a.lt_start OR (a.t_end IS NOT NULL AND e.lt > (SELECT lt FROM ev3 c WHERE c.pid = a.pid AND c.job = a.job AND c.an = a.an AND c.cls = 'attempt_end')))"""
# (b) completed attempts need >= 1 attributed subtask row or progress point before completion
bfail = "a.completed = 1 AND NOT EXISTS (SELECT 1 FROM sub_prog s WHERE s.aid = a.aid) AND NOT EXISTS (SELECT 1 FROM pt_prog p WHERE p.aid = a.aid)"
cnt_a = one(f"SELECT count(*) FROM ({viol_ids})")[0]
cnt_alocal = one(f"SELECT count(*) FROM ({viol_local})")[0]
cnt_b = one(f"SELECT count(*) FROM att a WHERE {bfail}")[0]
anom_old = one(f"""SELECT count(*) FROM att a WHERE (completed = 1 AND dur_s <= 0) OR sess_start < 0
   OR EXISTS (SELECT 1 FROM ({dup_ids}) d WHERE d.pid = a.pid AND d.job = a.job AND d.an = a.an)""")[0]
anom = one(f"""SELECT count(*) FROM att a WHERE (completed = 1 AND dur_s <= 0) OR sess_start < 0
   OR EXISTS (SELECT 1 FROM ({dup_ids}) d WHERE d.pid = a.pid AND d.job = a.job AND d.an = a.an)
   OR a.aid IN ({viol_ids}) OR ({bfail})""")[0]
anom_local = one(f"""SELECT count(*) FROM att a WHERE (completed = 1 AND dur_s <= 0) OR sess_start < 0
   OR EXISTS (SELECT 1 FROM ({dup_ids}) d WHERE d.pid = a.pid AND d.job = a.job AND d.an = a.an)
   OR a.aid IN ({viol_ids}) OR a.aid IN ({viol_local}) OR ({bfail})""")[0]
dup_c = one("""SELECT count(*) FROM (SELECT ts = lag(ts) OVER (PARTITION BY pid, job ORDER BY rid) AS same FROM ev3 WHERE kind = 'C') WHERE same""")[0]
R["q2_anom_extra"] = dict(old_checks=anom_old, a_utc=cnt_a, a_local=cnt_alocal, b_fail=cnt_b, with_local=anom_local)
R["q2_anom"] = dict(same_ts=same_ts, local_inversions=inv[0], adjacent_pairs=inv[1], zero_dur=zero_dur, dup_start_same_ts=dupS, neg_sess_start=negS,
                    anomalous_attempts=anom, dup_completion_same_ts=dup_c)
need(0 <= anom <= N_ATT, "anomalous attempts within range", f"{anom}", "q2 anomaly query")

ps_hist = q("""SELECT least(datediff('second', last_sr_ts, ts), 6) AS d, count(*), count(*) FILTER (WHERE lvl = 0) FROM ev3
  WHERE kind = 'X' AND cls = 'in_attempt' AND last_sr_ts IS NOT NULL GROUP BY 1 ORDER BY 1""")
ps_follow = q("""SELECT x.pseudo, count(*), count(*) FILTER (WHERE s.Time_utc IS NOT NULL AND datediff('second', x.ts, s.Time_utc) <= 120)
  FROM (SELECT * FROM ev3 WHERE kind = 'X' AND cls = 'in_attempt') x ASOF LEFT JOIN src.subtask_completed s ON x.pid = s.pid AND x.ts <= s.Time_utc GROUP BY 1 ORDER BY 1""")
ps_comp = q("""SELECT CASE WHEN n_exit > 0 THEN 'genuine' WHEN n_exit_raw > 0 THEN 'only_pseudo' ELSE 'none' END AS k, count(*), count(*) FILTER (WHERE completed = 1)
  FROM att GROUP BY 1 ORDER BY 1""")
R["pseudo_evidence"] = dict(hist=[list(r) for r in ps_hist], follow=[list(r) for r in ps_follow], comp=[list(r) for r in ps_comp])
dist = q("""SELECT 'raw' AS k, avg(n_exit_raw), quantile_cont(n_exit_raw, 0.5), quantile_cont(n_exit_raw, 0.9), max(n_exit_raw),
              count(*) FILTER (WHERE n_exit_raw = 0), count(*) FILTER (WHERE n_exit_raw = 1), count(*) FILTER (WHERE n_exit_raw >= 2) FROM att
            UNION ALL SELECT 'genuine', avg(n_exit), quantile_cont(n_exit, 0.5), quantile_cont(n_exit, 0.9), max(n_exit),
              count(*) FILTER (WHERE n_exit = 0), count(*) FILTER (WHERE n_exit = 1), count(*) FILTER (WHERE n_exit >= 2) FROM att
            UNION ALL SELECT 'resumes', avg(n_resume), quantile_cont(n_resume, 0.5), quantile_cont(n_resume, 0.9), max(n_resume),
              count(*) FILTER (WHERE n_resume = 0), count(*) FILTER (WHERE n_resume = 1), count(*) FILTER (WHERE n_resume >= 2) FROM att""")
q2c = [[{"raw": "job_exited 전부 (시도 안)", "genuine": "진짜 종료 (시작/재개 2초 이내 종료 제외)", "resumes": "job_resumed"}[r[0]], f(r[1], 3), f(r[2], 0), f(r[3], 0), n(r[4]),
        f"{pct(r[5], N_ATT)}%", f"{pct(r[6], N_ATT)}%", f"{pct(r[7], N_ATT)}%"] for r in dist]
dur = q("""SELECT count(*), quantile_cont(dur_s / 60.0, 0.5), quantile_cont(dur_s / 60.0, 0.9),
  count(*) FILTER (WHERE dur_s <= 900), count(*) FILTER (WHERE dur_s <= 3600), count(*) FILTER (WHERE dur_s <= 86400), count(*) FILTER (WHERE dur_s <= 604800) FROM att WHERE completed = 1""")[0]
R["q2_dur"] = dict(zip(["n", "p50_min", "p90_min", "le15m", "le1h", "le1d", "le7d"], dur))
q2d_rows = [[f"{pct(dur[i], dur[0])}%" for i in (3, 4, 5, 6)]]

modes = q("""SELECT mode, count(*), count(*) FILTER (WHERE completed = 1), count(*) FILTER (WHERE restarted), avg(n_exit), quantile_cont(n_exit, 0.5), quantile_cont(n_exit, 0.9),
  quantile_cont(dur_s / 60.0, 0.5) FILTER (WHERE completed = 1), quantile_cont(dur_s / 60.0, 0.9) FILTER (WHERE completed = 1)
  FROM att GROUP BY 1 ORDER BY 2 DESC""")
q2e = [[m[0], n(m[1]), f"{pct(m[1], N_ATT)}%", f"{pct(m[2], m[1])}%", f"{pct(m[3], m[1])}%", f(m[4], 3), f(m[5], 0), f(m[6], 0), f(m[7], 1), f(m[8], 1)] for m in modes]
need(sum(m[1] for m in modes) == N_ATT, "mode partition", "sum != attempts", "att.mode")
R["q2_modes"] = [list(m) for m in modes]

# variants of the attempt definition
merged = N_ATT - st["restarted"]
R["q2_variant"] = dict(attempts=N_ATT, completed=st["completed"], merged_attempts=merged,
                       completion_rate=round(100 * st["completed"] / N_ATT, 2), merged_completion_rate=round(100 * st["completed"] / merged, 2),
                       mean_exit_raw=dist[0][1], mean_exit_genuine=dist[1][1])

# ================================================================= Q3
q3 = []
q3b = []
for name, table, lab, has_a in (("subtask", "subtask_completed", "subtask_completed", True), ("task", "task_completed", "task_completed", True),
                                ("saved", "game_saved", "game_saved", True), ("state", "update_current_state", "update_current_state", False)):
    tot = src_cnt[table]
    cl = {k: v for k, v in q(f"SELECT cls, count(*) FROM attr_{name} GROUP BY 1")}
    need(sum(cl.values()) == tot, f"Q3 partition {table}", f"{sum(cl.values())} vs {tot}", f"03_attribute.sql attr_{name}")
    b_ok = cl.get("strict", 0) + cl.get("weak", 0)
    q3.append([lab, n(tot)] + [f"{n(cl.get(k, 0))} ({pct(cl.get(k, 0), tot)}%)" for k in ("strict", "weak", "ambiguous", "outside", "orphan_window", "no_window")] + [f"{pct(b_ok, tot)}%"])
    R[f"q3_b_{name}"] = cl
    if has_a:
        a = one(f"""SELECT count(*), count(*) FILTER (WHERE has_prefix), count(*) FILTER (WHERE a_ok), count(*) FILTER (WHERE a_aid IS NOT NULL),
           count(*) FILTER (WHERE a_aid IS NOT NULL AND b_aid IS NOT NULL), count(*) FILTER (WHERE a_aid = b_aid),
           count(*) FILTER (WHERE a_job IS NOT NULL AND b_job IS NOT NULL), count(*) FILTER (WHERE a_job = b_job),
           count(*) FILTER (WHERE a_job IS NOT NULL AND b_job IS NOT NULL AND regexp_replace(a_job, '^(TIME|WATER)_', '') = regexp_replace(b_job, '^(TIME|WATER)_', '')),
           count(*) FILTER (WHERE a_aid IS NOT NULL AND b_aid IS NULL), count(*) FILTER (WHERE a_aid IS NULL AND b_aid IS NOT NULL),
           count(*) FILTER (WHERE a_aid IS NOT NULL OR b_aid IS NOT NULL) FROM a_{name}""")
        need(a[0] == tot, f"Q3(a) rows {table}", f"{a[0]} vs {tot}", f"05_prefix_attr.sql a_{name}")
        q3b.append([lab, n(tot), f"{n(a[1])} ({pct(a[1], tot)}%)", f"{n(a[2])} ({pct(a[2], tot)}%)", f"{n(a[3])} ({pct(a[3], tot)}%)",
                    n(a[4]), f"{pct(a[5], a[4], 'agree attempt')}%", f"{pct(a[7], a[6], 'agree job')}%", f"{pct(a[8], a[6], 'agree base')}%",
                    n(a[9]), n(a[10]), f"{pct(a[11], tot)}%"])
        R[f"q3_a_{name}"] = list(a)
    else:
        q3b.append([lab, n(tot), "이름 열 없음", "-", "-", "-", "-", "-", "-", "-", "-", f"{pct(b_ok, tot)}% (시간 구간만)"])

seg_kinds = {k: v for k, v in q("SELECT end_kind, count(*) FROM seg2 GROUP BY 1")}
seg_orph = one("SELECT count(*) FROM seg2 WHERE aid IS NULL")[0]
R["q3_segments"] = dict(seg_kinds, orphan_segments=seg_orph, total=sum(seg_kinds.values()))

# ================================================================= Q4
prog = one("""SELECT count(*), count(*) FILTER (WHERE p.n >= 2), count(*) FILTER (WHERE p.n >= 2 AND p.viol = 0),
  count(*) FILTER (WHERE s.n >= 2), count(*) FILTER (WHERE s.n >= 2 AND s.viol = 0),
  count(*) FILTER (WHERE coalesce(p.n, 0) + coalesce(s.n, 0) >= 2),
  count(*) FILTER (WHERE p.n IS NOT NULL), count(*) FILTER (WHERE s.n IS NOT NULL)
  FROM att a LEFT JOIN pt_prog p USING (aid) LEFT JOIN sub_prog s USING (aid)""")
comp = one("""SELECT count(*), count(*) FILTER (WHERE s.n IS NOT NULL), quantile_cont(s.lvl_last, [0.1, 0.5, 0.9]), count(*) FILTER (WHERE s.lvl_last >= 0.9), count(*) FILTER (WHERE s.lvl_last >= 0.999),
  count(*) FILTER (WHERE p.n IS NOT NULL), quantile_cont(p.lvl_last, [0.1, 0.5, 0.9]), count(*) FILTER (WHERE p.lvl_last >= 0.9)
  FROM att a LEFT JOIN pt_prog p USING (aid) LEFT JOIN sub_prog s USING (aid) WHERE a.completed = 1""")
inc = one("""SELECT count(*), count(*) FILTER (WHERE s.n IS NOT NULL), quantile_cont(s.lvl_last, [0.1, 0.5, 0.9]), count(*) FILTER (WHERE s.lvl_last >= 0.9)
  FROM att a LEFT JOIN sub_prog s USING (aid) WHERE a.completed = 0""")
ex0 = one("SELECT count(*), count(*) FILTER (WHERE lvl = 0) FROM ev3 WHERE kind = 'X' AND cls = 'in_attempt' AND NOT pseudo AND lvl IS NOT NULL")
R["q4"] = dict(attempts=prog[0], exit_resume_ge2=prog[1], exit_resume_mono=prog[2], sub_ge2=prog[3], sub_mono=prog[4], either_ge2=prog[5],
               with_pts=prog[6], with_sub=prog[7], completed=comp[0], comp_sub=comp[1], comp_sub_q=comp[2], comp_sub_ge09=comp[3], comp_sub_ge0999=comp[4],
               comp_pts=comp[5], comp_pts_q=comp[6], comp_pts_ge09=comp[7], open_n=inc[0], open_sub=inc[1], open_sub_q=inc[2], open_sub_ge09=inc[3],
               genuine_exit_with_lvl=ex0[0], genuine_exit_lvl0=ex0[1])
q4 = [["종료/재개 이벤트 (job_exited 진짜 종료 + job_resumed)", n(prog[6]), f"{pct(prog[1], prog[0])}%", f"{pct(prog[2], prog[1], 'mono pts')}%"],
      ["시간 구간으로 귀속된 subtask_completed 행", n(prog[7]), f"{pct(prog[3], prog[0])}%", f"{pct(prog[4], prog[3], 'mono sub')}%"],
      ["위 둘 합산 (포인트 수 합 >= 2)", "-", f"{pct(prog[5], prog[0])}%", "-"]]
q4b = [["완료 시도 / subtask 마지막 값", n(comp[1]), f(comp[2][0], 3), f(comp[2][1], 3), f(comp[2][2], 3), f"{pct(comp[3], comp[1])}%"],
       ["완료 시도 / 종료·재개 마지막 값", n(comp[5]), f(comp[6][0], 3), f(comp[6][1], 3), f(comp[6][2], 3), f"{pct(comp[7], comp[5])}%"],
       ["미완료 시도 / subtask 마지막 값", n(inc[1]), f(inc[2][0], 3), f(inc[2][1], 3), f(inc[2][2], 3), f"{pct(inc[3], inc[1])}%"]]

# ================================================================= Q5
months = q(f"""SELECT strftime(t_start, '%Y-%m') m, count(*), count(DISTINCT pid), count(*) FILTER (WHERE completed = 1),
   count(*) FILTER (WHERE t_start >= TIMESTAMP '{T_STATE0}'), count(*) FILTER (WHERE t_start + INTERVAL 7 DAY > {GS}) FROM att GROUP BY 1 ORDER BY 1""")
need(sum(m[1] for m in months) == N_ATT, "monthly partition", "sum != attempts", "att.t_start")
q5a = [[m[0], n(m[1]), n(m[2]), f"{pct(m[3], m[1])}%", n(m[4]), n(m[5])] for m in months]
st_pl = one("SELECT count(DISTINCT pid) FROM src.update_current_state")[0]
ov = one(f"""SELECT count(*) FILTER (WHERE t_start >= TIMESTAMP '{T_STATE0}'), count(*) FILTER (WHERE pid IN (SELECT DISTINCT pid FROM src.update_current_state)),
  count(*) FILTER (WHERE t_start >= TIMESTAMP '{T_STATE0}' AND pid IN (SELECT DISTINCT pid FROM src.update_current_state)),
  count(*) FILTER (WHERE aid IN (SELECT DISTINCT aid FROM attr_state WHERE aid IS NOT NULL)),
  count(DISTINCT pid) FILTER (WHERE t_start >= TIMESTAMP '{T_STATE0}') FROM att""")
R["q5_state_overlap"] = dict(state_players=st_pl, attempts_in_window=ov[0], attempts_of_state_players=ov[1], both=ov[2], attempts_with_state_rows=ov[3], players_in_window=ov[4])
q5b = [["시도 시작이 update_current_state 시작({}) 이후".format(str(T_STATE0)[:16]), n(ov[0]), f"{pct(ov[0], N_ATT)}%"],
       [f"update_current_state가 있는 {n(st_pl)}명의 모든 시도", n(ov[1]), f"{pct(ov[1], N_ATT)}%"],
       ["위 두 조건 모두", n(ov[2]), f"{pct(ov[2], N_ATT)}%"],
       ["귀속된 update_current_state 행이 1개 이상 있는 시도", n(ov[3]), f"{pct(ov[3], N_ATT)}%"]]


def split(where, cutoff, H):
    """Time split at `cutoff` for target 'not completed within H days'.
    Label observed iff start + H <= data end (everyone else is dropped, completed or not). Train = labeled and start + H <= cutoff (embargo)."""
    lab = f"t_start + INTERVAL {H} DAY <= {GS}"
    neg = f"NOT (completed = 1 AND t_end <= t_start + INTERVAL {H} DAY)"
    c = f"TIMESTAMP '{cutoff}'"
    r = one(f"""SELECT count(*) FILTER (WHERE t_start < {c}), count(*) FILTER (WHERE t_start >= {c}),
      count(*) FILTER (WHERE t_start >= {c} AND {lab}), count(*) FILTER (WHERE t_start >= {c} AND {lab} AND {neg}),
      count(*) FILTER (WHERE {lab}),
      count(*) FILTER (WHERE t_start + INTERVAL {H} DAY <= {c}), count(*) FILTER (WHERE t_start + INTERVAL {H} DAY <= {c} AND {neg})
      FROM att WHERE {where}""")
    sh = one(f"""WITH tr AS (SELECT DISTINCT pid FROM att WHERE {where} AND t_start < {c}),
      te AS (SELECT pid FROM att WHERE {where} AND t_start >= {c} AND {lab})
      SELECT count(*), count(*) FILTER (WHERE pid NOT IN (SELECT pid FROM tr)), count(DISTINCT pid),
             count(DISTINCT pid) FILTER (WHERE pid IN (SELECT pid FROM src.demographics WHERE first_login >= TIMESTAMP '2023-01-31')),
             count(DISTINCT pid) FILTER (WHERE pid NOT IN (SELECT pid FROM tr)) FROM te""")
    need(sh[0] == r[2], "split test attempts reconcile", f"{sh[0]} vs {r[2]}", "split() query")
    return dict(train=r[0], test=r[1], test_labeled=r[2], test_censored=r[1] - r[2], test_neg=r[3], scope_labeled=r[4], train_emb=r[5], train_emb_neg=r[6],
                test_noprior_attempts=sh[1], test_players=sh[2], test_players_new=sh[3], test_players_noprior=sh[4])


scopes = {"A": "TRUE", "B": f"t_start >= TIMESTAMP '{T_STATE0}'"}
CANDS = ["2022-10-01", "2022-11-01", "2022-11-15", "2022-12-01", "2022-12-15", "2023-01-01", "2023-01-15", "2023-02-01", "2023-02-15", "2023-03-01", "2023-03-15"]
q5c = []
R["q5_splits"] = []
R["c2"] = {}
for sc, where in scopes.items():
    nsc = one(f"SELECT count(*) FROM att WHERE {where}")[0]
    first = one(f"SELECT min(t_start) FROM att WHERE {where}")[0]
    cuts = [c_ for c_ in CANDS if str(first.date()) < c_]
    rows_sc = []
    for cut in cuts:
        sp = split(where, cut, 7)
        sp["labeled_share"] = pct(sp["test_labeled"], sp["scope_labeled"], "labeled test share")
        rows_sc.append((cut, sp))
    ok = [c_ for c_, sp in rows_sc if sp["labeled_share"] >= THR["c2_test_share"]]
    need(ok, f"a cutoff leaves >= {THR['c2_test_share']}% labeled attempts in test (scope {sc})", f"candidates {cuts}", "CANDS in v0_linking.py")
    used = max(ok)
    R["c2"][sc] = dict(cutoff=used, H=7, **dict(rows_sc)[used])
    todo = [(c_, 7, sp) for c_, sp in rows_sc] + [(used, H_, split(where, used, H_)) for H_ in (1, 30)]
    for cut, H, sp in todo:
        if "labeled_share" not in sp:
            sp["labeled_share"] = pct(sp["test_labeled"], sp["scope_labeled"], "labeled test share")
        q5c.append([sc, cut + (" (사용)" if cut == used and H == 7 else ""), f"{H}일", n(sp["train_emb"]), n(sp["train_emb_neg"]), n(sp["test"]), n(sp["test_labeled"]), n(sp["test_censored"]),
                    f"{sp['labeled_share']}%", n(sp["test_neg"]), f"{pct(sp['test_neg'], sp['test_labeled']) if sp['test_labeled'] else 0}%",
                    f"{pct(sp['test_noprior_attempts'], sp['test_labeled']) if sp['test_labeled'] else 0}%", f"{pct(sp['test_players_new'], sp['test_players']) if sp['test_players'] else 0}%"])
        R["q5_splits"].append(dict(scope=sc, cutoff=cut, H=H, **sp))
need(R["c2"]["A"]["cutoff"] == "2023-02-01", "scope A primary cutoff is the fixed 2023-02-01", f"rule gave {R['c2']['A']['cutoff']}", "CANDS / split rule")

# ================================================================= Q6
H_LAB = {"T1": ("1일 안에 완료하지 못함", 1), "T7": ("7일 안에 완료하지 못함", 7), "TF": ("끝까지 완료하지 못함 (시작 후 30일 이상 관측된 시도만)", 30)}
MOM = {"M0": ("시도 시작 시점", "TRUE"), "M1": ("첫 진짜 종료 시점", "t_first_exit IS NOT NULL"),
       "M3": (f"시작 {M3_MIN}분 후 (그때까지 완료하지도 재시작으로 대체되지도 않은 시도)", "(t_end IS NULL OR t_end >= m3) AND (t_restart IS NULL OR t_restart >= m3)")}
q6 = []
R["q6"] = []
for tk, (tl, H) in H_LAB.items():
    for mk, (ml, mwhere) in MOM.items():
        extra = f" AND t_first_exit <= t_start + INTERVAL {H} DAY" if mk == "M1" else ""
        r = one(f"""SELECT count(*), count(DISTINCT pid), count(*) FILTER (WHERE t_start + INTERVAL {H} DAY <= {GS}),
           count(*) FILTER (WHERE t_start + INTERVAL {H} DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL {H} DAY)),
           count(DISTINCT pid) FILTER (WHERE t_start + INTERVAL {H} DAY <= {GS}) FROM att WHERE {mwhere}{extra}""")
        known, pos = r[2], r[3]
        q6.append([f"{tk}: {tl}", f"{mk}: {ml}", n(r[0]), f"{pct(r[0], N_ATT)}%", n(r[1]), n(known), n(pos), f"{pct(pos, known) if known else 0}%"])
        R["q6"].append(dict(target=tk, moment=mk, eligible=r[0], players=r[1], labeled=known, positives=pos, share=pct(r[0], N_ATT)))

# feature-group availability per moment population
con.execute("CREATE OR REPLACE TABLE pst AS SELECT pid, min(Time_utc) AS min_ts FROM src.update_current_state GROUP BY pid")


def avail(mk):
    where = MOM[mk][1].replace("t_end", "a.t_end").replace("t_restart", "a.t_restart").replace("t_first_exit", "a.t_first_exit").replace("m3", "a.m3")
    g4 = {"M0": "FALSE", "M1": "s1.n > 0", "M3": "s3.n > 0"}[mk]
    g5 = {"M0": "FALSE", "M1": "a.t_first_exit IS NOT NULL", "M3": "e3.n_x + e3.n_r > 0"}[mk]
    g6 = {"M0": "a.t_start > p.min_ts", "M1": "t1.n > 0", "M3": "t3.n > 0"}[mk]
    return one(f"""SELECT count(*), count(*) FILTER (WHERE a.mode IS NOT NULL AND a.job IS NOT NULL), count(*) FILTER (WHERE a.n_prior_att >= 1),
       count(*) FILTER (WHERE a.sess_start >= 0), count(*) FILTER (WHERE {g4}), count(*) FILTER (WHERE {g5}), count(*) FILTER (WHERE {g6}),
       count(*) FILTER (WHERE a.n_prior_prompt >= 1), count(*) FILTER (WHERE d.age IS NOT NULL)
       FROM att a LEFT JOIN f_sub3 s3 USING (aid) LEFT JOIN f_st3 t3 USING (aid) LEFT JOIN f_sub1 s1 USING (aid) LEFT JOIN f_st1 t1 USING (aid)
       LEFT JOIN f_ev3 e3 USING (aid) LEFT JOIN src.demographics d ON d.pid = a.pid LEFT JOIN pst p ON p.pid = a.pid WHERE {where}""")


GROUPS = [("G1 콘텐츠 속성 (job, 모드, 코드북 순서)", "job_started의 CurrentJobName, CurrentGameMode + codebook Levels"),
          ("G2 플레이어 과거 이력 (이전 시도 수, 이전 완료 수, 이전 로그인 수)", "시작 이전의 job_* 이벤트, player_logged_in"),
          ("G3 세션 맥락 (시작 시 CurrentSessionLength, 시작 시각의 요일/시간)", "job_started"),
          ("G4 시도 안 행동 (moment 이전 subtask 수, LevelProgressionAmount)", "귀속된 subtask_completed 행 (moment 이전)"),
          ("G5 시도 안 중단 이력 (moment 이전 종료/재개 수, 종료 시점 진행도)", "job_exited, job_resumed (moment 이전)"),
          ("G6 상태 행 (idle/메뉴/위치 등)", "귀속된 update_current_state 행, 해당 플레이어에 상태 행이 시작된 뒤"),
          ("G7 설문 이력 (이전 study_prompt_answered 수)", "study_prompt_answered (시도 시작 이전)"),
          ("G8 인구통계 (age, gender, country) - 사용 수에서 제외", "demographics 정적 열만 (시각 없음)")]
av = {mk: avail(mk) for mk in MOM}
q6b = []
usable = {}
for gi, (gname, gsrc) in enumerate(GROUPS):
    row = [gname, gsrc]
    for mk in MOM:
        tot = av[mk][0]
        v = av[mk][1 + gi]
        row.append(f"{pct(v, tot)}%" + (" (구성상 100%)" if (gi == 0 or (gi == 4 and mk == "M1")) else ""))
        usable.setdefault(mk, 0)
        if gi != 7:  # G8 (static demographics, no timestamp) is excluded from the usable count
            usable[mk] += int(100.0 * v / tot >= THR["usable_cov"])
    q6b.append(row)
R["q6_avail"] = {mk: list(av[mk]) for mk in MOM}
R["q6_usable_groups"] = usable
leak = [["demographics.responses, logins, last_login, n_demographics", "전체 기간 합계/마지막 값이라 시점 이전 값이 아님. 쓰지 않는 열로 분류."],
        ["job_completed.* (같은 시도의 종료 이벤트)", "라벨 자체. moment 이후 이벤트."],
        ["game_saved.LastTaskCompleted, job_*.LastTaskCompleted", "그 행의 시각까지의 값이라 해당 행 시각 이전 정보로 쓸 수 있음."]]

# C1-C3
orph_c = C_o1 + C_o2
c1 = dict(anom_start=anom, anom_pct=round(100.0 * anom / N_ATT, 4), wellformed_pct=round(100.0 - 100.0 * anom / N_ATT, 4), orphan_c=orph_c, orphan_c_pct=pct(orph_c, 155_100),
          orphan_c_dedup=orph_c - dup_c, orphan_c_dedup_pct=pct(orph_c - dup_c, 155_100))
R["c1"] = c1
best = max(((r["share"], r["target"], r["moment"]) for r in R["q6"] if usable[r["moment"]] >= 3), default=None)
R["c3_best"] = best
for r in R["q6"]:
    need(0 <= r["positives"] <= r["labeled"] <= r["eligible"] <= N_ATT, "Q6 counts nested", str(r), "Q6 query")

# attempt-definition variants measured on the same scope-A 7-day split
cut_a = R["c2"]["A"]["cutoff"]
con.execute("""CREATE OR REPLACE TABLE att_m AS SELECT pid, job, ch, arg_min(mode, an) AS mode, min(t_start) AS t_start, max(completed) AS completed, min(t_end) AS t_end, count(*) AS n_merged FROM (
  SELECT *, coalesce(sum((NOT restarted)::INT) OVER (PARTITION BY pid, job ORDER BY an ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS ch FROM att) GROUP BY pid, job, ch""")
mm = one(f"""SELECT count(*), count(*) FILTER (WHERE t_start >= TIMESTAMP '{cut_a}'),
  count(*) FILTER (WHERE t_start >= TIMESTAMP '{cut_a}' AND t_start + INTERVAL 7 DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL 7 DAY)),
  count(*) FILTER (WHERE t_start + INTERVAL 7 DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL 7 DAY)), sum(completed) FROM att_m""")
need(mm[0] == merged and mm[4] == st["completed"], "merged-restart variant reconciles", f"{mm[0]} vs {merged}; {mm[4]} vs {st['completed']}", "att_m")
r1 = one("SELECT count(*) FILTER (WHERE n_exit_raw >= 1), count(*) FILTER (WHERE n_exit >= 1) FROM att")
vm = q(f"""SELECT 'primary' d, mode, count(*), count(*) FILTER (WHERE completed = 1), count(*) FILTER (WHERE restarted),
    count(*) FILTER (WHERE t_start >= TIMESTAMP '{cut_a}' AND t_start + INTERVAL 7 DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL 7 DAY)) FROM att GROUP BY 2
  UNION ALL SELECT 'merged', mode, count(*), count(*) FILTER (WHERE completed = 1), 0,
    count(*) FILTER (WHERE t_start >= TIMESTAMP '{cut_a}' AND t_start + INTERVAL 7 DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL 7 DAY)) FROM att_m GROUP BY 2 ORDER BY 1 DESC, 3 DESC""")
R["variants_by_mode"] = [list(r) for r in vm]
R["variants"] = dict(merged_attempts=mm[0], merged_test=mm[1], merged_test_neg=mm[2], merged_neg_all=mm[3], m1_raw=r1[0], m1_genuine=r1[1],
                     prim_neg_all=one(f"SELECT count(*) FROM att WHERE t_start + INTERVAL 7 DAY <= {GS} AND NOT (completed = 1 AND t_end <= t_start + INTERVAL 7 DAY)")[0])

# ---------------------------------------------------------------- O1-O4 (measured)
o1w = q("""WITH u AS (SELECT 'update_current_state' t, Time_utc ts, pid FROM src.update_current_state UNION ALL SELECT 'game_saved', Time_utc, pid FROM src.game_saved
  UNION ALL SELECT 'study_reward_claimed', Time_utc, pid FROM src.study_reward_claimed UNION ALL SELECT 'study_reward_unlocked', Time_utc, pid FROM src.study_reward_unlocked
  UNION ALL SELECT 'job_started', Time_utc, pid FROM src.job_started)
  SELECT strftime(date_trunc('week', ts), '%Y-%m-%d') w, t, count(*), count(DISTINCT pid) FROM u WHERE ts >= TIMESTAMP '2023-01-09' AND ts < TIMESTAMP '2023-02-27' GROUP BY ALL ORDER BY 1, 2""")
piv = {}
for w, t_, c_, p_ in o1w:
    piv.setdefault(w, {})[t_] = f"{c_:,} / {p_:,}"
o1_tabs = ["update_current_state", "game_saved", "study_reward_claimed", "study_reward_unlocked", "job_started"]
o1a = [[w] + [piv[w].get(t_, "0") for t_ in o1_tabs] for w in sorted(piv)]
o1d = q("""SELECT strftime(date_trunc('day', Time_utc), '%Y-%m-%d'), count(*), count(DISTINCT pid) FROM src.game_saved WHERE Time_utc >= TIMESTAMP '2023-01-29' GROUP BY 1 ORDER BY 1""")
o1r = one(f"""WITH u AS (SELECT pid, min(Time_utc) f FROM src.update_current_state GROUP BY 1)
  SELECT count(*), count(*) FILTER (WHERE d.first_login >= TIMESTAMP '2023-01-31'), count(*) FILTER (WHERE u.f < TIMESTAMP '{T_STATE0}') FROM u JOIN src.demographics d USING (pid)""")
o1p = one(f"""SELECT count(DISTINCT pid), count(DISTINCT pid) FILTER (WHERE pid IN (SELECT pid FROM src.update_current_state)) FROM src.job_started WHERE Time_utc >= TIMESTAMP '{T_STATE0}'""")
o1g = one("SELECT max(Time_utc), count(*) FILTER (WHERE Time_utc >= TIMESTAMP '2023-02-01') FROM src.game_saved")
js_week = {w_: int(c_.split(" / ")[0].replace(",", "")) for w_, t_, c_, p_ in [(w, t, f"{cc:,}", pp) for w, t, cc, pp in o1w] if t_ == "job_started"}
gs_pl = one("SELECT count(DISTINCT pid) FROM src.game_saved")[0]
gs_pre = one("SELECT min(c), max(c) FROM (SELECT count(*) c FROM src.game_saved WHERE Time_utc >= TIMESTAMP '2023-01-16' AND Time_utc < TIMESTAMP '2023-01-31' GROUP BY date_trunc('day', Time_utc))")
R["o1"] = dict(js_prev_week=js_week["2023-01-23"], js_switch_week=js_week["2023-01-30"], game_saved_players=gs_pl, game_saved_daily_pre=list(gs_pre), weekly=o1a, daily_saved=[[a, b, c_] for a, b, c_ in o1d], state_players=o1r[0], state_players_first_login_ge_0131=o1r[1], state_rows_before_start=o1r[2],
               js_players_after=o1p[0], js_players_after_with_state=o1p[1], game_saved_last=str(o1g[0]), game_saved_rows_feb=o1g[1])

o2k = q("WITH o AS (SELECT pid, datediff('minute', lt, ts) AS m FROM ev3 UNION ALL SELECT pid, datediff('minute', \"Time\", Time_utc) FROM src.player_logged_in UNION ALL SELECT pid, datediff('minute', \"Time\", Time_utc) FROM src.exited_game), p AS (SELECT pid, count(DISTINCT m) k FROM o GROUP BY 1) SELECT least(k, 3), count(*) FROM p GROUP BY 1 ORDER BY 1")
con.execute("""CREATE OR REPLACE TABLE off AS SELECT pid, ts, datediff('minute', lt, ts) AS m FROM ev3
  UNION ALL SELECT pid, Time_utc, datediff('minute', "Time", Time_utc) FROM src.player_logged_in UNION ALL SELECT pid, Time_utc, datediff('minute', "Time", Time_utc) FROM src.exited_game""")
con.execute("""CREATE OR REPLACE TABLE chg AS WITH s AS (SELECT pid, ts, m, lag(m) OVER w AS pm, lag(ts) OVER w AS pts FROM off WINDOW w AS (PARTITION BY pid ORDER BY ts, m))
  SELECT pid, pts, ts, m - pm AS delta FROM s WHERE pm IS NOT NULL AND m <> pm""")
DST = ["2022-09-25", "2022-10-02", "2022-10-30", "2022-11-06", "2023-03-12", "2023-03-26", "2023-04-02"]
dl = ",".join(f"DATE '{d}'" for d in DST)
o2c = one(f"""SELECT count(*), count(DISTINCT pid), count(*) FILTER (WHERE abs(delta) = 60),
  count(*) FILTER (WHERE abs(delta) = 60 AND EXISTS (SELECT 1 FROM (SELECT unnest([{dl}]) AS d) WHERE d BETWEEN cast(pts AS DATE) - 1 AND cast(ts AS DATE))),
  count(*) FILTER (WHERE abs(delta) <> 60),
  count(*) FILTER (WHERE abs(delta) <> 60 AND EXISTS (SELECT 1 FROM (SELECT unnest([{dl}]) AS d) WHERE d BETWEEN cast(pts AS DATE) - 1 AND cast(ts AS DATE))) FROM chg""")
o2n = one("SELECT count(DISTINCT pid) FROM off")[0]
need(sum(r[1] for r in o2k) == o2n, "O2 players partition", f"{sum(r[1] for r in o2k)} vs {o2n}", "off table")
o2d = one(f"""SELECT count(*) FILTER (WHERE abs(delta) = 60 AND datediff('hour', pts, ts) < 1), count(*) FILTER (WHERE abs(delta) = 60 AND ts < TIMESTAMP '{T_STATE0}'),
  count(*) FILTER (WHERE abs(delta) = 60 AND ts >= TIMESTAMP '{T_STATE0}'), count(*) FILTER (WHERE delta = 60), count(*) FILTER (WHERE delta = -60),
  count(*) FILTER (WHERE abs(delta) = 60 AND ts >= TIMESTAMP '{T_STATE0}' AND ts < TIMESTAMP '{T_STATE0}' + INTERVAL 2 DAY) FROM chg""")
R["o2"] = dict(gap_lt_1h=o2d[0], d60_before_switch=o2d[1], d60_after_switch=o2d[2], plus60=o2d[3], minus60=o2d[4], d60_first2days=o2d[5], players=o2n, by_k=[list(r) for r in o2k], changes=o2c[0], players_with_change=o2c[1], d60=o2c[2], d60_in_dst=o2c[3], other=o2c[4], other_in_dst=o2c[5], dst_dates=DST)

o3 = q("""SELECT t, count(*), count(*) FILTER (WHERE s < 0), min(s) FROM (SELECT 'job_started' t, CurrentSessionLength s FROM src.job_started UNION ALL SELECT 'job_exited', CurrentSessionLength FROM src.job_exited
  UNION ALL SELECT 'job_completed', CurrentSessionLength FROM src.job_completed UNION ALL SELECT 'job_resumed', CurrentSessionLength FROM src.job_resumed
  UNION ALL SELECT 'update_current_state', CurrentSessionLength FROM src.update_current_state UNION ALL SELECT 'game_saved', CurrentSessionLength FROM src.game_saved) GROUP BY 1 ORDER BY 1""")
o3c = one("""SELECT count(*), count(*) FILTER (WHERE v > 1e6), count(*) FILTER (WHERE v > 1e8), count(*) FILTER (WHERE v >= 1e9), count(DISTINCT pid), count(DISTINCT pid) FILTER (WHERE v > 1e8),
  quantile_cont(v, [0.5, 0.99, 0.999]), count(*) FILTER (WHERE v > 1e8 AND v < 9.9e8), max(v) FILTER (WHERE t = 'game_saved'), max(v) FILTER (WHERE t = 'job_exited'), max(v) FILTER (WHERE t = 'update_current_state') FROM (SELECT 'game_saved' t, pid, CurrentCreditAmount v FROM src.game_saved UNION ALL SELECT 'job_exited', pid, CurrentCreditAmount FROM src.job_exited UNION ALL SELECT 'update_current_state', pid, CurrentCreditAmount FROM src.update_current_state)""")
o3a = one("""SELECT count(*) FILTER (WHERE a.sess_start < 0), count(*) FROM att a""")
o3x = one("""SELECT count(DISTINCT aid) FROM (SELECT a.aid FROM att a JOIN src.job_exited x ON x.pid = a.pid AND x.CurrentJobName = a.job AND x.Time_utc BETWEEN a.t_start AND coalesce(a.t_end, a.t_last) WHERE x.CurrentCreditAmount > 1e8)""")[0]
R["o3"] = dict(sess=[list(r) for r in o3], credit=[o3c[0], o3c[1], o3c[2], o3c[3], o3c[4], o3c[5]], credit_q=list(o3c[6]), credit_mid=o3c[7], credit_max=list(o3c[8:11]), attempts_neg_sess_start=o3a[0], attempts_credit_gt_1e8_in_exit=o3x)

o4 = one("""WITH g AS (SELECT pid, "Time" t, count(*) n, count(DISTINCT LastSubtaskCompleted) ds,
  count(DISTINCT (CrouchState, CurrentExtension, CurrentGameMode, CurrentNozzle, CurrentPosition, CurrentWasher, LastSubtaskCompleted, LevelProgressionAmount, Time_utc)) dall
  FROM src.subtask_completed GROUP BY 1, 2 HAVING count(*) > 1)
  SELECT count(*), sum(n), sum(n - 1), count(*) FILTER (WHERE ds = n), count(*) FILTER (WHERE ds = 1), count(*) FILTER (WHERE ds > 1 AND ds < n), sum(n - dall) FROM g""")
o4b = q("""SELECT least(n, 6), count(*) FROM (SELECT count(*) n FROM src.subtask_completed GROUP BY pid, "Time" HAVING count(*) > 1) GROUP BY 1 ORDER BY 1""")
o4j = [[t_, one(f"SELECT (SELECT count(*) FROM src.{t_}) - (SELECT count(*) FROM (SELECT DISTINCT * FROM src.{t_}))")[0]] for t_ in ("job_started", "job_exited", "job_resumed", "job_completed", "task_completed")]
R["o4"] = dict(groups=o4[0], rows_in_groups=o4[1], extra_rows=o4[2], all_diff_subtask=o4[3], same_subtask=o4[4], mixed=o4[5], exact_dup_rows=o4[6], size_hist=[list(r) for r in o4b], job_exact_dups=[list(r) for r in o4j])

# ---------------------------------------------------------------- numbers file + determinism hash
R["runtime_seconds"] = None
body = json.dumps({k: v for k, v in R.items() if k not in ("runtime_seconds", "build_seconds")}, sort_keys=True, default=str, ensure_ascii=False)
digest = hashlib.sha1(body.encode("utf-8")).hexdigest()[:12]


# ================================================================= document
V = R["variants"]
c2a, c2b = R["c2"]["A"], R["c2"]["B"]
L = []
w = L.append
w("# v0 검증: 플레이어 x 콘텐츠 시도 이력 재구성과 시점 기준 피처 구성 여부")
w("")
w(f"자동 생성 문서: `python src/data/v0_linking.py` (저장소 루트). 데이터 `data/content.duckdb`, 수치 지문 `{digest}`. 같은 데이터로 다시 실행하면 지문과 아래 숫자가 같다. "
  f"개인 식별자(pid)와 원본 행은 싣지 않고 집계만 싣는다. 시간 기준은 `Time_utc`이고 데이터 끝(G)은 `{G}` (UTC)이다.")
w("")
w("## 0. 용어와 정의")
w("")
w("- 콘텐츠 = job (`CurrentJobName`; job_completed는 `LastJobCompleted`). 시도(attempt) = 한 pid x job에서 job_started 하나부터 같은 pid x job의 다음 job_completed까지. 그 사이의 job_exited / job_resumed는 중단과 재개. 완료 전에 같은 pid x job의 job_started가 또 오면 앞 시도는 \"재시작\"으로 끝나고 새 시도가 시작된다.")
w("- 한 플레이어 안의 이벤트 순서는 `Time_utc`, 같은 초에서는 start < resume < exit < complete 순. 로컬 `Time`은 순서에 쓰지 않는다 (O2 참고).")
w(f"- 가짜 종료(pseudo exit) = 같은 pid x job의 직전 job_started/job_resumed로부터 {PSEUDO_SEC}초 이내에 찍힌 job_exited. 전체 {n(pseudo_n)}건 (시도 안 {n(pseudo_in)}건). 근거는 아래 표. 진짜 종료 = 가짜 종료가 아닌 시도 안의 job_exited.")
w("- 귀속 (b) 시간 구간: 구간 시작 = job_started/job_resumed, 구간 끝 = 같은 pid x job의 다음 job_completed 또는 진짜 종료. 끝이 없는 구간은 \"열린 구간\"이고 같은 pid의 다음 이벤트(없으면 데이터 끝)까지로 본다. 행이 구간 하나에만 들어가고 그 구간이 닫혀 있으면 strict, 열려 있으면 weak, 구간 2개 이상에 걸치면 ambiguous, 어떤 구간 밖이면 outside, 어떤 구간보다 앞이면 no_window, 시도에 속하지 않는 job_resumed 구간이면 orphan_window.")
w("- 귀속 (a) 이름 접두어: `LastSubtaskCompleted`가 점(.)을 포함하면 첫 토막, `LastTaskCompleted`는 그대로. 접두어 -> job 대응표는 (b) strict 행에서 학습하고, 플레이어를 hash(pid)%2로 나눠 반대쪽 절반에서 학습한 표만 적용한다 (같은 행을 학습과 평가에 쓰지 않음).")
w("")
pe = R["pseudo_evidence"]
w(f"가짜 종료 근거 (시도 안 job_exited {n(sum(r[1] for r in pe['hist']))}건, 직전 시작/재개 이후 경과 초):")
w("")
w(md(["경과 초", "job_exited 건수", "진행도 0인 건수 (%)"], [[(str(r[0]) if r[0] < 6 else "6 이상"), n(r[1]), f"{n(r[2])} ({pct(r[2], r[1])}%)"] for r in pe["hist"]]))
w("")
fw = {bool(r[0]): r for r in pe["follow"]}
cp = {r[0]: r for r in pe["comp"]}
w(md(["측정", "가짜 종료", "진짜 종료"],
     [["같은 pid의 subtask_completed가 종료 후 120초 안에 이어진 비율", f"{n(fw[True][2])} / {n(fw[True][1])} ({pct(fw[True][2], fw[True][1])}%)", f"{n(fw[False][2])} / {n(fw[False][1])} ({pct(fw[False][2], fw[False][1])}%)"]]))
w("")
w(md(["시도 분류", "시도", "완료 %"],
     [["종료가 없음", n(cp["none"][1]), f"{pct(cp['none'][2], cp['none'][1])}%"], ["가짜 종료만 있음", n(cp["only_pseudo"][1]), f"{pct(cp['only_pseudo'][2], cp['only_pseudo'][1])}%"], ["진짜 종료가 1회 이상", n(cp["genuine"][1]), f"{pct(cp['genuine'][2], cp['genuine'][1])}%"]]))
w("")
w("## 1. Q1 키")
w("")
w("### 1.1 CurrentJobName 과 코드북 Levels")
w("")
w(md(["테이블", "고유 job 수", "코드북에 있음", "코드북에 없음", "행", "코드북에 있는 행", "%"], R["q1_codebook_rows"]))
w("")
cb_ = R["q1_codebook"]
w(f"결론: DB의 job 이름 {cb_['db_names']}개는 모두 코드북 Levels({cb_['codebook_names']}개)에 있다 (행 기준 100%). 코드북에만 있는 이름 {len(cb_['codebook_not_in_db'])}개: {', '.join(cb_['codebook_not_in_db'])}. job_resumed는 Career 모드만이라 {R['q1_codebook_rows'][2][1]}개 이름만 나온다.")
w("")
w("### 1.2 이름 접두어 -> job")
w("")
qp = R["q1_prefix"]
w(md(["측정", "접두어 수", "% (접두어)", "행 수", "% (행)"],
     [["대응표를 만든 접두어 (task/subtask strict 행 기준)", qp["prefixes"], "100%", n(qp["ev_total"]), "100%"],
      ["정확히 1개 job에만 나타남", qp["single_job"], f"{pct(qp['single_job'], qp['prefixes'])}%", n(qp["ev_single"]), f"{pct(qp['ev_single'], qp['ev_total'])}%"],
      ["가장 많은 job의 비중이 95% 이상", qp["dominant95"], f"{pct(qp['dominant95'], qp['prefixes'])}%", n(qp["ev_dom95"]), f"{pct(qp['ev_dom95'], qp['ev_total'])}%"],
      ["TIME_/WATER_ 변형을 기본 level로 합치면 1개 level", qp["base_single_pref"], f"{pct(qp['base_single_pref'], qp['prefixes'])}%", n(qp["base_single_ev"]), f"{pct(qp['base_single_ev'], qp['ev_total'])}%"]]))
w("")
w(f"여러 job에 걸친 접두어 {qp['conflicts']}개 (행 수 순, 상위 20개; {qp['conflict_cap']}):")
w("")
w(md(["접두어", "job 수", "최다 job", "최다 비중", "다른 job (최대 3개)", "행"], conf_rows))
w("")
jq = R["q1_job_completed"]
w(f"참고: job_completed 행 자체의 `LastTaskCompleted`(값 {jq['task_names']}개)를 같은 행의 `LastJobCompleted`와 맞춰 보면 1개 job에만 나오는 이름은 {jq['single_job_names']}개이고 해당 행은 {n(jq['rows_single'])}행({pct(jq['rows_single'], jq['with_task'])}%)이다. 따라서 job_completed의 task 이름은 job 키로 쓰지 못하고, 대응표는 시간 구간에서 학습한 것을 쓴다.")
w("")
w(f"결론: 접두어 {qp['prefixes']}개 중 {qp['single_job']}개({pct(qp['single_job'], qp['prefixes'])}%)가 1개 job에 대응하고 {qp['dominant95']}개({pct(qp['dominant95'], qp['prefixes'])}%, 행 {pct(qp['ev_dom95'], qp['ev_total'])}%)가 한 job에 95% 이상 모인다. 여러 job에 걸친 {qp['conflicts']}개 접두어 중 {R['q1_conflict_base_single']}개는 job 이름에서 TIME_/WATER_를 떼면 1개 level로 모인다. 대응표가 가리키는 job은 {qp['jobs_covered_by_dominant95']}개 (전체 {cb_['db_names']}개 중).")
w("")
w("## 2. Q2 시도 (attempt)")
w("")
w(f"### 2.1 상태 (시도 {n(N_ATT)}개)")
w("")
w(md(["상태", "시도", "%"], q2a))
w("")
ol = R["q2_open_lastkind"]
w(f"미완료이고 재시작도 아닌 시도의 마지막 이벤트 종류 (S=시작, R=재개, X=종료): " + ", ".join(f"{a} {b}={n(c_)}" for a, b, c_ in ol) +
  f". 플레이어 데이터가 끝난 {n(st['open_end'])}개 중 마지막 활동이 데이터 끝 7일 이내인 시도는 {n(R['q2_open_end_near_G'])}개 ({pct(R['q2_open_end_near_G'], st['open_end'])}%).")
w("")
w("### 2.2 이벤트 행 분류 (모든 행이 어디에 속하는지)")
w("")
w(md(["테이블", "원본 행", "시도 안", "시작 없이 나온 행", "완료 뒤에 나온 행", "job 이름 없음", "시도 밖 합계 %"], R["q2_event_table"]))
w("")
w(f"job_completed의 시도 밖 {n(orph_c)}행은 시작 없이 나온 {n(C_o1)}행과 이미 완료된 시도 뒤에 다시 찍힌 {n(C_o2)}행이다. 후자 중 같은 pid x job x 같은 초에 두 번 찍힌 행이 {n(dup_c)}행이다.")
w("")
w("### 2.3 이상치")
w("")
a_ = R["q2_anom"]
ax = R["q2_anom_extra"]
w(md(["항목", "건수", "비고"],
     [["같은 pid x job 안에서 인접 이벤트가 같은 초", n(sum(x[2] for x in a_["same_ts"])), "; ".join(f"{x[0]} ({x[1]}) {n(x[2])}" for x in a_["same_ts"])],
      ["Time_utc 순서에서 로컬 Time이 거꾸로 가는 인접 쌍", n(a_["local_inversions"]), f"인접 쌍 {n(a_['adjacent_pairs'])} 중 {pct(a_['local_inversions'], a_['adjacent_pairs'])}%"],
      ["완료 시각이 시작 시각 이전 또는 같은 시도 (길이 0 이하)", n(a_["zero_dur"]), ""],
      ["같은 초에 job_started가 두 번 찍힌 시도", n(a_["dup_start_same_ts"]), ""],
      ["시작 시 CurrentSessionLength가 음수인 시도", n(a_["neg_sess_start"]), ""],
      ["(a) 시도에 속한 종료/재개가 시작~끝 (Time_utc) 밖에 있는 시도", n(ax["a_utc"]), f"같은 검사를 로컬 Time으로 하면 {n(ax['a_local'])}개"],
      ["(b) 완료했는데 귀속된 subtask 행도 진행도 포인트도 없는 시도", n(ax["b_fail"]), f"완료 시도의 {pct(ax['b_fail'], st['completed'])}%"],
      ["위 (a)(b)를 넣기 전의 검사 3개 중 하나라도 있는 시도", n(ax["old_checks"]), f"시도의 {round(100.0 * ax['old_checks'] / N_ATT, 4)}%"],
      ["모든 검사 중 하나라도 있는 시도 (C1의 분자, Time_utc 기준)", n(a_["anomalous_attempts"]), f"시도의 {c1['anom_pct']}%; 로컬 Time 검사까지 넣으면 {n(ax['with_local'])}개 ({round(100.0 * ax['with_local'] / N_ATT, 4)}%)"]]))
w("")
w("### 2.4 시도당 종료 수와 지속 시간")
w("")
w(md(["종류", "평균", "p50", "p90", "최대", "0회 %", "1회 %", "2회 이상 %"], q2c))
w("")
d_ = R["q2_dur"]
w(f"완료한 시도 {n(d_['n'])}개의 시작~완료 시간 (벽시계): p50 {f(d_['p50_min'], 1)}분, p90 {f(d_['p90_min'], 1)}분. 누적 비율: 15분 이내 {pct(d_['le15m'], d_['n'])}%, 1시간 이내 {pct(d_['le1h'], d_['n'])}%, 1일 이내 {pct(d_['le1d'], d_['n'])}%, 7일 이내 {pct(d_['le7d'], d_['n'])}%.")
w("")
w("### 2.5 게임 모드별")
w("")
w(md(["모드", "시도", "시도 %", "완료 %", "재시작 %", "진짜 종료 평균", "p50", "p90", "완료 시간 p50(분)", "p90(분)"], q2e))
w("")
w(f"결론: 시도 {n(N_ATT)}개 중 {pct(st['completed'], N_ATT)}%가 완료되고 {pct(st['restarted'], N_ATT)}%가 재시작으로 끝나며 나머지 {pct(st['open_later'] + st['open_end'], N_ATT)}%는 열려 있다 (이후 활동 있음 {pct(st['open_later'], N_ATT)}%, 데이터 끝 {pct(st['open_end'], N_ATT)}%). "
  f"job_started 행은 모두 정확히 1개 시도에 들어가고 job_completed는 시도의 끝 {n(C_end)}행과 시도 밖 {n(orph_c)}행({pct(orph_c, 155100)}%)으로 나뉜다. "
  f"종료는 job_exited 전체로 세면 시도당 평균 {f(R['q2_variant']['mean_exit_raw'], 3)}회이고 가짜 종료를 빼면 {f(R['q2_variant']['mean_exit_genuine'], 3)}회이다.")
w("")
w("## 3. Q3 상태 행 귀속")
w("")
w("### 3.1 (b) 시간 구간")
w("")
w(md(["테이블", "행", "strict", "weak", "ambiguous", "outside", "orphan_window", "no_window", "strict+weak"], q3))
w("")
w("### 3.2 (a) 이름 접두어, (b)와 비교")
w("")
w(md(["테이블", "행", "접두어 있음", "접두어가 한 job에 95%+ 대응", "(a)로 시도 1개에 귀속", "(a)와 (b) 둘 다 귀속", "시도 일치 %", "job 일치 %", "기본 level 일치 %", "(a)만 귀속", "(b)만 귀속", "(a) 또는 (b) 귀속"], q3b))
w("")
sg = R["q3_segments"]
w(f"활동 구간 {n(sg['total'])}개: 닫힘 {n(sg['closed'])}, 다음 이벤트까지 {n(sg['next_event'])}, 데이터 끝까지 {n(sg['tail'])}; 시도에 속하지 않는 구간 {n(sg['orphan_segments'])}. "
  f"update_current_state는 이름 열이 없어 (a)를 쓸 수 없다. \"시도 일치\"는 (a)(b)가 둘 다 시도에 귀속한 행 기준, \"job 일치\"는 (a)가 job을 지정하고 (b)도 귀속한 행 기준이다 (a의 job에 해당 시도가 없는 행도 분모에 들어간다). 코드북은 LastTaskCompleted를 \"플레이어가 마지막으로 완전히 청소한 task\"로 정의한다 (codebook Variables 시트). game_saved에서 (a)가 지정한 job과 (b)의 job이 다른 행은 {100 - float(q3b[2][7][:-1]):.2f}%이다.")
w("")
bs = {k: (R[f"q3_b_{k}"].get("strict", 0) + R[f"q3_b_{k}"].get("weak", 0)) for k in ("subtask", "task", "saved", "state")}
w(f"결론: 시간 구간(b)으로 한 시도에 귀속되는 행은 subtask_completed {pct(bs['subtask'], src_cnt['subtask_completed'])}%, task_completed {pct(bs['task'], src_cnt['task_completed'])}%, game_saved {pct(bs['saved'], src_cnt['game_saved'])}%, update_current_state {pct(bs['state'], src_cnt['update_current_state'])}%. "
  f"모호(ambiguous)는 각각 {pct(R['q3_b_subtask']['ambiguous'], src_cnt['subtask_completed'])}%, {pct(R['q3_b_task']['ambiguous'], src_cnt['task_completed'])}%, {pct(R['q3_b_saved']['ambiguous'], src_cnt['game_saved'])}%, {pct(R['q3_b_state']['ambiguous'], src_cnt['update_current_state'])}%이고, 구간 밖(outside)은 {pct(R['q3_b_subtask']['outside'], src_cnt['subtask_completed'])}%, {pct(R['q3_b_task']['outside'], src_cnt['task_completed'])}%, {pct(R['q3_b_saved']['outside'], src_cnt['game_saved'])}%, {pct(R['q3_b_state']['outside'], src_cnt['update_current_state'])}%이다. "
  f"접두어(a)와 시간 구간(b)이 둘 다 귀속한 행에서 시도 일치율은 subtask {q3b[0][6]}, task {q3b[1][6]}, game_saved {q3b[2][6]}.")
w("")
w("## 4. Q4 진행도 (LevelProgressionAmount)")
w("")
w(md(["출처", "포인트가 있는 시도", "포인트 2개 이상 (시도 대비 %)", "단조 비감소 (2개 이상 중 %)"], q4))
w("")
w(md(["대상 / 값", "시도", "p10", "p50", "p90", "0.9 이상 %"], q4b))
w("")
w(f"진짜 종료 {n(R['q4']['genuine_exit_with_lvl'])}건 중 진행도 0인 종료는 {n(R['q4']['genuine_exit_lvl0'])}건({pct(R['q4']['genuine_exit_lvl0'], R['q4']['genuine_exit_with_lvl'])}%)이다. subtask 행의 같은 초 정렬은 (ts, 값) 오름차순으로 했다.")
w("")
w(f"결론: 포인트 2개 이상인 시도는 종료/재개 기준 {pct(R['q4']['exit_resume_ge2'], N_ATT)}%, 귀속된 subtask 행 기준 {pct(R['q4']['sub_ge2'], N_ATT)}%이고 단조 비감소 비율은 각각 {pct(R['q4']['exit_resume_mono'], R['q4']['exit_resume_ge2'])}%, {pct(R['q4']['sub_mono'], R['q4']['sub_ge2'])}%. "
  f"완료한 시도의 마지막 subtask 진행도는 p50 {f(R['q4']['comp_sub_q'][1], 3)}, 0.9 이상 {pct(R['q4']['comp_sub_ge09'], R['q4']['comp_sub'])}%.")
w("")
w("## 5. Q5 시간 범위")
w("")
w(md(["시작 월 (UTC)", "시도", "플레이어", "완료 %", "update_current_state 시작 이후 시작", "시작+7일이 데이터 끝 이후"], q5a))
w("")
w(md(["측정", "시도", "%"], q5b))
w("")
w(f"라벨 규칙: 대상 \"시작 후 H일 안에 완료하지 못함\". 시작+H일이 데이터 끝(G)을 넘는 시도는 완료 여부와 관계없이 라벨 미관측으로 보고 train/test 모두에서 뺀다. 시간 분할은 시작 시각 기준이고 test = 시작 >= cutoff, train = 라벨 관측이면서 시작+H일 <= cutoff (embargo: 라벨 구간이 cutoff를 넘는 train 시도는 뺀다). test 비중 = 라벨 관측 test / 해당 범위의 라벨 관측 전체. 사용 cutoff = 후보 ({', '.join(CANDS)}) 중 test 비중이 {THR['c2_test_share']:g}% 이상인 가장 늦은 날짜.")
w("")
w(md(["범위", "cutoff", "H", "train 라벨 관측 (embargo)", "train 미완료", "test (시작 >= cutoff)", "test 라벨 관측", "test 라벨 미관측 (제외)", "test 비중 (라벨 관측 기준)", "test 미완료", "test 미완료 %", "test 시도 중 train 시도가 없는 플레이어의 시도 %", "test 플레이어 중 first_login >= 2023-01-31 %"], q5c))
w("")
w(f"범위 A = 전체 시도 ({n(N_ATT)}), 범위 B = 시작이 update_current_state 시작({str(T_STATE0)[:16]}) 이후인 시도 ({n(ov[0])}).")
w("")
n_pl = one("SELECT count(DISTINCT pid) FROM att")[0]
m89 = sum(m[1] for m in months if m[0] in ("2022-08", "2022-09"))
w(f"결론: 시도의 {pct(m89, N_ATT)}%가 2022-08~09에, {pct(ov[0], N_ATT)}%가 update_current_state 기간에 시작한다. 범위 A는 cutoff {c2a['cutoff']}에서 test 라벨 관측 {n(c2a['test_labeled'])}개 (비중 {c2a['labeled_share']}%), 그중 미완료 {n(c2a['test_neg'])}개이고, 범위 B는 cutoff {c2b['cutoff']}에서 {n(c2b['test_labeled'])}개 (비중 {c2b['labeled_share']}%), 미완료 {n(c2b['test_neg'])}개이다. "
  f"분포 이동: 범위 A test 시도의 {pct(c2a['test_noprior_attempts'], c2a['test_labeled'])}%는 train 기간에 시도가 없는 플레이어의 것이고 test 플레이어의 {pct(c2a['test_players_new'], c2a['test_players'])}%는 first_login이 2023-01-31 이후이다 (범위 B: {pct(c2b['test_noprior_attempts'], c2b['test_labeled'])}%, {pct(c2b['test_players_new'], c2b['test_players'])}%). "
  f"update_current_state가 있는 {n(st_pl)}명은 시도가 있는 {n(n_pl)}명 중 일부이며 그 플레이어의 시도는 {n(ov[1])}개 ({pct(ov[1], N_ATT)}%).")
w("")
w("## 6. Q6 시점 기준 피처 구성 여부 (개수만, 모델링 없음)")
w("")
w(f"대상: T1 = 시작 후 1일 안에 완료하지 못함, T7 = 7일 안에 완료하지 못함, TF = 끝까지 완료하지 못함 (시작 후 30일 이상 관측된 시도만). 시점: M0 = 시도 시작 시점, M1 = 첫 진짜 종료 시점 (시작 후 H일 안에 일어난 것만), M3 = 시작 {M3_MIN}분 후 (그때까지 완료하지도 같은 pid x job의 재시작으로 대체되지도 않은 시도). 양성 = 완료하지 못함.")
w("")
w(md(["대상", "시점", "시점이 있는 시도", "시도 대비 %", "플레이어", "라벨 관측", "양성(미완료)", "양성 %"], q6))
w("")
w("### 6.1 시점 이전 이벤트만으로 만들 수 있는 피처 그룹 (시점이 있는 시도 중 값이 있는 비율)")
w("")
w(md(["피처 그룹", "출처", "M0", "M1", "M3"], q6b))
w("")
w(f"값이 있는 시도가 {THR['usable_cov']:g}% 이상인 그룹 수 (G8 제외, 7개 중): M0 {usable['M0']}개, M1 {usable['M1']}개, M3 {usable['M3']}개. G8은 시각이 없는 정적 값이고 n_demographics가 최대 {n_demo_max}까지 있어 세지 않는다. \"구성상 100%\"는 시점 정의 자체가 그 값을 보장하는 칸이다. 모든 그룹은 `ts < 시점`인 행만 쓴다. G7은 시도 시작 이전 응답만 센다.")
w("")
w("시점 기준에서 쓰지 않는 열:")
w("")
w(md(["열", "이유"], leak))
w("")
w(f"결론: 시점이 있는 시도는 M0 {pct(R['q6'][0]['eligible'], N_ATT)}%, M3 {pct(R['q6'][2]['eligible'], N_ATT)}%, M1 {pct(R['q6'][1]['eligible'], N_ATT)}%. T7 기준 라벨 관측 시도는 M0 {n(R['q6'][3]['labeled'])}개(양성 {n(R['q6'][3]['positives'])}), M3 {n(R['q6'][5]['labeled'])}개(양성 {n(R['q6'][5]['positives'])}), M1 {n(R['q6'][4]['labeled'])}개(양성 {n(R['q6'][4]['positives'])}).")
w("")
w("## 7. 정리된 항목 (측정 또는 논문 인용)")
w("")
o1 = R["o1"]
w("### O1 update_current_state, study_reward_*의 시작일과 game_saved의 끝")
w("")
w("주별 행 수 / 플레이어 수 (UTC 주 시작일):")
w("")
w(md(["주"] + o1_tabs, o1["weekly"]))
w("")
w(md(["game_saved 일", "행", "플레이어"], [[a_, n(b_), n(c_)] for a_, b_, c_ in o1["daily_saved"]]))
w("")
w(f"측정: update_current_state는 `{T_STATE0}`에 처음 나타나고 (그 전 행 0개), 같은 주에 study_reward_claimed/unlocked도 처음 나타난다 (그 전 주 0건). game_saved는 2023-01-16~01-30에 하루 {n(o1['game_saved_daily_pre'][0])}~{n(o1['game_saved_daily_pre'][1])}행이었고 2023-02-01부터 하루 {n(o1['daily_saved'][3][1])}행 이하로 줄어 마지막 행이 `{o1['game_saved_last']}`이다 (2월 이후 {n(o1['game_saved_rows_feb'])}행). job_started는 같은 주(2023-01-30)에 {n(o1['js_switch_week'])}행으로 전주의 {n(o1['js_prev_week'])}행의 {f(o1['js_switch_week'] / o1['js_prev_week'], 1)}배이다. "
  f"update_current_state의 {n(o1['state_players'])}명 중 {n(o1['state_players_first_login_ge_0131'])}명({pct(o1['state_players_first_login_ge_0131'], o1['state_players'])}%)은 first_login이 2023-01-31 이후이고, 시작일 이후 job_started가 있는 {n(o1['js_players_after'])}명 중 {n(o1['js_players_after_with_state'])}명({pct(o1['js_players_after_with_state'], o1['js_players_after'])}%)에 update_current_state 행이 있다.")
w("")
w(f"논문 인용: 2023년 1월에 메인 게임에 연구판 참여 버튼을 넣은 2차 모집을 했다 (p.2, \"Participant recruitment\"). 연구판은 10개 행동 이벤트와 3개 상태 갱신 이벤트를 기록한다 (p.4, \"Game play data\"). 이벤트별 행 수와 플레이어 수의 Table 2 (p.5) 값은 update_current_state 12,710,590행 3,939명, game_saved 8,482,454행 7,725명이고, DB 측정값은 update_current_state {n(src_cnt['update_current_state'])}행 {n(o1['state_players'])}명, game_saved {n(src_cnt['game_saved'])}행 {n(o1['game_saved_players'])}명이다. 논문은 update_current_state의 시작일, game_saved의 끝, 보상 테이블의 시작일을 따로 적지 않는다. 따라서 이 시작/끝 날짜의 근거는 위 측정값이다.")
w("")
o2 = R["o2"]
w("### O2 Time_utc - Time 차이")
w("")
w(md(["플레이어당 서로 다른 차이 값", "플레이어", "%"], [[("3개 이상" if r[0] == 3 else str(r[0])), n(r[1]), f"{pct(r[1], o2['players'])}%"] for r in o2["by_k"]]))
w("")
w(md(["측정 (이벤트를 Time_utc 순으로 놓고 인접한 두 이벤트의 차이 값이 바뀐 경우)", "건수", "%"],
     [["차이 값이 바뀐 경우", n(o2["changes"]), "100%"],
      ["  플레이어 수", n(o2["players_with_change"]), f"전체 {pct(o2['players_with_change'], o2['players'])}%"],
      ["  변화량이 정확히 +-60분", n(o2["d60"]), f"{pct(o2['d60'], o2['changes'])}%"],
      ["    +60분 / -60분", f"{n(o2['plus60'])} / {n(o2['minus60'])}", ""],
      ["    두 이벤트 간격이 1시간 미만", n(o2["gap_lt_1h"]), f"{pct(o2['gap_lt_1h'], o2['d60'])}%"],
      [f"    두 이벤트 사이에 DST 전환일({', '.join(o2['dst_dates'])})이 있음", n(o2["d60_in_dst"]), f"{pct(o2['d60_in_dst'], o2['d60'])}%"],
      [f"    {str(T_STATE0)[:10]} 이전 / 이후", f"{n(o2['d60_before_switch'])} / {n(o2['d60_after_switch'])}", f"2023-01-31~02-01 이틀에 {n(o2['d60_first2days'])}건"],
      ["  변화량이 +-60분이 아님", n(o2["other"]), f"{pct(o2['other'], o2['changes'])}%"],
      ["    그중 DST 전환일 포함", n(o2["other_in_dst"]), f"{pct(o2['other_in_dst'], o2['other'])}%"]]))
w("")
w(f"측정 결과: 플레이어 {pct(o2['by_k'][0][1], o2['players'])}%는 차이 값이 하나이다. 값이 바뀐 {n(o2['changes'])}건 중 +-60분은 {pct(o2['d60'], o2['changes'])}%이고, 그중 DST 전환일을 포함하는 것은 {pct(o2['d60_in_dst'], o2['d60'])}%뿐이며 {pct(o2['gap_lt_1h'], o2['d60'])}%는 두 이벤트가 1시간 안에 붙어 있다. 즉 변화가 DST 날짜와 맞아떨어지지 않는다. 논문은 일부 플레이어 컴퓨터의 시계 설정 문제를 데이터 품질 문제로 언급한다 (p.4, \"Technical Validation\"). 순서에 Time_utc를 쓰면 이 변화의 영향을 받지 않는다. 로컬 시각의 시간대/요일 피처는 이벤트에 기록된 Time을 그대로 쓰는 방법과 플레이어별 최빈 차이 값으로 Time_utc를 변환하는 방법이 있고 (아래 8절), 후자는 플레이어의 {pct(o2['players'] - o2['by_k'][0][1], o2['players'])}%에서 일부 이벤트의 값을 바꾼다.")
w("")
o3 = R["o3"]
w("### O3 음수 CurrentSessionLength와 CurrentCreditAmount 이상값")
w("")
w(md(["테이블", "행", "음수 행", "음수 %", "최솟값"], [[r[0], n(r[1]), n(r[2]), f"{round(100.0 * r[2] / r[1], 4)}%", r[3]] for r in o3["sess"]]))
w("")
cr = o3["credit"]
w(f"CurrentCreditAmount (game_saved + job_exited + update_current_state, {n(cr[0])}행): 중앙값 {f(o3['credit_q'][0], 0)}, p99 {f(o3['credit_q'][1], 0)}, p99.9 {f(o3['credit_q'][2], 0)}. 1e6 초과 {n(cr[1])}행({pct(cr[1], cr[0], 'credit 1e6')}%), 1e8 초과 {n(cr[2])}행({pct(cr[2], cr[0], 'credit 1e8')}%, 플레이어 {n(cr[5])}명), 1e9 이상 {n(cr[3])}행. 1e8 초과 {n(cr[2])}행 중 9.9e8 미만인 행은 {n(o3['credit_mid'])}행이다. 테이블별 최댓값: game_saved {o3['credit_max'][0]:.4g}, job_exited {o3['credit_max'][1]:.4g}, update_current_state {o3['credit_max'][2]:.4g}.")
w("")
w(f"영향: 시작 시 CurrentSessionLength가 음수인 시도 {n(o3['attempts_neg_sess_start'])}개 ({round(100.0 * o3['attempts_neg_sess_start'] / N_ATT, 4)}%), 진짜 종료 시 크레딧이 1e8을 넘는 시도 {n(o3['attempts_credit_gt_1e8_in_exit'])}개 ({pct(o3['attempts_credit_gt_1e8_in_exit'], N_ATT)}%). 시도 정의, 정렬, 귀속에는 이 두 열을 쓰지 않으므로 C1과 귀속 수치는 정리 규칙과 무관하게 같다.")
w("")
o4 = R["o4"]
w("### O4 (pid, Time, EventName) 중복")
w("")
w(md(["측정", "값"],
     [["subtask_completed에서 (pid, Time)이 겹치는 그룹", n(o4["groups"])],
      ["그 그룹에 속한 행 / 그룹당 첫 행을 뺀 초과 행", f"{n(o4['rows_in_groups'])} / {n(o4['extra_rows'])}"],
      ["그룹 안 LastSubtaskCompleted가 모두 서로 다른 그룹", f"{n(o4['all_diff_subtask'])} ({pct(o4['all_diff_subtask'], o4['groups'])}%)"],
      ["그룹 안 LastSubtaskCompleted가 모두 같은 그룹", n(o4["same_subtask"])],
      ["일부만 같은 그룹", n(o4["mixed"])],
      ["모든 열 (Time_utc 포함)이 같은 완전 중복 행", n(o4["exact_dup_rows"])],
      ["그룹 크기 2 / 3 / 4 / 5 / 6 이상", " / ".join(n(r[1]) for r in o4["size_hist"])],
      ["다른 테이블의 모든 열이 같은 중복 행 (" + " / ".join(r[0] for r in o4["job_exact_dups"]) + ")", " / ".join(n(r[1]) for r in o4["job_exact_dups"])]]))
w("")
w(f"측정 결과: (pid, Time) 겹침의 {pct(o4['all_diff_subtask'], o4['groups'])}%는 LastSubtaskCompleted가 서로 다른 동시 완료이고, 이름까지 같은 그룹은 {n(o4['same_subtask'])}개, 완전 중복 행은 {n(o4['exact_dup_rows'])}행 ({pct(o4['exact_dup_rows'], src_cnt['subtask_completed'], 'exact dups')}%)이다. job_completed는 같은 pid x job x 같은 초에 두 번 찍힌 행이 {n(dup_c)}행 있고 시도 밖 job_completed로 분류된다.")
w("")
w("## 8. 데이터로 정해지지 않는 선택과 측정된 영향 (결정은 Jarvis)")
w("")
w("### 8.1 시도 정의")
w("")
w(md(["선택지", "시도", "완료율", f"시간 분할 test 미완료 (cutoff {c2a['cutoff']}, H=7일)", "M1 시점이 있는 시도"],
     [["재시작을 새 시도로 센다 (본문 정의)", n(N_ATT), f"{R['q2_variant']['completion_rate']}%", n(c2a["test_neg"]), f"{n(V['m1_genuine'])} ({pct(V['m1_genuine'], N_ATT)}%)"],
      ["재시작을 이어진 하나의 시도로 합친다", n(V["merged_attempts"]), f"{R['q2_variant']['merged_completion_rate']}%", n(V["merged_test_neg"]), "-"],
      ["가짜 종료도 종료로 센다", n(N_ATT), f"{R['q2_variant']['completion_rate']}%", n(c2a["test_neg"]), f"{n(V['m1_raw'])} ({pct(V['m1_raw'], N_ATT)}%)"]]))
w("")
w("모드별 (재시작 합치기 전후):")
w("")
w(md(["정의", "모드", "시도", "완료 %", "재시작 %", f"test 미완료 (cutoff {c2a['cutoff']}, H=7일)"],
     [[("재시작을 새 시도로 센다" if r[0] == "primary" else "재시작을 합친다"), r[1], n(r[2]), f"{pct(r[3], r[2])}%", (f"{pct(r[4], r[2])}%" if r[0] == "primary" else "-"), n(r[5])] for r in R["variants_by_mode"]]))
w("")
w("### 8.2 시간 정렬 열")
w("")
w(f"Time_utc 순서와 Time(로컬) 순서가 다른 곳은 같은 pid x job의 인접 이벤트 쌍 {n(a_['adjacent_pairs'])}개 중 {n(a_['local_inversions'])}개 ({pct(a_['local_inversions'], a_['adjacent_pairs'])}%)이다. 플레이어 전체 이벤트 기준 차이 값 변화는 O2 표와 같다. 선택지는 Time_utc (본문), Time이다.")
w("")
w("### 8.3 중복 제거")
w("")
w(md(["선택지", "C1 job_completed 시도 밖 %", "영향"],
     [["중복을 지우지 않는다 (본문)", f"{c1['orphan_c_pct']}% ({n(orph_c)}행)", "attempt/귀속 수치는 본문과 같다"],
      ["job_completed의 같은 pid x job x 같은 초 중복을 지운다", f"{c1['orphan_c_dedup_pct']}% ({n(c1['orphan_c_dedup'])}행)", f"job_completed {n(dup_c)}행 감소, 시도 수는 같다 (완료로 인정된 행이 아니므로)"],
      ["subtask_completed 완전 중복 행을 지운다", "-", f"{n(o4['exact_dup_rows'])}행 감소 ({pct(o4['exact_dup_rows'], src_cnt['subtask_completed'])}%), 한 시도의 subtask 존재 여부는 바뀌지 않는다 (복사본 하나는 남음)"]]))
w("")
w("### 8.4 이상값 정리")
w("")
w(md(["대상", "선택지", "영향 행 / 시도"],
     [["CurrentSessionLength < 0", "NULL로 바꾼다 / 그대로 둔다 / 0으로 올린다", f"{n(sum(r[2] for r in o3['sess']))}행 (시작 시 값 기준 시도 {n(o3['attempts_neg_sess_start'])}개). G3 값이 있는 M0 시도: NULL 처리 {n(av['M0'][3])}개, 그대로 둠 {n(av['M0'][0])}개"],
      ["CurrentCreditAmount > 1e8", "NULL로 바꾼다 / 1e8로 자른다 / 그대로 둔다", f"{n(cr[2])}행 ({pct(cr[2], cr[0])}%), 플레이어 {n(cr[5])}명, 진짜 종료 시 값 기준 시도 {n(o3['attempts_credit_gt_1e8_in_exit'])}개"]]))
w("")
w("### 8.5 상태 테이블 (update_current_state 등) 사용 범위")
w("")
w(md(["선택지", "시도", "사용 cutoff", "test 라벨 관측 (비중)", "test 미완료", "G6 상태 행 피처 (M3)"],
     [["상태 테이블을 쓰지 않는다 (범위 A)", n(N_ATT), c2a["cutoff"], f"{n(c2a['test_labeled'])} ({c2a['labeled_share']}%)", n(c2a["test_neg"]), "-"],
      ["상태 테이블을 쓴다 (범위 B: update_current_state 기간만)", n(ov[0]), c2b["cutoff"], f"{n(c2b['test_labeled'])} ({c2b['labeled_share']}%)", n(c2b["test_neg"]), f"{pct(av['M3'][6], av['M3'][0])}% (전체 M3 시도 기준)"],
      ["범위 A에서 상태 행은 해당 기간에만 값이 있는 피처로 쓴다", n(N_ATT), c2a["cutoff"], f"{n(c2a['test_labeled'])} ({c2a['labeled_share']}%)", n(c2a["test_neg"]), f"{pct(av['M3'][6], av['M3'][0])}%"]]))
w("")
w("### 8.6 대상과 시점")
w("")
w("6절 표가 대상 3개 x 시점 3개 조합의 시점 보유 시도, 라벨 관측 시도, 양성 수, 그룹별 값 보유율을 보여 준다.")
w("")
w("## 9. 판정 근거 (측정값)")
w("")
b1 = f"{c1['wellformed_pct']}% (이상 시도 {n(c1['anom_start'])}개 / job_started {n(N_ATT)}행; 검사: 길이 0 이하, 같은 초 중복 시작, 시작 시 음수 세션, 종료/재개가 구간 밖, 완료인데 귀속 행 없음); job_completed 시도 밖 {c1['orphan_c_pct']}% ({n(orph_c)}행)"
b2 = f"범위 A: cutoff {c2a['cutoff']}, test 비중 {c2a['labeled_share']}% (라벨 관측 {n(c2a['test_labeled'])}개), 미완료 {n(c2a['test_neg'])}개 / 범위 B: cutoff {c2b['cutoff']}, test 비중 {c2b['labeled_share']}% (라벨 관측 {n(c2b['test_labeled'])}개), 미완료 {n(c2b['test_neg'])}개"
mm_ = {m: (usable[m], pct(av[m][0], N_ATT)) for m in MOM}
b3 = " / ".join(f"{m}: 시점 보유 {mm_[m][1]}%, 값 있는 그룹 {mm_[m][0]}개 (G8 제외)" for m in MOM)
w(md(["기준", "측정값", "기준값"],
     [["C1 job_started 행이 정상 시도에 들어가는 비율 / job_completed 시도 밖 비율", b1, f"정상 시도 {THR['c1_wellformed']:g}% 이상; job_completed 시도 밖 {THR['c1_orphan']:g}% 미만"],
      ["C2 시작 시각 기준 시간 분할에서 라벨 관측 test 비중이 20% 이상인 가장 늦은 cutoff의 라벨 관측 미완료 test 시도 수 (H=7일)", b2, f"{n(THR['c2_neg'])}개 이상 (test 비중 {THR['c2_test_share']:g}% 이상)"],
      ["C3 시점 이전 이벤트만으로 만든 피처 그룹 수와 시점이 있는 시도 비율", b3, f"시점 보유 {THR['c3_cov']:g}% 이상, 값 있는 그룹 {THR['c3_groups']}개 이상"]]))
w("")
w(f"C2의 라벨 미관측 처리: 시작+7일이 데이터 끝을 넘는 시도는 완료 여부와 상관없이 분자와 분모 모두에서 뺀다. train은 embargo(시작+7일 <= cutoff)를 적용한다. C3의 \"값 있는 그룹\"은 시점이 있는 시도의 {THR['usable_cov']:g}% 이상에서 값이 있는 그룹이고, 구성상 100%인 칸(G1, M1의 G5)도 센다.")
w("")
w("## 판정")
w("")
DOC.parent.mkdir(parents=True, exist_ok=True)
text = "\n".join(L) + "\n"
for bad in ("미검증", "미확인", "가능성", "추정", "조건부", "부분 채택"):
    need(bad not in text, "document wording rule", f"'{bad}' found in generated text", "v0_linking.py document section")
# keep the hand-written verdict (Jarvis) under "## 판정" across regenerations
if DOC.exists() and "\n## 판정\n" in (prev := DOC.read_text(encoding="utf-8")):
    text += prev.split("\n## 판정\n", 1)[1].lstrip("\n")
DOC.write_text(text, encoding="utf-8")




R["runtime_seconds"] = round(time.time() - T0, 1)
NUMS.write_text(json.dumps({k: v for k, v in R.items() if k not in ("runtime_seconds", "build_seconds")}, sort_keys=True, default=str, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"numbers sha1: {digest}  runtime: {R['runtime_seconds']} s  (build {R['build_seconds']} s)")
print(f"wrote {DOC} and {NUMS}")
