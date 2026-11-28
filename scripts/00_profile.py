"""Data profile: grain, columns used, leakage timing, and the traps - written to docs/data_profile.md."""
import pandas as pd
import matplotlib.pyplot as plt
from common import ROOT, POST_ISSUE, connect, save, BLUE, ORANGE

con = connect()
dic = pd.read_excel(ROOT / "docs" / "LCDataDictionary.xlsx", sheet_name=None)
desc = {str(k).strip(): str(v).strip() for k, v in dic["LoanStats"].iloc[:, :2].dropna().values}
rej_desc = {str(k).strip(): str(v).strip() for k, v in dic["RejectStats"].iloc[:, :2].dropna().values}

# Columns the project uses. "application" = known when the applicant applies; "post-issue" = only after.
USED = {
    "id": "application", "loan_amnt": "application", "funded_amnt": "application", "term": "application",
    "int_rate": "application", "installment": "application", "grade": "application", "sub_grade": "application",
    "emp_length": "application", "annual_inc": "application", "issue_d": "application",
    "dti": "application", "fico_range_low": "application", "fico_range_high": "application",
    "application_type": "application", "addr_state": "application", "zip_code": "application",
    "purpose": "application", "policy_code": "application",
    "loan_status": "post-issue (outcome)", "total_pymnt": "post-issue", "total_rec_prncp": "post-issue",
    "total_rec_int": "post-issue", "recoveries": "post-issue", "collection_recovery_fee": "post-issue",
    "last_pymnt_d": "post-issue",
}


def stats(table, col):
    t, n, nulls, distinct = con.sql(f"""select typeof(any_value("{col}")), count(*), count(*) - count("{col}"),
        count(distinct "{col}") from {table}""").fetchone()
    ex = [str(r[0]) for r in con.sql(f"""select distinct "{col}" from {table}
        where "{col}" is not null using sample 2000 rows limit 3""").fetchall()]
    return t, nulls / n, distinct, ", ".join(ex)


def md_table(df):
    return df.to_markdown(index=False)


rows = []
for col, timing in USED.items():
    t, pnull, dist, ex = stats("accepted", col)
    rows.append({"column": col, "type": t, "% null": f"{pnull:.1%}", "distinct": f"{dist:,}",
                 "examples": ex, "meaning": desc.get(col, ""), "known at": timing})
used = pd.DataFrame(rows)

rej_rows = []
for col in ["amount_requested", "application_date", "risk_score", "dti", "zip_code", "state", "emp_length", "policy_code"]:
    t, pnull, dist, ex = stats("rejected", col)
    rej_rows.append({"column": col, "type": t, "% null": f"{pnull:.1%}", "distinct": f"{dist:,}", "examples": ex})
rej = pd.DataFrame(rej_rows)

missing_post = [c for c in POST_ISSUE if c not in [r[0] for r in con.sql("describe accepted").fetchall()]]
assert not missing_post, missing_post


def one(sql):
    return con.sql(sql).fetchone()[0]


traps = pd.DataFrame([
    ("Summary lines in the accepted file ('Total amount funded in policy code...')", "32 rows (dropped in build)"),
    ("'Loans that do not meet the credit policy' header line", "1 row (dropped in build)"),
    ("Status 'Does not meet the credit policy. Status:...' (old policy loans)",
     f"{one("select count(*) from loans where off_policy"):,} loans"),
    ("Loans with no final outcome (Current, Late, In Grace Period, Default)",
     f"{one("select count(*) from loans where status_clean not in ('Fully Paid', 'Charged Off')"):,} loans"),
    ("int_rate / revol_util stored as plain numbers (13.99 = 13.99%), not '%' strings in this copy",
     f"int_rate type {one('select typeof(int_rate) from accepted limit 1')}"),
    ("emp_length is text ('10+ years', '< 1 year')",
     f"{one('select count(*) from accepted where emp_length is null'):,} nulls"),
    ("FICO stored as a range; project uses the midpoint",
     f"{one('select count(*) from accepted where fico_range_high - fico_range_low = 4'):,} rows 4 points wide, "
     f"{one('select count(*) from accepted where fico_range_high - fico_range_low = 5'):,} rows 5 points wide"),
    ("Joint applications (DTI is the primary applicant's; dti = 999 appears)",
     f"{one("select count(*) from loans where application_type = 'Joint App'"):,} joint loans; "
     f"{one('select count(*) from loans where dti >= 999'):,} with dti = 999"),
    ("policy_code: accepted file all 1; rejected file 0 or 2 (0 is not in the data dictionary)",
     f"rejected: {one('select count(*) from rejected where policy_code = 0'):,} with 0, "
     f"{one('select count(*) from rejected where policy_code = 2'):,} with 2"),
    ("Rejected Risk_Score is FICO before 5 Nov 2013, VantageScore after (values up to 990 appear from 6 Nov 2013)",
     f"{one('select count(*) from rejected where risk_score > 850'):,} scores above 850; "
     f"{one('select count(*) from rejected where risk_score is null'):,} null"),
    ("Rejected DTI stored as text with '%' ('10%'); parsed to a number",
     f"{one('select count(*) from rejected where dti is null'):,} unparseable; "
     f"{one('select count(*) from rejected where dti = -1'):,} coded -1 (missing); "
     f"{one('select count(*) from rejected where dti > 100'):,} above 100 (incl. 9999 / 99999 codes) - funnel keeps 0-200"),
    ("Zip codes masked to 3 digits + 'xx'",
     f"{one("select count(*) from accepted where zip_code not like '___xx'"):,} accepted rows not in that form"),
    ("Rejected file under-records 14-30 Nov 2013 (~300/day vs ~3,000/day) and May 2011",
     f"Nov 2013: {one("select count(*) from rejected where application_date between '2013-11-01' and '2013-11-30'"):,}; "
     f"May 2011: {one("select count(*) from rejected where application_date between '2011-05-01' and '2011-05-31'"):,}"),
    ("Accepted dates are issue month; rejected dates are application day (timing differs by days to weeks)",
     "funnel uses month on both sides"),
], columns=["trap", "count / evidence"])

