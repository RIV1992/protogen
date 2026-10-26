# Sources and method limits

## Scientific representation

- Novak, J. D.; Cañas, A. J. The Theory Underlying Concept Maps and How to Construct and Use Them. IHMC, 2008.
  https://cmap.ihmc.us/docs/theory-of-concept-maps
  Basis: a focus question, labeled relationships, and meaningful propositions.
- Pearl, J. Causal Diagrams for Empirical Research. Biometrika, 1995.
  https://people.csail.mit.edu/tdanford/discovering-causal-graphs-papers/pearl-causal-diagrams-empirical-research.pdf
  Basis: causal assumptions and conditions for inference from a graph.
- Victor, B. Explorable Explanations. 2011; afterword, 2024.
  https://worrydream.com/ExplorableExplanations/
  Basis: changing assumptions and exploring model consequences.

The four approaches and selection procedure are Protogen's working synthesis.
This synthesis is not an established universal ranking.
An argument map uses notation defined for the specific task.

## Task, data, and verification

The extension rules are a design synthesis of these sources.
Do not attribute validation of the entire skill to an individual paper.

| Source | Checked section and use | Limit on transfer |
| --- | --- | --- |
| [Munzner, 2009](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/NestedModel.pdf) | §2–3, §7; distinct levels of task, representation, and validation | An InfoVis design model, not evidence that any given figure is effective |
| [Brehmer & Munzner, 2013](https://www.cs.ubc.ca/labs/imager/tr/2013/MultiLevelTaskTypology/brehmer_infovis13.pdf) | §3; purpose, input data, and action | A typology, not an experimental ranking of methods |
| [Heer & Bostock, 2010](https://idl.cs.washington.edu/files/2010-MTurk-CHI.pdf) | Experiment 1A; quantity comparison through visual encodings | Results for specific tasks, not a universal ordering of all charts |
| [Weissgerber et al., 2015](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002128) | Figures 1–2, Solutions; distributions and pairing | Especially relevant to small samples of continuous data |
| [Correll & Gleicher, 2014](https://graphics.cs.wisc.edu/Papers/2014/CG14/Preprint.pdf) | §2.1, §3–5.1; means and uncertainty | Does not require replacing every interval with a violin plot |
| [NIST, §1.3.5.2](https://itl.nist.gov/div898/handbook/eda/section3/eda352.htm), [§4.1.3.2](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd132.htm) | Uncertainty of an estimate and a new observation | Calculation depends on the model and observation design |
| [Crameri et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7595127/) | Design and implementation; Figures 4–6; numerical color scales | Methodological work; a palette name does not replace checking the specific figure |

## Temporal data

The review [Ortigossa et al., arXiv:2507.14920v2](https://arxiv.org/abs/2507.14920v2), dated 23 September 2025, informed question and primary-source discovery.
It is an author version accepted by IEEE Access; DOI 10.1109/ACCESS.2025.3609404.
Check disputed HTML passages against the [PDF](https://arxiv.org/pdf/2507.14920v2).
A field review does not establish a universally best representation.

| Source | Checked section and use | Limit on transfer |
| --- | --- | --- |
| [Javed et al., 2010](https://www.cs.au.dk/~elm/pdf/multilinevis.pdf) | §3–7; shared plots and separate panels | Selection depends on the task and visual span of comparison; no general four-line limit |
| [Albers et al., 2014](https://graphics.cs.wisc.edu/Papers/2014/ACG14/affordances-preprint.pdf) | Methods, Discussion; matching aggregates to questions | The eight studied designs are not an exhaustive list |
| [Song & Szafir, 2018](https://cmci.colorado.edu/visualab/papers/song_VIS_2018.pdf) | §2, §4, §7; missing and reconstructed values | Perceived confidence is not inference accuracy |
| [Hyndman & Athanasopoulos, FPP3, chapter 2](https://otexts.com/fpp3/graphics.html) | §2.1–2.5; time index, period, and calendar | Does not require R or a specific model for every figure |

## Medium and accessibility

| Source | Checked section and use | Limit on transfer |
| --- | --- | --- |
| [Robertson et al., 2008](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tvcg2008-trendvis.pdf) | §5.2–5.7; animation and static views | Results for the studied tasks, not a ban on all animation |
| [Goodsell, 2016](https://journals.uic.edu/ojs/index.php/jbc/article/download/6627/5596?inline=1) | Methods; geometry sources, scale, and projection | An account of scientific illustration practice, not a comparative experiment |
| [Goodsell & Johnson, 2007](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0050308) | Acceptable Limits; reconstruction and artistic conventions | An educational reconstruction is not an experimental image |
| [D3 Sankey](https://github.com/d3/d3-sankey) | API Reference, sankey.links; numerical meaning of width | One implementation's properties do not define all flow diagrams |
| [W3C WAI, Complex Images](https://www.w3.org/WAI/tutorials/images/complex/) | Overview, Long descriptions; essential content in text | Accessible adjacent text can serve as the description |
| [WCAG 2.2, 12 December 2024 edition](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) | 1.1.1, 1.4.3, 1.4.11, 2.1.1, 2.1.2, 2.4.7 | Web requirements; partial checking does not establish full conformance |
| [Arcand et al., 2024](https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2024.1288896/full) | §2.3, §4.1, Future Work; sonification and perception | Self-reported learning; objective learning outcomes were not tested here |

## Technical language

ASD-STE100, Issue 9, 15 January 2025.
https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf

Basis: rule 1.11 and rules 5.1–5.5.
Use consistent terms, short commands, and explicit conditions.
Do not apply the standard's English dictionary to Russian text.
Do not present word counting as a complete standards check.

## Name

The skill is named after the ancient painter Protogenes, a contemporary of Apelles.
Pliny describes his meticulous work in Natural History, book 35, §80.
Pliny also reports Apelles' observation about knowing when to finish a painting.
This is historical testimony, not independent verification of biographical details.

https://www.attalus.org/pliny/hn35a.html

For the skill, the name stands for attention to detail and a clear stopping criterion.
It does not require endless editing.
