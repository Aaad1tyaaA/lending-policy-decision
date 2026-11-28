# Data profile - Lending Club accepted and rejected applications

Source: Kaggle `wordsforthewise/lending-club` (CC0), files `accepted_2007_to_2018Q4.csv.gz` and
`rejected_2007_to_2018Q4.csv.gz`. Column meanings from Lending Club's `LCDataDictionary.xlsx`
(the dictionary lists `verified_status_joint`; the data calls it `verification_status_joint`).

## Grain

**Accepted file:** one row = one issued loan, with its status as of the data snapshot (latest payment month 2019-03-01). 2,260,668 loans x 151 columns, issued 2007-06-01 to 2018-12-01.

**Rejected file:** one row = one rejected application. 27,648,741 rows x 9 columns, applied 2007-05-26 to 2018-12-31.

Approved applications that the borrower did not take up are in neither file, so 'issued' is the only approval we can see.

## Columns used - accepted file

| column                  | type    | % null   |   distinct | examples                                             | meaning                                                                                                                                                                                                  | known at             |
|:------------------------|:--------|:---------|-----------:|:-----------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------|
| id                      | VARCHAR | 0.0%     |  2,260,668 | 48080557, 1421189, 68942117                          | A unique LC assigned ID for the loan listing.                                                                                                                                                            | application          |
| loan_amnt               | DOUBLE  | 0.0%     |      1,572 | 8250.0, 21850.0, 14325.0                             | The listed amount of the loan applied for by the borrower. If at some point in time, the credit department reduces the loan amount, then it will be reflected in this value.                             | application          |
| funded_amnt             | DOUBLE  | 0.0%     |      1,572 | 13600.0, 6200.0, 9600.0                              | The total amount committed to that loan at that point in time.                                                                                                                                           | application          |
| term                    | VARCHAR | 0.0%     |          2 | 36 months,  60 months                                | The number of payments on the loan. Values are in months and can be either 36 or 60.                                                                                                                     | application          |
| int_rate                | DOUBLE  | 0.0%     |        673 | 30.84, 11.55, 23.13                                  | Interest Rate on the loan                                                                                                                                                                                | application          |
| installment             | DOUBLE  | 0.0%     |     93,301 | 673.27, 397.56, 194.03                               | The monthly payment owed by the borrower if the loan originates.                                                                                                                                         | application          |
| grade                   | VARCHAR | 0.0%     |          7 | B, F, E                                              | LC assigned loan grade                                                                                                                                                                                   | application          |
| sub_grade               | VARCHAR | 0.0%     |         35 | D1, A4, C4                                           | LC assigned loan subgrade                                                                                                                                                                                | application          |
| emp_length              | VARCHAR | 6.5%     |         11 | 3 years, 7 years, 8 years                            | Employment length in years. Possible values are between 0 and 10 where 0 means less than one year and 10 means ten or more years.                                                                        | application          |
| annual_inc              | DOUBLE  | 0.0%     |     89,368 | 41000.0, 55000.0, 66218.0                            | The self-reported annual income provided by the borrower during registration.                                                                                                                            | application          |
| issue_d                 | VARCHAR | 0.0%     |        139 | Apr-2016, Jan-2017, Jul-2014                         | The month which the loan was funded                                                                                                                                                                      | application          |
| dti                     | DOUBLE  | 0.1%     |     10,845 | 10.41, 22.67, 9.06                                   | A ratio calculated using the borrower’s total monthly debt payments on the total debt obligations, excluding mortgage and the requested LC loan, divided by the borrower’s self-reported monthly income. | application          |
| fico_range_low          | DOUBLE  | 0.0%     |         48 | 700.0, 730.0, 715.0                                  | The lower boundary range the borrower’s FICO at loan origination belongs to.                                                                                                                             | application          |
| fico_range_high         | DOUBLE  | 0.0%     |         48 | 679.0, 719.0, 669.0                                  | The upper boundary range the borrower’s FICO at loan origination belongs to.                                                                                                                             | application          |
| application_type        | VARCHAR | 0.0%     |          2 | Individual, Joint App                                | Indicates whether the loan is an individual application or a joint application with two co-borrowers                                                                                                     | application          |
| addr_state              | VARCHAR | 0.0%     |         51 | CO, CA, GA                                           | The state provided by the borrower in the loan application                                                                                                                                               | application          |
| zip_code                | VARCHAR | 0.0%     |        956 | 074xx, 171xx, 080xx                                  | The first 3 numbers of the zip code provided by the borrower in the loan application.                                                                                                                    | application          |
| purpose                 | VARCHAR | 0.0%     |         14 | major_purchase, debt_consolidation, home_improvement | A category provided by the borrower for the loan request.                                                                                                                                                | application          |
| policy_code             | DOUBLE  | 0.0%     |          1 | 1.0                                                  | publicly available policy_code=1                                                                                                                                                                         | application          |
|                         |         |          |            |                                                      | new products not publicly available policy_code=2                                                                                                                                                        |                      |
| loan_status             | VARCHAR | 0.0%     |          9 | Current, Charged Off, In Grace Period                | Current status of the loan                                                                                                                                                                               | post-issue (outcome) |
| total_pymnt             | DOUBLE  | 0.0%     |  1,633,878 | 29830.05, 18036.33, 2349.63                          | Payments received to date for total amount funded                                                                                                                                                        | post-issue           |
| total_rec_prncp         | DOUBLE  | 0.0%     |    486,463 | 12000.0, 2187.76, 2037.82                            | Principal received to date                                                                                                                                                                               | post-issue           |
| total_rec_int           | DOUBLE  | 0.0%     |    635,921 | 2127.01, 2631.17, 795.76                             | Interest received to date                                                                                                                                                                                | post-issue           |
| recoveries              | DOUBLE  | 0.0%     |    132,777 | 0.0, 0.63, 397.7                                     | post charge off gross recovery                                                                                                                                                                           | post-issue           |
| collection_recovery_fee | DOUBLE  | 0.0%     |    146,222 | 0.0, 358.8012, 216.0                                 | post charge off collection fee                                                                                                                                                                           | post-issue           |
| last_pymnt_d            | VARCHAR | 0.1%     |        136 | May-2014, Jul-2018, May-2013                         | Last month payment was received                                                                                                                                                                          | post-issue           |

