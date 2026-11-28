"""Policy boundary map: where the real FICO and DTI cutoffs sit, and how they moved."""
import matplotlib.pyplot as plt
import numpy as np
from common import connect, save, write, SEQ, INK2

con = connect()

# Observed cutoffs among issued individual loans, per year.
cutoffs = write(con.sql("""
select year(issue_month) as year,
       min(fico) as min_fico, max(dti) filter (where application_type = 'Individual') as max_dti_individual,
       count(*) filter (where application_type = 'Individual' and dti >= 40) as individual_loans_dti_40_plus,
       count(*) as loans
from loans group by 1 order by 1
""").df(), "policy_cutoffs_by_year")
print("Observed cutoffs among issued loans:")
print(cutoffs.to_string(index=False))

# FICO x DTI approval grid. Rejected FICO is only valid up to 5 Nov 2013, so use 2010 to Oct 2013.
grid = write(con.sql("""
with a as (
  select year(issue_month) as year, fico, dti, true as issued from loans
  where application_type = 'Individual' and issue_month between '2010-01-01' and '2013-10-01'
  union all
  select year(application_date), risk_score, dti, false from rejected
  where application_date between '2010-01-01' and '2013-10-31'
)
select year,
       least(greatest(floor(fico / 20) * 20, 600), 780)::int as fico_band,
       least(floor(dti / 5) * 5, 40)::int as dti_band,
       count(*) as applications, count(*) filter (where issued) as issued,
       round(count(*) filter (where issued) / count(*), 4) as approval_rate
from a where fico between 300 and 850 and dti between 0 and 100
group by all order by all
""").df(), "policy_grid_fico_dti")

years = [2010, 2011, 2012, 2013]
fig, axes = plt.subplots(1, 4, figsize=(18, 5), sharey=True)
for ax, y in zip(axes, years):
    p = grid[grid.year == y].pivot(index="fico_band", columns="dti_band", values="approval_rate")
    im = ax.imshow(p.values, origin="lower", cmap=SEQ, vmin=0, vmax=0.5, aspect="auto")
    ax.set_xticks(range(len(p.columns)), [f"{c}" for c in p.columns])
    ax.set_yticks(range(len(p.index)), [f"{i}" for i in p.index])
    ax.set_title(str(y), loc="center")
    ax.set_xlabel("DTI band (%)")
    ax.grid(False)
    for i in range(p.shape[0]):
        for j in range(p.shape[1]):
            v = p.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=7,
                        color="white" if v > 0.3 else INK2)
axes[0].set_ylabel("FICO band")
fig.suptitle("Two hard walls: FICO below 660 never approved; the DTI wall moved from 25% to 35%",
             x=0.01, y=1.03, ha="left", fontweight="bold")
fig.colorbar(im, ax=axes, shrink=0.8, label="Approval rate", format=lambda x, _: f"{x:.0%}")
save(fig, "02_policy_map")
