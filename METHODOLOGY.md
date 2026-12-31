# Where Real Californians Live — Methodology

## Project framing

*Where Real Californians Live* is a work of speculative cartography rather than spatial demography. It does not claim to objectively measure how cultural groups are distributed across the state. It asks a different question: when a cultural archetype is operationalized as a vector of demographic, occupational, and household characteristics, does the resulting geography match the one that motivated the archetype in the first place?

The trait vector for each cohort is therefore the hypothesis, not the measurement. We are testing whether stereotypes, archetypes, and other intuitive cultural categories have demographic anchoring in census data. Some categories validate cleanly: the bilingual baddie (young, female, non-English at home, service or healthcare-support work, lives with family or roommates, lower-middle income) maps closely onto Spanish-language and Hispanic-population geography in California. Other categories anchor poorly. Married gays are heavily over-represented in a few historical enclaves such as Palm Springs, central San Francisco and West Hollywood: in the 2020 Census, ten PUMAs with 4% of the population held 17% of same-sex married couples. The other 83% live in every part of the state. Knowing the age, income, housing and work of everyone in a neighborhood places same-sex couples only slightly better than spreading them by population (see "Placing people in tracts"). This is not because the model is broken; it is because the category lives in cultural-historical specificity that demographic predictors cannot reach.

Both outcomes are findings. A cohort that maps tightly tells us its archetype is demographically real, in the sense that the census measures it. A cohort that maps loosely tells us its archetype lives more in cultural performance, historical migration patterns, or other non-demographic anchorings. The map is the medium of the test, and the test sits in the third position between "stereotypes are obviously true" and "stereotypes are obviously made up." It says: here is whether your imagination of a cultural category has demographic anchoring, given the census's particular categories.

Methodological precedents for this orientation include Rebecca Solnit's *Infinite City: A San Francisco Atlas* (University of California Press, 2010) and the broader tradition of speculative or critical cartography, which treats geographic data as a substrate for rendering social imaginaries rather than for measuring objective truths. The statistical care taken in this project (placing whole survey households in tracts by a published method, and checking the result against independent Census counts) is what makes each observation within each test reliable. The tests themselves, however, are intentionally subjective: they operationalize cultural intuition into census categories and report what the data does with them. The "Sources of uncertainty" subsection of Limitations names the irreducibly subjective component of the project explicitly.

## Overview

This document describes the methodology behind *Where Real Californians Live*: data sources, scoring framework, geographic distribution procedure, visualization approach, and known limitations.

Each named cohort (a "subculture") is defined by the American Community Survey (ACS) answers a person must give to be eligible, further answers that earn points, and the share of those points needed to belong. The pipeline applies that definition to every person in the ACS Public Use Microdata Sample (PUMS), weights the members by their sampling weight, and places the members' households in census tracts so that each tract matches its published Census tables. The resulting tract-level member counts are rendered as dot density on an interactive map.

## Data sources

All data is from the U.S. Census Bureau, free and public.

**American Community Survey Public Use Microdata Sample (ACS PUMS), 2023 5-Year (covering 2019–2023).** The PUMS is an anonymized individual-record release of about 5% of California's population pooled across the five survey years (~1.85 million CA person records and ~790,000 housing-unit records). It carries detailed person-level attributes (age, sex, race, education, occupation, industry, income subtypes, commute mode, language, disability, marital status, military service, school enrollment, etc.) and household-level attributes (tenure, household type, units in structure, year built, lot size, heating fuel, agricultural sales, broadband subscription, vehicles available, etc.) that together support multi-dimensional cohort definitions. Each record carries a Public Use Microdata Area (PUMA) identifier as its lowest geographic resolution. PUMAs are statistical areas of approximately 100,000 people each; California has 281 in the 2020 vintage.

The 5-year file is preferred over the 1-year file at this scale because narrow trait vectors (e.g., gated on `SAME_SEX = 1` or `INDP = agriculture`) produce small per-PUMA cohorts whose direct estimates carry high sampling variance under a single year of data. With ~5× more records, the sampling variance drops by roughly the same factor. The trade-off is that 5-year estimates are an average over 2019–2023 rather than a 2023-only snapshot — appropriate for the structural questions this project asks, less so for tracking sharp recent inflections (e.g., post-COVID work-from-home shifts).

