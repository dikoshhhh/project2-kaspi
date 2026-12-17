# Kaspi.kz | Delivery cost pressure on marketplace sellers
**Data Analytics — Project 2, Task 2**  
Diana Jumabekova | Scenario period: January–June 2026

## Executive summary
Kaspi.kz revised merchant delivery tariffs effective 1 January 2026. The B2B question is which order configurations face a relatively high delivery charge. This project uses real public tariff rules and 2,400 simulated orders to compare delivery fee as a percentage of order value. The analysis finds a 7.81 percentage-point increase around the KZT 5,000 threshold and a 2.01 percentage-point difference between national and city shipments in a selected weight band. These are conditional scenario results, not estimates of real seller losses.

## 1. Problem and evidence
Seller delivery fees reduce the revenue remaining to cover merchandise cost, commissions and overhead. A tariff revision was publicly reported in December 2025 (S2). The official tariff grid (S1) and a merchant accounting guide (S3) confirm that charges depend on value, route and weight. Kaspi's 2025 annual filing reports 182 million deliveries, versus 99 million in 2024 (S4). The business issue is therefore real fee exposure; realized profit decline at individual merchants is not established. See [sources.md](sources.md) for citations and access dates.

**Objective:** assess the gross delivery-fee burden for comparable order configurations under the ordinary 2026 tariff during January–June 2026. Target = gross delivery charge / order value × 100. This is a cost-share proxy, not a net profit margin. No before/after 2025 comparison is claimed because historic transaction and margin data were not verified.

## 2. Process map and bottleneck
```mermaid
flowchart TD
 A[Seller lists product and sets price] --> B[Customer orders]
 B --> C[Seller packs and hands over]
 C --> D[Kaspi delivers order]
 D --> E[Delivered status and tariff charge]
 E --> F[Seller receives remaining proceeds]
 classDef bottleneck fill:#fbe0df,stroke:#9b312d,color:#222;
 class E bottleneck;
```
**Candidate constraint:** tariff calculation and charge at fulfillment, a cost-squeeze bottleneck rather than a physical queue. The pricing rule reduces the value left for the seller. The simulation measures the rule's mechanical effect, not whether it is the largest real cost driver.

## 3. Possible reasons
1. Order-value tier jump (especially KZT 5,000): a discrete fee increase.
2. Route premium: national delivery can cost more than city delivery.
3. Weight tier: heavier parcels at order values of KZT 10,000+ incur higher charges.
4. Low pre-delivery contribution: the same fee absorbs a larger share of otherwise available profit. Not tested because merchant COGS and commissions are unavailable.

Prioritized the first two because the fee rules are public and directly measurable. Other reasons need separate testing.

## 4. Hypotheses (fixed by scenario design before testing)
| Pair | H0 | H1 | Controlled scope |
|---|---|---|---|
| P1 | Mean delivery burden is equal for the two order-value bands. | Mean burden is higher for KZT 5,000–6,999 than KZT 3,000–4,999. | City route, weight 0.2–4.9 kg. |
| P2 | Mean delivery burden is equal for national and city shipments. | Mean burden is higher for national shipments. | Order value KZT 10,000–30,000, weight >5–15 kg. |

Welch independent-samples t-tests, two-sided, alpha = 0.05; check observed direction against H1. Also report differences in percentage points and 95% confidence intervals. The two-sided approach is conservative for the stated directional H1. Samples are independently generated. P-values quantify uncertainty conditional on the synthetic sampling design, not a real market sample. The tariff-driven differences are expected by construction; no causal discovery is claimed.

## 5. Dataset and cleaning
Four independently generated cohorts of 600 orders, seed 20261217 (NumPy PCG64). Dates and price bands sampled uniformly as specified in `generate_data.py`; city/category labels equally likely, parcel weights uniform in the designed range rounded to 2 decimals. Routes assigned by cohort. No promotions, returns, tyres, express, buyer charges, reimbursement, or VAT credit modeled. Standard tariffs assumed throughout the scenario period. The raw data intentionally includes format inconsistencies, 24 duplicates and 12 invalid records. Cleaning removes exact duplicates, normalizes date/price/weight/route/city formats, rejects incomplete or impossible inputs, checks ranges and cohort membership, joins tariffs, and calculates gross fees and burden. Valid extreme observations are retained; IQR check flags zero. Final: 2,400 × 12, no missing cells or duplicate rows. See `data_dictionary.csv` and `data_note.pdf`.

## 6. Results
| Pair | Group A | Group B | A−B | p-value | Decision |
|---|---:|---:|---:|---:|---|
| P1: above vs below threshold | 13.68% | 5.87% | +7.81 pp | < 1e-300 (floating-point underflow) | H0 rejected |
| P2: national vs city | 10.63% | 8.62% | +2.01 pp | 4.92e-28 | H0 rejected |

95% confidence intervals for mean differences: P1 [7.68, 7.94] pp; P2 [1.66, 2.36] pp. Both support their predicted directions in the scenario. At an illustrative KZT 5,000 order value, the city gross fee is KZT 810.84 compared with KZT 230.84 at KZT 4,999; the gross charge rises by KZT 580 for one tenge of additional basket value. This is not a recommendation to manipulate order values. At a KZT 20,000 order in the 5–15 kg band, national delivery costs KZT 406 more gross than city delivery (2.03 pp of order value).

![Scenario results](delivery_burden.png)

## 7. Recommendations using Theory of Constraints
- Identify: monitor gross fee burden and actual contribution margin by tariff band, category and route; reconcile settlements and compensation.
- Exploit: add a tariff-aware pre-listing margin calculator and alerts around thresholds using existing data; use packaging optimization where lawful and practical.
- Subordinate: align assortment and fulfillment decisions with contribution after fees, customer service and conversion targets; do not split orders or misstate weights to avoid charges.
- Elevate: if real transaction evidence confirms the issue, pilot a targeted seller support or logistics-cost reduction measure. Randomize eligible sellers (not individual correlated orders); compare actual contribution margin, conversion and delivery quality, not just gross fee. Pre-register guardrails and the analysis before the pilot.
- Repeat: monitor the next largest constraint after improvements.

## 8. Limitations and bias
Balanced artificial cohorts overrepresent selected tariff bands, three origins, standard delivered orders and products up to 15 kg. The model omits actual seller frequency, COGS, commission, customer delivery revenue, reimbursements, cancellation, returns, VAT recovery, other routes and seasonal variation. It does not prove that seller profits declined, estimate population effects, or justify pricing/contract decisions without real records. Both test results follow published tariff rules and assumed distributions; the p-values must not be interpreted as empirical evidence from Kaspi customers. Sources corroborate the fee mechanism, not actual seller-level margin losses.

## 9. Reproduce
Python 3.10+; install dependencies with `pip install -r requirements.txt`. In this folder, run `python generate_data.py` then `python analysis_core.py` or open and run `analysis.ipynb` after generation. The notebook contains executed outputs, tests and chart. `tariff_reference.csv` is the public-source extract; do not overwrite it with generated values. `excluded_rows.csv` and `hypothesis_results.csv` are audit outputs. The raw file is provided so cleaning can also be reproduced without regeneration. `data_note.pdf` and `memo.pdf` are the required one-page documents.

## Deliverables
- [Business memo](memo.pdf) · [Data note](data_note.pdf)
- [Raw data](data_raw.csv) · [Clean data](data_clean.csv) · [Dictionary](data_dictionary.csv)
- [Executed analysis](analysis.ipynb) · [Sources](sources.md)
