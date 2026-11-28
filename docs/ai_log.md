# AI log

I built this project with an AI assistant. I chose the questions, the segment and the decision framing, directed the work, and reviewed every result before keeping it. The assistant wrote most of the code and drafts; the checks below are where reviewing the output against the data changed something.

| Check | What it caught | What I did |
| --- | --- | --- |
| Row counts on the raw accepted file | 2,260,701 rows, of which 33 were not loans (32 "Total amount funded…" summary lines and one section header) | Dropped them in the build; 2,260,668 loans remain |
| Rejected `Risk_Score` range by date | Scores above 850 (29,001 of them) start on 6 November 2013, when the field switched from FICO to VantageScore | Limited the FICO × DTI policy map to January 2010 – October 2013 |
| Rejected DTI values | 1,203,063 rows coded -1 and 807,971 above 100 (codes like 9999) | Kept 0–200 in the funnel and documented the codes |
| Daily rejected volume | About 300 a day from 14–30 November 2013 against about 3,000 normally, and only 6,380 in May 2011 | Treated those approval-rate spikes as recording gaps, not policy changes |
| Chart titles against the numbers | A draft title said applications grew 16× after 2014 (actual 4.6× from 2014 to 2018), and another said every newer vintage was worse (2013 was best at 12.3%) | Rewrote both titles from the computed values |
| Test design review | The 1,862-per-arm sample size compares funded cohorts, not randomized applicants | Kept the number and flagged that applicant-level power needs sign-off |
| Charge-off timing source | Teaching material says 150+ days past due; Lending Club's FY2024 annual report says 120 days | Cited both in the memo and left the live definition to servicing |
| Full rebuild | The local database held only the accepted table after an interrupted build | Rebuilt from Parquet: 2,260,668 loans and 27,648,741 rejected applications; all 8 tests pass |
| Excel business case | Recalculated in desktop Excel | Reproduced $5,976,279 base contribution, 32.71% break-even and 1.447× |

Still pending: Goal Seek run by hand in Excel, and a Tableau Public build of the spec in `docs/tableau_spec.md`.
