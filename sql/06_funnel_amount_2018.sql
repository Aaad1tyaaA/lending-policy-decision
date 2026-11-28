select least(floor(amount / 5000) * 5000, 40000)::int as amount_band, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps where year(month) = 2018 and amount > 0
group by all order by all;
