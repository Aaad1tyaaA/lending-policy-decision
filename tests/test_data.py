"""Data checks. Build checks run on a small real-data fixture; output checks run on the committed outputs/."""
import re
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_db  # noqa: E402
from common import POST_ISSUE  # noqa: E402

OUT = ROOT / "outputs"
FIX = ROOT / "tests" / "fixtures"


@pytest.fixture(scope="module")
def fixture_db(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("build")
    counts = build_db.main(raw=FIX, pq=tmp / "parquet", db_path=tmp / "test.duckdb")
    con = duckdb.connect((tmp / "test.duckdb").as_posix(), read_only=True)
    yield counts, con
    con.close()


def test_build_drops_junk_rows(fixture_db):
    counts, _ = fixture_db
    assert counts == {"raw": 303, "junk": 3, "accepted": 300, "accepted_cols": 151, "rejected": 500}


def test_loan_ids_unique(fixture_db):
    _, con = fixture_db
    n, distinct = con.sql("select count(*), count(distinct id) from accepted").fetchone()
    assert n == distinct


def test_rejected_dti_parsed_from_percent_text(fixture_db):
    _, con = fixture_db
    assert con.sql("select typeof(dti) from rejected limit 1").fetchone()[0] == "DOUBLE"
    assert con.sql("select count(*) from rejected where dti is null").fetchone()[0] == 0


def test_no_post_issue_columns_in_funnel_or_policy_features():
    for script in ["01_funnel.py", "02_policy_map.py"]:
        src = (ROOT / "scripts" / script).read_text(encoding="utf-8")
        used = [c for c in POST_ISSUE if re.search(rf"\b{c}\b", src)]
        assert not used, f"{script} uses post-issue columns {used}"


SHARES = {"approval_rate", "charge_off_rate", "rate", "pd", "cum_charge_off", "pd_base", "lgd",
          "break_even_pd", "approval_35_40_2018", "base_rate_mob6", "base_rate_mob12", "kill_switch_mob6_rate"}


def test_rates_between_0_and_1():
    checked = 0
    for f in OUT.glob("*.csv"):
        df = pd.read_csv(f)
        for col in SHARES & set(df.columns):
            assert df[col].dropna().between(0, 1).all(), f"{f.name}:{col}"
            checked += 1
    assert checked >= 10


def test_funnel_never_grows():
    for f in OUT.glob("funnel_*.csv"):
        df = pd.read_csv(f)
        assert (df.issued <= df.applications).all(), f.name


def test_funnel_control_totals():
    yearly, monthly = pd.read_csv(OUT / "funnel_yearly.csv"), pd.read_csv(OUT / "funnel_monthly.csv")
    assert yearly.applications.sum() == monthly.applications.sum() == 29_909_409
    assert yearly.issued.sum() == monthly.issued.sum() == 2_260_668


def test_scenarios_follow_unit_economics():
    ue = pd.read_csv(OUT / "unit_economics.csv").iloc[0]
    scen = pd.read_csv(OUT / "scenarios.csv")
    expected = (1 - scen.pd) * ue.gain_good + scen.pd * ue.loss_bad
    assert (expected - scen.profit_per_loan).abs().max() < 1.0
    be = ue.break_even_pd
    assert abs((1 - be) * ue.gain_good + be * ue.loss_bad) < 1e-6
