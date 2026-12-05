# Inside the ER: Fact-Checking an E-Bike Injury Headline

> A viral headline claimed that US product injuries surged 18% in 2024 and that e-bike injuries nearly quadrupled in a year. Using 286,000 emergency-room visits from the US National Electronic Injury Surveillance System (NEISS), this project tests each claim like for like and decides where a regulator's US$10M prevention budget should go.

**2nd Runner-Up at the BAC Datathon 2026.**

**Tech stack:** Python, pandas, NumPy, scikit-learn, LightGBM, SHAP, statsmodels, matplotlib, seaborn, python-pptx, Jupyter

---

## Key outcomes

- **All three headline claims tested and overturned:** the 18% "surge" is mostly a change in survey weights, the "quadrupling" is a product-code split, and e-bikes are only modestly more severe than pedal bikes
- Found that **60% of the 2024 increase comes from larger weights per record**, not more patients (records rose only 6.9%)
- Rebuilt e-bike counts on consistent codes and on nurses' narratives: **+23% to +62% like-for-like growth**, with 95% CIs far below the claimed +300%
- Showed that **falls by adults 65+ cause 51% of all severe ER cases**, and carry **63 times the predicted severe burden of e-bikes**
- Recommended a **fall-prevention campaign for adults 65+** and their caregivers, which published programmes suggest could avert **168,000 to 203,000 severe cases a year** at full reach, and advised the city council against an e-bike ban
- Delivered a **5-slide deck generated from the notebook's own metrics file**, so no number on a slide can drift from the analysis

---

## Table of Contents