**Coded answers.** PUMS stores most answers as numbers whose meaning is set by the Census Bureau's [data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2019-2023.txt) and [code lists](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/code_lists/ACSPUMS2019_2023CodeLists.xlsx). `data-pipeline/scripts/describe_cohorts.py` prints each cohort condition beside its official label and fails on a code that does not exist. It cannot tell whether a valid code is the intended one, so the output has to be read. Occupation and industry groups use the ranges in `scoring.py`; on all 1,100,441 California records with a job or industry code they agree with the official SOC and NAICS codes published on the same records (`SOCP`, `NAICSP`).

**Dollar amounts.** The five-year file pools answers from 2019 to 2023 in the dollars of each year. `data_prep.py` multiplies every dollar field by the factor supplied with each record, `ADJINC` for income and `ADJHSG` for housing costs and property value, as the [PUMS User Guide](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/2019_2023ACS_PUMS_User_Guide.pdf) (p. 17) requires. Cohort conditions are therefore in 2023 dollars, the same as the published tract tables. Without the conversion, the records gave 2.15 million California households with incomes of $200,000 or more; with it they give 2.63 million, against 2.61 million published (table B19001).

**ACS 5-Year Aggregated Tables, 2023, tract level.** Pre-tabulated cross-tabs at the census tract level (~9,000 in California). The PUMS API does not expose tract identifiers (a Census Bureau disclosure rule), so we use the 5-Year Detailed Tables, with their margins of error, to learn how each tract is made up. `data-pipeline/tract_tables.yaml` lists the tables.

**2020 Census Demographic and Housing Characteristics File, tract level.** Used only to check the result, never by the model.

**TIGER/Line shapefiles** for census tract boundaries (CA, 2024 vintage), and the cartographic boundary state file for clipping tracts against California's land area to remove ocean, bay, and lake portions of polygons.

**Census Bureau crosswalk file** mapping 2020 census tracts to 2020 PUMAs. Used to determine which PUMA contains each tract.

The PUMS file is downloaded as bulk CSV from the Census FTP rather than via the Microdata API; the tract tables are queried via the Census Data API.

## Subculture model

Each subculture is a record in `web/lib/library.json` with four parts:

1. **Required conditions** (`required`) decide who is eligible. A person must meet all of them, and they earn no points.

2. **Optional traits** (`optional`) decide who fits. Each trait is a question about one survey field, with one or more answers. Each answer has a weight, which is the number of points it earns. If a person matches several answers, only the highest counts.

3. **A membership threshold** τ ∈ (0, 1] (`threshold`) is the share of the available points a person must earn to be a member. It is where the author decides how exclusive the cohort is. The default is 0.5.

4. **A proxy-gap note** (`proxy_gap`) records what the census cannot see, such as gender identity, politics, religion or taste.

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

A condition or answer can test whether a field equals a value, is one of several values, falls in a range, is at least or at most a value, or belongs to an occupation group (SOC) or industry sector (NAICS). A field can appear only once among the optional traits, so that its answers are alternatives and the points available are points a person could earn.

Elsewhere in this document, a cohort's **trait vector** means its required conditions and optional traits together.

### Cohorts in this implementation

Eight cohorts are configured at the time of writing.

