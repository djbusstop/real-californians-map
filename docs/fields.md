# Survey fields

The fields a subpopulation definition can use, as loaded by `data-pipeline/config/pums_fields.yaml`. Codes and meanings come from the Census Bureau's [2019–2023 PUMS data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2019-2023.txt), which has the full wording. Long code lists are in the [PUMS code lists](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/code_lists/ACSPUMS2019_2023CodeLists.xlsx).

- Dollar fields are in 2023 dollars.
- A field is blank for people the question does not apply to, such as commuting for people without a job. A blank matches no condition and earns no points.
- Household fields are blank for people in group quarters (dormitories, prisons, nursing homes, shelters), except where the dictionary says otherwise.
- The operators are in the [API spec](subpopulation_api_spec.md#24-conditions-and-traits).

## Person fields

### Age, sex, race and origin

| Field | Meaning | Codes |
|---|---|---|
| `AGEP` | Age | Years, 0–99 |
| `SEX` | Sex | 1 male, 2 female |
| `RAC1P` | Race | 1 white, 2 Black, 3 American Indian, 4 Alaska Native, 5 American Indian or Alaska Native tribe or not specified, 6 Asian, 7 Native Hawaiian or Pacific Islander, 8 some other race, 9 two or more |
| `RACAIAN`, `RACASN`, `RACBLK`, `RACSOR`, `RACWHT` | American Indian or Alaska Native; Asian; Black; some other race; white; alone or in combination | 0 no, 1 yes |
| `HISP` | Hispanic origin | 1 not Hispanic, 2–24 specific origins |
| `ANC1P`, `ANC2P` | First and second ancestry | Code list |
| `NATIVITY` | Nativity | 1 native, 2 foreign born |
| `POBP` | Place of birth | Code list |
| `CIT` | Citizenship | 1 born in the US, 2 born in a US territory, 3 born abroad to US parents, 4 naturalized, 5 not a citizen |
| `YOEP` | Year of entry to the US | Year |
| `DECADE` | Decade of entry | 1 before 1950, 2 1950s, 3 1960s, 4 1970s, 5 1980s, 6 1990s, 7 2000s, 8 2010 or later |

### Marriage, family and household role

| Field | Meaning | Codes |
|---|---|---|
| `MAR` | Marital status | 1 married, 2 widowed, 3 divorced, 4 separated, 5 never married or under 15 |
| `MSP` | Married, spouse present or absent | 1 present, 2 absent, 3 widowed, 4 divorced, 5 separated, 6 never married |
| `MARHT` | Times married | 1, 2, 3 or more |
| `MARHYP` | Year last married | Year |
| `MARHD` | Divorced in the past 12 months | 1 yes, 2 no |
| `RELSHIPP` | Relationship to the householder | 20 householder, 21 opposite-sex spouse, 22 opposite-sex partner, 23 same-sex spouse, 24 same-sex partner, 25 biological child, 26 adopted child, 27 stepchild, 28 sibling, 29 parent, 30 grandchild, 31 parent-in-law, 32 child-in-law, 33 other relative, 34 roommate, 35 foster child, 36 other nonrelative, 37 institutional group quarters, 38 other group quarters |
| `FER` | Gave birth in the past 12 months | 1 yes, 2 no (women 15–50) |
| `PAOC` | Own children at home (women 16 and over) | 1 under 6 only, 2 6–17 only, 3 both, 4 none |
| `NOP` | Whether parents are native or foreign born (children living with parents) | 1–8 |
| `GCL` | Lives with grandchildren | 1 yes, 2 no |

### Education

| Field | Meaning | Codes |
|---|---|---|
| `SCHL` | Highest education | 1 none, 2–15 up to 12th grade without a diploma, 16 high school diploma, 17 GED, 18 less than a year of college, 19 a year or more of college, 20 associate's, 21 bachelor's, 22 master's, 23 professional, 24 doctorate |
| `SCH` | In school | 1 no, 2 public, 3 private or home school |
| `SCHG` | Grade attending | 1 preschool, 2 kindergarten, 3–14 grades 1–12, 15 undergraduate, 16 graduate or professional |
| `FOD1P` | Field of bachelor's degree | Code list |

### Language

| Field | Meaning | Codes |
|---|---|---|
| `LANX` | Speaks a language other than English at home | 1 yes, 2 no |
| `LANP` | Which language | 1200 Spanish, 1960 Vietnamese, 1970 Chinese, 2000 Mandarin, 2050 Cantonese, 2575 Korean, 2910 Filipino, 2920 Tagalog, others in the dictionary |
| `ENG` | Ability to speak English (people who speak another language at home) | 1 very well, 2 well, 3 not well, 4 not at all |

### Disability and health insurance

All use 1 yes, 2 no.

| Field | Meaning |
|---|---|
| `DIS` | Any disability |
| `DEAR` | Difficulty hearing |
| `DEYE` | Difficulty seeing |
| `DPHY` | Difficulty walking or climbing stairs |
| `DREM` | Difficulty concentrating, remembering or making decisions |
| `DDRS` | Difficulty dressing or bathing |
| `DOUT` | Difficulty doing errands alone |
| `HICOV` | Any health insurance |
| `HINS1` | Through an employer or union |
| `HINS2` | Bought directly |
| `HINS3` | Medicare |
| `HINS4` | Medicaid (Medi-Cal) |
| `HINS6` | Veterans Affairs |
| `PUBCOV` | Any public coverage |

### Military service

| Field | Meaning | Codes |
|---|---|---|
| `MIL` | Service | 1 active duty, 2 active duty in the past, 3 training only, 4 never |
| `VPS` | Period of service | 1–14 |

### Work and commuting

| Field | Meaning | Codes |
|---|---|---|
| `ESR` | Employment status | 1 at work, 2 has a job but not at work, 3 unemployed, 4 armed forces at work, 5 armed forces not at work, 6 not in the labor force |
| `COW` | Class of worker | 1 private company, 2 nonprofit, 3 local government, 4 state government, 5 federal government, 6 self-employed, not incorporated, 7 self-employed, incorporated, 8 unpaid in a family business, 9 unemployed and last worked 5 or more years ago or never |
| `OCCP` | Occupation | Use `occupation_soc_major`: 11 management, 13 business and finance, 15 computer and math, 17 engineering, 19 science, 21 community and social service, 23 legal, 25 education, 27 arts and media, 29 healthcare, 31 healthcare support, 33 protective service, 35 food service, 37 cleaning and grounds, 39 personal care, 41 sales, 43 office, 45 farming, 47 construction, 49 repair, 51 production, 53 transportation and moving, 55 military |
| `INDP` | Industry | Use `industry_naics`: 11 agriculture, 21 mining, oil and gas, 22 utilities, 23 construction, 31 manufacturing, 42 wholesale, 44 retail, 48 transportation and warehousing, 51 information, 52 finance and insurance, 53 real estate and rental, 54 professional services, 55 management of companies, 56 administrative, support and waste services, 61 education, 62 healthcare and social assistance, 71 arts and recreation, 72 hotels and restaurants, 81 other services, 92 public administration and armed forces |
| `WKHP` | Usual hours per week | 1–99 |
| `WKL` | When last worked | 1 past 12 months, 2 1–5 years ago, 3 over 5 years ago or never |
| `JWTRNS` | Travel to work | 1 car, truck or van, 2 bus, 3 subway, 4 commuter rail, 5 light rail, 6 ferry, 7 taxi, 8 motorcycle, 9 bicycle, 10 walked, 11 worked from home, 12 other |
| `JWMNP` | Travel time to work | Minutes, 1–200 |
| `MIG` | Lived in the same home a year ago | 1 yes, 2 no, outside the US, 3 no, elsewhere in the US |

### Income

Yearly dollars unless noted.

| Field | Meaning |
|---|---|
| `PINCP` | Total income |
| `PERNP` | Earnings (wages and self-employment) |
| `WAGP` | Wages and salary |
| `SEMP` | Self-employment |
| `INTP` | Interest, dividends and net rent |
| `RETP` | Retirement |
| `SSP` | Social Security |
| `SSIP` | Supplemental Security Income |
| `PAP` | Public assistance |
| `OIP` | All other, including alimony, child support, unemployment and VA payments |
| `POVPIP` | Income as a percentage of the poverty line: 0–500, 501 for more |

## Household fields

### Household

| Field | Meaning | Codes |
|---|---|---|
| `HHT` | Household type | 1 married couple; other family: 2 male householder, 3 female householder; not a family: 4 man alone, 5 man with others, 6 woman alone, 7 woman with others |
| `NP` | People in the household | Number |
| `HUPAC` | Children under 18 | 1 under 6 only, 2 6–17 only, 3 both, 4 none |
| `HUPAOC` | The householder's own children under 18 | Same codes |
| `PARTNER` | Unmarried partner | 0 none, 1 man with male partner, 2 man with female partner, 3 woman with female partner, 4 woman with male partner |
| `MULTG` | Multigenerational | 1 no, 2 yes |
| `R65` | People 65 and over | 0, 1, 2 or more |
| `HHL` | Household language | 1 English only, 2 Spanish, 3 other Indo-European, 4 Asian or Pacific Island, 5 other |
| `LNGI` | Someone 14 or over speaks only English or speaks it very well | 1 yes, 2 no |
| `HHLDRAGEP` | Householder's age | Years |
| `HHLDRRAC1P` | Householder's race | Same codes as `RAC1P` |
| `MV` | When the householder moved in | 1 past year, 2 13–23 months, 3 2–4 years, 4 5–9 years, 5 10–19 years, 6 20–29 years, 7 30 years or more |
| `VEH` | Vehicles | 0–5, 6 or more |

### Home

| Field | Meaning | Codes |
|---|---|---|
| `TEN` | Tenure | 1 owned with a mortgage, 2 owned free and clear, 3 rented, 4 occupied without rent |
| `BLD` | Building | 1 mobile home, 2 detached house, 3 attached house, 4 2 apartments, 5 3–4, 6 5–9, 7 10–19, 8 20–49, 9 50 or more, 10 boat, RV or van |
| `YRBLT` | Decade built | First year of the decade (1939 means 1939 or earlier); single years from 2020 |
| `ACR` | Lot size (houses and mobile homes) | 1 under 1 acre, 2 1–9.9 acres, 3 10 acres or more |
| `AGS` | Yearly farm sales (lots of an acre or more) | 1 none, 2 under $1,000, 3 $1,000–2,499, 4 $2,500–4,999, 5 $5,000–9,999, 6 $10,000 or more |
| `BDSP` | Bedrooms | Number |
| `HFL` | Heating fuel | 1 utility gas, 2 propane, 3 electricity, 4 fuel oil, 5 coal, 6 wood, 7 solar, 8 other, 9 none |
| `PLM` | Hot and cold running water and a bath or shower | 1 yes, 2 no |
| `TEL` | Telephone service | 1 yes, 2 no |
| `LAPTOP` | Laptop or desktop | 1 yes, 2 no |
| `SMARTPHONE` | Smartphone | 1 yes, 2 no |
| `BROADBND` | Cellular data plan (blank without paid internet access) | 1 yes, 2 no |

### Money

Yearly dollars unless noted.

| Field | Meaning |
|---|---|
| `HINCP` | Household income |
| `FINCP` | Family income |
| `VALP` | Property value |
| `RNTP` | Monthly rent |
| `GRPIP` | Gross rent as a percentage of household income (101 for more than 100) |
| `MRGP` | Monthly first mortgage payment |
| `SMOCP` | Monthly owner costs |
| `OCPIP` | Owner costs as a percentage of household income (101 for more than 100) |
| `FS` | Food stamps in the past year: 1 yes, 2 no |
| `WIF` | Family members who worked: 0–2, 3 or more |

## Calculated field

| Field | Meaning | Codes |
|---|---|---|
| `SAME_SEX` | The household includes a same-sex couple: anyone in it has `RELSHIPP` 23 or 24. It describes everyone in the household, including children | 1 yes, 0 no |

## Other loaded fields

`PUMA`, `SERIALNO`, `PWGTP` (person weight), `WGTP` (household weight), `ADJINC` and `ADJHSG` (inflation factors) are used by the pipeline.