1. [The problem](#the-problem)
2. [Key findings](#key-findings)
3. [Approach](#approach)
4. [Models](#models)
5. [Repository structure](#repository-structure)
6. [Setup](#setup)
7. [Limitations](#limitations)

---

## The problem

> *"Product injuries surged 18% in 2024, and e-bikes are the deadly new threat. E-bike injuries nearly quadrupled in a year."*

A safety regulator holds **US$10M for one national prevention campaign in 2026**, and a city council wants to cite the headline above to ban e-bikes. As the regulator's analysts, we had to decide whether the headline is true, and where the money should go.

| | |
|---|---|
| Data | 285,559 ER visits (a 1-in-5 NEISS sample), 15 columns, for 2005, 2014, 2023 and 2024 |
| Severe outcome | Admitted, transferred to another hospital, or died |
| Deliverables | A 5-slide pitch deck and a reproducible analysis notebook |
| Traps | Rows are not totals (each carries a survey weight), and both the weights and the product codes changed between 2023 and 2024 |

---

## Key findings

| # | Finding | What it means |
|---|---|---|
| **1** | The weighted estimate rose **18.3%** (95% CI 17.5% to 19.2%), but patient records rose only **6.9%**, and 2023 was a dip, 8% below 2014 | **"Surged 18%" is true but misleading.** About 60% of the rise comes from the 2024 sample redesign |
| **2** | CPSC **split the e-bike code** in 2024. Like-for-like growth is **+23%** on product codes (CI +15% to +32%) and **+62%** on nurses' narratives (CI +42% to +86%) | **"Quadrupled in a year" is false.** A fourfold figure only appears when the new 2024 code is compared with a 2023 code that did not exist |
| **3** | **No e-bike deaths** in the 2024 sample. Same age, sex and year: an e-bike injury has **1.30 times the odds** of hospital care of a pedal-bike injury (CI 1.01 to 1.67) | **"Deadly new threat" is not supported.** Age, not the e-bike, drives how badly people are hurt |
| **4** | The share of visits from adults 65+ **doubled, from 12.4% to 26.1%**, and the severe rate rose from 5.3% to 12.7%. Ageing explains **41%** of that rise, and greater severity within each age band the other **59%** | The injury burden is ageing, and each older patient is also more likely to need hospital care |
| **5** | Once diagnosis words are removed, the narrative terms that predict a severe outcome are **medical states**: weakness, fainting, "found down", altered mental status. Fainting raises the severe rate among adults 65+ from **29% to 46%** | Many severe "product injuries" are a medical event ending in a fall, which shapes the campaign message: see a doctor after a dizzy spell |
| **6** | LightGBM (about 32,000 parameters) beat a **133-parameter logistic regression** by less than one point of ROC-AUC (0.810 against 0.803) | Most of the signal sits in a few strong features: age, product and mechanism |

---

## Approach

1. **Clean the five data traps:** every national figure is a weighted sum, ages above 200 are infants in months, a blank alcohol field is not "No", product codes are harmonised across years, and "Not recorded" is kept as its own location.
2. **Engineer features from the nurses' narratives:** an injury mechanism (fall, collision, cut, burn, ingestion, crush, overexertion) plus fainting and blood-thinner flags, using only the text before the diagnosis so the doctor's finding cannot leak in.
3. **Weighted exploratory analysis:** bootstrap 95% confidence intervals, a shift-share decomposition of the severity rise, and per-capita rates using US Census populations.
4. **Fact-check each claim like for like:** split the 18% into patient records and weight per record, and rebuild e-bike counts on consistent codes and on narrative mentions.
5. **Model, then allocate:** three models, each the simplest that answers its question (below), used to rank every candidate campaign target by its predicted severe cases.
6. **State the limits:** each limitation is paired with the data that would change the answer.

![Fact-check of the 18% surge](figures/ps1_surge.png)

![E-bike growth: a product-code split, not a fourfold surge](figures/ps2_ebike.png)

---

## Models

| Question | Model | Result |
|---|---|---|
| Is e-bike growth really fourfold, and what will 2026 look like? | **Poisson regression** on monthly counts with trend and seasonality (ARIMA rejected: only four snapshot years. SARIMA rejected: its 2026 interval ran from 2k to 1,013k visits) | E-bikes grow **+62% a year** (CI +43% to +85%), projecting about **134k visits in 2026** against **4.4M falls among adults 65+** |
| Are e-bike injuries more severe? | **Logistic regression** with adjusted odds ratios (n = 49,244) | E-bike odds ratio **1.30** against pedal bikes. For a man aged 25 to 44, an e-bike crash has a 15% chance of a severe outcome, and for a man aged 75 to 84, a fall on the floor 43% |
| Where will severe injuries be, so where should the $10M go? | **Iterative model selection** on an out-of-time test (train 2005, 2014 and 2023, test on unseen 2024): logistic regression, random forest, neural network (MLP), LightGBM | **LightGBM** selected on PR-AUC (0.376 against 0.357 for the baseline, no-skill 0.127). Its top 10% of risk holds about a third of severe cases. Falls among adults 65+: **849k predicted severe cases against 13k for e-bikes** |

![Predicted severe ER cases by campaign target](figures/ps4_targets.png)

---

## Repository structure

```text
neiss-injury-factcheck/
├── NEISS_analysis.ipynb            full analysis, executed with outputs: cleaning, EDA, fact-check, models, recommendation
├── BAC_Datathon_NEISS_Final.pptx   the submitted 5-slide deck, with speaker notes
├── build_deck_final.py             builds the deck from figures/ and outputs/metrics.json
├── figures/                        every chart, written by the notebook
├── outputs/metrics.json            every number quoted in the deck, written by the notebook
└── requirements.txt
```

---

## Setup

The datathon dataset is not included in this repository. It was a 1-in-5 sample of the public [CPSC NEISS data](https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data), supplied as `neiss_all_years.csv` and one file per year. Place those files in a folder named `Datathon 2026/` next to this repository, or change `DATA_DIR` in the first code cell, then run:

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace NEISS_analysis.ipynb   # about one minute
python build_deck_final.py
```

Every sample, bootstrap and model uses the seed 42, so repeated runs reproduce the same figures.

---

## Limitations

- **No exposure data:** NEISS counts injuries, not riders or distance travelled, so it cannot show the risk per e-bike rider
- **Emergency rooms only:** riders killed at the scene of a crash are not recorded
- **Sample redesign in 2024:** part of the reported 18% increase reflects how the sample was weighted
- **1-in-5 extract without design variables:** the confidence intervals are lower bounds on the true uncertainty
- **Only two consecutive years:** the forecast cannot capture longer cycles

Section P3.3 of the notebook pairs each limitation with the data that would resolve it.
