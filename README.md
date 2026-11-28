# Lending Club credit policy: who are we wrongly turning away?

[![tests](https://github.com/Aaad1tyaaA/lending-policy-decision/actions/workflows/tests.yml/badge.svg)](https://github.com/Aaad1tyaaA/lending-policy-decision/actions/workflows/tests.yml)

**Bottom line: test approving individual applicants with 40–45% debt-to-income. About 11,600 extra loans a year would add an estimated $6.0M in lifetime contribution. A 25% champion/challenger pilot can test the risk before a wider rollout.**

[Live app](https://aditya-lending-policy.streamlit.app) · [Decision memo](docs/decision_memo.md) · [Power BI dashboard](dashboard/Lending_Policy.pbix) · [Editable Power BI project](dashboard/powerbi/Lending_Policy.pbip) · [Dashboard PDF](output/pdf/lending-club-dashboard.pdf) · [Business requirements](docs/Business_Requirements.pdf) · [Excel business case](excel/DTI_Business_Case.xlsx) · [Data profile](docs/data_profile.md)

Open the `.pbix` to view the saved dashboard. To open an editable copy and load its CSV data, run `Open dashboard.cmd` and select **Home → Refresh** in Power BI Desktop.

![Approval rate by DTI band](charts/01_approval_by_dti.png)
![Charge-off curves above and below the cap](charts/04_pilot_curves.png)

| Question | Finding | What it means |
| --- | --- | --- |
| What share of observed records became loans? | 2,260,668 issued out of 29,909,409 observed records (7.6%). The issuance proxy fell to 5.0% in 2018. | Observed volume grew 4.6× from 2014 to 2018 while issuance grew 2.1×. Accepted offers that never funded are unobserved. |
| Where are the observed cutoffs? | The lower bound of origination FICO was below 660 on 489 issued loans, all in 2007–2008. Among individual loans from 2014 onward, only 2016 had loans above 40% DTI. | The observed DTI boundary defines the proposed pilot band. |
| How did loans above the cap perform? | 2016 loans at DTI 40–45% charged off 1.08× as often as DTI 35–40% (95% CI 0.95–1.22). | The interval includes equal charge-off rates and a 22% relative increase. |
| Is it profitable? | Break-even needs 1.45× the base charge-off rate. Modeled lifetime contribution is $5.98M in the base case and $3.72M in the high-risk case. | All three modeled risk scenarios show a positive contribution. |
| How do we test it safely? | 1,862 funded loans per arm to detect a 1.25× rise in month-12 charge-offs; about 8 months to enrol and a first read at month 25 | A pilot can confirm the risk first; applicant-level power still needs sign-off |

**How I got there**
1. Combined 2.26M issued loans and 27.6M rejected applications into one application funnel in DuckDB.
2. Mapped approval by FICO and DTI band to find where the policy walls sit and how they moved.
3. Built 36-month vintage curves on the complete 2012–2015 cohorts.
4. Used the 2,485 loans issued above the DTI cap in 2016 as a natural pilot for the band's risk.
5. Priced low, base and high scenarios from realized cash flows, recoveries and charge-offs.
6. Sized a randomized champion/challenger test, with a simple time-split scorecard (ROC AUC 0.631) as a cross-check.

**Reproduce**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/run_all.py
```

Put `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz` from the Kaggle dataset in `data/raw/` first. `run_all.py` builds `lending.duckdb`, runs every module, saves each step's output in `outputs/logs/` and runs the tests. `python -m pytest -q` runs the fixture checks alone.

**Repo map**

| Folder | Contents |
| --- | --- |
| `scripts/` | Database build, analysis modules 00–07, `run_all.py` |
| `sql/` | The same analysis as DuckDB SQL |
| `notebooks/` | Executed walkthrough notebooks |
| `outputs/`, `charts/` | Result tables, logs and charts |
| `docs/` | Memo, data profile, requirements, workflows, metric definitions, Tableau spec, India notes |
| `excel/` | Business case with sensitivity table, traceability workbook |
| `dashboard/` | Power BI project; `app/` holds the Streamlit app |
| `tests/` | Data checks on a small real-data fixture, run in CI |

**Data and limits.** Source: [Lending Club accepted and rejected loans on Kaggle](https://www.kaggle.com/datasets/wordsforthewise/lending-club) (CC0), issued 2007 to 2018 Q4, outcomes as of March 2019. Rejected applicants have no repayment outcomes, so the band's risk comes from loans Lending Club chose to issue above the cap in 2016. Approved-but-not-taken-up applications are in neither file. Contribution is undiscounted and excludes funding, servicing and operating costs.

Built with AI assistance; I chose the questions, directed the work and checked the results. [AI log](docs/ai_log.md)
