"""Select real observations for UAT at the proposed 40% DTI boundary."""

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]

QUERY = """
with records as (
    select 'Issued' as source, dti, funded_amnt as amount, addr_state as state,
           strptime(issue_d, '%b-%Y')::date as source_month
    from accepted
    where application_type = 'Individual' and trim(term) = '36 months'
      and right(issue_d, 4) = '2016' and dti in (39.99, 40, 40.01)
    union all
    select 'Rejected' as source, dti, amount_requested as amount, state,
           date_trunc('month', application_date)::date as source_month
    from rejected
    where year(application_date) = 2018 and dti in (39.99, 40, 40.01)
), distinct_records as (
    select distinct source, dti, amount, state, source_month from records
    where amount is not null and state is not null
), selected as (
    select * from distinct_records
    qualify row_number() over (partition by source, dti order by source_month, state, amount) <= 2
)
select concat('UAT-', lpad(row_number() over (order by dti, source, source_month, state, amount)::varchar,
                           2, '0')) as uat_case,
       source, dti, amount as historical_amount_usd, state, strftime(source_month, '%Y-%m') as source_month,
       case when dti < 40 then 'Existing policy' else 'Current high-DTI rule' end as expected_champion_route,
       case when dti < 40 then 'Existing policy' else 'Pilot eligibility and review' end as expected_challenger_route
from selected order by uat_case
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=ROOT / "lending.duckdb")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as con:
        cases = con.sql(QUERY).df()
    if len(cases) != 11:
        raise ValueError(f"Expected 11 boundary cases. Found {len(cases)} cases.")
    cases.to_csv(ROOT / "docs" / "uat_boundary_cases.csv", index=False)
    print(cases.to_string(index=False))


if __name__ == "__main__":
    main()