- **Queer leftist** (`queer_leftist`). College-educated, urban, transit-using, creative-or-social-service occupation, often a student. Living in a same-sex couple's household earns the most points but is not required, so the cohort spans both partnered and single LGBTQ records plus lifestyle-aligned allies. τ = 0.49.
- **Married gays** (`married_gays`). Same-sex married couples: a householder and their spouse. Over-represented in a few enclaves (central San Francisco, West Hollywood, Palm Springs) that demographic predictors do not explain, though most live elsewhere.
- **Bilingual baddie** (`bilingual_baddie`). Young, female, non-English at home, mostly in service, sales or healthcare work, mid-low income. τ = 0.6, so that her work and income count and not only her age and language.
- **Crumbl cookie couple** (`crumbl_cookie_couple`). 24-38, married, household income of at least $130,000, full-time worker who drives to work, often a recent mover in a single-family home with two cars. Homeowners with a mortgage and renters are both eligible; owning earns points. τ = 0.45.
- **Divorced wine moms** (`divorced_wine_moms`). Divorced or separated women aged 38-65 who run their household. Points for other income such as alimony or child support, a household income of $100,000 or more, children at home, and a detached house they own. τ = 0.43.
- **Moneybags** (`moneybags`). Employed men aged 55-70 earning at least $150,000 and married for at least the second time. Points for earning over $200,000, three or more people at home, driving to work, and a job in management, finance or law. τ = 0.59.
- **California hillbilly** (`hill_people`). Adult, lives on 1+ acres, mobile home or detached single-family, off-grid heating fuel (wood, propane), low income, often disabled, settled. τ = 0.42. Concentrates in the Sierra foothills, North Coast, and northeastern California.
- **Crazy person on the bus** (`crazy_person`). 25-55, disabled, on public health coverage and below the poverty line (all required). Serious difficulty concentrating, remembering or deciding (`DREM`) earns the most points, followed by long detachment from work and living in group quarters. τ = 0.45. Concentrates in inner-city tracts (Tenderloin, Skid Row, downtown Oakland) and working-class non-major cities (Stockton, Fresno, Bakersfield).

## Modeling constraints

The cohorts follow these constraints.

**No race or ethnicity in definitions, with one exception.** Cohorts are defined by behavior, occupation, household structure, language, and circumstance. Race is in the survey but decides neither who is eligible nor how many points they earn, so any racial pattern on the map is a finding and not an assumption. The exception is Queer leftist, where not being white earns 1 point and being Hispanic earns 0.5, out of 53.5.

**No geographic gating.** Cohorts are not restricted to specific PUMAs, counties, or regions. Geographic concentration emerges from the demographic, occupational, and behavioral signals.

**No political affiliation as a variable.** Census data does not carry political affiliation. Where a cohort's typical character includes political dimensions, those dimensions are not directly measured; the proxy-gap note records this.

**Required conditions reserved for defining traits.** Most traits are optional and earn points. A condition is required only when nobody without it could belong.

## Scoring

Membership is decided in two steps: who is eligible, then who fits well enough. Members are then added up by PUMA.

The UK government measures poverty with the same kind of rule. A child counts as in "low income and material deprivation" if their household's income is below a set level and their deprivation score is 25 or more out of 100. The score adds up the weights of the things the family cannot afford and divides by the most it could be ([DWP 2024](https://www.gov.uk/government/statistics/households-below-average-income-for-financial-years-ending-1995-to-2023/households-below-average-income-series-quality-and-methodology-information-report-fye-2023)). Geographers choose suitable land the same way: yes/no constraints rule places out, and weighted factors rank the rest (Eastman 1999). In urban studies, Freeman (2005) first finds the neighborhoods that could gentrify and then tests which did, without weights.

These sources support the form of the rule, not our particular numbers. The UK weights come from how common each item is, and ours are chosen by the author of each cohort. Cutoffs are a judgement everywhere: Freeman calls the one used there "admittedly arbitrary" and repeats the analysis with another. Nobody can say who is truly a queer leftist, so we also report how much our choices matter (see "How much the cutoff and weights matter").

### Why weights chosen by judgement are reasonable

Points and a cutoff are widely used to pick out people within a larger group. Poverty scorecards ask a household about ten questions, give each answer points, and serve those on one side of a cutoff the program chooses. Schreiner (2011) notes that accurate scorecards are often built from expert judgement alone. Our definitions have the same form, and the author of a cohort is the expert on what they have in mind.

Alkire & Foster (2011) also leave the weights to judgement. Decancq & Lugo (2009) survey the ways of setting weights and conclude that, with no agreed theory, a researcher has to rely on common sense, state the weights openly, and test whether the results depend on them. We do both.

There is a limit to this support. A scorecard can be checked against who is really poor, and our cohorts have no such check. The sources show that weighting by judgement is a sound way to apply a definition. They do not show that a definition is true, or that our weights are better than others.

### Step 1: Who is eligible

