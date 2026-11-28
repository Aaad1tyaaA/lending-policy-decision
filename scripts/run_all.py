"""Build the database if needed, then run the Lending Club analysis and tests."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("00_profile.py", "01_funnel.py", "02_policy_map.py", "03_vintages.py",
           "04_marginal_economics.py", "05_test_design.py", "06_uat_boundary_cases.py", "07_scorecard.py")


def run(script, env, *args):
    """Run one step, echo its output and keep a copy in outputs/logs/<step>.log."""
    print(f"\n{script}", flush=True)
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], cwd=ROOT, env={**env, "PYTHONUTF8": "1"},
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = "\n".join(line for line in done.stdout.splitlines() if "▕" not in line)
    print(text, flush=True)
    logs = ROOT / "outputs" / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / f"{Path(script).stem}.log").write_text(text + "\n", encoding="utf-8")
    if done.returncode:
        print(done.stderr, file=sys.stderr)
        raise SystemExit(f"{script} failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, help="Use an existing database in read-only mode")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the project database from raw files")
    args = parser.parse_args()
    env = os.environ.copy()
    supplied = args.database or env.get("LENDING_DATABASE")
    if supplied and args.rebuild:
        parser.error("--rebuild cannot be combined with an existing database")
    database = Path(supplied).resolve() if supplied else ROOT / "lending.duckdb"
    if supplied and not database.is_file():
        parser.error(f"Database file does not exist: {database}")
    if args.rebuild or not database.is_file():
        run("build_db.py", env, "--raw-dir", str(args.raw_dir.resolve()))
    env["LENDING_DATABASE"] = str(database)
    for script in MODULES:
        extra = ("--database", str(database)) if script == "06_uat_boundary_cases.py" else ()
        run(script, env, *extra)
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ROOT, env=env,
                           capture_output=True, text=True)
    print(tests.stdout)
    (ROOT / "outputs" / "logs" / "tests.log").write_text(tests.stdout, encoding="utf-8")
    sys.exit(tests.returncode)


if __name__ == "__main__":
    main()
