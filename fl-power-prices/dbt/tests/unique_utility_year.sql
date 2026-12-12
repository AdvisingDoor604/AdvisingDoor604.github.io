-- One row per utility per year.
select year, utility_id, count(*) n from {{ ref('fct_utility_year') }} group by 1, 2 having count(*) > 1
