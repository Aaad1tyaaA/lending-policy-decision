"""Vintage curves: cumulative charge-off by issue quarter and months on book, 36-month loans."""
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from common import connect, save, write, BLUE, ORANGE, AQUA, GREY

con = connect()

# Data snapshot is March 2019 (latest last_pymnt_d). A 36-month loan issued by Dec 2015 has
# reached maturity by Dec 2018, so 2012Q1-2015Q4 vintages are complete.
# The file has no charge-off date: we time each charge-off by its months on book at last payment.
con.sql("""
create or replace temp view v as
select date_trunc('quarter', issue_month)::date as vintage, status_clean,
       case when status_clean = 'Charged Off'
            then coalesce(datediff('month', issue_month, last_pymnt_month), 0) end as mob_last_pay
from loans
where term_months = 36 and issue_month between '2012-01-01' and '2015-12-01' and not off_policy
""")

status = write(con.sql("""
select year(vintage) as vintage_year, count(*) as loans,
       count(*) filter (where status_clean = 'Charged Off') as charged_off,
       count(*) filter (where status_clean not in ('Charged Off', 'Fully Paid')) as still_open,
       round(count(*) filter (where status_clean = 'Charged Off') / count(*), 4) as charge_off_rate
from v group by 1 order by 1
""").df(), "vintage_final_by_year")
print("36-month vintages, final status:")
print(status.to_string(index=False))

curves = write(con.sql("""
with base as (select vintage, count(*) as loans from v group by 1),
     co as (select vintage, mob_last_pay as mob, count(*) as n from v where mob_last_pay is not null group by all),
     grid as (select vintage, loans, unnest(range(0, 37)) as mob from base)
select g.vintage, g.mob, g.loans,
       sum(coalesce(co.n, 0)) over (partition by g.vintage order by g.mob) / g.loans as cum_charge_off
from grid g left join co on co.vintage = g.vintage and co.mob = g.mob
order by all
""").df(), "vintage_curves_quarterly")

q = curves[curves.mob == 36][["vintage", "loans", "cum_charge_off"]]
print("\nCumulative charge-off at 36 months on book, by quarter:")
print(q.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 4.8))
cols = {2012: "#9ec5f4", 2013: "#5598e7", 2014: "#1c5cab", 2015: ORANGE}
for vint, d in curves.groupby("vintage"):
    ax.plot(d.mob, d.cum_charge_off, color=cols[vint.year], lw=1.4,
            label=str(vint.year) if vint.month == 1 else None)
ax.yaxis.set_major_formatter(mt.PercentFormatter(1, decimals=0))
ax.set_xlabel("Months on book (at borrower's last payment)")
ax.set_ylabel("Cumulative share charged off")
ax.set_xlim(0, 36)
ax.legend(title="Issue year (one line per quarter)", loc="upper left")
ax.set_title("36-month charge-offs bottomed with 2013 loans (12.3%) and rose to 14.9% for 2015")
save(fig, "03_vintage_curves")
