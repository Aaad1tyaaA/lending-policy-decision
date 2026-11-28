"""Build data/parquet/*.parquet and lending.duckdb from the raw Lending Club files."""
from pathlib import Path
import argparse
import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PQ = ROOT / "data" / "parquet"
DB = ROOT / "lending.duckdb"


def main(raw=RAW, pq=PQ, db_path=DB):
    pq.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(config={"threads": 2, "memory_limit": "1400MB"})
    acc = (raw / "accepted_2007_to_2018Q4.csv.gz").as_posix()
    rej = (raw / "rejected_2007_to_2018Q4.csv.gz").as_posix()

    # Accepted: full type detection, then drop the summary/junk lines (no loan amount).
    con.sql(f"""
        create or replace temp view acc_raw as
        select * from read_csv('{acc}', header=true, sample_size=-1)
    """)
    raw_n, junk_n = con.sql(
        "select count(*), count(*) filter (where loan_amnt is null) from acc_raw").fetchone()
    con.sql(f"""copy (select * from acc_raw where loan_amnt is not null)
               to '{(pq / "accepted.parquet").as_posix()}' (format parquet, compression zstd)""")

    # Rejected: 9 columns, keep as text first, parse into clean typed columns.
    con.sql(f"""
        copy (
          select
            try_cast("Amount Requested" as double)                      as amount_requested,
            try_cast("Application Date" as date)                        as application_date,
            "Loan Title"                                                as loan_title,
            try_cast("Risk_Score" as double)                            as risk_score,
            try_cast(replace("Debt-To-Income Ratio", '%', '') as double) as dti,
            "Zip Code"                                                  as zip_code,
            "State"                                                     as state,
            "Employment Length"                                         as emp_length,
            try_cast("Policy Code" as double)                           as policy_code
          from read_csv('{rej}', header=true, all_varchar=true)
        ) to '{(pq / "rejected.parquet").as_posix()}' (format parquet, compression zstd)
    """)
    con.close()

    acc_n, acc_cols, rej_n = build_database(pq, db_path)
    print(f"accepted raw rows {raw_n:,} | junk rows dropped {junk_n:,} | loans {acc_n:,} x {acc_cols} cols")
    print(f"rejected rows {rej_n:,}")
    return {"raw": raw_n, "junk": junk_n, "accepted": acc_n, "accepted_cols": acc_cols, "rejected": rej_n}


def build_database(parquet_dir, db_path):
    """Load both tables atomically from converted Parquet files."""
    accepted = parquet_dir / "accepted.parquet"
    rejected = parquet_dir / "rejected.parquet"
    settings = {"threads": 1, "memory_limit": "750MB", "preserve_insertion_order": "false"}
    with duckdb.connect(str(db_path), config=settings) as db:
        db.execute("begin")
        db.execute("create or replace table accepted as select * from read_parquet(?)", [str(accepted)])
        db.execute("create or replace table rejected as select * from read_parquet(?)", [str(rejected)])
        accepted_rows = db.execute("select count(*) from accepted").fetchone()[0]
        accepted_columns = len(db.execute("describe accepted").fetchall())
        rejected_rows = db.execute("select count(*) from rejected").fetchone()[0]
        db.execute("commit")
    return accepted_rows, accepted_columns, rejected_rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--raw-dir", type=Path, default=RAW)
    inputs.add_argument("--parquet-dir", type=Path, help="Use existing accepted and rejected Parquet files")
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    if args.parquet_dir:
        accepted, columns, rejected = build_database(args.parquet_dir.resolve(), args.database.resolve())
        print(f"accepted {accepted:,} x {columns} columns | rejected {rejected:,}")
    else:
        main(raw=args.raw_dir.resolve(), db_path=args.database.resolve())
