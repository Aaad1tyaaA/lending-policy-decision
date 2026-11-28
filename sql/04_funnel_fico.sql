select least(greatest(floor(fico / 20) * 20, 560), 800)::int as fico_band, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps where month between '2010-01-01' and '2013-10-01' and fico between 300 and 850
group by all order by all;
