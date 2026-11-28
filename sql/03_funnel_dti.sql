select year(month) as year, least(floor(dti / 5) * 5, 60)::int as dti_band, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps where dti between 0 and 200 and application_type <> 'Joint App'
group by all order by all;
