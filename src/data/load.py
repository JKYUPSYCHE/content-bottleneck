"""Build data/content.duckdb from the raw CSVs in DATA_DIR (env var or .env; default data/raw)."""
import os
import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "content.duckdb"


def data_dir() -> Path:
    env = ROOT / ".env"
    if "DATA_DIR" not in os.environ and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "DATA_DIR":
                os.environ["DATA_DIR"] = v.strip().strip('"')
    return ROOT / os.environ.get("DATA_DIR", "data/raw")  # relative paths resolve from the repo root; absolute ones are kept


def main() -> None:
    src = data_dir()
    schema = src / "schema.sql"
    if not schema.exists():
        sys.exit(f"schema.sql not found in {src}: set DATA_DIR in .env to the folder holding the raw CSVs")
    ddl = schema.read_text(encoding="utf-8")
    tables = re.findall(r"CREATE TABLE (\w+)\(", ddl)

    tmp = DB.with_suffix(".duckdb.tmp")
    tmp.unlink(missing_ok=True)
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(tmp))
    con.execute(ddl)  # declared types from the dataset's own schema
    for t in tables:
        csv = src / f"{t}.csv"
        con.execute(f"COPY {t} FROM '{csv.as_posix()}' (FORMAT csv, HEADER true)")
        print(f"{t}: {con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:,}")
    con.close()
    tmp.replace(DB)  # a failed run never leaves a half-built content.duckdb
    print(f"done: {DB} ({DB.stat().st_size / 1e9:.2f} GB)")


if __name__ == "__main__":
    main()
