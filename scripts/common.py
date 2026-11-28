"""Shared paths, database connection and chart style."""
import os
from pathlib import Path
import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get("LENDING_DATABASE", ROOT / "lending.duckdb")).resolve()
OUT = ROOT / "outputs"
CHARTS = ROOT / "charts"

BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"
INK, INK2 = "#0b0b0b", "#52514e"
SEQ = LinearSegmentedColormap.from_list("seq", ["#cde2fb", "#6da7ec", "#2a78d6", "#184f95", "#0d366b"])

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": "#c3c2b7", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e5e0", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "lines.linewidth": 2, "legend.frameon": False,
})

# Every post-issue column in the 151, kept out of funnel and policy features.
POST_ISSUE = [
    "loan_status", "pymnt_plan", "out_prncp", "out_prncp_inv", "total_pymnt", "total_pymnt_inv",
    "total_rec_prncp", "total_rec_int", "total_rec_late_fee", "recoveries", "collection_recovery_fee",
    "last_pymnt_d", "last_pymnt_amnt", "next_pymnt_d", "last_credit_pull_d", "last_fico_range_high",
    "last_fico_range_low", "hardship_flag", "hardship_type", "hardship_reason", "hardship_status",
    "deferral_term", "hardship_amount", "hardship_start_date", "hardship_end_date",
    "payment_plan_start_date", "hardship_length", "hardship_dpd", "hardship_loan_status",
    "orig_projected_additional_accrued_interest", "hardship_payoff_balance_amount",
    "hardship_last_payment_amount", "debt_settlement_flag", "debt_settlement_flag_date",
    "settlement_status", "settlement_date", "settlement_amount", "settlement_percentage", "settlement_term",
]

# Clean, typed view of issued loans used by every module.
LOANS = """
create or replace temp view loans as
select id, loan_amnt, funded_amnt, int_rate, installment, grade, sub_grade, term,
       cast(trim(replace(term, 'months', '')) as int)              as term_months,
       strptime(issue_d, '%b-%Y')::date                            as issue_month,
       loan_status,
       loan_status like 'Does not meet%'                           as off_policy,
       replace(loan_status, 'Does not meet the credit policy. Status:', '') as status_clean,
       (fico_range_low + fico_range_high) / 2                      as fico,
       dti, annual_inc, application_type, addr_state, zip_code, emp_length, purpose,
       total_pymnt, total_rec_prncp, total_rec_int, recoveries, collection_recovery_fee,
       strptime(last_pymnt_d, '%b-%Y')::date                       as last_pymnt_month
from accepted
"""


def connect():
    con = duckdb.connect(DB.as_posix(), read_only=True, config={"threads": 2, "memory_limit": "1400MB"})
    con.sql("set enable_progress_bar = false")
    con.sql(LOANS)
    return con


def save(fig, name):
    CHARTS.mkdir(exist_ok=True)
    fig.savefig(CHARTS / f"{name}.png")
    plt.close(fig)


def write(df, name):
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / f"{name}.csv", index=False)
    return df
