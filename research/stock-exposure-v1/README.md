# Stock exposure and aggregate holder base

As of 2026-12-04; continuation of integrated synthesis v1 (23482d9e74651ea3fc2492d2fd452074cd7f8003). Executed retrospective aggregate comparison, not an independent replication, new celestial test or individual behavior study. Question: does settled cash allocation identify changing wealth exposure or willingness to bear risk?

## Actual source scope

The [official stock catalog](https://www.tesourotransparente.gov.br/ckan/dataset/estoque-do-tesouro-direto) and [dictionary](https://www.tesourotransparente.gov.br/ckan/dataset/4d4dac3b-96d2-4011-92c9-ddf7d8392622/resource/ca43792c-5580-47d4-9eb5-fae55dce0ce0/download/estoquedotesourodireto-metadados.pdf) identify the type/maturity/month, PU, quantity and value fields; monthly CSV, accrual at issuance rates, not market valuation. The dictionary's general periodicity label says daily, but reference field and resource say month. Generally released in the second subsequent month; revisions possible. The exact CSV download initially returned DNS failure in the container and was inaccessible through web retrieval. A subsequent isolated GitHub Actions run acquired and inspected the actual licensed CSV; see source qualification below.

Use the five consecutive published Treasury releases June–October 2026, with June as the opening stock for four transitions, not selected for outcomes. [Published observations and source URLs](published-aggregates.json) preserve the published dates and known modifications, nominal BRL billions rounded to one decimal, and integer active/registered counts. Public factual numbers only, no reproduced article text or person-level records. Current retrieved versions, not authenticated original release vintages. The October press article has an inconsistent prior-year month label and erroneous parenthetical description of prefixados; do not use either claim. June group stocks sum to 262.4 versus rounded total 262.5; preserve rounding. Inconsistent maturity-profile month labels in the July/August articles are excluded. Active refers to persons currently holding balances in these publications; do not equate it to the individual-record dataset's activity indicator or sum registrations across intermediaries.

Reuse [previous monthly cash aggregates](../portfolio-allocation/monthly.json) (Treasury ODbL; [notices](../portfolio-allocation/DATA-NOTICES.md)), through the same October cutoff. Treasury press releases report net issuance after redemptions/contractual payments; verify actual amounts, not assume category semantics. Compare purchases, sum of early/maturity/coupon, and net to rounded published totals. All 15 comparisons match within 0.00501bn; this is independent publication cross-check of the same underlying Treasury data, not independent measurement of outcomes. The initial comparison uses published rounded aggregates, not source-level rows. Execute [replay](replay.py) offline from repository root.

## Executed observations

Nominal BRL billions. June anchor stock 262.5, active 3,689,486 and registered 35,853,678.

| Month | End stock | Purchases | Early | Maturity | Coupons | Recorded net | Stock change | Change minus net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| July | 272.3 | 11.666 | 3.959 | .021 | .313 | 7.373 | 9.8 | 2.427 |
| August | 272.0 | 15.004 | 4.387 | 12.566 | .263 | -2.213 | -.3 | 1.913 |
| September | 279.3 | 8.770 | 3.923 | .021 | 0 | 4.826 | 7.3 | 2.474 |
| October | 285.2 | 10.557 | 7.669 | .021 | 0 | 2.867 | 5.9 | 3.033 |

All four aggregate stock changes differ from recorded net cash; positive residuals about R$1.9–3.0bn. Endpoint rounding alone creates up to roughly R$0.1bn uncertainty in total monthly change. Residual combines accrual, differing cash/competence basis, possible coverage, timing and revisions; it is neither observed interest income nor market revaluation. No full accounting reconciliation without issue-level stocks, quantities, accrual and payout schedules.

August demonstrates maturity versus voluntary choice: stock falls R$0.3bn while net cash is -R$2.213bn; R$12.566bn recorded maturity cash, concentrated in inflation-linked securities, is not discretionary exit. Inflation-linked stock fell from 136 to 128bn; conventional and payout types are grouped only to match the published indexer aggregates. Selic-linked stock rose 5.2bn and fixed rose 2.5bn. The monthly group categories are compositional; not same-investor switching.

### Opening-stock denominators

Early redemption cash / previous month-end reported accrual stock (%). Crosswalk Selic + Reserva, IPCA + payout + legacy IGP-M, fixed. Do not sum physical quantities across securities; these are gross currency ratios, not eligible-holder hazard, duration risk, or portfolio return. Newly bought securities, product changes and restrictions can make opening stock an imperfect exposure denominator.

| Month | Selic-linked | Inflation-linked | Fixed |
|---|---:|---:|---:|
| July | 2.687 | .703 | 1.271 |
| August | 2.907 | .740 | 1.224 |
| September | 2.623 | .592 | .975 |
| October | 3.984 | 1.880 | 2.133 |

October ratios increased across all three groups compared with September; Selic-linked largest in every observed month. This is a descriptive intensity comparison, not proof of changing risk appetite. Shorter holding periods, liquidity and product eligibility, different coupon/maturity mixes, newly issued product supply and redemption pricing are rivals. Cash stock denominators are not risk-weighted exposures. No causal fit or event-time inference from four monthly transitions.

### Holder population

| Month | Active holders | Registered | Stock / active (BRL, approximate) |
|---|---:|---:|---:|
| June | 3,689,486 | 35,853,678 | 71,148 |
| July | 3,808,491 | 36,124,180 | 71,498 |
| August | 3,832,453 | 36,439,397 | 70,973 |
| September | 3,924,677 | 36,746,622 | 71,165 |
| October | 3,987,860 | 37,097,172 | 71,517 |

June to October stock +8.65%, active +8.09%, mean accrual stock/active +0.52%; the ratio is not median balance, typical holder's wealth change or within-person accumulation. August active +23,962 despite negative net cash. Holder count change is net population change, not gross entry, and operations are not people. Distinguish extensive (holder count) from intensive (balance/exposure) margins; no panel linkage, demographics inference or causal attribution.

## Interpretation and portable capability

The empirical case shows why observed settlement cannot alone identify a change in risk bearing or collective subjectivity. A future ordinary mechanism would separate eligible prior quantity, purchases, voluntary redemptions, maturity and payout, and accrual PU changes on the same exact issue. For same-issue Q and accrual PU, the symmetric stock identity decomposes change into quantity and accrual-value components; neither equals market-price return. A matched quantity residual may expose settlement or coverage differences rather than hidden behavior. For a question about belief-to-action, first measure information exposure, target-specific belief and actual choice separately. Aggregate active counts cannot identify these links.

Western/Vedic symbolic timing hypotheses from the prior integrated case remain untested. These monthly aggregate stocks are not event-time participant observations and cannot validate those hypotheses. A new prospective study needs independent support and prespecified outcomes; do not retrofit this four-transition comparison. Original equity/DI/IRS, precise ephemeris, native host and December/Dec–Feb frozen study gates remain. The new stock denominator method extends the existing portfolio allocation reference without a required runtime.

Next: the source acquisition below establishes actual issue/month records through September. Qualify comparable quantities, stock PU precision, cash/stock reference timing and full payout identities from existing cash sources. Preserve null/absent cases; no daily interpolation, private records, or claim of complete exposure reconciliation before these inputs.


## Actual CSV source recovery (same session)

[Hosted run 47459222203](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47459222203), job 145480319944, source revision 30d5622af7a5e87e92d2240ae10e0370330cf583, succeeded. [Receipt](stock-source-receipt.json) and [research-only source probe](stock_probe.py) preserve the source URL, exact digest, metadata identity, encoding, actual headers and aggregate diagnostics. Secretaria do Tesouro Nacional, Estoque do Tesouro Direto, ODbL 1.0; no raw records or person-level data published. The 722,496-byte CSV has 9,193 rows from 2002-01 through 2026-09 (resource modified Nov 16), NOT October. Selected June–September 240 rows (61/61/59/59), no duplicate issue-month keys or sign flags; observed max absolute reported V minus PU*Q residual R$94.58143872, so do not assume an exact underlying quantity or PU precision. Six actual fields: Tipo Titulo, Vencimento do Titulo, Mes Estoque, PU, Quantidade, Valor Estoque. Nine observed title labels, including Reserva and separate payout products.

All 16 total/group comparisons for June–September match published stock values within R$0.05bn, consistent with one-decimal rounding. Exact aggregate stocks: R$262.469033bn, 272.257162bn, 271.991925bn and 279.348825bn respectively. The original rounded five-month crosswalk is retained; October remains publication-only, not assumed missing-zero or backfilled. The stock source is qualified for the observed schema, coverage and aggregate values, not yet for matched issue quantity changes, accrual decomposition, contractual schedules or point-in-time vintages. No new astrofinancial test.
