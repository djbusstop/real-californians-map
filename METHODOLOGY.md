# Where Real Californians Live — Methodology

## Project framing

*Where Real Californians Live* is a work of speculative cartography rather than spatial demography. It does not claim to objectively measure how cultural groups are distributed across the state. It asks a different question: when a cultural archetype is operationalized as a vector of demographic, occupational, and household characteristics, does the resulting geography match the one that motivated the archetype in the first place?

The trait vector for each cohort is therefore the hypothesis, not the measurement. We are testing whether stereotypes, archetypes, and other intuitive cultural categories have demographic anchoring in census data. Some categories validate cleanly: the bilingual baddie (young, female, non-English at home, service or healthcare-support work, lives with family or roommates, lower-middle income) maps closely onto Spanish-language and Hispanic-population geography in California. Other categories anchor poorly. Married gays exist in a handful of historical enclaves (the Castro, West Hollywood, Palm Springs) rather than as a smooth demographic gradient. Knowing the age, income, housing and work of everyone in a neighborhood places same-sex couples only slightly better than spreading them by population (see "Placing people in tracts"). This is not because the model is broken; it is because the category lives in cultural-historical specificity that demographic predictors cannot reach.

Both outcomes are findings. A cohort that maps tightly tells us its archetype is demographically real, in the sense that the census measures it. A cohort that maps loosely tells us its archetype lives more in cultural performance, historical migration patterns, or other non-demographic anchorings. The map is the medium of the test, and the test sits in the third position between "stereotypes are obviously true" and "stereotypes are obviously made up." It says: here is whether your imagination of a cultural category has demographic anchoring, given the census's particular categories.

Methodological precedents for this orientation include Rebecca Solnit's *Infinite City: A San Francisco Atlas* (University of California Press, 2010) and the broader tradition of speculative or critical cartography, which treats geographic data as a substrate for rendering social imaginaries rather than for measuring objective truths. The statistical care taken in this project (placing whole survey households in tracts by a published method, and checking the result against independent Census counts) is what makes each observation within each test reliable. The tests themselves, however, are intentionally subjective: they operationalize cultural intuition into census categories and report what the data does with them. The "Sources of uncertainty" subsection of Limitations names the irreducibly subjective component of the project explicitly.

## Overview

This document describes the methodology behind *Where Real Californians Live*: data sources, scoring framework, geographic distribution procedure, visualization approach, and known limitations.

Each named cohort (a "subculture") is operationalized as a weighted vector of conditions over American Community Survey (ACS) variables paired with a per-cohort membership threshold τ. The pipeline scores ACS Public Use Microdata Sample (PUMS) records against each vector, applies the threshold to derive a binary cohort membership indicator per record, weights records by their sampling weight, and places the members' households in census tracts so that each tract matches its published Census tables. The resulting tract-level member counts are rendered as dot density on an interactive map.

## Data sources

All data is from the U.S. Census Bureau, free and public.

**American Community Survey Public Use Microdata Sample (ACS PUMS), 2023 5-Year (covering 2019–2023).** The PUMS is an anonymized individual-record release of about 5% of California's population pooled across the five survey years (~2 million CA person records and ~830k housing-unit records). It carries detailed person-level attributes (age, sex, race, education, occupation, industry, income subtypes, commute mode, language, disability, marital status, military service, school enrollment, etc.) and household-level attributes (tenure, household type, units in structure, year built, lot size, heating fuel, agricultural sales, broadband subscription, vehicles available, etc.) that together support multi-dimensional cohort definitions. Each record carries a Public Use Microdata Area (PUMA) identifier as its lowest geographic resolution. PUMAs are statistical areas of approximately 100,000 people each; California has 281 in the 2020 vintage.

The 5-year file is preferred over the 1-year file at this scale because narrow trait vectors (e.g., gated on `SAME_SEX = 1` or `INDP = agriculture`) produce small per-PUMA cohorts whose direct estimates carry high sampling variance under a single year of data. With ~5× more records, the sampling variance drops by roughly the same factor. The trade-off is that 5-year estimates are an average over 2019–2023 rather than a 2023-only snapshot — appropriate for the structural questions this project asks, less so for tracking sharp recent inflections (e.g., post-COVID work-from-home shifts).

