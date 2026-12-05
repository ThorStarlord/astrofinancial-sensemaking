# Market-valued patrimonial exposure

As of 2026-12-04; base 850379506ad28b0860f5a4af69494efd9cad4122 (v0.5.19). **Executed retrospective reference valuation, not portfolio performance, identified behavioral effects or a celestial test.** [Protocol](PROTOCOL.md), [runner](study.py), [result and receipts](result.json), [hosted run 47467637774](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47467637774), job 145508289935, revision 9b57775ca60b43a61751ab351ce6f9e8d844e66e.

Question: what does market repricing add to the accounting and opportunity analysis of accumulated holdings?

## Sources and clocks

Reuse the actual [stock/cash inquiry](../issue-stock-reconciliation-v1/README.md) and [quote/opportunity inquiry](../exposure-opportunity-v1/README.md). Six official aggregate Treasury resources, ODbL 1.0, all byte-identical to the corresponding prior retrieved CSVs. All 16 comparisons to four monthly stock totals and 12 monthly cash amounts match to the cent. Selected 240 stock rows, 2,400 sales, 3,821 early, 5 maturity and 13 coupon rows; 236 price rows on June 30, July 31, August 31 and September 30 (60/60/58/58), positive base PU, no duplicate key. No raw source records or person-level data retained.

