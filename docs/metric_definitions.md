# Lending metrics and data treatment

| Metric | Definition |
| --- | --- |
| Observed applications | Issued loans plus rejected-file records under comparable filters. Issued month and rejected application date describe different events. |
| Issuance proxy | Issued loans divided by observed applications. Accepted offers that never funded are not observable here. |
| DTI | Debt-to-income percentage. `[40%, 45%)` includes 40% and excludes 45%. Current policy and historical issuance share are separate concepts. |
| Vintage charge-off proxy | Loans marked charged off whose last payment falls within the specified months-on-book window, divided by issued loans in the vintage. |
| Modeled charge-off probability | Resolved 2015 baseline-band charge-off share multiplied by the scenario's historical relative risk. |
| Expected credit loss | Scenario charge-off probability × exposure at default × loss given default. |
| Net contribution | Extra funded loans × probability-weighted collections less funding and modeled recovery fees. Contribution excludes funding costs, operations, taxes and discounting. |

## Data cleaning

| Issue | Treatment |
| --- | --- |
| 33 accepted-file summary rows | Drop records with missing loan amount during the parquet build. |
| Joint applications and sentinel DTI | Use individual loans for DTI policy work and exclude out-of-range DTI from the relevant funnel. |
| Rejected risk score definition changed in November 2013 | Restrict joint FICO comparisons to the comparable period. Report missing scores. |
| Incomplete final outcomes and off-policy status | Use the defined complete vintage cohort and exclude off-policy outcomes from vintage comparisons. |
| Missing dated charge-off events | Use last payment month as a proxy and describe the reporting limitation. |
| Rejected-file recording gaps | Flag affected months. Avoid interpreting the gaps as evidence of looser policy. |
