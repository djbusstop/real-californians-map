# Methodology

## What this is

This map is speculative cartography. It takes a cultural stereotype, writes it down as a set of census answers, and maps the people who fit. In the tradition of Rebecca Solnit's *Infinite City: A San Francisco Atlas* (2010), it uses geographic data to draw a social imaginary.

The definition of a subpopulation is the hypothesis. The map tests whether the stereotype has a demographic footprint, given what the census asks. Some do: the bilingual baddie follows the geography of Spanish-speaking California. Others mostly do not. In the 2020 Census, ten survey areas with 4% of the population held 17% of same-sex married couples, in places such as Palm Springs, central San Francisco and West Hollywood. The other 83% lived in every part of the state. Both outcomes are findings.

The definitions are subjective. Everything after them is a calculation that can be checked: who meets the definition, how many people they represent, and which census tracts they are estimated to live in.

## What the model is for

The Complex People Population Model estimates where people with **several characteristics at once** live. The Census Bureau's tract tables describe residents by one characteristic, or by a few together, but not by every combination (Nagle et al. 2014). For example, separate tables count renters aged 65 and over who live alone (B25011) and those with no vehicle (B25045), but none counts renters aged 65 and over who both live alone and have no vehicle.

The survey records hold all of these answers for the same household, but give its location only to the PUMA (Public Use Microdata Area). The model combines the two sources to estimate the combination for each tract, an approach established in spatial microsimulation (Williamson, Birkin & Rees 1998).

For a single characteristic that is already published by tract, the Census table is the better source.

## Overview

Steps 1 to 4 are the **Complex People Population Model**. Step 5 is the map.

1. A subpopulation is defined by survey answers: some that a person must give, and others that earn points.
2. The definition is applied to every California record in the American Community Survey (ACS) microdata.
3. Each member is counted by their survey weight, which gives the number of members in each survey area (PUMA).
4. The members' households are placed in census tracts so that each tract matches its published tables.
5. The tract counts are drawn as dots.

## Data sources

All data is from the U.S. Census Bureau.

| Source | Use |
|---|---|
| ACS Public Use Microdata Sample (PUMS), 5-year file, 2019–2023 | Individual survey records, used to decide who belongs to a subpopulation |
| ACS 5-year detailed tables, 2019–2023, by tract, with margins of error | What each tract is made up of |
| 2020 Census Demographic and Housing Characteristics File | Checking the placement. The model does not use it |
| 2020 tract-to-PUMA crosswalk | Which PUMA each tract is in |
| TIGER/Line tract boundaries (2024) and cartographic state boundary (2023) | Drawing the map |

**The survey records.** The file has 1,853,429 person records for California, about 5% of the population, and 786,832 housing records. Each person is joined to their household, so a definition can use both personal answers and household ones. The smallest area on a record is the PUMA (Public Use Microdata Area). PUMAs are drawn to hold at least 100,000 people. California has 281, with about 140,000 people on average. Estimates from the file describe the average over 2019–2023 and not a single year (U.S. Census Bureau 2020).

The fields a definition can use are listed in [docs/fields.md](docs/fields.md).

**Coded answers.** PUMS stores most answers as numbers. Their meaning is set by the Census Bureau's [data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2019-2023.txt) and [code lists](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/code_lists/ACSPUMS2019_2023CodeLists.xlsx). `data-pipeline/scripts/describe_subpopulations.py` prints each subpopulation condition beside its official label and fails on a code that does not exist. The occupation and industry groups are listed in `data-pipeline/config/code_groups.yaml`. `data-pipeline/tests/test_inputs.py` checks that they agree with the SOC and NAICS codes on all 1,100,441 California records with a job or industry code. 9,215 of those records are of unemployed people who last worked five or more years ago, or never, and they are in no group.

**Dollar amounts.** All dollar fields are converted to 2023 dollars with the factors supplied on each record, `ADJINC` for income and `ADJHSG` for housing costs and property value, as the [PUMS User Guide](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/2019_2023ACS_PUMS_User_Guide.pdf) (p. 17) requires. The published tract tables are in 2023 dollars too. As a check, the records give 2.63 million California households with incomes of $200,000 or more, against 2.61 million published (table B19001).

