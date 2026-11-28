"""Funded-cohort planning analog for the DTI challenger."""
import math
import pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
from common import ROOT, OUT, connect, write


def design_pilot(early_outcomes, estimates):
    early, ue = early_outcomes.iloc[0], estimates.iloc[0]
    p_base = early.co_mob12
    target_rr = 1.25                       # half-way between "no extra risk" and break-even (1.45x)
    p_alt = p_base * target_rr
    n_chal = NormalIndPower().solve_power(effect_size=proportion_effectsize(p_alt, p_base),
                                          alpha=0.05, power=0.8, ratio=1.0, alternative="larger")
    n_chal = math.ceil(n_chal)
    extra_per_month = ue.extra_loans / 12
    share = 0.25                           # share of eligible DTI 40-45% applicants routed to the challenger
    months_to_enrol = math.ceil(n_chal / (extra_per_month * share))
    charge_off_lag = 5                     # a loan is charged off ~150 days after the last payment
    months_to_read = months_to_enrol + 12 + charge_off_lag

    return pd.DataFrame([{
        "leading_indicator": "charged off by month-on-book 12",
        "base_rate_mob6": round(early.co_mob6, 4), "base_rate_mob12": round(p_base, 4),
        "target_relative_risk": target_rr, "break_even_relative_risk": round(ue.break_even_multiplier, 3),
        "alpha_one_sided": 0.05, "power": 0.8, "loans_needed_per_arm": n_chal,
        "eligible_new_band_loans_per_month": round(extra_per_month), "share_to_challenger": share,
        "months_to_enrol": months_to_enrol, "months_to_first_read": months_to_read,
        "kill_switch_mob6_rate": round(early.co_mob6 * ue.break_even_multiplier, 4),
    }])


def main():
    with connect() as con:
        early = con.execute((ROOT / "sql/16_pilot_early_outcomes.sql").read_text(encoding="utf-8")).df()
    estimates = pd.read_csv(OUT / "unit_economics.csv")
    design = write(design_pilot(early, estimates), "test_design")
    print(design.T.to_string(header=False))


if __name__ == "__main__":
    main()
