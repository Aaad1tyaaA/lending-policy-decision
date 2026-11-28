select count(*) filter (where status_clean = 'Fully Paid')                     as fully_paid,
       count(*) filter (where status_clean = 'Charged Off')                    as charged_off,
       avg(funded_amnt)                                                        as avg_loan,
       avg(int_rate)                                                           as avg_int_rate,
       avg(total_pymnt - funded_amnt) filter (where status_clean = 'Fully Paid') as gain_good,
       avg(total_pymnt - collection_recovery_fee - funded_amnt)
           filter (where status_clean = 'Charged Off')                         as loss_bad,
       avg(funded_amnt - total_rec_prncp) filter (where status_clean = 'Charged Off') as ead,
       avg(recoveries - collection_recovery_fee) filter (where status_clean = 'Charged Off') as net_recovery
from loans
where application_type = 'Individual' and term_months = 36 and year(issue_month) = 2015
  and dti >= 35 and dti < 40 and status_clean in ('Fully Paid', 'Charged Off');
