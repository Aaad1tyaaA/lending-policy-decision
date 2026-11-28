"""Application funnel: applications -> issued loans, by month, DTI, FICO, state and amount."""
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from common import connect, save, write, BLUE, ORANGE, GREY, INK2

con = connect()

# One table of every application: issued loans (accepted file) + rejected applications.
con.sql("""
create or replace temp view apps as
select issue_month as month, true as issued, dti, fico, addr_state as state, loan_amnt as amount,
       application_type
from loans
union all
select date_trunc('month', application_date)::date, false, dti,
       case when application_date <= date '2013-11-05' then risk_score end,  -- FICO only up to 5 Nov 2013
       state, amount_requested, 'Unknown'
from rejected
""")

FUNNEL = """
select {key}, count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from apps {where} group by all order by all
"""

monthly = write(con.sql(FUNNEL.format(key="month", where="")).df(), "funnel_monthly")
yearly = write(con.sql(FUNNEL.format(key="year(month) as year", where="")).df(), "funnel_yearly")
dti = write(con.sql(FUNNEL.format(
    key="year(month) as year, least(floor(dti / 5) * 5, 60)::int as dti_band",
    where="where dti between 0 and 200 and application_type <> 'Joint App'")).df(), "funnel_dti")
fico = write(con.sql(FUNNEL.format(
    key="least(greatest(floor(fico / 20) * 20, 560), 800)::int as fico_band",
    where="where month between '2010-01-01' and '2013-10-01' and fico between 300 and 850")).df(), "funnel_fico")
state = write(con.sql(FUNNEL.format(key="state", where="where year(month) = 2018")).df()
              .sort_values("applications", ascending=False), "funnel_state_2018")
amount = write(con.sql(FUNNEL.format(
    key="least(floor(amount / 5000) * 5000, 40000)::int as amount_band",
    where="where year(month) = 2018 and amount > 0")).df(), "funnel_amount_2018")

print("Funnel by year:")
print(yearly.to_string(index=False))
tot = yearly[["applications", "issued"]].sum()
print(f"\nAll years: {tot.applications:,} applications, {tot.issued:,} issued, "
      f"approval rate {tot.issued / tot.applications:.1%}")
print("\nApproval rate by FICO band (Jan 2010 - Oct 2013, FICO on both files):")
print(fico.to_string(index=False))

# Chart 1: volume and approval rate - two panels, one axis each.
m = monthly[monthly.month >= "2010-01-01"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True, height_ratios=[3, 2])
a1.fill_between(m.month, m.applications / 1e3, color="#cde2fb", label="Applications", step="mid")
a1.fill_between(m.month, m.issued / 1e3, color=BLUE, label="Issued loans", step="mid")
a1.set_ylabel("Per month (thousands)")
a1.legend(loc="upper left")
a1.set_title("Applications grew 4.6x from 2014 to 2018; issued loans only 2.1x")
a2.plot(m.month, m.approval_rate, color=ORANGE)
a2.yaxis.set_major_formatter(mt.PercentFormatter(1, decimals=0))
a2.set_ylabel("Approval rate")
save(fig, "01_funnel_monthly")

# Chart 2: approval rate by DTI band, 2014-2018 (individual applicants vs all rejected).
fig, ax = plt.subplots(figsize=(9, 4.5))
for y, col in zip(range(2014, 2019), ["#9ec5f4", "#6da7ec", "#2a78d6", "#1c5cab", "#0d366b"]):
    d = dti[(dti.year == y) & (dti.dti_band <= 55)]
    ax.plot(d.dti_band + 2.5, d.approval_rate, marker="o", ms=4, color=col, label=str(y))
ax.axvline(40, color=GREY, ls="--", lw=1)
ax.text(40.5, 0.2, "DTI cap 40%", color=INK2)
ax.yaxis.set_major_formatter(mt.PercentFormatter(1, decimals=0))
ax.set_xlabel("Debt-to-income band (%, midpoint)")
ax.set_ylabel("Approval rate")
ax.set_title("Approval falls to zero above 40% DTI in every year except 2016")
ax.legend(title="Year", loc="center right")
save(fig, "01_approval_by_dti")
