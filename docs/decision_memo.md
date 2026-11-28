# DTI expansion decision

**To:** Head of Personal Loans / Credit Policy

**Decision.** Move the proposed 40–45% debt-to-income (DTI) band to pilot design review. Route 25% of eligible applicants to challenger review once Credit Risk signs off on the design and Operations can monitor it. Apply existing non-DTI checks in both arms. The lower boundary is inclusive and 45% stays outside the proposed band.

| Historical-volume scenario | Extra funded loans | Modelled charge-offs | Net lifetime contribution |
| --- | ---: | ---: | ---: |
| No additional risk above baseline | 11,589 | 2,619 | $7.21M |
| Historical relative risk of 1.077× | 11,589 | 2,819 | $5.98M |
| Upper 95% risk-ratio bound of 1.217× | 11,589 | 3,186 | $3.72M |

The model applies the below-boundary approval rate of 3.10% to 373,898 rejected-file applications in 2018. Contribution is the undiscounted 36-month loan economics of one annual intake cohort and excludes funding costs, operating costs and taxes. The base charge-off estimate is 24.33%, against a 32.71% break-even rate before those costs. At 25% routing, comparable mix and conversion would imply about $1.49M in contribution before pilot costs.

**Pilot measurement.** Use stable random assignment within the eligible band. Compare funded loans, funded dollars and realized cash contribution per assigned application on an intention-to-treat basis. Monitor charge-offs per funded challenger loan against a separately defined and contemporaneous funded reference. The champion may fund few or no applicants in the band. The 1,862-per-arm estimate in `outputs/test_design.csv` is a two-funded-cohort calculation and needs a new power analysis for the randomized applicant comparison. The 5.87% early warning threshold uses historical last-payment timing. Confirm the live event definition and escalation rule before launch.

**Decision changes.** Pause for a guardrail breach, inconsistent eligibility, underwriter overrides without explanation, or an unexplained subgroup disparity. Revisit the band if realized take-up or fully loaded contribution falls below the pilot approval criteria. The 2016 above-band cohort was selected under historical underwriting, and rejected applications have no repayment outcomes.

**Charge-off timing.** Historical LendingClub teaching material describes charge-off at 150+ days past due for its dataset. LendingClub's FY2024 annual report describes 120 days past due for unsecured personal loans. Last payment and days past due measure different things. Use the live servicing system’s dated events and approved charge-off policy to finalize the schedule. [Historical case](https://daniel.guetta.com/files/cases/lc/lc_student_handout.pdf) · [LendingClub FY2024 annual report](https://www.sec.gov/Archives/edgar/data/1409970/000114036125015187/edge20043268x4_ars.pdf)
