-- Outcome is a label only. All four predictors are available before funding.
with usable as (
    select year(issue_month) as cohort_year, fico,
           dti, ln(1 + annual_inc) as log_income, ln(1 + loan_amnt) as log_requested_amount,
           status_clean = 'Charged Off' as charged_off, hash(id) as sample_order
    from loans
    where year(issue_month) between 2012 and 2015 and term_months = 36
      and application_type = 'Individual' and not off_policy
      and status_clean in ('Fully Paid', 'Charged Off')
      and fico between 300 and 850 and dti between 0 and 200
      and annual_inc > 0 and loan_amnt > 0
)
select cohort_year, fico, dti, log_income, log_requested_amount, charged_off
from usable qualify row_number() over (partition by cohort_year order by sample_order) <= 35000
order by cohort_year, sample_order;