The [official stock metadata](https://www.tesourotransparente.gov.br/ckan/dataset/4d4dac3b-96d2-4011-92c9-ddf7d8392622/resource/ca43792c-5580-47d4-9eb5-fae55dce0ce0/download/estoquedotesourodireto-metadados.pdf) describes accrual at issuance rates, not market valuation, despite the ambiguous stock-value field description. Reference month is MM/YYYY without precise time. The [price dictionary, p. 2](https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/1a8eb2e3-4902-4a38-a1eb-6410f23d90de/download/Taxa.pdf) distinguishes D0 PU Base Manha intended for marking holdings to market from D+1 purchase/redemption quotations. Apply exact calendar month-end morning reference price to monthly reported quantity; do not represent it as an authenticated contemporaneous closing stock or executable liquidation price. Stock data are subsequently released; not a historical point-in-time trading signal. [Official Reserva methodology, p. 5](https://www.tesourodireto.com.br/documents/d/guest/calculo-da-rentabilidade-dos-titulos-publicos-ofertados-no-tesouro-direto-tesouro-reserva-lft-td1) states it trades at par, without ordinary marking to market. Exclude it from the market-price sum and report separately. No assumed equality of its accounting stock and redemption balance.

## Endpoint valuation

BRL billions. Use exact label/maturity/date and the previously qualified RendA+ label-only mapping as separate views. Exact view covers 52/52/50/50 stock rows; alias view 60/60/58/58. The latter matches every reported stock row except the par product, not every investor or portfolio. No missing dates filled, no substitute conventional Selic price.

| Month | Total reported accrual | Matched accrual (alias view) | Reference mark | Mark minus accrual | Matched share of reported stock | Unmarked Reserva |
|---|---:|---:|---:|---:|---:|---:|
| June | 262.469 | 258.965 | 242.700 | -16.266 | 98.67% | 3.504 |
| July | 272.257 | 267.167 | 250.230 | -16.936 | 98.13% | 5.090 |
| August | 271.992 | 265.498 | 252.302 | -13.196 | 97.61% | 6.494 |
| September | 279.349 | 271.885 | 263.218 | -8.668 | 97.33% | 7.463 |

All four covered marks are below comparable accounting values. In July the gap is -6.339% of covered accounting stock; September -3.188%. This is a comparison of two valuation bases, not realized losses, profits, wealth distribution or true total return. Largest absolute issue gaps in July: IPCA+ 2035 -R$4.155bn, IPCA+ 2045 -R$3.786bn. Long nominal Prefixado 2032, chosen by largest June stock among conventional zero-coupon nominal titles, has reported accrual R$8.238bn versus mark R$8.022bn in June and R$10.636bn versus R$10.613bn in September. Changes mix repricing and stock quantity. Nominal and real yields, remaining maturity, coupons, amortization and inflation indexation have different exposures; no duration/DV01 derived from the gap.

## Continuing-stock comparison

Use only keys marked at both endpoints. Two August maturity exits are not imputed zero or included in continuing changes. Decompose mark change = mean market PU * delta Q + mean Q * delta market PU; separately compare reported accrual decomposition including reporting residual. The two-price contribution is neither an identified yield-shock effect nor a return with cash entitlements.

| Month | Common keys | Market quantity component | Market PU component | Market change | Accrual change | Change in valuation gap |
|---|---:|---:|---:|---:|---:|---:|
| July | 60 | 6.107 | 1.424 | 7.531 | 8.201 | -.671 |
| August | 58 | 9.373 | 5.369 | 14.742 | 11.055 | 3.688 |
| September | 58 | 3.939 | 6.977 | 10.916 | 6.387 | 4.529 |

August endpoint population changes: the two July-matured-in-August securities had combined July accrual R$12.723bn and reference mark R$12.671bn; they do not appear in August stock. Continuing-market growth is not total-program growth. Prior contractual payment evidence remains separate. September market-price contribution exceeds quantity contribution; does not prove portfolio returns or participant profit.

## Same-numerator exposure intensity

For each transition include cash only on the same opening marked issue set, including maturities where present. Compare identical numerators against comparable accrual and marked denominators. Report excluded cash separately; here purchase and early cash exclusions are all Reserva. Coupon and maturity amounts retained separately in result. No pool of unlike quantities.

| Month | Covered purchase cash (R$bn) | Purchase/accrual % | Purchase/mark % | Covered early cash (R$bn) | Early/accrual % | Early/mark % |
|---|---:|---:|---:|---:|---:|---:|
| July | 9.876 | 3.814 | 4.069 | 3.703 | 1.430 | 1.526 |
| August | 13.334 | 4.991 | 5.329 | 4.057 | 1.519 | 1.621 |
| September | 7.496 | 2.824 | 2.971 | 3.544 | 1.335 | 1.405 |

All marked denominators are lower, hence these ratios are mechanically higher. It is a denominator effect, not a behavioral change; cash can include newly acquired quantities and participant eligibility is unknown. Do not describe either ratio as risk-weighted exposure, turnover of initial holdings or liquidation hazard.

## Product implication

The portable method must distinguish contractual accounting accumulation, market-reference valuation, cash realization, and the quantity base to which a price change is applied. A change in price on fixed quantities is a distinct observable from a change in quantities, and the two can have opposite directions. Mark-to-market is not equivalent to interest-rate risk measurement: matched term structure, cash-flow schedule and shock definition would be required for sensitivity, and actual actor-level holdings/eligibility for behavioral transmission. Do not equate security exposure with risk-bearing capacity across people's entire wealth or liability structure.

Keep the empirical result separate from independent Western/Vedic symbolic interpretation. No astrological fit on this spent panel, no change to frozen prospective studies. October stock rows remain unavailable. Exact intraday stock clock, original release vintages, actual orderable menus/lot eligibility, full participant exposure, market-return series and independent DI/IRS/equity/native-host gates remain open.


## Integrated Copom follow-up: repricing versus action

[Hosted run 47467749554](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47467749554), job 145508654574, revision 08bd9dd3e7c286fdc6d81bae27a3d5dcbe33b807. [Retained event result](integrated-event-result.json). All six data digests identical and endpoint/transition results reproduced exactly. This is a post-result descriptive extension, not independent replication. Choose both Copom events inside the July–September stock-transition period (280 and 281); retain the already selected 2028 and 2032 nominal issues from the prior repricing study, not new outcome-selected instruments. Match event identity, reference dates, five subsequent cash dates and yield changes. Use latest reported stock reference month strictly before the first pre-event cash date: June for August (pre-window begins July 29), August for September (pre-window begins September 9). These are retrospective quantities, not known point-in-time event holdings. Do not use a later-in-window stock to mark earlier exposure.

### Independent financial analysis

Both cuts were 25 bp and matched both surveyed pre-decision medians. August base0 next-target revision -0.25 pp, base1 unchanged; September both -0.25 pp. Offered-yield changes from decision morning to next morning and corresponding D0 base-PU changes on constant prior-reference quantities differ:

| Event | Issue | Yield change (bp) | D0 PU decision to next (BRL) | Fixed-quantity reference price change (BRL m) |
|---|---|---:|---:|---:|
| Aug 5 | 2028 | +8 | 833.64 to 833.25 | -2.009 |
| Aug 5 | 2032 | +10 | 484.91 to 482.90 | -33.913 |
| Sep 16 | 2028 | -4 | 847.44 to 848.26 | +4.134 |
| Sep 16 | 2032 | -15 | 492.49 to 496.16 | +73.097 |

These price movements are consistent with ordinary inverse price/rate mechanics for fixed-rate zero-coupon securities. The long issue has a longer remaining term and larger prior-reference stock; larger monetary changes do not isolate duration or a shock. Compare the same issue's five-day settled quantities: 2032 purchases 262,025.21 to 323,079.60 (Aug) and 353,395.61 to 360,349.11 (Sep); early redemption 67,471.29 to 51,360.78 and 40,614.17 to 34,896.16. Both purchase quantity increases and early-quantity decreases coexist with opposite reference price changes. The full program's net voluntary cash fell both times; short-issue purchase comparisons are unavailable. No claim about actual holding-period wealth change, a linked participant, identified policy surprise or risk-induced transaction. Quote date, order, settlement, stock reference and stock publication are distinct. The [prior integrated synthesis](../integrated-synthesis-v1/README.md) supplies all retained survey, offered yield, cash and geometry provenance.

### Independent Western tropical reading

Use the pinned Swiss Ephemeris Moshier apparent geocentric reference at 21:30 UTC, not an authenticated policy announcement instant. August Mercury in Cancer (114.601°), Saturn in Aries (14.664°), separation 99.938°: outside the existing six-degree square screen, not a square under that convention. Moon Taurus (40.851°), fixed modality and exaltation sign; Saturn in fall sign. A symbolic proposition concerns persistence of an existing orientation or negotiating around security rather than the sign of asset-price change. September Mercury Libra (190.157°) opposite Saturn Aries (12.649°), separation 177.508°, within 2.492° of exact opposition; Moon Sagittarius (242.428°), mutable modality. The traditional Mercury/constraint interpretation motivates a competing question about deliberation, information revision or disciplined clarification. This does not predict price direction or measure actual belief. Rulers beyond available bodies, houses, exact dignity strength and full mundane chart are unqualified; do not add them.

### Independent Vedic Lahiri reading

August Budha Cancer (90.370°), Shani Pisces (350.432°), Chandra Aries (16.620°). Inclusive directed counts from Shani to Budha and Chandra are five and two, outside the selected 3/7/10 graha-drishti convention. Do not import the Western fixed-Moon or exaltation reading into the sidereal chart. September Budha Virgo (165.925°, own/exaltation sign), Chandra Scorpio (218.195°, debilitation sign), Shani Pisces (348.416°). Shani's seventh sign contact reaches Budha, not Chandra. This separately motivates an interpretation of discrimination/judgment under constraint, not a market-direction forecast. No complete dispositor paths, cancellation, Shadbala, houses, Lagna or Dasha. Western opposition and Vedic directed seventh contact share underlying geometry; not independent confirmations.

### Discriminating propositions and limits

The conventional price/rate mechanism already accounts for the sign of each nominal issue's reference-price move. The same-direction quantity behavior despite opposite repricing challenges a simplistic positive-mark-to-inflow story (not a causal test). A future Western symbolic proposition might compare persistence of a pre-existing same-target judgment under a fixed versus mutable Moon context; a distinct Vedic proposition might compare fixed-horizon judgment dispersion/revision under directed Shani–Budha contact versus no contact. Preserve ordinary information composition, prior target expectations, rate-risk exposure, product menu, liquidity and contractual eligibility as rival mechanisms. Evaluate only on independent, prespecified event support with actual participant or qualified aggregate outcomes and measured prior exposure; include conventional main effects and opportunity-matched comparisons. Do not pool these two cases, equate symbolic features to predictive signals, or fit on the spent sample. The material feedback link (repricing -> accessible wealth/liquidity -> subsequent action) specifically remains unmeasured. Two different symbolic interpretations plus aligned data improve the question, not the evidence tier for astrology.
