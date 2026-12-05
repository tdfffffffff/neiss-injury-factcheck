# Inside the ER: Fact-Checking an E-Bike Headline with NEISS Injury Data

**BAC Datathon 2026, 2nd Runner-Up**

A viral headline claimed that *"product injuries surged 18% in 2024, and e-bikes are the deadly new threat. E-bike injuries nearly quadrupled in a year."* A city council wanted to cite it to ban e-bikes, while a safety regulator held US$10M for one national prevention campaign in 2026.

Working as the regulator's analysts, this project uses the US National Electronic Injury Surveillance System (NEISS), about 286,000 emergency-room visits from 2005, 2014, 2023 and 2024, to test each claim like for like and to decide where the $10M should go.

## Findings

| Claim | Verdict | Evidence |
| --- | --- | --- |
| "Product injuries surged 18% in 2024" | **True but misleading** | The weighted estimate rose 18.3% (95% CI 17.5% to 19.2%), but patient records rose only 6.9%. About 60% of the rise comes from larger survey weights after a change in the hospital sample, and 2023 was a dip, 8% below 2014 |
| "E-bike injuries nearly quadrupled in a year" | **False** | CPSC split the e-bike product code in 2024. Like-for-like growth is +23% on product codes (CI +15% to +32%) and +62% on nurses' narratives (CI +42% to +86%), far below +300% |
| "E-bikes are the deadly new threat" | **Not supported** | No e-bike deaths in the 2024 sample. After adjusting for age, sex and year, an e-bike injury has 1.30 times the odds of hospital care of a pedal-bicycle injury (CI 1.01 to 1.67) |

**Recommendation:** spend the $10M on preventing falls at home among adults aged 65 and over, and the caregivers around them, rather than on e-bikes. Falls by older adults cause about 51% of all severe ER cases, and a severity model predicts about 63 times the severe burden of e-bikes. Published programmes cut falls by 19 to 23%, which would avert about 168,000 to 203,000 severe cases a year at full reach. The data does not justify an e-bike ban.

![Fact-check of the 18% surge](figures/ps1_surge.png)

![E-bike growth: a product-code split, not a fourfold surge](figures/ps2_ebike.png)

![Predicted severe ER cases by campaign target](figures/ps4_targets.png)

## Approach

1. **Clean the five data traps:** rows are not totals (every figure is a weighted national estimate), ages above 200 are infants in months, a blank alcohol field is not "No", product codes are split and renamed between years, and "Not recorded" is a valid location.
2. **Engineer features from the nurses' narratives:** injury mechanism (fall, collision, cut, burn, ingestion, crush, overexertion), fainting and blood-thinner flags, with the diagnosis text removed to prevent leakage.
3. **Weighted exploratory analysis:** bootstrap confidence intervals, a shift-share decomposition (ageing explains 41% of the rise in severity since 2005, and greater severity within each age band the other 59%) and per-capita rates using US Census populations.
4. **Fact-check each claim:** decomposing the 18% into patient records and weight per record, and rebuilding e-bike counts on consistent product codes and on narrative mentions.
5. **Three models, each the simplest that answers its question:**
   - **Forecast:** a Poisson regression on monthly counts with trend and seasonality, chosen over ARIMA (four snapshot years) and SARIMA (a 2026 interval of 2k to 1,013k visits). It projects about 134,000 e-bike visits in 2026 against 4.4 million falls among adults 65+.
   - **Severity:** a logistic regression with adjusted odds ratios, showing that age, not the e-bike, drives how badly people are hurt.
   - **Targeting:** logistic regression, random forest, a neural network and LightGBM, compared on an out-of-time test on unseen 2024 visits. LightGBM was selected on PR-AUC (0.376 against 0.357 for the 133-parameter baseline and a no-skill 0.127), and its top 10% of predicted risk holds about a third of all severe cases.
6. **Recommend and state the limits:** which hazard, population, message and channels to fund, advice to the city council, and the data that would change the answer (ridership, traffic deaths, the CPSC sample design).

## Repository Structure

```text
neiss-injury-factcheck/
├── NEISS_analysis.ipynb            full analysis, executed with outputs: cleaning, EDA, fact-check, models, recommendation
├── BAC_Datathon_NEISS_Final.pptx   the submitted 5-slide deck, with speaker notes
├── build_deck_final.py             builds the deck from figures/ and outputs/metrics.json
├── figures/                        every chart, written by the notebook
├── outputs/metrics.json            every number quoted in the deck, written by the notebook
└── requirements.txt
```

The deck is generated from `outputs/metrics.json`, so every number on a slide comes from the notebook and the two cannot diverge.

## Reproducing the Analysis

The datathon dataset is not included in this repository. It was a 1-in-5 sample of the public [CPSC NEISS data](https://www.cpsc.gov/Research--Statistics/NEISS-Injury-Data), supplied as `neiss_all_years.csv` and one file per year. Place those files in a folder named `Datathon 2026/` next to this repository, or change `DATA_DIR` in the first code cell, then run:

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace NEISS_analysis.ipynb   # about one minute
python build_deck_final.py
```

Every sample, bootstrap and model uses the seed 42, so repeated runs reproduce the same figures.

## Limitations

- **No exposure data:** NEISS counts injuries, not riders or distance travelled, so it cannot show the risk per e-bike rider.
- **Emergency rooms only:** riders killed at the scene of a crash are not recorded.
- **Sample redesign in 2024:** part of the reported 18% increase reflects how the sample was weighted.
- **1-in-5 extract without design variables:** the confidence intervals are lower bounds on the true uncertainty.
- **Only two consecutive years:** the forecast cannot capture longer cycles.

The notebook's Section P3.3 lists each limitation with the data that would resolve it.