**Coded answers.** PUMS stores most answers as numbers whose meaning is set by the Census Bureau's [data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2019-2023.txt) and [code lists](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/code_lists/ACSPUMS2019_2023CodeLists.xlsx). `data-pipeline/scripts/describe_cohorts.py` prints each cohort condition beside its official label and fails on a code that does not exist. It cannot tell whether a valid code is the intended one, so the output has to be read. Occupation and industry groups use the ranges in `scoring.py`; on all 1,100,441 California records with a job or industry code they agree with the official SOC and NAICS codes published on the same records (`SOCP`, `NAICSP`).

**Dollar amounts.** The five-year file pools answers from 2019 to 2023 in the dollars of each year. `data_prep.py` multiplies every dollar field by the factor supplied with each record, `ADJINC` for income and `ADJHSG` for housing costs and property value, as the [PUMS User Guide](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/2019_2023ACS_PUMS_User_Guide.pdf) (p. 17) requires. Cohort conditions are therefore in 2023 dollars, the same as the published tract tables. Without the conversion, the records gave 2.15 million California households with incomes of $200,000 or more; with it they give 2.63 million, against 2.61 million published (table B19001).

**ACS 5-Year Aggregated Tables, 2023, tract level.** Pre-tabulated cross-tabs at the census tract level (~9,000 in California). The PUMS API does not expose tract identifiers (a Census Bureau disclosure rule), so we use the 5-Year Detailed Tables, with their margins of error, to learn how each tract is made up. `data-pipeline/tract_tables.yaml` lists the tables.

**2020 Census Demographic and Housing Characteristics File, tract level.** Used only to check the result, never by the model.

**TIGER/Line shapefiles** for census tract boundaries (CA, 2024 vintage), and the cartographic boundary state file for clipping tracts against California's land area to remove ocean, bay, and lake portions of polygons.

**Census Bureau crosswalk file** mapping 2020 census tracts to 2020 PUMAs. Used to determine which PUMA contains each tract.

The PUMS file is downloaded as bulk CSV from the Census FTP rather than via the Microdata API; the tract tables are queried via the Census Data API.

## Subculture model

Each subculture is defined as a configuration record with three components:

1. A **trait vector** of weighted conditions over PUMS variables. Each condition is one of: equals a value, in a set of values, in a numeric range, greater-or-equal-than, less-or-equal-than, in the top Nth percentile of the column, mapped to a NAICS sector, or mapped to an SOC major occupation group. Each condition carries a non-negative weight and may optionally be marked as `required` (a hard gate).

2. A **membership threshold** τ ∈ (0, 1], the cutoff applied to the soft fit score to derive a binary cohort membership indicator. A record counts as a cohort member iff every required condition passes AND the fit score is at or above τ. The default τ is 0.5, declared in the YAML `settings` block; cohorts may override per cohort. The threshold is the place where editorial intent about "how exclusive is this cohort" is concentrated.

3. A **proxy-gap note** documented in the configuration, recording the categorical attributes that the trait vector cannot directly capture (e.g. gender identity, political affiliation, religious affiliation, consumption preferences). These notes are part of the published configuration for methodological transparency.

The full configuration is in `data-pipeline/web/lib/library.json`.

### Cohorts in this implementation

Six named cohorts are configured at the time of writing.

- **Queer leftist** (`queer_leftist`). College-educated, urban, transit-using, creative-or-social-service occupation, often a student. SAME_SEX = 1 is a heavy soft signal but not a gate, so the cohort spans both partnered and single LGBTQ records plus lifestyle-aligned allies. τ = 0.45.
- **Married gays** (`married_gays`). Any same-sex married couple. Lives in a few enclaves (Castro / West Hollywood / Palm Springs) that demographic predictors cannot smoothly map.
- **Bilingual baddie** (`bilingual_baddie`). Young, female, non-English at home, service or healthcare-support work, mid-low income.
- **Crumbl cookie couple** (`crumbl_cookie_couple`). 24-38, married, dual-earner ≥ $130k household income, full-time worker, recent mover, single-family detached or attached, two cars. Both homeowners-with-mortgage and renters qualify (homeowners weighted higher).
- **California hillbilly** (`hill_people`). Adult, lives on 1+ acres, mobile home or detached single-family, off-grid heating fuel (wood, propane), low income, often disabled, settled. Concentrates in the Sierra foothills, North Coast, and northeastern California.
- **Crazy person on the bus** (`crazy_person`). Below poverty line (gated), severely mentally-ill (DREM heavy), 25-55, often in shelters or group quarters, no plumbing, long-detached from labor force. Concentrates in inner-city tracts (Tenderloin, Skid Row, downtown Oakland) and working-class non-major cities (Stockton, Fresno, Bakersfield).

