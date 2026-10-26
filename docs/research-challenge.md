# Research challenge: extending Protogen

This is an English translation of the earlier research and implementation record for the Russian package. Its trial results do not validate the English translation of the skill. See the [Russian original](ru/research-challenge.md).

Source review and implementation: 26 October 2026.

## Decision

Retain four scientific functions: explain a mechanism, explore a model, connect concepts and show the grounds for a claim. Add three references: quantitative data, temporal data, and medium and accessibility. These are additional tools for particular tasks, not a new universal ranking.

The main gap in the original version lay between a scientific claim and the finished image. The skill distinguished observation from model output, but gave insufficient guidance on data transformations, statistical meaning, temporal semantics and access to content. The changes address these transitions.

## Information layers

| Layer | What must be established | What does not establish it |
| --- | --- | --- |
| Question | What should the reader understand, compare or explore? | An attractive example |
| Scientific basis | Which relations and findings are actually supplied? | Confident wording or a realistic drawing |
| Data and transformations | What does an observation represent, and what did filtering, calculation and aggregation change? | Successful program execution |
| Visual encoding | How can the reader obtain the required answer from position, line, color or shape? | The chart type's name alone |
| Medium and access | Is the content accessible on paper, on screen and through the chosen controls? | A click handler working in a simulated DOM |
| Validation | What was checked: meaning, numbers, image, controls or human understanding? | A successful check at another layer |

