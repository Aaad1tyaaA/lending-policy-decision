select state, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps where year(month) = 2018
group by all order by all;