## Modeling constraints

The vectors in this implementation observe the following modeling constraints.

**No race or ethnicity as gates or weights.** Cohorts are defined by behavior, occupation, household structure, language, and circumstance. Race is present in the underlying data but is not used as a filter or scoring weight. Any racial composition observed in the geographic distribution is therefore an emergent finding, not an assumption. A single documented exception applies to one cohort, where non-white identity is incorporated as a soft signal; the exception is recorded in the configuration.

**No geographic gating.** Cohorts are not restricted to specific PUMAs, counties, or regions. Geographic concentration emerges from the demographic, occupational, and behavioral signals.

**No political affiliation as a variable.** Census data does not carry political affiliation. Where a cohort's typical character includes political dimensions, those dimensions are not directly measured; the proxy-gap note records this.

**Hard gates reserved for structurally defining traits.** Most conditions are soft (weighted) signals that contribute fractionally to the score. Hard gates are reserved for variables that structurally define category membership rather than score it.

## Scoring

The membership rule is two-stage. We first compute a continuous fit score per record, then apply a per-cohort threshold to derive a binary cohort membership indicator. The PUMA-level estimand is then the weighted count of cohort members, a well-defined population total.

The approach connects directly to standard practice in synthetic-population microsimulation, where binary cohort criteria are applied to a tract-resolution synthetic dataset (Beckman, Baggerly & McKay 1996; Williamson, Birkin & Rees 1998; Tanton & Edwards 2013). The threshold-as-operating-point structure is also identical to operating-point selection on a continuous decision function in classifier evaluation (Hanley & McNeil 1982; Pepe 2003).

### Stage 1: Fit score

For each PUMS person record and each subculture, we compute a continuous fit score in [0, 1] as follows:

1. Evaluate every condition in the subculture's trait vector against the record. Each condition returns 1 if satisfied, 0 if not.
2. If any condition is marked as `required` and returns 0, the record's fit score is 0 (the gate fails closed).
3. Otherwise the fit score is `Σ_i weight_i × match_i / Σ_i weight_i`, the weight-normalized fraction of the cohort vector matched by the record.

Records that exactly satisfy the full vector score 1.0. Records that pass all gates but match none of the soft conditions score the gate-only baseline (the fraction of total vector weight contributed by required conditions).

### Stage 2: Membership indicator

Each cohort declares a threshold τ ∈ (0, 1] (default 0.5, settable in the YAML `settings` block, overridable per cohort). A record counts as a cohort member iff (a) its gate evaluates True AND (b) its fit score is at or above τ:

```
member(record, s) = 1   if   gate(record, s)   AND   fit_score(record, s) ≥ τ_s
                  = 0   otherwise
```

The threshold operationalizes "how exclusive is this cohort." A cohort with τ = 0.3 admits records that capture roughly a third of the trait-vector weight; a cohort with τ = 0.7 admits only records that match most of the vector. Where external benchmarks exist (Williams Institute LGBTQ population estimates, Pew language statistics, county voter-registration totals), τ can be calibrated against them; otherwise τ is chosen editorially with stated rationale.

The threshold-based formulation is structurally identical to the operating-point selection problem in classifier evaluation (Hanley & McNeil 1982; Pepe 2003), with τ as the operating point on a continuous decision function.

### Stage 3: PUMA aggregation

Each member indicator is weighted by the record's person weight (`PWGTP`, the integer count of real Californians the sampled record represents) and summed by PUMA:

```
y_p(s) = Σ_{records ∈ p}  member(record, s) × PWGTP(record)
```

The result is a well-defined population total: the weighted count of cohort members in PUMA p. Placing people in tracts leaves it unchanged.

### Secondary diagnostics

Three within-cohort diagnostics are retained alongside the primary count, for transparency and threshold-sensitivity analysis. The scoring service returns them with each cohort.

