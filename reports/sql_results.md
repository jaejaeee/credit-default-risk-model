# SQL exploratory analysis

## overall_default_rate

|   customers |   defaults |   default_rate_pct |
|------------:|-----------:|-------------------:|
|       30000 |       6636 |              22.12 |

## default_by_credit_limit_band

| limit_band     |   customers |   default_rate_pct |
|:---------------|------------:|-------------------:|
| 1. < 50k       |        4311 |              36.07 |
| 2. 50k - 150k  |       10979 |              25.2  |
| 3. 150k - 300k |        9593 |              16.82 |
| 4. 300k +      |        5117 |              13.68 |

## default_by_latest_repayment_status

|   months_late_sep_capped |   customers |   default_rate_pct |
|-------------------------:|------------:|-------------------:|
|                       -2 |        2759 |              13.23 |
|                       -1 |        5686 |              16.78 |
|                        0 |       14737 |              12.81 |
|                        1 |        3688 |              33.95 |
|                        2 |        2667 |              69.14 |
|                        3 |         322 |              75.78 |
|                        4 |         141 |              63.12 |

## default_by_education

| education_level   |   customers |   default_rate_pct |
|:------------------|------------:|-------------------:|
| High school       |        4917 |              25.16 |
| University        |       14030 |              23.73 |
| Graduate school   |       10585 |              19.23 |
| Others            |         468 |               7.05 |

## default_by_age_band

| age_band   |   customers |   default_rate_pct |
|:-----------|------------:|-------------------:|
| 1. 21-29   |        9618 |              22.84 |
| 2. 30-39   |       11238 |              20.25 |
| 3. 40-49   |        6464 |              22.97 |
| 4. 50+     |        2680 |              25.3  |

## utilisation_vs_default

| utilisation_band   |   customers |   default_rate_pct |
|:-------------------|------------:|-------------------:|
| 1. < 30%           |       14792 |              18.31 |
| 2. 30% - 70%       |        5686 |              24.01 |
| 3. 70% - 100%      |        7399 |              26.02 |
| 4. over limit      |        2123 |              30.05 |