**Same-sex households.** `SAME_SEX` is the one field calculated by the pipeline. It is 1 for everyone in a household where someone is recorded as the householder's same-sex spouse or partner (`RELSHIPP` 23 or 24). It describes the household and not the person, so it is also 1 for children living there. The ACS has asked separately about same-sex and opposite-sex spouses and partners since 2019 ([Census Bureau guidance](https://www.census.gov/topics/families/same-sex-couples/guidance.html)).

## Subpopulation definitions

Each subpopulation is a record in `web/lib/library.json`:

- **Required conditions** (`required`) decide who is eligible. A person must meet all of them, and they earn no points. An entry can also be a list of conditions under `any`, and then meeting one of them is enough.
- **Optional traits** (`optional`) decide who fits. Each trait is about one survey field and has one or more answers, each worth a number of points (its `weight`).
- **The threshold** (`threshold`), written τ below, is the share of the available points a member must earn. The default is 0.5.
- **The proxy gap** (`proxy_gap`) says what the census cannot show about the subpopulation.

This is part of the definition of Bilingual baddies:

```json
"threshold": 0.6,
"required": [
  {"field": "SEX", "op": "eq", "value": 2},
  {"field": "AGEP", "op": "range", "value": [19, 29]}
],
"optional": [
  {"field": "OCCP", "answers": [
    {"op": "occupation_soc_major", "value": [39, 31, 41], "weight": 3},
    {"op": "occupation_soc_major", "value": [29, 31, 35, 39, 41, 23], "weight": 2}
  ]}
]
```

She must be a woman aged 19 to 29. A job in personal care, healthcare support or sales earns 3 points. A job in food service, health care or law earns 2. Any other job earns nothing.

An answer can equal a value, be one of several, fall in a range, be at least or at most a value, or belong to an occupation group (SOC) or industry sector (NAICS).

### The subpopulations

| Subpopulation | Required | Optional traits worth the most | τ |
|---|---|---|---|
| **Queer leftist** | Aged 18–40, at least a year of college, in or looking for work, worked in the past five years, with a computer and a mobile data plan at home | Living in a same-sex couple's household (6); no car (3.5); arts or social service job (3); in a shared nonfamily household (3); difficulty concentrating, remembering or deciding (3) | 0.49 |
| **Married gays** | A married householder and their same-sex spouse | None | – |
| **Bilingual baddies** | Women aged 19–29, divorced, separated or never married, who speak another language at home and live with others | Personal care, healthcare support or sales job (3); speaks English well (1.5); income of $20,000–65,000 (1.5) | 0.6 |
| **Crumbl cookie couple** | Aged 24–38, at least a year of college, half of a married couple who head the household, household income of $130,000 or more, works at least 35 hours a week, drives to work, rents or has a mortgage | Two or more cars (3); a house (2); has a mortgage (2) | 0.45 |
| **Divorced wine moms** | Divorced or separated women aged 38–65 who are the householder or the householder's unmarried partner | Other income such as alimony (3); household income of $100,000 or more (3); children at home, owning the home, a detached house (2 each) | 0.43 |
| **Absolutely evil dads** | Employed married men aged 50–70, with an income of $100,000 or more, who are the householder or the householder's husband | Four or more cars (3), or three (2); drives to work (2); married at least twice (2); five or more bedrooms (2); income of $200,000 or more (2); management, finance, engineering or law job (2) | 0.57 |
| **California hillbilly** | Aged 25 or over, no college, in a mobile home or detached house on an acre or more | Ten acres or more (3); three or more vehicles (2); income of $22,000 or less (2) | 0.42 |
| **Down and out homies** | Aged 25–55, disabled, on public health coverage, at or below the poverty line | Difficulty concentrating, remembering or deciding (5); last worked over five years ago or never (3); income of $10,000 or less (3); income at or below half the poverty line (3); living in noninstitutional group quarters (3) | 0.45 |
| **Disney adult** | Aged 25–45, divorced or never married, no one under 18 at home, and either renting alone for less than 30% of income or the householder's child or grandchild | Public sector job (4); office or administrative job (3); income of $45,000–100,000 (2) | 0.55 |

### Rules the definitions follow

- **Race and ethnicity** are not used, except in Queer leftist, where not being white earns 1 point and being Hispanic earns 0.5, out of 53.5.
- **Location** is not used. Where a subpopulation concentrates comes from the other answers.
- **Politics, religion, gender identity and taste** are not in the census. Each subpopulation's proxy gap says what stands in for them, if anything does.