- **Weighted gate-pass count:** `Σ gate × PWGTP`, the weighted count of records that pass the cohort's required conditions before the threshold filter is applied. The ratio `member_count / gate_pass_count` is the share of gate-passers who clear the threshold; values close to 1 indicate τ is loose, values close to 0 indicate τ is tight.
- **Weighted soft total:** `Σ fit_score × PWGTP`, the weighted sum of fit scores across all gate-passing records. A continuous companion to the binary member count, useful for threshold-sensitivity analysis: it answers "what would the cohort size look like if we credited partial fit instead of binary membership?"
- **Mean fit per member:** `Σ (fit × member × PWGTP) / Σ (member × PWGTP)`, the average fit score among cohort members. Values close to 1 indicate the cohort is dominated by textbook examples; values close to τ indicate the cohort is dominated by marginal qualifiers, which is a sign τ may be too low for the cohort's editorial intent.

### Interpretation

`y_p(s)` is a weighted population total under the threshold-based membership rule. It is interpretable as "the weighted count of California residents in PUMA p who, according to the cohort's editorial vector and threshold, qualify as cohort members." Sums across cohorts can still exceed the state population because cohorts are not mutually exclusive; a single individual may qualify for multiple cohorts. But within a single cohort, `y_p(s)` is a count, not a fuzzy quantity.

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
| Previous method: a regression on two tables chosen for each comparison | 15.9% |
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

### What it replaced

Until December 2026 each cohort named one or more tract tables by hand, and a regression on them decided where its members went. The result was only as good as the guess. Married gays were placed by apartment buildings, which put 38% of them in the wrong tract compared with same-sex married couples in the 2020 Census, against 22% for spreading them by population. The new method also gives 22%. The regression was slightly better in one case: for women with degrees, a trait published directly, it misplaced 4.6% against about 5.6% now.

### Reading a cohort's geography

Cohorts relate to the census in different ways, and each can be a correct result. Some are common enough to follow the population. Some track particular traits sharply, such as language, occupation or housing. Some live in neighborhoods shaped by migration and history that current demographics do not explain.

These patterns are findings from the cohort library, not categories decided in advance, and they are not a closed set. For that reason the scoring service returns counts and summary figures without labeling a cohort's type. What the result means depends on what the cohort's author had in mind.

### Field derivation policy: the SAME_SEX exception

The PUMS field catalog (`data-pipeline/pums_fields.yaml`) is a strict enumeration of CSV columns the pipeline reads, with one documented exception: `SAME_SEX`, a binary person-level indicator derived in `data_prep.fetch_pums` from `RELSHIPP` codes 23 (same-sex spouse) and 24 (same-sex unmarried partner). The derived field is persisted to the parquet alongside the raw fields and is selectable by cohort definitions in the same way any other PUMS variable is.

**Methodological basis.** Projecting a household-level fact onto person records is standard ACS practice and is documented in the Census Bureau's *Understanding and Using American Community Survey Data: What All Data Users Need to Know* (2020). The official poverty rate is the canonical example: a household-level threshold reported as a person-level statistic. For the specific case of same-sex household composition on ACS, the Williams Institute at UCLA Law has been doing this kind of household-to-person projection for over a decade (Gates & Newport at Gallup/Williams is the canonical line); the framing is that the person is the unit of analysis and the household trait is the exposure.

**Interpretation.** `SAME_SEX = 1` on a person record means "lives in a same-sex household," not "is in a same-sex relationship." For a child in such a household, `SAME_SEX = 1` is a statement about home environment, not identity. Cohort definitions that gate on `SAME_SEX` should be written with that distinction in mind, because the data supports the claim "this tract has high density of persons in same-sex households," which is what the map actually shows.

**Policy.** `SAME_SEX` is the project's *one* documented derivation exception. It exists because it propagates a household-level fact (the householder/partner relationship) onto person records, and the current cohort operators cannot express that join. If a future cohort definition reaches for a second household-level field as a person-level filter (e.g. `MULTG`, `LNGI`, `HUPAC`), the architecturally correct response is to build a generic `household_has` operator rather than add a second special-case derivation. The catalog should not accumulate ad-hoc derivations.

### Data-quality guards

The pipeline includes guards that surface data-quality issues at the source rather than letting them propagate silently into the cohort scores:

**Unusable tract tables.** A table that cannot be downloaded, is zero in every tract, or lacks a count or margin of error for any tract stops the service from starting. The Census Bureau withholds some detailed tables at tract level (for example `B16001`, detailed language, and `B11009`, same-sex partner households) and the API returns zeros for them.

**Missing-field detection in trait vectors.** When a condition in `web/lib/library.json` references a PUMS field that is not present in the loaded DataFrame (e.g., a typo such as `AGEPP` for `AGEP`, or a variable that was removed from `PERSON_VARS`), the pipeline prints a one-time warning per field and continues with that condition scoring zero for every record. Without the guard, the cohort would silently lose that condition's contribution and the configurer would have no signal that anything was wrong.