Every required condition must hold. These conditions define the group and earn no points.

### Step 2: Who fits

For each optional trait, a person earns the weight of their best matching answer, or nothing if none matches. The fit score is the points they earn as a share of the most the traits can give. A member is an eligible person whose score reaches the cohort's threshold τ:

```
points(person, trait) = the highest weight among the answers that match, or 0
fit(person)           = Σ points(person, trait) / Σ highest weight in trait        over optional traits
member(person)        = 1   if eligible and fit(person) ≥ τ,   otherwise 0
```

For example, the Bilingual baddies traits can give 10 points in all, so τ = 0.6 asks for 6. Someone who speaks English well, has never married, was born in the US and lives with her parents earns 5 points and is not a member. With a sales job paying $32,000 she earns all 10.

Counting only the best answer matters. Queer leftist gives points for seven groups of jobs, but nobody has seven jobs. Adding up all seven weights would raise the points available by 10 that no one could earn, and make the threshold look more lenient than it is.

If a cohort has no optional traits, everyone eligible is a member. Married gays works this way.

A fit score is not a probability. A score of 0.6 means a person earns 60% of the points, not that they have a 60% chance of belonging. Traits can also work against each other, so the full score may be out of reach: the best-fitting person eligible for Queer leftist earns 43 of 53.5 points. Thresholds are therefore not comparable between cohorts.

Counting people who meet a rule in a population placed in small areas is standard practice in spatial microsimulation (Beckman, Baggerly & McKay 1996; Williamson, Birkin & Rees 1998; Tanton & Edwards 2013).

### Step 3: Adding up by PUMA

Each member indicator is weighted by the record's person weight (`PWGTP`, the integer count of real Californians the sampled record represents) and summed by PUMA:

```
y_p(s) = Σ_{records ∈ p}  member(record, s) × PWGTP(record)
```

Adding up weights is how the Census Bureau says to estimate from PUMS ([Accuracy of the PUMS](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2019_2023AccuracyPUMS.pdf), "Estimation"). The result is a well-defined population total: the weighted count of cohort members in PUMA p. Placing people in tracts leaves it unchanged.

### How much the cutoff and weights matter

Results that rest on judgement should survive other reasonable choices (Alkire et al. 2015, ch. 8). `data-pipeline/scripts/check_robustness.py` moves each cutoff by 0.05, and separately multiplies the weight of every answer by a random number between 0.5 and 1.5, 200 times over, following Saisana, Saltelli & Tarantola (2005). It compares each result with the published cohort. "Same people" is the share of everyone in either version who is in both. "Moved" is the share of the cohort that ends up in a different PUMA. For the weights, the median is shown.

| | Size, cutoff 0.05 lower / higher | Weights: same people | Weights: moved |
|---|---|---|---|
| Queer leftist | 246% / 35% | 60% | 9% |
| Crumbl cookie couple | 103% / 92% | 96% | 2% |
| Divorced wine moms | 126% / 71% | 85% | 3% |
| Moneybags | 100% / 72% | 84% | 6% |
| Bilingual baddies | 123% / 87% | 86% | 3% |
| California hillbilly | 136% / 61% | 83% | 4% |
| Crazy person on the bus | 123% / 75% | 88% | 4% |

Where a cohort lives is much steadier than who is in it. The number of queer leftists should not be read as an estimate of anything beyond this definition: a small move of the cutoff more than doubles it or cuts it by about two thirds.

### Other figures

The scoring service returns these with each cohort.

- **Weighted gate-pass count:** `Σ eligible × PWGTP`, the number of eligible people.
- **Weighted soft total:** `Σ fit × PWGTP`, the eligible people's fit scores added up.
- **Mean fit per member:** the average fit score of members. Close to τ means most only just belong.

### Interpretation

`y_p(s)` is a weighted population total under the threshold-based membership rule. It is interpretable as "the weighted count of California residents in PUMA p who, according to the cohort's traits and threshold, qualify as cohort members." Sums across cohorts can still exceed the state population because cohorts are not mutually exclusive; a single individual may qualify for multiple cohorts. But within a single cohort, `y_p(s)` is a count, not a fuzzy quantity.

