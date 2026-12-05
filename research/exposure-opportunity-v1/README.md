# Exposure-conditioned choices and observed opportunity

As of 2026-12-04; base 1c0c2143e52bcebfc7b01649a68b2db901b36984 (v0.5.18). **Executed retrospective descriptive inquiry, not choice identification or a celestial test.** [Protocol](PROTOCOL.md), [runner](study.py), [actual result and receipts](result.json), [hosted run 47460740631](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47460740631), job 145485384070, revision 50af827f2dfb20968ec3565097687087c7aa413b.

Question: what can we infer about financial behavior when a product can remain owned or quoted even after purchases stop, or actual purchases occur outside the observed price feed?

## Source and population qualification

Reuse actual July–September 2026 stock and cash resource loaders from the [exact-issue inquiry](../issue-stock-reconciliation-v1/README.md). Stock, sales, early and maturity files have the same SHA-256 digests as that study. The [official quote resource](https://www.tesourotransparente.gov.br/ckan/dataset/taxas-dos-titulos-ofertados-pelo-tesouro-direto) was reacquired, with a different digest from the older market-repricing study; no claim of byte-identical replay. Five official Treasury aggregate sources, ODbL 1.0; no raw records or person-level data retained. Selected 240 stock, 2,400 sales, 3,821 early, 5 maturity and 3,836 daily price rows, all 12 monthly stock/cash comparisons agree exactly to the cent. Quote rows cover 23/21/21 observed reference dates, 60/60/58 exact issue-month keys; both purchase and redemption PU positive on every selected row, no duplicate date/key. This does not certify all venue sessions, historical executable purchase menu, account access or original publication time. The [dictionary, pp. 1–2](https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/1a8eb2e3-4902-4a38-a1eb-6410f23d90de/download/Taxa.pdf) confirms the D+1 purchase/redemption and D0 base conventions and subsequent publication. No intraday or matched order-date inference.

The [2026 product-roll explanation](https://www.tesourodireto.com.br/b/novo-rol-de-titulos-do-tesouro-direto-2026) says ordinary Selic has one purchase offering from 2026 and describes discontinuing contributions without removing existing holdings. The page's visible publication metadata predates the stated 2026 policy; use it as a currently retrieved explanation, not proof of first availability or uninterrupted historical rule. [Educa+ rules](https://tesourodireto.com.br/b/invista-na-educacao-com-o-educa-) specify a 60-day restriction per purchase lot, not a restriction on the whole account after a new purchase. [Reserva](https://www.tesourodireto.com.br/tesouro-reserva) has a distinct distribution channel (Banco do Brasil in the retrieved product description), and [official notices](https://tesourodireto.com.br/como-investir/avisos) identify a July 31 price-opening disruption and September 23 Reserva interruption/normalization. These are actual alternative explanations for access and timing; no assumption that the current product channel applies to every historical account/day or that a complete suspension log was acquired.

## Executed exact-identity comparison

Each row below counts issue-months, not independent investors or trials. The key union is 69, 69, 67; 61, 61, 59 opening stock keys. Eight quote-only long-label RendA keys per month have no exact stock/flow label counterpart. "Reported purchase" means positive observed settled cash. "No reported purchase" means absence of a positive cash record, not observed rejection. Ratios use only keys with positive opening stock; every observed sale and early flow has a matched opening key.

| Month | Positive quote + purchase | Positive quote + no reported purchase (opening stock keys) | Purchase without exact quote | Share of opening stock in quoted/no purchase |
|---|---:|---:|---:|---:|
| July | 28 | 24 | 9 | 60.31% |
| August | 28 | 24 | 9 | 57.87% |
| September | 28 | 22 | 9 | 52.91% |

70 of 181 opening issue-months have positive purchase PU but no purchase reported; 69 have early redemption records, total R$5.032bn. Both purchase and redemption prices are published even for the legacy IGPM+ class, whose no-new-sale status is explicitly described in the official dictionary. A positive purchase price is not an orderable offering flag.

111 issue-months have reported purchases, 84 with exact positive quotation match, 27 without exact match. The latter total R$5.931bn of R$35.440bn purchases (16.73%); 24 RendA+ issue-months and three Reserva issue-months. The quote source calls the former 'Tesouro Renda+ Aposentadoria Extra', while stock/cash uses 'Tesouro Renda+'. No Reserva quote label. The [official price history](https://tesourodireto.com.br/produtos/dados-sobre-titulos/historico-de-precos-e-taxas) uses the long RendA title, supporting a bounded label-only sensitivity, not an inferred conversion-date mapping. Preserve this primary exact-label result.

### Same-type contrast: ordinary Selic

Across all 65 observed reference dates, Selic 2029-03-01 and 2031-03-01 both have positive published purchase and redemption prices. The 2029 security has no reported purchase in any selected month but reported early cash R$315.53m, 344.08m and 317.37m. The 2031 security has purchases R$4.180bn, 5.373bn and 3.766bn and early redemptions R$1.389bn, 1.589bn and 1.492bn. The offering-roll explanation and settlement observations together strongly motivate menu constraint as an ordinary rival to preference. This does not establish the exact historical menu on every date. Do not infer that holders preferred 2031 because they did not buy 2029.

### Opening-exposure intensities

| Month | Reported purchases/opening accrual stock | Early cash/opening accrual stock | Quoted/purchased keys: early cash/stock | Quoted/no-purchase keys: early cash/stock |
|---|---:|---:|---:|---:|
| July | 4.445% | 1.508% | 2.160% | 1.121% |
| August | 5.511% | 1.611% | 2.245% | 1.153% |
| September | 3.224% | 1.442% | 1.844% | 1.001% |

The quoted/purchased group shows higher early cash intensity each month; this grouping is defined by an observed outcome and is endogenous, not causal. Stock sizes, duration, contractual maturity, product menu, intra-month acquisition, holder composition, and eligibility differ. August includes two contractual maturity boundaries (not voluntary exits); prior exact-issue findings remain intact. The source result retains exact product-label groups; median same-issue quantity ratios are not pooled quantities. Field names purchase_reported_rows / early_reported_rows in summary count issue-months with reported source contributions, not individual CSV rows. No reported contribution is zero in the sum, not verified zero activity.

Reserva alone has R$4.733bn of purchases outside this quote feed. Its gross same-issue purchase/opening quantity intensities decline 50.80%, 32.62%, 19.52%; early quantity intensities 7.26%, 6.43%, 5.81%. These ratios reflect a rapidly expanding product with different distribution/settlement arrangements. They are not individual turnover or proof of falling appetite for liquidity. The exact opening-stock denomination and within-month flows make them interpretable without aggregating unlike units.

## Reconciliation with integrated astrofinancial investigation

Recover the [September Copom case](../integrated-synthesis-v1/README.md): observed rate reduction, same-target survey revisions, offered-yield declines and net voluntary cash decline refer to different reference clocks and populations. The present calendar-month comparison does not measure that event's choice set or individual exposure. The earlier tropical Mercury–Saturn opposition and Lahiri directed Shani-to-Budha contact remain separately interpreted symbolic observations at a declared reference instant, with no causal link. This inquiry adds ordinary rivals to any persistence/revision hypothesis: source identity, changing issuer menu, restricted holding lots, provider access and contractual cash. A future independently prespecified comparison would condition on an actually dated available menu and eligible lots, compare same target and horizon, and separate changes in information interpretation from observed purchase or redemption decisions. It needs actual opportunity/eligibility and independent outcomes. No fitting on this spent sample, no claim of psychological measurement, no trading recommendation.

## Method retained

Extend [portfolio allocation](../../skills/astrofinancial-sensemaking/references/portfolio-allocation.md) with the distinction between observed quote, available offering, actor eligibility, ownership exposure and actual action. No new portable runtime or mandatory sequence. Actual complete historical day-by-day menu and lot eligibility remain unavailable; aggregate opening quantity is not an eligible-holder denominator. Existing adjusted equity, DI/IRS, native-host and prospective gates unchanged. The next independently valuable source task is exact endpoint market-value coverage: qualify D0 base price and compatible dated stock quantities, disclose product-specific non-marking and coverage, not a portfolio return. Do not infer or backfill missing exposures.


## Explicit RendA+ naming sensitivity (post-result follow-up)

[Hosted run 47460910511](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47460910511), job 145485945338, revision 0e370e7c748578d5a708278736af8eb603c7498d, succeeded with all five source digests identical to the initial run and all 12 aggregate checks still exact. [Retained sensitivity](renda-alias-result.json). Apply only the long-to-short RendA+ label mapping supported by the official price-history naming; require the exact reference month and stated maturity, opening stock, positive purchase cash, positive purchase quote and no exact-label collision. No fuzzy matching or conversion-year transformation. All eight maturities (2049-12-15 through 2084-12-15 at five-year intervals) match in each month: 24 issue-months and R$1.198bn purchases. After this separate sensitivity, 108 of 111 purchased issue-months have a positive quote match; the three remaining records are Reserva with R$4.733bn purchases (13.36% of total). Do not infer a missing market price for Reserva or substitute conventional Selic prices; its product structure and channel differ. The original exact-label analysis remains primary, and this follow-up is not independent evidence.
