select year(vintage) as vintage_year, count(*) as loans,
       count(*) filter (where status_clean = 'Charged Off') as charged_off,
       count(*) filter (where status_clean not in ('Charged Off', 'Fully Paid')) as still_open,
       round(count(*) filter (where status_clean = 'Charged Off') / count(*), 4) as charge_off_rate
from v group by 1 order by 1;
