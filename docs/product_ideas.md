# Product ideas

Notes from December 2026. Nothing here is built or planned; the point is to keep the model general while we work on it.

## What the tool is

The **Complex People Population Model**. Give it a description of a kind of person, and it returns how many live in each census tract.

Underneath is a **synthetic population**: every household in the Census Bureau's survey sample, placed in tracts so that each tract matches its published counts. The placement is done once and knows nothing about what it will be used for. The map of California subcultures is one use of it.

The Census already publishes tables for single traits. The tool is useful for **combinations** nobody publishes.

## Uses

- **Planning and services.** Who may need mobility help: people who have trouble walking, live alone and have no car. The Census publishes the first by tract (table B18105), but not the three together. The survey has all of them (`DPHY`, `NP`, `VEH`).
- **Community and background.** Where people with a particular mix of language, birthplace, age and work live.
- **Culture and art.** Cohorts as an author imagines them, which is how this project uses it.
- **Marketing.** Audiences richer than the usual categories.
- **From a study to a map.** See below.

## From a study to a map

A study finds that some people are more likely to give a certain answer. The tool can estimate where similar people live.

- **Simple version:** describe the people who gave the answer as a cohort.
- **Better version:** use the study to estimate each person's *probability* of giving the answer, from traits both surveys ask about, and add up probabilities instead of yes or no. `allocate()` in `data-pipeline/allocation.py` already accepts any number per person, so the placement step would not change.

Both have been done:
- Bates et al. (2018), [opioid misuse in Cincinnati](https://doi.org/10.1007/s10588-018-09281-2): a model built from a national drug-use survey gave every person in RTI's synthetic population a probability of misuse.
- CDC [PLACES](https://www.cdc.gov/places/methodology/index.html) and Zhang et al. (2014), [chronic lung disease](https://doi.org/10.1093/aje/kwu018): health survey answers turned into local estimates by a related method, multilevel regression and poststratification.

The limit: this shows where people *like* those in the study live, not where the behavior happens. Two places with the same residents can differ for reasons the survey never asked about.

## Choosing how fine the result is

| Level | What it would mean |
|---|---|
| Tract | What the model estimates now |
| Block group | Could be estimated the same way, since the Census publishes many of the same tables. The counts are less certain, and some tables are missing. |
| Block | No survey tables exist. Tract counts would be spread by where homes are, and nothing would be learned about who lives on which block. |

Block results would be an optional last step with a choice of rule. The first would be homes per block from the 2020 Census (table H1), as RTI places households by housing density ([Rineer et al. 2025](https://doi.org/10.1038/s41597-025-04380-7)). Anyone given block numbers should be told they are spread, not estimated.

## Keep in mind

- **Areas, not individuals.** The tool estimates how many people of a kind live in an area. It cannot say who they are.
- **Targeting can do harm.** The same map that finds people who need help can be used to exclude them. Housing, credit and job advertising have anti-discrimination rules, and maps of sensitive groups deserve care.
- **Small groups are uncertain.** Results should carry a margin of error before anyone makes decisions with them.