## Columns used - rejected file

| column           | type    | % null   |   distinct | examples                           |
|:-----------------|:--------|:---------|-----------:|:-----------------------------------|
| amount_requested | DOUBLE  | 0.0%     |      3,640 | 35000.0, 40000.0, 20000.0          |
| application_date | DATE    | 0.0%     |      4,238 | 2017-09-04, 2016-07-28, 2018-03-10 |
| risk_score       | DOUBLE  | 66.9%    |        692 | 725.0, 750.0, 694.0                |
| dti              | DOUBLE  | 0.0%     |    126,145 | 16.38, 22.19, 42.77                |
| zip_code         | VARCHAR | 0.0%     |      1,001 | 229xx, 087xx, 104xx                |
| state            | VARCHAR | 0.0%     |         51 | WA, MD, MN                         |
| emp_length       | VARCHAR | 3.4%     |         11 | 8 years, 3 years, 7 years          |
| policy_code      | DOUBLE  | 0.0%     |          2 | 0.0, 2.0                           |

Rejected-file meanings (Lending Club dictionary): **Amount Requested**: The total amount requested by the borrower; **Application Date**: The date which the borrower applied; **Loan Title**: The loan title provided by the borrower; **Risk_Score**: For applications prior to November 5, 2013 the risk score is the borrower's FICO score. For applications after November 5, 2013 the risk score is the borrower's Vantage score.; **Debt-To-Income Ratio**: A ratio calculated using the borrower’s total monthly debt payments on the total debt obligations, excluding mortgage and the requested LC loan, divided by the borrower’s self-reported monthly income.; **Zip Code**: The first 3 numbers of the zip code provided by the borrower in the loan application.; **State**: The state provided by the borrower in the loan application; **Employment Length**: Employment length in years. Possible values are between 0 and 10 where 0 means less than one year and 10 means ten or more years.; **Policy Code**: publicly available policy_code=1
new products not publicly available policy_code=2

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

`loan_status`, `pymnt_plan`, `out_prncp`, `out_prncp_inv`, `total_pymnt`, `total_pymnt_inv`, `total_rec_prncp`, `total_rec_int`, `total_rec_late_fee`, `recoveries`, `collection_recovery_fee`, `last_pymnt_d`, `last_pymnt_amnt`, `next_pymnt_d`, `last_credit_pull_d`, `last_fico_range_high`, `last_fico_range_low`, `hardship_flag`, `hardship_type`, `hardship_reason`, `hardship_status`, `deferral_term`, `hardship_amount`, `hardship_start_date`, `hardship_end_date`, `payment_plan_start_date`, `hardship_length`, `hardship_dpd`, `hardship_loan_status`, `orig_projected_additional_accrued_interest`, `hardship_payoff_balance_amount`, `hardship_last_payment_amount`, `debt_settlement_flag`, `debt_settlement_flag_date`, `settlement_status`, `settlement_date`, `settlement_amount`, `settlement_percentage`, `settlement_term`

## Traps found

| trap                                                                                                        | count / evidence                                                                                               |
|:------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------|
| Summary lines in the accepted file ('Total amount funded in policy code...')                                | 32 rows (dropped in build)                                                                                     |
| 'Loans that do not meet the credit policy' header line                                                      | 1 row (dropped in build)                                                                                       |
| Status 'Does not meet the credit policy. Status:...' (old policy loans)                                     | 2,749 loans                                                                                                    |
| Loans with no final outcome (Current, Late, In Grace Period, Default)                                       | 912,609 loans                                                                                                  |
| int_rate / revol_util stored as plain numbers (13.99 = 13.99%), not '%' strings in this copy                | int_rate type DOUBLE                                                                                           |
| emp_length is text ('10+ years', '< 1 year')                                                                | 146,907 nulls                                                                                                  |
| FICO stored as a range; project uses the midpoint                                                           | 2,260,227 rows 4 points wide, 441 rows 5 points wide                                                           |
| Joint applications (DTI is the primary applicant's; dti = 999 appears)                                      | 120,710 joint loans; 135 with dti = 999                                                                        |
| policy_code: accepted file all 1; rejected file 0 or 2 (0 is not in the data dictionary)                    | rejected: 27,559,694 with 0, 88,129 with 2                                                                     |
| Rejected Risk_Score is FICO before 5 Nov 2013, VantageScore after (values up to 990 appear from 6 Nov 2013) | 29,001 scores above 850; 18,497,630 null                                                                       |
| Rejected DTI stored as text with '%' ('10%'); parsed to a number                                            | 0 unparseable; 1,203,063 coded -1 (missing); 807,971 above 100 (incl. 9999 / 99999 codes) - funnel keeps 0-200 |
| Zip codes masked to 3 digits + 'xx'                                                                         | 0 accepted rows not in that form                                                                               |
| Rejected file under-records 14-30 Nov 2013 (~300/day vs ~3,000/day) and May 2011                            | Nov 2013: 35,985; May 2011: 6,380                                                                              |
| Accepted dates are issue month; rejected dates are application day (timing differs by days to weeks)        | funnel uses month on both sides                                                                                |

![Monthly volume](../charts/00_monthly_volume.png)
