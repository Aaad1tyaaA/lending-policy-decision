select count(*) as loans,
       count(*) filter (where status_clean = 'Charged Off'
                        and datediff('month', issue_month, coalesce(last_pymnt_month, issue_month)) <= 6) / count(*) as co_mob6,
       count(*) filter (where status_clean = 'Charged Off'
                        and datediff('month', issue_month, coalesce(last_pymnt_month, issue_month)) <= 12) / count(*) as co_mob12
from loans
where application_type = 'Individual' and term_months = 36
  and issue_month between '2016-01-01' and '2016-06-01' and dti >= 35 and dti < 40;
