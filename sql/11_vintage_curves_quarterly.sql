with base as (select vintage, count(*) as loans from v group by 1),
     co as (select vintage, mob_last_pay as mob, count(*) as n from v where mob_last_pay is not null group by all),
     grid as (select vintage, loans, unnest(range(0, 37)) as mob from base)
select g.vintage, g.mob, g.loans,
       sum(coalesce(co.n, 0)) over (partition by g.vintage order by g.mob) / g.loans as cum_charge_off
from grid g left join co on co.vintage = g.vintage and co.mob = g.mob
order by all;
