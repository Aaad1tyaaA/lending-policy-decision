"""Compute the DTI challenger unit economics from three aggregate queries."""

import math
import pandas as pd


def summarize_economics(baseline, pilot, volume):
    unit, vol = baseline.iloc[0], volume.iloc[0]
    pd_base = unit.charged_off / (unit.charged_off + unit.fully_paid)
    lgd = 1 - unit.net_recovery / unit.ead
    below, above = pilot.iloc[0], pilot.iloc[1]
    below_events, above_events = below.charged_off_by_mob24, above.charged_off_by_mob24
    rr = (above_events / above.loans) / (below_events / below.loans)
    se = math.sqrt(1 / above_events - 1 / above.loans + 1 / below_events - 1 / below.loans)
    rr_lo, rr_hi = math.exp(math.log(rr) - 1.96 * se), math.exp(math.log(rr) + 1.96 * se)
    approval = vol.issued_35_40 / (vol.issued_35_40 + vol.rejected_35_40)
    extra_loans = round(vol.applicants * approval)
    break_even = unit.gain_good / (unit.gain_good - unit.loss_bad)
    rows = []
    for name, multiplier in [("Low (no extra risk)", 1.0), ("Base (2016 pilot)", rr), ("High (pilot upper 95% CI)", rr_hi)]:
        probability = pd_base * multiplier
        profit = (1 - probability) * unit.gain_good + probability * unit.loss_bad
        rows.append({"scenario": name, "risk_multiplier": round(multiplier, 3), "pd": round(probability, 4),
                     "expected_loss_per_loan": round(probability * lgd * unit.ead, 2),
                     "profit_per_loan": round(profit, 2), "extra_loans": extra_loans,
                     "extra_defaults": round(extra_loans * probability), "total_profit": round(extra_loans * profit)})
    details = pd.DataFrame([{
        "pd_base": pd_base, "lgd": lgd, "ead": unit.ead, "avg_loan": unit.avg_loan, "avg_int_rate": unit.avg_int_rate,
        "gain_good": unit.gain_good, "loss_bad": unit.loss_bad, "rr": rr, "rr_lo": rr_lo, "rr_hi": rr_hi,
        "applicants_40_45_2018": vol.applicants, "approval_35_40_2018": approval, "extra_loans": extra_loans,
        "break_even_pd": break_even, "break_even_multiplier": break_even / pd_base,
    }])
    return details, pd.DataFrame(rows)