## Placing people in tracts

PUMS says which PUMA a household lives in, not which tract, because the Census Bureau withholds the tract to protect respondents. We estimate it with the penalized maximum entropy method of Nagle, Buttenfield, Leyk & Spielman (2014), which was designed for this survey and these tables.

### The idea

The Census Bureau publishes tables for every tract: how many people of each age, how many renters, how many households in each income bracket. For each tract we ask how much each surveyed household in the PUMA should count so that, added together, the households match those tables. A tract with many older owners ends up made mostly of older owner households.

Households are never split up. Someone's age, job, income and home stay together, so a cohort defined by a combination of traits is placed by that combination and not by one trait at a time.

This is done once, for all households and all tracts. A cohort is then placed by adding up the households its members live in.

### The method

For one tract, let `d_i` be the survey weight of household *i* scaled to the tract's share of the PUMA's population, `a_ik` the number of people (or 1, for household counts) that household adds to published count *k*, `y_k` that count, and `σ_k` its standard error. The weights `w_i` minimize Nagle et al. (2014), equation 3:

```
(n/N) · Σ_i [ w_i · log(w_i / d_i) − w_i ]  +  Σ_k e_k² / (2σ_k²),     e_k = Σ_i a_ik · w_i − y_k
```

where *n* is the number of surveyed households in the PUMA and *N* the number they represent. The first term keeps the weights close to the survey. The second pulls them toward the published counts, more strongly where a count is more certain. Standard errors come from the margins of error published with every count (`σ = MOE / 1.645`); for a sum of cells the variances are added, the approximation in U.S. Census Bureau (2020), ch. 8.

Person counts are added up within each household, as in Tuccillo & Gaboardi (2022), so that one set of household weights satisfies person and household tables together. People carry their own survey weight (`PWGTP`), which differs slightly from their household's (`WGTP`).

The last step is ours. Each household's weights are divided by their sum over the PUMA's tracts, giving the share of the household in each tract:

```
share(i, t) = w_i(t) / Σ_t' w_i(t')
tract count(t) = Σ_i share(i, t) · Σ_{members j in i} PWGTP_j
```

Every PUMA total therefore stays equal to the survey's own estimate, and nobody is lost or added. The code is `data-pipeline/allocation.py`.

### Which tables

`data-pipeline/tract_tables.yaml` lists 90 counts from 23 tables: age by sex, group quarters, race and ethnicity, country of birth, language, marital status, education, school enrollment, employment, occupation, commuting, poverty, disability, veterans, household type, children, income, food stamps, tenure, building type, year built, heating fuel and vehicles. They cover the traits cohorts use, wherever the Census Bureau publishes them for tracts. The same tables serve every cohort.

The set was chosen by comparing versions against the 2020 Census counts described below, averaging the share of people placed in the wrong tract over the eight comparisons:

| Version | Wrong tract |
|---|---|
| 63 basic counts: age, race, language, marital status, education, commuting, income, tenure, household type, children, building type, food stamps, group quarters | 12.6% |
| Basic counts plus any one of the other topics listed above | 12.6–12.7% |
| All 90 counts (used) | 12.8% |
| Basic counts plus household size | 12.8% |

The other topics cost 0.2 points here. They are included because cohorts use them, and the 2020 Census does not ask about them, so this comparison cannot show what they add. It can test household size, and there the table did harm: renters in households of five or more went from 10.2% to 11.2% wrong. It is left out.

Matching the tables more tightly than their margins of error justify is also worse. With variances cut to a tenth, the average rose from 13.0% to 15.6% (measured with household size included).

### Checks

**The two descriptions of each count agree.** Each count is described once by table cells and once by survey answers. Added up over the state, all 90 agree within 1.6%. `tests/test_tract_tables.py` fails if any drifts past 3%, which would point to a wrong code, a wrong cell, or dollars from different years.

**The solver is right.** `tests/test_allocation.py` compares it with classic raking (Deming & Stephan 1940), which the method reduces to when counts have no error, and with a general-purpose optimizer given the formula above.

