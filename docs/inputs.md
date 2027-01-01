# Inputs for defining a subpopulation

The survey fields in [fields.md](fields.md), arranged as questions about a person, in eight families.

- **★** marks the most common questions, chosen by judgement.
- **Answer** is the kind of answer: yes or no, a range of numbers, a list of choices, or a list long enough to search.
- **About** is who the answer describes: the person, or everyone in the home.
- **Asked of** is who has an answer. Everyone else is blank, and a blank matches nothing. Questions about the home leave out group quarters (dormitories, prisons, nursing homes, shelters) unless noted.
- **Counted by tract** is whether the answer is one of the published counts that place households in tracts ([METHODOLOGY.md](../METHODOLOGY.md#which-tables)). Other answers follow from the ones that are. Totals by PUMA come straight from the survey for every question.

## You

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Age | `AGEP` | Range, years | Person | Everyone | Yes, in bands |
| ★ Sex | `SEX` | List | Person | Everyone | Yes |
| Military service | `MIL`, `VPS` | List | Person | 17 and over | Veterans only |

## Background

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Race | `RAC1P`, `RACWHT`, `RACBLK`, `RACASN`, `RACAIAN`, `RACSOR` | List; alone, or alone or in combination | Person | Everyone | White, Black and Asian alone, not Hispanic |
| ★ Hispanic or Latino origin | `HISP` | List | Person | Everyone | Hispanic or not |
| Ancestry | `ANC1P`, `ANC2P` | Search | Person | Everyone; 18% gave none | No |
| Birthplace | `POBP`, `NATIVITY` | Search | Person | Everyone | Born abroad or not |
| Citizenship | `CIT` | List | Person | Everyone | Born abroad or not |
| When they came to the US | `YOEP`, `DECADE` | Range, years | Person | People born outside the 50 states | No |
| Parents born abroad | `NOP` | List | Person | Under 18, living with a parent | No |
| Language spoken at home | `LANP`, `LANX` | Search | Person | 5 and over | Only English; Spanish |
| How well they speak English | `ENG` | List | Person | 5 and over who speak another language | No |
| The home's main language | `HHL`, `LNGI` | List | Home | People in a home | No |

## Who you live with

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Marital status | `MAR`, `MSP` | List | Person | 15 and over | Yes |
| Marriage history | `MARHT`, `MARHYP`, `MARHD` | List or range; times married, year, divorced in the past year | Person | 15 and over who ever married | No |
| ★ Children | `HUPAC`, `HUPAOC`, `PAOC` | List, by age; any in the home, the householder's own, or a woman's own | Home; `PAOC` person | People in a home; `PAOC` women 16 and over | Any under 18 in the home |
| Partner | `PARTNER`, `SAME_SEX` | List | Home | People in a home | No |
| Kind of household | `HHT` | List | Home | People in a home | Yes |
| Role in the home | `RELSHIPP` | List | Person | Everyone | Group quarters only |
| People in the home | `NP` | Range | Home | Everyone; 1 in group quarters | Living alone only |
| Generations | `MULTG` | Yes or no | Home | People in a home | No |
| People 65 and over in the home | `R65` | List | Home | People in a home | No |
| Lives with grandchildren | `GCL` | Yes or no | Person | 30 and over | No |
| Gave birth in the past year | `FER` | Yes or no | Person | Women 15–50 | No |
| The householder's age or race | `HHLDRAGEP`, `HHLDRRAC1P` | Range or list | Home | People in a home | No |

## School and work

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Education | `SCHL` | List | Person | 3 and over | Yes, from 25 |
| In school | `SCH`, `SCHG` | List | Person | 3 and over | College and graduate school |
| Degree subject | `FOD1P` | Search | Person | People with a bachelor's degree | No |
| ★ Working or not | `ESR`, `WKL` | List | Person | 16 and over | Yes |
| ★ Job | `OCCP` | Search | Person | 16 and over who worked in the past 5 years | Eight broad kinds, people with a job |
| Industry | `INDP` | Search | Person | 16 and over who worked in the past 5 years | No |
| Kind of employer | `COW` | List | Person | 16 and over who worked in the past 5 years | No |
| Hours a week | `WKHP` | Range | Person | 16 and over who worked in the past year | No |
| Workers in the family | `WIF` | List | Home | People in family homes | No |

## Money

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Income | `HINCP`, `FINCP`, `PINCP`, `PERNP`, `POVPIP` | Range; household, family, personal, earnings, or relative to the poverty line | Home; `PINCP`, `PERNP` person; `POVPIP` family | Household: people in a home; personal: 15 and over; earnings: 16 and over; poverty: most people outside group quarters | Household income; poverty line up to twice |
| Gets money from | `WAGP`, `SEMP`, `INTP`, `RETP`, `SSP`, `SSIP`, `PAP`, `OIP` | List, with an optional range | Person | 15 and over | No |
| Food stamps | `FS` | Yes or no | Home | Everyone | Yes |

## Home

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ Own or rent | `TEN` | List | Home | People in a home | Own or rent; not whether there is a mortgage |
| ★ Type of home | `BLD` | List | Home | People in a home | Yes |
| Age of the building | `YRBLT` | Range, decades | Home | People in a home | Yes, in bands |
| Bedrooms | `BDSP` | Range | Home | People in a home | No |
| Housing cost | `RNTP`, `MRGP`, `SMOCP`, `GRPIP`, `OCPIP` | Range; monthly, or share of income | Home | Renters, or owners | No |
| Home value | `VALP` | Range | Home | Owners | No |
| Heating | `HFL` | List | Home | People in a home | Piped gas, propane, wood |
| Running water and a bath | `PLM` | Yes or no | Home | People in a home | No |
| Land and farming | `ACR`, `AGS` | List | Home | Houses and mobile homes; farm sales on an acre or more | No |
| Moved in | `MV`, `MIG` | List; the householder, or the person in the past year | Home; `MIG` person | People in a home; `MIG` everyone 1 and over | No |
| Phones and internet | `TEL`, `SMARTPHONE`, `LAPTOP`, `BROADBND` | List | Home | People in a home | No |

## Health

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| Disability | `DIS`, `DEAR`, `DEYE`, `DPHY`, `DREM`, `DDRS`, `DOUT` | List | Person | Everyone; some kinds from 5 or 15 | Any disability |
| Health insurance | `HICOV`, `HINS1`, `HINS2`, `HINS3`, `HINS4`, `HINS6`, `PUBCOV` | List | Person | Everyone | No |

## Getting around

| Input | Fields | Answer | About | Asked of | Counted by tract |
|---|---|---|---|---|---|
| ★ How they get to work | `JWTRNS` | List | Person | People at work in the past week | Car, transit, bike or foot, from home |
| Time to work | `JWMNP` | Range, minutes | Person | People at work who do not work from home | No |
| Vehicles | `VEH` | Range | Home | People in a home | Yes |

## Answers that are easy to misread

Shares are of Californians, from the 2019–2023 survey.

| Input | What to know |
|---|---|
| Children | 36% of adults live with someone under 18. For 38% of those, the child is not the householder's own or the adult is not the householder or their partner. `PAOC` covers women only. `HUPAOC` with `RELSHIPP` 20–24 selects householders and partners of either sex in homes with the householder's own children. |
| Partner | `SAME_SEX` describes everyone in the home. 23% of the people it marks are not in the couple. `RELSHIPP` 20, 23 and 24 select the couple. |
| People in the home | People in group quarters have `NP` 1. `HHT` 4 and 6 select people who live alone in a home. |
| Job, industry, kind of employer | These give the current or most recent job. 18% of people with a job recorded are not working now. `ESR` selects those who are. |
| Income | 41% of adults have a personal income under $25,000. A third of them live in a household with $100,000 or more. |
| Income relative to poverty | The poverty line counts [relatives who live together](https://www.census.gov/topics/income-poverty/poverty/guidance/poverty-measures.html), so an unmarried partner's income is left out. |
| Sexuality | The survey does not ask. Only same-sex couples who live together can be seen, and only if one of them is the householder. |

## Answers that span several fields

Several answers to one field go in one condition with `in`, such as rented or rent-free. Answers in different fields go in an `any` list ([API spec](subpopulation_api_spec.md#24-conditions-and-traits)). The inputs that need it are race alone or in combination, ancestry, gets money from, housing cost, phones and internet, disability, and health insurance.
