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
from accepted;

create or replace temp view apps as
select issue_month as month, true as issued, dti, fico, addr_state as state, loan_amnt as amount,
       application_type
from loans
union all
select date_trunc('month', application_date)::date, false, dti,
       case when application_date <= date '2013-11-05' then risk_score end,  -- FICO only up to 5 Nov 2013
       state, amount_requested, 'Unknown'
from rejected;
