# Personal loan DTI pilot requirements

## Decision and scope

Credit Policy owns a limited test of incremental funding in the `[40%, 45%)` DTI band for eligible individual 36-month applicants. The test should measure whether funding increases enough to justify realized credit losses and operations effort. The historical case describes a potential 11,589 incremental loans and $5.98M of lifetime contribution at full modeled volume. A live pilot requires a firm-specific profitability forecast and approvals.

## Origination flows

**Current flow.** Applicant submits data → origination validates application → policy engine applies controls and DTI rule → underwriter reviews designated cases → funding disburses after acceptance and confirmation. The historical observations identify an issuance boundary and an earlier exception cohort. Operational owners need to validate the current process depiction.

**Proposed flow.** Applicant submits data → origination validates and calculates DTI → engine applies existing policy rules outside the candidate band → for eligible applications in the band, persist the assigned policy arm → champion follows the existing high-DTI rule → challenger enters controlled review → underwriter records the decision → funding checks authorization before disbursement. A pilot pause sends new band cases through the existing rule while booked loans remain in outcome reporting.

## Requirements and acceptance criteria

| Requirement | Story and owner | Given / when / then | UAT evidence |
| --- | --- | --- | --- |
| BR-01 Validate DTI | LC-01, Origination | Given a submitted application, when DTI inputs cannot be validated, then hold for review and store the validation reason. | UAT-13 invalid input, proposed integration check |
| BR-02 Keep the lower band on current policy | LC-02, Credit Policy | Given DTI below 40%, when a decision is requested, then apply the current rules without assigning a pilot arm. | UAT-01–04 |
| BR-03 Make the lower pilot boundary inclusive | LC-03, Credit Policy | Given valid DTI of 40.00% and other eligibility checks passed, when assignment runs, then the application is eligible for routing. | UAT-05–07 |
| BR-04 Retain treatment routing above 40% | LC-04, Credit Policy | Given DTI of 40.01%, when an eligible applicant is assigned to challenger, then queue a review. A champion assignment follows the current high-DTI rule. | UAT-08–11 |
| BR-05 Exclude the upper boundary | LC-05, Credit Policy | Given DTI of 45.00%, when routing runs, then keep the application outside the pilot. | UAT-12 exact upper boundary, proposed integration check |
| BR-06 Preserve assignment | LC-06, Engineering | Given an eligible application already assigned, when it is resubmitted or retried, then retain the arm and record the reused assignment. | UAT-14 retry, proposed integration check |
| BR-07 Require independent underwriting checks | LC-07, Underwriting | Given a challenger assignment, when a non-DTI check fails, then follow the normal review or decline path and record the reason. | UAT-08 review with a failed prerequisite |
| BR-08 Prevent duplicate funding | LC-08, Funding | Given one approved and accepted loan, when the funding request is retried, then reconcile to the original payment authorization. | UAT-14 funding retry, proposed integration check |
| BR-09 Preserve decision evidence | LC-09, Compliance | Given a named policy release, when it returns a decision, then capture policy version, DTI, assignment, reason codes and override evidence. | UAT-01–11 decision record review |
| BR-10 Monitor and stop | LC-10, Portfolio Risk | Given a confirmed guardrail breach, when the risk owner pauses enrollment, then route new cases through current policy and maintain the existing cohort for observation. | UAT-15 pause and report, proposed integration check |

The 11 observations in `uat_boundary_cases.csv` come from issued loans in 2016 and rejected applications in 2018. Use the recorded DTI to exercise routing and the two expected policy-arm columns to check the answer. Issued records show funded amounts and rejected records show requested amounts. The file supports boundary replay. Historical underwriting outcomes do not establish present eligibility. Cases 12–15 are requirements for live-system testing whose integration data and system are pending.

## Accountability and monitoring

| Activity | Responsible | Accountable | Consulted | Informed |
| --- | --- | --- | --- | --- |
| Eligibility and pilot decision | Credit Policy | Head of Personal Loans | Risk, Compliance | Underwriting, Funding |
| Decision service and audit trail | Engineering | Origination Product | Credit Policy, Compliance | Operations |
| Manual review and override handling | Underwriting | Credit Operations | Risk, Compliance | Origination Product |
| Disbursement controls | Funding Operations | Credit Operations | Engineering, Underwriting | Portfolio Risk |
| Cohort analysis and pause | Portfolio Risk | Head of Credit Risk | Compliance, Credit Policy | Credit Operations |

Release review requires agreement on the unit of random assignment, comparison plan, charge-off event dates, costs, guardrails and escalation owner. Estimate power for the outcome per assigned applicant after measuring the expected conversion. The historical funded-loan calculation supplies a feasibility reference.