## Scoring

### Who is a member

A person is **eligible** if they meet every entry in `required`. For each optional trait, they earn the weight of their best matching answer, or nothing. Their **fit** is the points earned as a share of the most the traits can give. An eligible person whose fit reaches τ is a member:

```
points(person, trait) = the highest weight among the answers that match, or 0
fit(person)           = Σ points(person, trait) / Σ highest weight in trait        over optional traits
member(person)        = 1   if eligible and fit(person) ≥ τ,   otherwise 0
```

For example, the Bilingual baddies traits can give 10 points in all, so τ = 0.6 asks for 6. Someone who speaks English well, has never married, was born in the US and lives with her parents earns 5 points and is not a member. With a sales job paying $32,000 she earns all 10.

If a subpopulation has no optional traits, everyone eligible is a member. Married gays works this way.

A fit score is not a probability: 0.6 means a person earns 60% of the points, not that they have a 60% chance of belonging. Thresholds cannot be compared between subpopulations, because some traits rule each other out. The best-fitting person eligible for Queer leftist earns 43 of 53.5 points.

### Sources for the rule

**Conditions, then a weighted score.** The UK government measures child poverty with a rule of this kind. A child is in "low income and material deprivation" if household income is below a set level and a deprivation score is 25 or more out of 100. The score adds up the weights of the things the family cannot afford and divides by the most it could be ([DWP 2024](https://www.gov.uk/government/statistics/households-below-average-income-for-financial-years-ending-1995-to-2023/households-below-average-income-series-quality-and-methodology-information-report-fye-2023)). Land suitability analysis combines yes/no constraints and weighted factors in the same way (Eastman 1999). Freeman (2005) first finds the neighborhoods that could gentrify and then tests which did.

**OR inside an entry, AND between entries.** Every mix of AND and OR can be written in this form, known in logic as conjunctive normal form (Franks 2023, section 2.1.1). Systematic reviews use it to set out which studies they search for: terms for one concept are joined with OR, and the concepts with AND (Lefebvre et al. 2025, section 4.4.2).

**Weights set by judgement.** Each subpopulation's author chooses its weights. Schreiner (2011) notes that accurate poverty scorecards are often built from expert judgement alone. Alkire & Foster (2011) leave the weights in their poverty measure to judgement. Decancq & Lugo (2009) survey the ways of setting weights and conclude that a researcher should state them openly and test whether the results depend on them.

**The threshold.** Cutoffs of this kind are a judgement. Freeman (2005) calls the one used there "admittedly arbitrary" and repeats the analysis with another.

These sources support the form of the rule. They do not show that a definition is true. A poverty scorecard can be checked against who is poor, and there is no such check for these subpopulations.

**Counting people who meet a rule** in a population placed in small areas is standard in spatial microsimulation (Beckman, Baggerly & McKay 1996; Williamson, Birkin & Rees 1998; Tanton & Edwards 2013).

### Totals by PUMA

Each member counts for the number of people their record represents (`PWGTP`):

```
members in PUMA p = Σ_(records in p)  member(record) × PWGTP(record)
```

This is how the Census Bureau says to estimate from PUMS ([Accuracy of the PUMS](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2019_2023AccuracyPUMS.pdf), "Estimation"). A person can belong to more than one subpopulation, so subpopulations should not be added together.

### How much the threshold and weights matter

Results that rest on judgement should survive other reasonable choices (Alkire et al. 2015, ch. 8). `data-pipeline/scripts/check_robustness.py` moves each threshold by 0.05. Separately, it multiplies the weight of every answer by a random number between 0.5 and 1.5, 200 times over, following Saisana, Saltelli & Tarantola (2005). "Same people" is the share of everyone in either version who is in both. "Moved" is the share of the subpopulation that ends up in a different PUMA. For the weights, the median is shown.

| | Size, threshold 0.05 lower / higher | Weights: same people | Weights: moved |
|---|---|---|---|
| Queer leftist | 246% / 35% | 60% | 9% |
| Crumbl cookie couple | 103% / 92% | 96% | 2% |
| Divorced wine moms | 126% / 71% | 85% | 3% |
| Absolutely evil dads | 100% / 61% | 73% | 5% |
| Bilingual baddies | 123% / 87% | 86% | 3% |
| California hillbilly | 136% / 61% | 83% | 4% |
| Down and out homies | 123% / 75% | 88% | 4% |

Where a subpopulation lives is much steadier than who is in it. The size of Queer leftist depends most on the threshold: a move of 0.05 more than doubles it or cuts it by about two thirds.

### Summary figures

The scoring service returns these with each subpopulation: the number of members and of eligible people, the sum of eligible people's fit scores, the average fit of members, the number of PUMAs with any members, and how concentrated the members are among PUMAs (the Gini coefficient, Gini 1912). They are defined in the [API spec](docs/subpopulation_api_spec.md#33-summary-figures).

## Placing people in tracts

PUMS gives a household's PUMA and not its tract, to protect respondents. The tract is estimated with the penalized maximum entropy method of Nagle, Buttenfield, Leyk & Spielman (2014), which was designed for this survey and these tables.

### The idea

The Census Bureau publishes tables for every tract: how many people of each age, how many renters, how many households in each income bracket. For each tract, the method finds how much each surveyed household in the PUMA should count so that together they match those tables. A tract with many older owners ends up made mostly of older owner households.

Households are never split up. Someone's age, job, income and home stay together, so a subpopulation is placed by its combination of traits.

This is done once, for all households and all tracts. A subpopulation is then placed by adding up the households its members live in.

### The method

For one tract, let `d_i` be the survey weight of household *i* scaled to the tract's share of the PUMA's population, `a_ik` the number of people (or 1, for household counts) that household adds to published count *k*, `y_k` that count, and `σ_k` its standard error. The weights `w_i` minimize Nagle et al. (2014), equation 3:

```
(n/N) · Σ_i [ w_i · log(w_i / d_i) − w_i ]  +  Σ_k e_k² / (2σ_k²),     e_k = Σ_i a_ik · w_i − y_k
```

where *n* is the number of surveyed households in the PUMA and *N* the number they represent. The first term keeps the weights close to the survey. The second pulls them toward the published counts, more strongly where a count is more certain. Standard errors come from the published margins of error (`σ = MOE / 1.645`). For a sum of cells the variances are added, the approximation in U.S. Census Bureau (2020), ch. 8.

Person counts are added up within each household, as in Tuccillo & Gaboardi (2022), so that one set of household weights satisfies person and household tables together. People carry their own survey weight (`PWGTP`), which differs slightly from their household's (`WGTP`).

Each household's weights are then divided by their sum over the PUMA's tracts, giving the share of the household in each tract:

```
share(i, t) = w_i(t) / Σ_t' w_i(t')
tract count(t) = Σ_i share(i, t) · Σ_{members j in i} PWGTP_j
```

This step is specific to this project. It keeps every PUMA total equal to the survey's own estimate. The code is `data-pipeline/allocation.py`.

### Which tables

`data-pipeline/config/tract_tables.yaml` lists 90 counts from 23 tables: age by sex, group quarters, race and ethnicity, country of birth, language, marital status, education, school enrollment, employment, occupation, commuting, poverty, disability, veterans, household type, children, income, food stamps, tenure, building type, year built, heating fuel and vehicles. The same tables serve every subpopulation.

A table that cannot be downloaded, is zero in every tract, or lacks a count or margin of error for any tract stops the service from starting.

### Checks

**The two descriptions of each count agree.** Each count is described once by table cells and once by survey answers. Added up over the state, all 90 agree within 1.6%. `tests/test_tract_tables.py` fails if any differs by more than 3%.

**The solver is right.** `tests/test_allocation.py` compares it with raking (Deming & Stephan 1940), which the method reduces to when counts have no error, and with a general-purpose optimizer given the formula above.

**The result fits the published counts.** 96.5% of tract counts are within their published 90% margin of error. Tuccillo & Gaboardi (2023) report at least 90% in every block group of Leon County, Florida, with the same method, and `tests/check_placement.py` fails below 90%. The weakest are group quarters (68%) and year built (71–81%).

**The result agrees with the 2020 Census.** `tests/check_placement.py` compares combinations of traits that the model has to work out for itself. The table shows the share of people or households placed in the wrong tract of their PUMA, which is half the sum of the differences between the two distributions, the calculation behind the index of dissimilarity (Duncan & Duncan 1955). "By population" spreads them in proportion to each tract's population.

| | By population | Model |
|---|---|---|
| Owners under 35 | 15.2% | 12.1% |
| Renters 65 and over | 25.0% | 12.5% |
| Black renters | 28.7% | 15.3% |
| Renters, 5 or more people | 18.4% | 10.6% |
| Married with children | 9.6% | 6.8% |
| Unmarried couples with children | 15.8% | 13.9% |
| Women 65+ living alone | 23.1% | 13.4% |
| Same-sex couples | 19.8% | 18.0% |

The Census Bureau adds random noise to small 2020 counts to protect privacy and advises against using them one at a time (U.S. Census Bureau 2024, p. 2), so no method would score 0%. The survey covers 2019–2023 and the Census one day in 2020. The choice of tables was informed by these same comparisons, so they are not a fully independent test.

## The map

One dot stands for about 10 members (`DOTS_PER_UNIT` in `web/components/MapView.tsx`). Each tract gets its count divided by 10, rounded, at random points inside its boundary. Tract boundaries are clipped to the state's land area with the Census Bureau's 1:500,000 boundary file, so shorelines are approximate.

The scale is the same for every subpopulation, so a smaller subpopulation has fewer dots. Dots from all subpopulations are drawn in random order, so that no subpopulation is always on top.

## Limitations

**The definitions are subjective.** They describe the demographic correlates of a stereotype. Two subpopulations with similar correlates will have similar maps even if their cultures differ.

**Same-sex couples are only partly visible.** The survey identifies couples that include the householder. It does not ask about sexual orientation, so single people cannot be identified.

**Small subpopulations rest on few surveyed people.** Down and out homies has 6,960 surveyed members, about 25 per PUMA. Measured with the 80 replicate weights supplied with PUMS, the typical PUMA total has a standard error of about 40% of its value for Queer leftist and California hillbilly, 30% for Married gays and Down and out homies, 20% for Absolutely evil dads, and 15–17% for the other three. Statewide totals have standard errors of 0.7–1.9%.

**Placement within a PUMA is an estimate.** The checks above suggest that roughly 7–18% of a group is placed in the wrong tract. Households that look the same in the 90 published counts are placed the same way, so anything else that separates them, such as belonging to a community, is missed. Same-sex couples are the clearest case.

**People in group quarters are placed least well.** Dormitories, prisons and shelters stand in a few tracts, and the model knows only their total population. Tuccillo & Gaboardi (2023) report the same.

**Rounding hides small counts.** A tract with fewer than five members shows no dot. That is where up to 6% of each subpopulation live. Other tracts round up, so the map as a whole shows at most 3% too few of any subpopulation.

**The map does not show margins of error**, for a subpopulation's size or for its placement.

## Reproducing the results

| File | What it does |
|---|---|
| `web/lib/library.json` | Every condition, answer, weight and threshold |
| `data-pipeline/data_prep.py` | Downloads the survey and joins people to households |
| `data-pipeline/scoring.py`, `config/code_groups.yaml` | Decide who belongs to a subpopulation |
| `data-pipeline/config/tract_tables.yaml`, `tract_tables.py`, `allocation.py` | Place households in tracts |
| `web/components/MapView.tsx` | Draws the map |

The steps are in [data-pipeline/README.md](data-pipeline/README.md). There is no randomness in the calculation. Only the position of each dot inside its tract is random.

## References

- Alkire, S., & Foster, J. (2011). Counting and multidimensional poverty measurement. *Journal of Public Economics*, 95(7–8), 476–487. https://doi.org/10.1016/j.jpubeco.2010.11.006
- Alkire, S., Foster, J., Seth, S., Santos, M. E., Roche, J. M., & Ballon, P. (2015). *Multidimensional Poverty Measurement and Analysis*. Oxford University Press. Ch. 8: https://ophi.org.uk/sites/default/files/2024-03/OPHIWP089_Ch8.pdf
- Beckman, R. J., Baggerly, K. A., & McKay, M. D. (1996). Creating synthetic baseline populations. *Transportation Research Part A*, 30(6), 415–429.
- Decancq, K., & Lugo, M. A. (2009). *Setting weights in multidimensional indices of well-being and deprivation* (OPHI Working Paper 18). University of Oxford. https://www.ophi.org.uk/sites/default/files/OPHI-wp18.pdf
- Deming, W. E., & Stephan, F. F. (1940). On a least squares adjustment of a sampled frequency table when the expected marginal totals are known. *Annals of Mathematical Statistics*, 11(4), 427–444.
- Department for Work and Pensions. (2024). *Households below average income series: quality and methodology information report FYE 2023*. https://www.gov.uk/government/statistics/households-below-average-income-for-financial-years-ending-1995-to-2023/households-below-average-income-series-quality-and-methodology-information-report-fye-2023
- Duncan, O. D., & Duncan, B. (1955). A methodological analysis of segregation indexes. *American Sociological Review*, 20(2), 210–217. https://doi.org/10.2307/2088328
- Eastman, J. R. (1999). Multi-criteria evaluation and GIS. In P. A. Longley, M. F. Goodchild, D. J. Maguire, & D. W. Rhind (Eds.), *Geographical Information Systems* (2nd ed., pp. 493–502). Wiley. https://www.geos.ed.ac.uk/~gisteac/gis_book_abridged/files/ch35.pdf
- Franks, C. (2023). Propositional logic. In E. N. Zalta & U. Nodelman (Eds.), *The Stanford Encyclopedia of Philosophy*. https://plato.stanford.edu/entries/logic-propositional/
- Freeman, L. (2005). Displacement or succession? Residential mobility in gentrifying neighborhoods. *Urban Affairs Review*, 40(4), 463–491. https://doi.org/10.1177/1078087404273341
- Gini, C. (1912). *Variabilità e mutabilità*. Bologna: C. Cuppini.
- Lefebvre, C., Glanville, J., Briscoe, S., Featherstone, R., Littlewood, A., Metzendorf, M.-I., Noel-Storr, A., Paynter, R., Rader, T., Thomas, J., & Wieland, L. S. (2025). Searching for and selecting studies. In J. P. T. Higgins et al. (Eds.), *Cochrane Handbook for Systematic Reviews of Interventions* (version 6.5.1, ch. 4). Cochrane. https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04
- Nagle, N. N., Buttenfield, B. P., Leyk, S., & Spielman, S. (2014). Dasymetric modeling and uncertainty. *Annals of the Association of American Geographers*, 104(1), 80–95. https://pmc.ncbi.nlm.nih.gov/articles/PMC4109831/
- Saisana, M., Saltelli, A., & Tarantola, S. (2005). Uncertainty and sensitivity analysis techniques as tools for the quality assessment of composite indicators. *Journal of the Royal Statistical Society: Series A*, 168(2), 307–323. https://doi.org/10.1111/j.1467-985X.2005.00350.x
- Schreiner, M. (2011). *A simple poverty scorecard for Timor-Leste*. Microfinance Risk Management. https://www.findevgateway.org/sites/default/files/publications/files/mfg-en-paper-a-simple-poverty-scorecard-for-timor-leste-sep-2011.pdf
- Solnit, R. (2010). *Infinite City: A San Francisco Atlas*. University of California Press.
- Tanton, R., & Edwards, K. L. (Eds.). (2013). *Spatial Microsimulation: A Reference Guide for Users*. Springer.
- Tuccillo, J. V., & Gaboardi, J. D. (2022). Likeness: a toolkit for connecting the social fabric of place to human dynamics. *Proceedings of the 21st Python in Science Conference*. https://proceedings.scipy.org/articles/majora-212e5952-014
- Tuccillo, J. V., & Gaboardi, J. D. (2023). Spatial microsimulation and activity allocation in Python: An update on the Likeness toolkit. *Proceedings of the 22nd Python in Science Conference*. https://proceedings.scipy.org/articles/gerudo-f2bc6f59-00c
- U.S. Census Bureau. (2020). *Understanding and Using American Community Survey Data: What All Data Users Need to Know*. Handbook for users. https://www.census.gov/content/dam/Census/library/publications/2020/acs/acs_general_handbook_2020.pdf
- U.S. Census Bureau. (2024). *Disclosure Avoidance for the Demographic and Housing Characteristics File (DHC) and Guidance for Data Users*. 2020 Census Briefs, C2020BR-08. https://www2.census.gov/library/publications/decennial/2020/census-briefs/c2020br-08.pdf
- Williamson, P., Birkin, M., & Rees, P. H. (1998). The estimation of population microdata by using data from small area statistics and samples of anonymised records. *Environment and Planning A*, 30(5), 785–816.