## Visualization (dot density)

The map renders each tract score as randomly placed dots inside the tract polygon. The number of dots is `round(tract_score / DOTS_PER_UNIT)` where `DOTS_PER_UNIT` is a tunable constant (currently 10). Random points are generated by rejection sampling within each tract's bounding box, accepted if they lie inside the tract polygon (using a standard ray-casting point-in-polygon test from `@turf/boolean-point-in-polygon`).

**What one dot represents.** Under the threshold-based membership rule, the PUMA-level estimate `y_p(s)` is `Σ (member × PWGTP)` across PUMS records, the weighted count of cohort members in PUMA p. The tract-level estimate is the part of that count placed in each tract. Each unit of the resulting tract estimate therefore corresponds to approximately one cohort member. With `DOTS_PER_UNIT = 10`, a single dot represents on the order of 10 cohort members in that tract. The user-facing legend says so, and the dot count maps to a meaningful population quantity rather than a fuzzy-set cardinality. The constant is exposed in `web/components/MapView.tsx` and is the only place dot density needs to be edited.

Across all selected cohorts, the combined dot feature collection is randomly shuffled (Fisher–Yates) before being assigned to the rendering source. This prevents systematic paint-order bias between cohorts: when multiple cohorts are visualised simultaneously, no single cohort's dots are consistently drawn above another's.

The PUMA and tract polygons are pre-clipped against the California state cartographic boundary (the "land" version, which excludes major water bodies). Dots therefore only fall on land.

Multiple subcultures can be rendered simultaneously. Each subculture has its own color; dots from different subcultures stack as separate point features and blend visually.

Dot counts are proportional to the underlying tract-level score within a single fixed dots-per-unit ratio. Smaller cohorts therefore render genuinely fewer dots than larger cohorts; per-cohort dot counts are not normalized for visual comparability.

## Limitations

### Sources of uncertainty (overview)

The map carries uncertainty from two sources, the first much larger than the second:

1. **The trait vector that defines each cohort.** This is the largest source of uncertainty and is irreducibly subjective. No statistical machinery can determine "what counts as a queer leftist" from data alone; the trait vector is an editorial operationalization of a cultural archetype. The per-cohort proxy-gap notes in `web/lib/library.json` document what the trait vector cannot capture.

2. **Placement within a PUMA.** How many members a PUMA has comes from the survey. Which of its tracts they live in is estimated, and the checks above suggest that roughly 7–18% of people in a group are placed in the wrong tract of their PUMA.

**Trait vectors are correlate-based, not direct measurements.** Cultural attributes are not directly observable in census data; the vectors describe demographic, occupational, and behavioral correlates. Two cohorts with overlapping correlate profiles will produce similar geographic distributions even if the underlying cultural attributes differ.

**Several attributes are absent from census data.** Gender identity, sexual orientation beyond same-sex household composition, religion, political affiliation, and consumption preferences are not collected by the ACS. Cohorts whose defining attributes fall into these categories rely on correlated proxies; the proxy-gap notes record this per cohort.

**The same-sex household indicator covers only a portion of LGBTQ Californians.** Roughly 20% of LGBTQ adults are in same-sex partnerships at any given time, so cohort definitions that depend on this indicator systematically under-represent single LGBTQ residents.

**Cohort membership is sensitive to the threshold τ.** Membership is binary at the per-record level (a record is in or out of each cohort), but the rule that determines membership has one tunable parameter per cohort. Adjusting τ moves the cohort's membership boundary along the soft-fit gradient: a lower τ admits marginal qualifiers, a higher τ admits only textbook examples. Per-cohort sensitivity to τ has not been formally characterized in this implementation; a threshold sweep across `{0.3, 0.4, 0.5, 0.6, 0.7}` per cohort, reporting how member counts and tract-level geographies move, would be a natural extension. For cohorts where external benchmarks exist (Williams Institute LGBTQ population estimates, Pew language statistics, county-level voter-registration totals), τ can be calibrated against them.

**Cohorts can overlap.** Because cohorts are not mutually exclusive (a single individual may be a queer leftist *and* a bilingual baddie), sums of member counts across cohorts can exceed the state population. Within a single cohort, the count is a well-defined population total; across cohorts, the sum is interpretable only as the total of overlapping cohort participations, not as a partition of the state.

