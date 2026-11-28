"""Marginal segment economics for a Lending Club DTI challenger."""
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from common import ROOT, connect, save, write, BLUE, ORANGE, GREY, INK2
from lending_economics import summarize_economics

MOB_WINDOW = 24
con = connect()


def query(name):
    return con.execute((ROOT / "sql" / name).read_text(encoding="utf-8")).df()


baseline = query("12_baseline_economics.sql")
pilot = write(query("13_pilot_2016_comparison.sql"), "pilot_2016_comparison")
volume = query("14_2018_eligible_volume.sql")
details, scenarios = summarize_economics(baseline, pilot, volume)
write(details, "unit_economics")
write(scenarios, "scenarios")
rr = details.rr.iloc[0]
print(details.to_string(index=False))
print(scenarios.to_string(index=False))

# Chart: charge-off curves for the two bands in the 2016 pilot months.
curve = con.sql("""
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
from m join t using (band) order by all
""").df()
fig, ax = plt.subplots(figsize=(9, 4.6))
for band, col in [("35-40% (below cap)", BLUE), ("40-45% (approved above cap)", ORANGE)]:
    d = curve[curve.band == band]
    ax.plot(d.mob, d.cum_co, color=col, label=band)
    ax.text(30.4, d.cum_co.iloc[-1], f"{d.cum_co.iloc[-1]:.1%}", color=INK2, va="center")
ax.axvline(MOB_WINDOW, color=GREY, ls="--", lw=1)
ax.yaxis.set_major_formatter(mt.PercentFormatter(1, decimals=0))
ax.set_xlabel("Months on book (at borrower's last payment)")
ax.set_ylabel("Cumulative share charged off")
ax.legend(title="DTI band, 36-month loans issued Jan-Jun 2016", loc="upper left")
ax.set_title(f"Loans approved above the cap charged off only {rr:.2f}x as often as those just below it")
save(fig, "04_pilot_curves")
