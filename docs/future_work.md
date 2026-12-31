# Ideas for later

None of these is built. [METHODOLOGY.md](../METHODOLOGY.md) describes what is.

## Group traits into themes

**Now.** Every optional trait stands alone in one long list. Queer leftist has 31, and several measure nearly the same thing, such as household income, personal income and the poverty ratio. Across all cohorts, 13 of 115 optional traits barely change who gets in (removing one changes under 5% of members).

**Idea.** Sort traits into a few themes such as work, home, household and money. Give each theme a weight and divide it among its traits. Drop traits that do nothing, and write a reason for each one that stays. A cohort builder could then ask about a few themes instead of dozens of traits.

**Literature**
- Alkire et al. (2015), *Multidimensional Poverty Measurement and Analysis*, [ch. 5](https://ophi.org.uk/sites/default/files/OPHIWP086_Ch5.pdf): weights nested in themes, then a cutoff on the weighted sum. [Ch. 8](https://ophi.org.uk/sites/default/files/2024-03/OPHIWP089_Ch8.pdf): testing whether results survive other reasonable weights and cutoffs.
- OECD & JRC (2008), [*Handbook on Constructing Composite Indicators*](https://www.unescap.org/sites/default/files/JRC-OECD_Handbook%20Composite%20Indicators.pdf): overlapping indicators count the same thing twice; weights are value judgements.
- Paruolo, Saisana & Saltelli (2013), [Ratings and rankings: voodoo or science?](https://doi.org/10.1111/j.1467-985x.2012.01059.x): stated weights rarely match real influence, so measure it.
- Adcock & Collier (2001), [Measurement validity](https://www.doi.org/10.1017/S0003055401003100): getting from an idea to indicators that capture it.

## Put dots where homes are

**Now.** Dots land at random points in a tract, and move on every page load. About 29% of California hillbillies are in tracts larger than 100 km², much of it empty.

**Idea.** Weight dots by the 2020 Census count of homes in each block, which is published without privacy noise, and fix the random positions so the map is the same every time. This improves the picture, not the estimates.

**Literature**
- Rineer et al. (2025), [A national synthetic populations dataset for the United States](https://doi.org/10.1038/s41597-025-04380-7): places households in proportion to a 100-metre housing density grid, then at random within each cell.
- Roth (2010), [Dot density maps](https://geography.wisc.edu/cartography/projects/publications/Roth_2010_EG.pdf): purely random dots can create false clusters; use other data to guide them.
- Dmowska & Stepinski (2019), [the case against tract-based dot maps](https://mdpi.com/2076-0760/8/5/157).

## Say more in the legend

**Now.** The legend on the map is headed "Legend", and the bottom-left readout says that one dot is about 10 people. On narrow screens the readout leaves that out. A captured picture shows neither: its legend is only colors and names.

**Idea.** Put the heading in captured pictures too, and add this text to the legend in both places: "Locations are approximate. One dot represents 10 people." A picture then makes sense away from the site. The 10 should come from `DOTS_PER_UNIT`, the constant that sets how many dots are drawn, moved from `MapView.tsx` to `lib/constants.ts` so that the map and the picture share it.

## Show margins of error

**Now.** Each cohort's total for a PUMA is a single number from the survey, and some rest on only a few surveyed people. [METHODOLOGY.md](../METHODOLOGY.md) gives the typical error, but nothing calculates it for each cohort and area. The map shows dots and no area counts, so there is nowhere to show one.

**When.** Once the site shows counts for areas, or people can build their own cohorts.

**Idea.** The survey file we already download has 80 extra sets of weights, made for this. Recount the cohort with each set, and the spread gives the margin. It changes no count and no dot. Two things to be careful about:
- It covers PUMAs, counties and the state. A tract count is also uncertain because of where people are placed, which these weights do not measure.
- Mark wide margins rather than drawing a "low" and a "high" map. Every area being at its low end at once is very unlikely, so such maps would exaggerate the doubt about the whole state.

**Literature**
- Jurjevich et al. (2018), [Navigating statistical uncertainty](https://pdxscholar.library.pdx.edu/usp_fac/204): report margins of error or say that they are left out, and test differences before comparing places.
- U.S. Census Bureau, [PUMS Accuracy of the Data](https://usa.ipums.org/usa/resources/codebooks/AccuracyPUMS_2019.pdf): the method, and why its result is a lower bound on the total error.
- Whitworth et al. (2017), [Estimating uncertainty in spatial microsimulation](https://eprints.whiterose.ac.uk/id/eprint/101159/), and Moretti & Whitworth (2023), [a later method](https://strathprints.strath.ac.uk/78302): where to start for tract counts.

## Study what a new transit line changed

**Now.** The model covers one period, 2019–2023. It knows how each person gets to work (`JWTRNS`), and tract placement uses published counts of people who commute by car, by transit, and by bike or on foot, and who work from home (table B08301).

**Idea.** Run the model for the years before a line or station opened and again for the years after, then compare the areas near it with similar areas that got nothing. The Census already publishes how many people in each tract commute by transit. The model would add who they are: for example, low-income renters without a car who now take the train. A finished study of one California line would be a project worth showing, and an example of what the tool can be hired to do.

Four things to be careful about:
- The two periods must not share any survey years, such as 2014–2018 and 2019–2023.
- A change near the line is not proof that the line caused it. The comparison areas are what separate the two, and people may also have moved in because of the line.
- 2019–2023 includes the pandemic, when many people began working from home.
- Tract and PUMA boundaries changed with the 2020 Census, and tract counts have wide margins of error. Results are safer for groups of tracts than for a single station.

**Literature**
- Baum-Snow & Kahn (2005), [Effects of urban rail transit expansions](https://doi.org/10.1353/urb.2006.0001): compares transit commuting near and far from new lines in sixteen metropolitan areas, 1970–2000. Results differed widely between and within them.
- Severen (2023), [Commuting, labor, and housing market effects of mass transportation](https://doi.org/10.1162/rest_a_01100): the effect of Los Angeles Metro Rail on commuting between tracts.
- Boarnet, Wang & Houston (2017), [Can new light rail reduce personal vehicle carbon emissions?](https://doi.org/10.1111/jors.12275): a before-and-after study of the Expo Line, with households farther away as the comparison.
- U.S. Census Bureau, [Comparing ACS data](https://www.census.gov/programs-surveys/acs/guidance/comparing-acs-data.html): compare only five-year periods that do not overlap.
