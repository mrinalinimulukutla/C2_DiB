# HTMDEC Campaign 2 dataset: Al–V–Cr–Mn–Fe–Co–Ni–Cu high-entropy alloys

This repository is the working home for the Data in Brief manuscript, data, data dictionary and figure scripts. A finalized release is planned for archival in Zenodo, alongside a linked HTMDEC Data Catalog collection for the underlying measurement files.

The article is in preparation:

> M. Mulukutla, B. Vela, *et al.*, **Dataset of composition, phase, processing, and quasi-static and dynamic mechanical properties for FCC Al–V–Cr–Mn–Fe–Co–Ni–Cu high-entropy alloys from a Bayesian design campaign**, *Data in Brief* (in preparation).

The data accompany the BRAVE alloy design study:

> M. Mulukutla *et al.*, A BRAVE Alloy Design Campaign (Bayesian Risk-aware Alloy discoVery and Exploration), SSRN preprint, https://doi.org/10.2139/ssrn.7242879

<!-- Add the Zenodo DOI badge here after the first release, e.g.
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX) -->

## What the dataset contains

67 alloy records from the second design campaign of the High-Throughput Materials Discovery for Extreme Conditions (HTMDEC) program, one row per alloy:

| Batch | Records | Route | Selection |
|---|---|---|---|
| BAA | 16 | homogenized, hot forged (~65%) | same nominal compositions as BBA01–BBA16 |
| BBA | 19 | homogenized, cold rolled (~60%), recrystallized 950 °C | diversity sampling (BBA01–16); BBA17–19 off-target because of weighing errors |
| BBB | 16 | as BBA | risk-aware Bayesian optimization (TCHEA6 screen) |
| BBC | 16 | as BBA | risk-aware Bayesian optimization (TCHEA7 re-screen) |

The 48 designed alloys analysed in the BRAVE study are BBA01–BBA16, BBB01–BBB16 and BBC01–BBC16.

Each record gives an IGSN, the nominal composition and the processing route. Where measured, it also gives:
- EDS composition;
- XRD phase label (52 FCC, 8 FCC+σ, 7 not recorded);
- grain size and Vickers hardness;
- quasi-static tensile properties;
- nanoindentation hardness, modulus and strain-rate sensitivity;
- dynamic and quasi-static hardness from high-strain-rate indentation.

Two model-derived fields are kept separate from the measurements: the Cowper–Symonds exponent *M* and the simulated depth of penetration.

## Files

```
data/
  HTMDEC_Campaign2_records.xlsx   67 Year-2 records, 59 columns, values unchanged
  HTMDEC_Campaign2_records.csv    same content as CSV (UTF-8)
  data_dictionary.csv             definition, unit and category of every column
  original/HTMDEC_Y2_db.xlsx      the original project workbook (147 rows), unchanged
scripts/
  make_dib_figures.py             regenerates Figs. 1–4 of the article
figures/
  Fig1–Fig4 (.pdf vector, .png 600 dpi), tiff_600dpi/ (.tif 600 dpi)
  figure_source_values.csv        every value plotted in Figs. 1–4
```

Data publication is planned through both Zenodo and the [HTMDEC Data Catalog](https://data.htmdec.org/). The Zenodo release DOI and direct Campaign 2 collection link will be added once available. The presence and access status of raw measurement files (tensile, SHPB, XRD, EBSD, EDS) in HTMDEC still need to be verified; the catalog homepage is not a dataset-specific access link.

The HTMDEC catalog provides a REST API at `https://data.htmdec.org/api/v1` for programmatic data and metadata management. Authenticated changes require an account with write access to the target collection and an appropriate API key. Credentials must be supplied outside the tracked repository.

## Reading the data

- **Missing values are blank, never zero.** An empty cell means no value was recorded.
- **An empty XRD phase label is not a non-FCC result.** The seven unlabelled alloys were brittle, could not be cold rolled and were not analysed further.
- **Processing flags** (`Cold Roll Success`, `Recrystallization Success`, `Both`) are given exactly as recorded; they are blank for BAA.
- **Headers are kept exactly as in the original workbook.** Six EDS headers end in a non-breaking space, and `Recrystallization Success ` ends in a space; strip whitespace when loading. Some EDS cells are stored as text; convert them with `pd.to_numeric(..., errors="coerce")`.
- **Data splits:** keep each BAA record and its BBA counterpart in the same split when testing generalization to unseen compositions.
- **Sample naming:** sample and measurement identifiers follow the convention in Section 2.7 of the BRAVE paper and Sections 4.3–4.4 of its Supplementary Information.

```python
import pandas as pd
df = pd.read_csv("data/HTMDEC_Campaign2_records.csv")
df.columns = [c.replace("\xa0", " ").strip() for c in df.columns]
```

## Reproducing the figures

```bash
pip install -r requirements.txt
python scripts/make_dib_figures.py        # reads data/original/HTMDEC_Y2_db.xlsx, writes figures/
```

## Licence and citation

- **Data and figures:** CC BY 4.0 (see `LICENSE-DATA.md`).
- **Code:** MIT (see `LICENSE`).
- **Citation:** please cite the Data in Brief article and this repository; see `CITATION.cff`.

## Funding

This research was sponsored by the Army Research Laboratory under Cooperative Agreement Number W911NF-22-2-0106.