This is a working adaptation, not a reproduction of an existing classification. Its basis is the distinction between design and validation levels in [Munzner, 2009, §2–3 and §7](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/NestedModel.pdf), and between purpose, material and action in [Brehmer & Munzner, 2013, §3](https://www.cs.ubc.ca/labs/imager/tr/2013/MultiLevelTaskTypology/brehmer_infovis13.pdf). The first work focuses on InfoVis; applying it to spatial scientific illustration requires separate attention to geometry.

## Contributions of the four starting materials

| Material | Role in the investigation | Critique and decision |
| --- | --- | --- |
| [Baghaei Daemei, LinkedIn, 21 July 2024](https://www.linkedin.com/pulse/art-scientific-data-visualization-research-papers-baghaei-daemei-1txcc/) | Examples of distributions, flows, hierarchies and multidimensional displays | The collection does not compare effectiveness. Chart selection requires the meaning of values and relations. A check for numerical Sankey weights was added. |
| [Crearte, The Art of Scientific Visualization](https://crearte.ca/artscicurrents/blog/the-art-of-scientific-visualization-bringing-data-to-life/) | Questions about scientific illustration, metaphor, motion and sound | Artistic expression does not establish accuracy or improved learning. Rules for the provenance of spatial reconstructions were added. No new technology was made mandatory. |
| [Inmywork, 10 October 2024](https://inmywork.com/key-principles-to-scientific-data-visualization/) | Audience, uncertainty, small multiples, and the distinction between data and models | A useful general introduction. The rule to show the full dataset was qualified by task and density; justified aggregation remains permissible. References were checked through primary works. |
| [Ortigossa et al., arXiv:2507.14920v2](https://arxiv.org/abs/2507.14920v2) | A map of time-series problems and a route to original studies | The author version dated 23 September 2025 was accepted in IEEE Access. The review is not a meta-analysis of the effectiveness of all display types. Its recommendations were not adopted wholesale. |

All four materials were read. Section 2.1 of the review reports 297 identified works, 232 read works and 219 references. The HTML displays `$??$` instead of the last count; the number is present in the PDF. An initial criticism of the missing count was withdrawn after comparison. The procedure does not give exact query strings or the search date; appendices and supplementary materials were excluded. These limits were considered when using the review as a literature map. Not all 219 primary sources were checked in this challenge.

## Necessity criterion

Each addition was checked against four questions:

1. Which specific error does it prevent?
2. Does an existing rule already prevent that error?
3. For which data and tasks is it needed?
4. Can the result be checked, and would a shorter instruction suffice?

The new rules are design decisions informed by the sources read. An individual publication does not validate the effectiveness of the complete set.

## Accepted changes

| Gap | Minimum change | Why it is needed | Implementation |
| --- | --- | --- | --- |
| A mean can hide the distribution and pairing | Identify the observational unit; retain pairs and relevant data shape | Readers may mistake dependent measurements for independent ones | `references/quantitative.md` |
| Similar bands can represent different statistical objects | State the interval's object, type, level and method | Observation spread, precision of the mean and prediction are not interchangeable | `quantitative.md`, routing from `models.md` |
| Color or area can hinder the required comparison | Start a precise comparison with a common scale; assess other channels against the task | Effectiveness depends on the reading operation | `quantitative.md` |
| Data transformations can change the conclusion | State denominators, filters, normalization and consequential aggregation | Figure reproducibility requires more than rendering code | Core, `quantitative.md` |
| Missing values and unequal intervals can appear to be continuous measurement | Preserve the time scale; distinguish zero, missing and reconstructed values | A line must not imply an observation that does not exist | `time-series.md` |
| An interval mean can hide a short peak | Check whether the aggregate preserves the feature named in the question | Maximum and mean require different summaries | `time-series.md` |
| Any control can be mistaken for a model change | Distinguish a parameter, filter and view change; show the active state | Selecting observations does not change the physical process | `models.md`, `time-series.md` |
| A realistic reconstruction can look like an observation | Identify the geometry source, scale, projection, hidden parts and conventions | Artistic detail does not establish scientific detail | `media.md` |
| Motion can hinder precise comparison | Compare animation with static reference states | Preference for animation and answer accuracy are different outcomes | `media.md` |
| A caption and color do not ensure full access | Provide a meaningful description; check keyboard access and essential states | Important results must be accessible without color discrimination or hovering | Core, `media.md` |
| A flow display can give relations fictitious weights | Require a numerical meaning for width or use unweighted links | The existence of relations does not determine their quantitative strength | `mechanisms.md` |

The concept-map reference was not rewritten because no separate material gap was established. The argument-map reference gained a route to quantitative evidence; a compulsory new argument map for every chart was removed.

## Evidence for the accepted changes

| Source and evidence type | Checked location | Applied finding and limitation |
| --- | --- | --- |
| [Heer & Bostock, 2010 — experiment](https://idl.cs.washington.edu/files/2010-MTurk-CHI.pdf) | Experiment 1A, Figure 4 | Position performed better than angle and area in a ratio-estimation task. No universal hierarchy of channels was introduced. |
| [Weissgerber et al., 2015 — publication review and examples](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002128) | Figures 1–2, Solutions | Identical summaries can hide different distributions and paired changes. This is especially relevant to small samples of continuous data. |
| [Correll & Gleicher, 2014 — experiments](https://graphics.cs.wisc.edu/Papers/2014/CG14/Preprint.pdf) | §2.1, §3–5.1 | Encoding the mean and error affects judgments. The study does not establish one universal replacement for error bars. A displayed parameter distribution must not be substituted for raw observations. |
| [NIST — statistical handbook](https://itl.nist.gov/div898/handbook/eda/section3/eda352.htm) | §1.3.5.2; also [§4.1.3.2](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd132.htm) | A confidence procedure for the mean and uncertainty about a new observation concern different objects. No universal interval calculation was added to the skill. |
| [Crameri et al., 2020 — methodological paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7595127/) | Design and implementation, Figures 4–6 | Uneven color can emphasize boundaries that do not exist. Scale selection depends on order, center and cyclic structure; no specific palette is mandatory. |
| [Javed et al., 2010 — experiment](https://www.cs.au.dk/~elm/pdf/multilinevis.pdf) | §3–7 | The benefit of shared and separate plots depends on the operation and spatial scope of comparison. The tested 2/4/8 series do not establish a universal threshold. |
| [Albers et al., 2014 — experiment](https://graphics.cs.wisc.edu/Papers/2014/ACG14/affordances-preprint.pdf) | Methods, Discussion | Aggregate representations should match the task. Original peaks need inspection when the conclusion concerns peaks. |
| [Song & Szafir, 2018 — experiments](https://cmci.colorado.edu/visualab/papers/song_VIS_2018.pdf) | §2, §4, §7 | The display of missing data affects perceived quality and confidence. Imputation does not become mandatory; subjective confidence does not establish accuracy. |
| [Hyndman & Athanasopoulos — textbook by the authors](https://otexts.com/fpp3/graphics.html) | §2.1–2.5 | The time index, calendar and observation window carry meaning. A time zone is stated when it changes the interval or conclusion. |
| [Robertson et al., 2008 — experiment](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tvcg2008-trendvis.pdf) | §5.2–5.7 | Static displays could outperform animation in accuracy for the tasks studied. This supports comparing alternatives, not banning motion. |
| [Goodsell, 2016 — account of the author's practice](https://journals.uic.edu/ojs/index.php/jbc/article/download/6627/5596?inline=1) | Methods | Structural sources, scale, projection and omitted components require explicit decisions. The work does not establish a controlled advantage for watercolor. |
| [Goodsell & Johnson, 2007 — methodological essay](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0050308) | Acceptable Limits, Tricks of the Trade | An educational reconstruction and a display of experimental data permit different conventions. |
| [D3 Sankey — official documentation](https://github.com/d3/d3-sankey) | API Reference, sankey.links | Width represents a numerical value. Acyclicity in this implementation was not adopted as a rule for all flow diagrams. |
| [W3C WAI — guidance](https://www.w3.org/WAI/tutorials/images/complex/) | Overview, Long descriptions | An accessible description conveys essential content; adjacent text may already serve that function. |
| [WCAG 2.2 — W3C recommendation](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) | 1.1.1, 1.4.3, 1.4.11, 2.1.1, 2.1.2, 2.4.7 | Web content requires checks of the chosen access methods. Partial checking does not establish full conformance. |

## Additions rejected

- A new main method for each chart type. This would mix scientific function with the means of execution.
- A limit of “no more than four lines.” Task, overlap and size matter.
- Mandatory violin plots or reconstruction of a distribution from one interval.
- Mandatory imputation, smoothing or display of every point at any density.
- A fixed palette, style or number of figures.
- Animation merely because time is present; 3D merely because three numerical columns are available.
- A catalog of AR, VR, sound and tools without a specific task.
- New software dependencies: the changes concern instructions, not the plotting mechanism.

For sound, only a conditional rule was retained: state the mapping from data to sound, and do not present sonification as a recording of the phenomenon. [Arcand et al., 2024, Future Work](https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2024.1288896/full) explicitly distinguish the self-reported learning they studied from objective learning, which requires a different evaluation. This does not support a promise of universal benefit from sound.

## Language and structure

The instructions in the evaluated Russian package retained a Russian adaptation of ASD-STE100 principles: short commands, consistent names, explicit conditions and separate actions. Conformance to the English standard was not claimed. The [official page](https://www.asd-ste100.org/) confirmed Issue 9, dated 15 January 2025; direct access to the full PDF returned 403 during this review. No new mandatory provisions of the standard were introduced from incomplete access.

Routing and common requirements remained in the core. Details are read only when the relevant data or medium is present. Research history stays outside the installable package.

## Critique and successive corrections

| Cycle | Question asked of the current version | Decision |
| --- | --- | --- |
| 1 | Are new main methods needed? | Four functions were retained; three conditional extensions were selected instead of a chart catalog. |
| 2 | Are the rules sufficiently grounded? | Primary works were checked; the criticism of the reference count was withdrawn after PDF comparison; study limitations were retained. |
| 3 | Do the instructions impose unnecessary work? | A mandatory argument map for a chart was removed; alternative aggregation became conditional; animation became a candidate. |
| 4 | Do the rules work across different task types? | Parameter, filter and view were distinguished; interval bars were clarified; the comparison check became a check against the original question. |
| 5 | Are the language, routes and limits clear? | Routes were checked; an imperative form was corrected; an ambiguous pronoun was removed; sources were connected to their scope of application. |
| 6 | Does the skill perform new tasks without hints about the expected answer? | Four new tasks were completed. Numbers, captions, images and format selection were checked. No material defects were found in these tasks; no artificial revisions were made. |

Cycles mean checks of a successively refined version, not six compulsory rewrites. Independent tasks ran on the version with complete substantive content. The final editing of two phrases did not change the rules; the evaluation report records the version difference.

## Implementation checks and limits of the conclusion

Codebase analysis covered two Python maintenance files. The map found no static links between them and does not index Markdown instructions. Skill routes were therefore checked by reading and by the validator; behavior was checked through separate tasks.

Changed instructions do not establish improved human understanding. That claim would require a comparison using the target audience and its tasks. Independent tasks test specific agent behavior. Their results and actual limitations are in the [extension evaluation report](evaluation-challenge.md). The original tasks remain in the [first report](evaluation.md).

The search ended after checking the grounds for accepted and rejected changes. This was an in-depth, targeted investigation, not an exhaustive systematic review of the field.