# Monthly volumes chart (gaps check).
vol = con.sql("""
select issue_month as month, count(*) as n, 'Issued loans' as file from loans group by 1
union all select date_trunc('month', application_date), count(*), 'Rejected applications' from rejected group by 1
order by 1
""").df()
fig, ax = plt.subplots(figsize=(9, 4))
for f, col in [("Rejected applications", ORANGE), ("Issued loans", BLUE)]:
    d = vol[vol.file == f]
    ax.plot(d.month, d.n / 1e3, color=col, label=f)
ax.set_ylabel("Records per month (thousands)")
ax.legend(loc="upper left")
ax.set_title("No missing months in either file; rejected records dip in May 2011 and Nov 2013")
save(fig, "00_monthly_volume")

grain = (f"**Accepted file:** one row = one issued loan, with its status as of the data snapshot "
         f"(latest payment month {one('select max(last_pymnt_month) from loans')}). "
         f"{one('select count(*) from loans'):,} loans x 151 columns, issued "
         f"{one('select min(issue_month) from loans')} to {one('select max(issue_month) from loans')}.\n\n"
         f"**Rejected file:** one row = one rejected application. "
         f"{one('select count(*) from rejected'):,} rows x 9 columns, applied "
         f"{one('select min(application_date) from rejected')} to {one('select max(application_date) from rejected')}.\n\n"
         "Approved applications that the borrower did not take up are in neither file, so 'issued' is the "
         "only approval we can see.")

md = f"""# Data profile - Lending Club accepted and rejected applications

Source: Kaggle `wordsforthewise/lending-club` (CC0), files `accepted_2007_to_2018Q4.csv.gz` and
`rejected_2007_to_2018Q4.csv.gz`. Column meanings from Lending Club's `LCDataDictionary.xlsx`
(the dictionary lists `verified_status_joint`; the data calls it `verification_status_joint`).

## Grain

{grain}

## Columns used - accepted file

{md_table(used)}

## Columns used - rejected file

{md_table(rej)}

Rejected-file meanings (Lending Club dictionary): {"; ".join(f"**{k}**: {v}" for k, v in rej_desc.items())}

## How the two files line up

| Rejected column | Accepted column | Note |
|---|---|---|
| amount_requested | loan_amnt | requested vs listed amount |
| application_date | issue_d | day vs month; we compare by month |
| risk_score | (fico_range_low + fico_range_high) / 2 | FICO only before 5 Nov 2013 |
| dti | dti | rejected parsed from '10%' text |
| zip_code | zip_code | both 3 digits + 'xx' |
| state | addr_state | |
| emp_length | emp_length | same text categories |
| policy_code | policy_code | accepted 1; rejected 0 or 2 |

## Post-issue columns (leakage - never used as funnel or policy features)

{", ".join(f"`{c}`" for c in POST_ISSUE)}

## Traps found

{md_table(traps)}

![Monthly volume](../charts/00_monthly_volume.png)
"""
(ROOT / "docs" / "data_profile.md").write_text(md, encoding="utf-8")
print(used[["column", "type", "% null", "distinct", "known at"]].to_string(index=False))
print()
print(traps.to_string(index=False))
