select year(month) as year, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps 
group by all order by all;
