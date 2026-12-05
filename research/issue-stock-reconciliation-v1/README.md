# Individual-security stock and cash reconciliation

As of 2026-12-04. Continuation of [stock exposure v1](../stock-exposure-v1/README.md), base 44473e4df54c312c9a89a7764cdb99e93774e9b3. **Executed retrospective accounting investigation, not causal mediation or a celestial test.** [Protocol](PROTOCOL.md), [runner](study.py), [result and source receipts](result.json), [hosted run 47460049977](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47460049977), job 145483088689, revision ea1e4805a9d88ff42c3427b2d56931fcb01870cd.

## Scope and source evidence

Official Secretaria do Tesouro Nacional aggregate ODbL 1.0 resources: [stock](https://www.tesourotransparente.gov.br/ckan/dataset/estoque-do-tesouro-direto), [sales](https://www.tesourotransparente.gov.br/ckan/dataset/vendas-do-tesouro-direto), [redemptions](https://www.tesourotransparente.gov.br/ckan/dataset/resgates-do-tesouro-direto) (early, contractual maturity and coupon files). No personal or raw source records retained. Actual data downloaded from the pinned resource identities and validated against expected schema, licensing and prior receipts. Stock digest unchanged; all four cash CSV digests differ from the earlier retrieval. **New cash-source vintage**, not byte-identical reproduction. Nevertheless all 12 July–September aggregate cash comparisons and four June–September stock totals agree with the earlier retained results to the cent (largest floating representation discrepancy less than R$0.000002). This checks those aggregate totals, not unobserved row-level equality or original release vintages. The selected stock set contains 240 issue-month records; cash set contains 2,400 sales, 3,821 early, 5 maturity and 13 coupon rows. All selected reported quantities have two decimal places. No duplicate stock keys or sign flags. Month/label/maturity exact join; never sum unlike security units.

## Executed findings

Monetary amounts in BRL billions; reporting residual separately in BRL. Continuing-key decomposition uses reported PU, not V/Q and not market price. Delta V = mean(P)*delta Q + mean(Q)*delta P + delta(V-PQ). Boundary contribution is change in the sum of reported stock values, not an imputed endpoint balance.

| Month | Continuing quantity component | Continuing accrual-PU component | Reporting component (BRL) | Boundary change | Total stock change | Net cash |
|---|---:|---:|---:|---:|---:|---:|
| July | 7.822260 | 1.965869 | 66.34 | 0 | 9.788129 | 7.373061 |
| August | 10.845549 | 1.612256 | -5.42 | -12.723042 | -0.265237 | -2.212732 |
| September | 4.818953 | 2.537948 | -126.29 | 0 | 7.356901 | 4.825833 |

Three distinct facts emerge:

- Stock changes reflect new net quantities **and** changes in issuance-rate accrual PU, not market-price returns. The aggregate cash/stock residual (2.415068, 1.947495, 2.531068bn) is not identical to the continuing accrual-PU effect. The quantity component uses average stock PU rather than realized settlement prices, coupons/contractual payments are separate, and boundary cash and reporting precision matter.
- August's near-flat total stock concealed R$12.458bn growth among continuing securities and R$12.723bn removal from the reported opening sum for two IPCA-linked issues maturing August 15. Reported associated redemption/coupon cash was R$12.751bn. These are contractual boundary records, not evidence of reduced risk appetite or a verified zero closing balance.
- There are 179 continuing issue-month comparisons (61/59/59); 176 are eligible for the reported-quantity diagnostic, excluding one amortizing Educa+ issue in each month. Every eligible residual is within 0.1 units: 60/58/58. This is consistency of reported quantities for the observed periods, not inferred true precision or verified zero unreported activity. All eligible comparisons have at least one category without a reported row. For example, July Selic 2031 quantity residual 0.05 units; its opening-PU valuation is R$961.77. August Selic 2028 has no recorded sales row and a 0.01-unit residual. Sum absolute residuals monetized at each issue's opening PU: R$961.88, R$195.75 and R$591.35, respectively; never sum quantities across securities. No causal interpretation.

The three excluded amortizing Educa+ 2030-12-15 observations record maturity-category cash of R$21.273m, 21.052m and 20.773m. [Official rules](https://www.tesourodireto.com.br/sobre-o-tesouro/regras-e-regulamento) distinguish monthly income payments for Educa+/RendA+ from single principal payment and coupon-only payments. Treat amortization as a separate contractual cash mechanism; maturity-category quantity is not necessarily quantity retired. The prior protocol excluded those comparisons from ordinary retirement inference.

## Product implications

The portable method can now separate changes in asset ownership exposure from changes in the accounting unit value and contractual exits. For ordinary financial analysis use exact issue identity, endpoint membership, actual settled quantities and cash types, and reporting residual. Interpret an accrual-PU contribution as accounting change only: interest, indexation, contractual adjustments, reporting conventions or other components require further qualification. For belief/action questions distinguish remaining eligibility, stock denominator, purchase/withdrawal, and maturity. No observer-level motives, causal response or market risk measurement. Native skill does not require a new runtime or this research runner for routine qualitative inquiries.

The previous Western/Vedic hypotheses remain distinct and untested by these data; no fitting to this spent panel or modification to frozen prospective studies. Next examine payout-specific quantity convention and issue availability; then choose a genuinely discriminating observation for exposure-conditioned financial behavior. October remains publication-only. Equity adjustment, DI/IRS, direct participant measures and native-host gates remain independent.
