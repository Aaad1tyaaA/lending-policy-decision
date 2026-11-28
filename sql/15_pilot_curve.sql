with l as (
  select case when dti < 40 then '35-40% (below cap)' else '40-45% (approved above cap)' end as band,
         status_clean, datediff('month', issue_month, coalesce(last_pymnt_month, issue_month)) as mob
  from loans
  where application_type = 'Individual' and term_months = 36
    and issue_month between '2016-01-01' and '2016-06-01' and dti >= 35 and dti < 45),
t as (select band, count(*) as loans from l group by 1),
m as (select band, unnest(range(0, 31)) as mob from t)
select m.band, m.mob,
       (select count(*) from l where l.band = m.band and status_clean = 'Charged Off' and l.mob <= m.mob)
       / t.loans as cum_co
from m join t using (band) order by all;
