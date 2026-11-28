select year(issue_month) as year,
       min(fico) as min_fico, max(dti) filter (where application_type = 'Individual') as max_dti_individual,
       count(*) filter (where application_type = 'Individual' and dti >= 40) as individual_loans_dti_40_plus,
       count(*) as loans
from loans group by 1 order by 1;