**The result fits the published counts.** 96.5% of tract counts are within their published 90% margin of error. For comparison, Tuccillo & Gaboardi (2023) report at least 90% in every block group of Leon County, Florida, with the same method, and `tests/check_placement.py` fails below 90%. The weakest are group quarters (68%) and year built (71–81%).

**The result agrees with an independent count.** The 2020 Census counted everyone, and none of its counts are used by the model. `tests/check_placement.py` compares combinations the model has to work out for itself. Share of people placed in the wrong tract within their PUMA:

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

Three cautions. The Census Bureau adds random noise to small 2020 counts to protect privacy and advises against using them one at a time (U.S. Census Bureau 2024, p. 2), so no method would score 0%. The survey covers 2019–2023 and the Census one day in 2020. And the same comparisons informed the choice of tables, so they are not wholly untouched evidence.

### Reading a cohort's geography

Cohorts relate to the census in different ways, and each can be a correct result. Some are common enough to follow the population. Some track particular traits sharply, such as language, occupation or housing. Some live in neighborhoods shaped by migration and history that current demographics do not explain.

These patterns are findings from the cohort library, not categories decided in advance, and they are not a closed set. For that reason the scoring service returns counts and summary figures without labeling a cohort's type. What the result means depends on what the cohort's author had in mind.

### Field derivation policy: the SAME_SEX exception

The PUMS field catalog (`data-pipeline/pums_fields.yaml`) is a strict enumeration of CSV columns the pipeline reads, with one documented exception: `SAME_SEX`, a binary person-level indicator derived in `data_prep.fetch_pums` from `RELSHIPP` codes 23 (same-sex spouse) and 24 (same-sex unmarried partner). The derived field is persisted to the parquet alongside the raw fields and is selectable by cohort definitions in the same way any other PUMS variable is.

**Methodological basis.** Projecting a household-level fact onto person records is standard ACS practice and is documented in the Census Bureau's *Understanding and Using American Community Survey Data: What All Data Users Need to Know* (2020). The official poverty rate is the canonical example: a household-level threshold reported as a person-level statistic. For the specific case of same-sex household composition on ACS, the Williams Institute at UCLA Law has been doing this kind of household-to-person projection for over a decade (Gates & Newport at Gallup/Williams is the canonical line); the framing is that the person is the unit of analysis and the household trait is the exposure.

