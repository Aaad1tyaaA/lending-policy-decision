create or replace temp view v as
select date_trunc('quarter', issue_month)::date as vintage, status_clean,
       case when status_clean = 'Charged Off'
            then coalesce(datediff('month', issue_month, last_pymnt_month), 0) end as mob_last_pay
from loans
where term_months = 36 and issue_month between '2012-01-01' and '2015-12-01' and not off_policy;
