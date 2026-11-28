select (select count(*) from rejected where year(application_date) = 2018 and dti >= 40 and dti < 45) as applicants,
       (select count(*) from loans where year(issue_month) = 2018 and application_type = 'Individual'
                                      and dti >= 35 and dti < 40) as issued_35_40,
       (select count(*) from rejected where year(application_date) = 2018 and dti >= 35 and dti < 40) as rejected_35_40;