**What the survey records.** Since 2019 the ACS has asked separately about same-sex and opposite-sex spouses and partners of the householder, which the Census Bureau did to fix known errors in counting same-sex couples ([guidance for data users](https://www.census.gov/topics/families/same-sex-couples/guidance.html)). It covers couples that include the householder only.

**Interpretation.** `SAME_SEX = 1` on a person record means "lives in a same-sex household," not "is in a same-sex relationship." For a child in such a household, `SAME_SEX = 1` is a statement about home environment, not identity. Cohort definitions that gate on `SAME_SEX` should be written with that distinction in mind, because the data supports the claim "this tract has high density of persons in same-sex households," which is what the map actually shows.

**Policy.** `SAME_SEX` is the project's *one* documented derivation exception. It exists because it propagates a household-level fact (the householder/partner relationship) onto person records, and the current cohort operators cannot express that join. If a future cohort definition reaches for a second household-level field as a person-level filter (e.g. `MULTG`, `LNGI`, `HUPAC`), the architecturally correct response is to build a generic `household_has` operator rather than add a second special-case derivation. The catalog should not accumulate ad-hoc derivations.

### Data-quality guards

The pipeline includes guards that surface data-quality issues at the source rather than letting them propagate silently into the cohort scores:

**Unusable tract tables.** A table that cannot be downloaded, is zero in every tract, or lacks a count or margin of error for any tract stops the service from starting. The Census Bureau withholds some detailed tables at tract level (for example `B16001`, detailed language, and `B11009`, same-sex partner households) and the API returns zeros for them.

**Missing-field detection.** When a condition or answer in `web/lib/library.json` references a PUMS field that is not present in the loaded DataFrame (e.g., a typo such as `AGEPP` for `AGEP`, or a variable that was removed from `PERSON_VARS`), the pipeline prints a one-time warning per field and continues as if nobody matched it. Without the guard, the cohort would silently lose that trait's contribution and the configurer would have no signal that anything was wrong.

## Visualization (dot density)

The map renders each tract score as randomly placed dots inside the tract polygon. The number of dots is `round(tract_score / DOTS_PER_UNIT)` where `DOTS_PER_UNIT` is a tunable constant (currently 10). Random points are generated by rejection sampling within each tract's bounding box, accepted if they lie inside the tract polygon (using a standard ray-casting point-in-polygon test from `@turf/boolean-point-in-polygon`).

**What one dot represents.** Under the threshold-based membership rule, the PUMA-level estimate `y_p(s)` is `Σ (member × PWGTP)` across PUMS records, the weighted count of cohort members in PUMA p. The tract-level estimate is the part of that count placed in each tract. Each unit of the resulting tract estimate therefore corresponds to approximately one cohort member. With `DOTS_PER_UNIT = 10`, a single dot represents on the order of 10 cohort members in that tract. The user-facing legend says so, and the dot count maps to a meaningful population quantity rather than a fuzzy-set cardinality. The constant is exposed in `web/components/MapView.tsx` and is the only place dot density needs to be edited.

Across all selected cohorts, the combined dot feature collection is randomly shuffled (Fisher–Yates) before being assigned to the rendering source. This prevents systematic paint-order bias between cohorts: when multiple cohorts are visualised simultaneously, no single cohort's dots are consistently drawn above another's.

The PUMA and tract polygons are pre-clipped against the California state cartographic boundary (the "land" version, which excludes major water bodies). Dots therefore only fall on land.

Multiple subcultures can be rendered simultaneously. Each subculture has its own color; dots from different subcultures stack as separate point features and blend visually.

Dot counts are proportional to the underlying tract-level score within a single fixed dots-per-unit ratio. Smaller cohorts therefore render genuinely fewer dots than larger cohorts; per-cohort dot counts are not normalized for visual comparability.

## Limitations

### Sources of uncertainty (overview)

The map carries uncertainty from three sources:

1. **The trait vector that defines each cohort.** This is irreducibly subjective. No statistical machinery can determine "what counts as a queer leftist" from data alone; the trait vector is an editorial operationalization of a cultural archetype. The per-cohort proxy-gap notes in `web/lib/library.json` document what the trait vector cannot capture.

2. **How many members each PUMA has.** This comes straight from the survey and is imprecise for small cohorts (see below).

3. **Placement within a PUMA.** Which of its tracts they live in is estimated, and the checks above suggest that roughly 7–18% of people in a group are placed in the wrong tract of their PUMA.

**Trait vectors are correlate-based, not direct measurements.** Cultural attributes are not directly observable in census data; the vectors describe demographic, occupational, and behavioral correlates. Two cohorts with overlapping correlate profiles will produce similar geographic distributions even if the underlying cultural attributes differ.

**Several attributes are absent from census data.** Gender identity, sexual orientation beyond same-sex household composition, religion, political affiliation, and consumption preferences are not collected by the ACS. Cohorts whose defining attributes fall into these categories rely on correlated proxies; the proxy-gap notes record this per cohort.

**The same-sex household indicator covers only a portion of LGBTQ Californians.** Roughly 20% of LGBTQ adults are in same-sex partnerships at any given time, so cohort definitions that depend on this indicator systematically under-represent single LGBTQ residents.

**Cohort membership is sensitive to the threshold τ.** Lowering it lets in people who fit less well and raising it keeps only the best fits. The effect is measured under "How much the cutoff and weights matter"; it is by far the largest for Queer leftist.

**Cohorts can overlap.** Because cohorts are not mutually exclusive (a single individual may be a queer leftist *and* a bilingual baddie), sums of member counts across cohorts can exceed the state population. Within a single cohort, the count is a well-defined population total; across cohorts, the sum is interpretable only as the total of overlapping cohort participations, not as a partition of the state.

**Placement assumes that similar households live in similar places.** Two households that look the same in the 90 published counts are placed the same way. Anything that separates them but is not in the tables, such as belonging to a community, is missed. Same-sex couples are the clearest case: the model places them only slightly better than population does. Combinations of traits absent from the tables are placed only as well as the traits they go with.

**Small cohorts rest on few surveyed households.** Moneybags has 2,817 surveyed members, about ten per PUMA. Their placement within a PUMA depends heavily on those few households, and so does the PUMA total itself. Measured with the 80 replicate weights PUMS supplies for the purpose, the typical PUMA total has a standard error of about 40% of its value for Moneybags, Queer leftist and California hillbilly, 30% for Married gays and Crazy person, and 15–17% for the other three. Statewide totals are far steadier (0.7–2.3%). Fractions of a person are spread over many tracts, and a tract with fewer than five members shows no dot. That is where 18% of Moneybags live, and up to 6% of the other cohorts. Other tracts round up, so the map as a whole shows 10% too few Moneybags and at most 3% too few of any other cohort.

**Group quarters are placed least well.** Tuccillo & Gaboardi (2023) report the same. Dormitories, prisons and shelters stand in a few tracts, and the model knows only their total population.

**Uncertainty is not shown.** PUMS is a sample of roughly 5% of the population, and both the size of a cohort in a PUMA and its division among tracts are estimates. Neither is reported with a margin of error. Nagle et al. (2014) describe how the second could be calculated.

**Cartographic clipping is at 1:500,000 scale.** Coastlines, bay edges, and small water bodies are simplified at this resolution; tract boundaries near these features are approximate.

## Reproducibility

The full pipeline — configuration, scoring code, distribution code, and visualization code — is open. The relevant files are:

- `web/lib/library.json` — every condition, answer, weight and threshold for every cohort.
- `data-pipeline/data_prep.py` — fetches PUMS and builds the survey file.
- `data-pipeline/scoring.py` — decides who belongs to a cohort.
- `data-pipeline/tract_tables.yaml`, `tract_tables.py`, `allocation.py` — place people in tracts.
- `web/components/MapView.tsx` — rendering.

Modifying a single condition in the configuration, re-running the pipeline (approximately one minute on cached data), and re-rendering produces an updated map. There is no hidden tuning; the methodology is fully expressed in the configuration and code.

There is no randomness in the calculation. Dots are placed at random points inside their tract each time the map loads.

## References

- Alkire, S., & Foster, J. (2011). Counting and multidimensional poverty measurement. *Journal of Public Economics*, 95(7–8), 476–487. https://doi.org/10.1016/j.jpubeco.2010.11.006
- Alkire, S., Foster, J., Seth, S., Santos, M. E., Roche, J. M., & Ballon, P. (2015). *Multidimensional Poverty Measurement and Analysis*. Oxford University Press. Ch. 8: https://ophi.org.uk/sites/default/files/2024-03/OPHIWP089_Ch8.pdf
- Beckman, R. J., Baggerly, K. A., & McKay, M. D. (1996). Creating synthetic baseline populations. *Transportation Research Part A*, 30(6), 415–429.
- Decancq, K., & Lugo, M. A. (2009). *Setting weights in multidimensional indices of well-being and deprivation* (OPHI Working Paper 18). University of Oxford. https://www.ophi.org.uk/sites/default/files/OPHI-wp18.pdf
- Deming, W. E., & Stephan, F. F. (1940). On a least squares adjustment of a sampled frequency table when the expected marginal totals are known. *Annals of Mathematical Statistics*, 11(4), 427–444.
- Department for Work and Pensions. (2024). *Households below average income series: quality and methodology information report FYE 2023*. https://www.gov.uk/government/statistics/households-below-average-income-for-financial-years-ending-1995-to-2023/households-below-average-income-series-quality-and-methodology-information-report-fye-2023
- Eastman, J. R. (1999). Multi-criteria evaluation and GIS. In P. A. Longley, M. F. Goodchild, D. J. Maguire, & D. W. Rhind (Eds.), *Geographical Information Systems* (2nd ed., pp. 493–502). Wiley. https://www.geos.ed.ac.uk/~gisteac/gis_book_abridged/files/ch35.pdf
- Freeman, L. (2005). Displacement or succession? Residential mobility in gentrifying neighborhoods. *Urban Affairs Review*, 40(4), 463–491. https://doi.org/10.1177/1078087404273341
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
