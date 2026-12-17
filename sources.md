# Sources and provenance

All web sources were consulted on 17 December 2026. The public tariff table was transcribed from the official HTML page, not downloaded as an order-level dataset. The CSV `tariff_reference.csv` is a manually structured extract (city and national, ordinary non-tyre orders). `data_raw.csv` contains synthetic scenario inputs, not company records.

| ID | Source | Evidence and use |
|---|---|---|
| S1 | [Kaspi Guide for Partners: How much does Kaspi Delivery cost?](https://guide.kaspi.kz/partner/ru/shop/delivery/shipping/q2288) (updated 15 Dec 2026) | Standard tariff schedule effective 1 Jan 2026; fee depends on price, route and weight. Base amounts exclude VAT; charges include VAT after completed delivery. The December promotion is outside the simulated period. |
| S2 | [Finratings, 15 Dec 2025: Kaspi delivery will become more expensive](https://finratings.kz/news/9941-kaspi-dostavka-stanet-dorozhe-kogo-zatronut-novye-tarify-s-2026-goda/) | Seller tariff revision announced; rising operating costs and continued subsidies. Approximately KZT 85bn of subsidies reported for 2025 and KZT 100bn planned for 2026. These are context, not inputs to the order generation. |
| S3 | [Invoices.kz, updated 23 Oct 2026: Seller delivery tariffs](https://docs.invoices.kz/guides/tarify-dostavki-kaspi-magazin) | Independently published tariff explanation and seller unit-economics example; corroborates S1. It uses the official table, so it is not independent transaction-level evidence. |
| S4 | [Kaspi.kz FY2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1985487/000198548726000008/kspi-20251231.htm) (2026) | Company reports 182 million deliveries in 2025 vs 99 million in 2024; scale of logistics exposure. No seller-level margin data. |
| S5 | [Kaspi Guide: VAT registration threshold](https://guide.kaspi.kz/partner/ru/tax/code/q4565) | Standard 2026 VAT rate of 16%; used to compute gross fee. No assumption that VAT is unrecoverable for all sellers. |
| S6 | [Kaspi Guide: Compensation for delivery](https://guide.kaspi.kz/partner/ru/shop/delivery/own/q2988) | Compensation arrangements can affect net seller economics; not modeled. |

### Real versus simulated
- Real: tariff amounts and applicable standard VAT rate; public company and news context.
- Simulated: order IDs, dates, origin, category, order values, weights, assigned route and cohort. Uniform draws and equal cohort sizes are design assumptions, not estimated customer distributions.
- Derived: tariff band, published delivery fee, gross fee and fee-to-order-value ratio. No private merchant data or actual net profit is claimed.
