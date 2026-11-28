# Tableau lending policy dashboard

Use separate CSV data sources at their existing grains. Put applications and funded levels on different marks or axes with units labelled. Use `#2A78D6` for the below-boundary cohort and `#EB6834` for the proposed band. Label the band `[40%, 45%)`.

| Page | CSVs from `outputs/` | Worksheets |
| --- | --- | --- |
| Observed application funnel | `funnel_monthly.csv`, `funnel_yearly.csv`, `funnel_dti.csv` | Total observed records, issued loans and weighted issuance proxy. Monthly volumes and annual DTI boundary. Date and DTI filters apply only where those fields exist. |
| Policy boundary and vintages | `policy_grid_fico_dti.csv`, `policy_cutoffs_by_year.csv`, `vintage_curves_quarterly.csv` | FICO by DTI heatmap with cell volume, year boundary markers and cumulative charge-off curves by vintage and months on book. Mark FICO coverage and censoring conditions from `docs/data_profile.md`. |
| Marginal economics | `scenarios.csv`, `unit_economics.csv`, `test_design.csv` | Low, base and high scenario bars in USD with incremental loans, charge-offs, unit margin and break-even. Show fixed historical assumptions and which values are pilot proposals. |

For the funnel ratio, use `IF SUM([applications]) > 0 THEN SUM([issued]) / SUM([applications]) END`. Use `SUM([applications])` and `SUM([issued])` only across disjoint buckets from the same source. `funnel_dti.csv` applies additional DTI and applicant-type filters. Keep its subtotals separate from the headline controls. Use the precomputed cell and vintage rates at their original grains. Avoid summing percentages or combining heatmap marks with different populations.

Verify 29,909,409 observed records and 2,260,668 issued loans on the unfiltered headline charts. The base scenario is 11,589 incremental funded loans, 2,819 modelled charge-offs and $5,976,279 of lifetime net contribution for a full annual intake cohort. The break-even charge-off rate is 32.71%. Include a visible note explaining that the issued and rejected data use different event dates and may miss accepted offers that did not fund.