**Placement assumes that similar households live in similar places.** Two households that look the same in the 90 published counts are placed the same way. Anything that separates them but is not in the tables, such as belonging to a community, is missed. Same-sex couples are the clearest case: the model places them only slightly better than population does. Combinations of traits absent from the tables are placed only as well as the traits they go with.

**Small cohorts rest on few surveyed households.** Moneybags has 2,817 surveyed members, about ten per PUMA. Their placement within a PUMA depends heavily on those few households. Fractions of a person are spread over many tracts, and a tract with fewer than five members shows no dot; that hides 10% of Moneybags and at most 3% of every other cohort.

**Group quarters are placed least well.** Tuccillo & Gaboardi (2023) report the same. Dormitories, prisons and shelters stand in a few tracts, and the model knows only their total population.

**Uncertainty is not shown.** PUMS is a sample of roughly 5% of the population, and both the size of a cohort in a PUMA and its division among tracts are estimates. Neither is reported with a margin of error. Nagle et al. (2014) describe how the second could be calculated.

**Cartographic clipping is at 1:500,000 scale.** Coastlines, bay edges, and small water bodies are simplified at this resolution; tract boundaries near these features are approximate.

## Reproducibility

The full pipeline — configuration, scoring code, distribution code, and visualization code — is open. The relevant files are:

- `web/lib/library.json` — every condition, weight and gate for every cohort.
- `data-pipeline/data_prep.py` — fetches PUMS and builds the survey file.
- `data-pipeline/scoring.py` — decides who belongs to a cohort.
- `data-pipeline/tract_tables.yaml`, `tract_tables.py`, `allocation.py` — place people in tracts.
- `web/components/MapView.tsx` — rendering.

Modifying a single condition in the configuration, re-running the pipeline (approximately one minute on cached data), and re-rendering produces an updated map. There is no hidden tuning; the methodology is fully expressed in the configuration and code.

There is no randomness in the calculation. Dots are placed at random points inside their tract each time the map loads.

## References

- Beckman, R. J., Baggerly, K. A., & McKay, M. D. (1996). Creating synthetic baseline populations. *Transportation Research Part A*, 30(6), 415–429.
- Deming, W. E., & Stephan, F. F. (1940). On a least squares adjustment of a sampled frequency table when the expected marginal totals are known. *Annals of Mathematical Statistics*, 11(4), 427–444.
- Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*, 143(1), 29–36.
- Nagle, N. N., Buttenfield, B. P., Leyk, S., & Spielman, S. (2014). Dasymetric modeling and uncertainty. *Annals of the Association of American Geographers*, 104(1), 80–95. https://pmc.ncbi.nlm.nih.gov/articles/PMC4109831/
- Pepe, M. S. (2003). *The Statistical Evaluation of Medical Tests for Classification and Prediction*. Oxford University Press.
- Solnit, R. (2010). *Infinite City: A San Francisco Atlas*. University of California Press.
- Tanton, R., & Edwards, K. L. (Eds.). (2013). *Spatial Microsimulation: A Reference Guide for Users*. Springer.
- Tuccillo, J. V., & Gaboardi, J. D. (2022). Likeness: a toolkit for connecting the social fabric of place to human dynamics. *Proceedings of the 21st Python in Science Conference*. https://proceedings.scipy.org/articles/majora-212e5952-014
- Tuccillo, J. V., & Gaboardi, J. D. (2023). Spatial microsimulation and activity allocation in Python: An update on the Likeness toolkit. *Proceedings of the 22nd Python in Science Conference*. https://proceedings.scipy.org/articles/gerudo-f2bc6f59-00c
- U.S. Census Bureau. (2020). *Understanding and Using American Community Survey Data: What All Data Users Need to Know*. Handbook for users. https://www.census.gov/content/dam/Census/library/publications/2020/acs/acs_general_handbook_2020.pdf
- U.S. Census Bureau. (2024). *Disclosure Avoidance for the Demographic and Housing Characteristics File (DHC) and Guidance for Data Users*. 2020 Census Briefs, C2020BR-08. https://www2.census.gov/library/publications/decennial/2020/census-briefs/c2020br-08.pdf
- Williamson, P., Birkin, M., & Rees, P. H. (1998). The estimation of population microdata by using data from small area statistics and samples of anonymised records. *Environment and Planning A*, 30(5), 785–816.
