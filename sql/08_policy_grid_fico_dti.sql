with a as (
  select year(issue_month) as year, fico, dti, true as issued from loans
  where application_type = 'Individual' and issue_month between '2010-01-01' and '2013-10-01'
  union all
  select year(application_date), risk_score, dti, false from rejected
  where application_date between '2010-01-01' and '2013-10-31'
)
select year,
       least(greatest(floor(fico / 20) * 20, 600), 780)::int as fico_band,
       least(floor(dti / 5) * 5, 40)::int as dti_band,
       count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from a where fico between 300 and 850 and dti between 0 and 100
group by all order by all;
