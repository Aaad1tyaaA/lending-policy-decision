select case when dti < 40 then '35-40% (below cap)' else '40-45% (pilot above cap)' end as band,
       count(*) as loans, avg(int_rate) as avg_int_rate, avg(fico) as avg_fico,
       count(*) filter (where status_clean = 'Charged Off'
                        and datediff('month', issue_month, coalesce(last_pymnt_month, issue_month)) <= 24)
           as charged_off_by_mob24
from loans
where application_type = 'Individual' and term_months = 36
  and issue_month between '2016-01-01' and '2016-06-01' and dti >= 35 and dti < 45
group by 1 order by 1;
