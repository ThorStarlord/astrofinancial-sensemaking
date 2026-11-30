# Corporate-action contamination: a real-data boundary for fixed-axis v1

Record BR-2026-11-06, 2026-11-30. Base `8c23bdf58dbb5df129ddcf06400bb61f8eb8545a`. Prior [PR #7 canonical validation](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46511353537) passed. Follow [fixed-axis v1](../fixed-axis-v1/README.md) and [input re-entry](../fixed-axis-reentry/README.md). Preserve frozen model, calendar, outcomes, family and split. The question is whether conventional corporate actions can mechanically contaminate the apparent fixed-sign peak/volatility relation, and whether an accessible research dataset can remove that problem.

## 1. New candidate, not yet a qualified dataset

[FURG BovDB v3](https://github.com/Ginfofinance/BovDbV3repository) documents a research-oriented SQLite database, licensed by its authors CC BY-NC 4.0, with claimed coverage from 1995 onward. Direct inspection of its [data dictionary](https://github.com/Ginfofinance/BovDbV3repository/blob/main/docs/data-dictionary.md) and [query code](https://github.com/Ginfofinance/BovDbV3repository/blob/main/src/bovdb/queries.py) shows that adjusted close is raw close divided by factor, documented for splits, reverse splits and bonuses; cash dividends/JCP are not established as included. Actual dates and rights of underlying source data remain to be verified for private noncommercial use. No raw dataset redistributed. The [official download instructions](https://github.com/Ginfofinance/BovDbV3repository/blob/main/BovdbV3/link_database.txt) point to a Dropbox RAR archive, not a database committed to GitHub. Attempted the advertised mirror and Harvard Dataverse metadata endpoint with local requests; both failed DNS. Opening the Dropbox and [BovDB v2 DOI](https://doi.org/10.7910/DVN/TMB4IG) through web retrieval also failed. V2 is described as ending in 2024; it cannot supply the entire frozen 2024–25 period. No archive bytes, schema, actual data coverage or market fit obtained. Do not run a large download blindly in hosted CI or mistake a software license for a complete upstream data-rights qualification.

If the archive becomes available on an authorized host, inspect its schema read-only before using the documented SQL (adapt column names only after inspecting the actual database):

```sql
SELECT t.cd_ticker, p.date, p.close, p.factor
FROM price p JOIN ticker t ON p.id_ticker = t.id_ticker
WHERE t.cd_ticker IN ('BBAS3','PETR4')
  AND p.date BETWEEN '2024-01-02' AND '2025-12-30'
ORDER BY t.cd_ticker, p.date;
```

Check exact ticker identity, unique positive finite observations on all 501 sessions, nonzero positive factors, split treatment, cash distributions and explicit total-return or price policy. Do not assume that the database includes IBOV; obtain a separately qualified true index series. The B3 public hub [expressly restricts automated collection](https://www.b3.com.br/pt_br/dados/hub-de-dados-publicos/); no automated B3 data acquisition attempted. Prior Lummios route remains contingent on authorized credentials and terms. No registration, purchase or credential request undertaken.

## 2. Actual BBAS3 split witness

[BB's Investalk publication, 8 April 2024](https://investalk.bb.com.br/noticias/mercado/banco-do-brasil-anuncia-split-de-acoes-saiba-o-que-significa) identifies April 15 as record date and April 16 as first ex-split session, two shares for each old share. [InfoMoney's contemporaneous final-close report](https://www.infomoney.com.br/mercados/bbas3-banco-do-brasil-puxa-perdas-dos-grandes-bancos-apos-desdobramento-de-acoes/) gives April 15 close R$56.46 and April 16 close R$27.91; the comparable prior close on new share basis is R$28.23. These are isolated published observations, not an acquired price panel.

| Calculation | Unadjusted | Split-adjusted |
|---|---:|---:|
| Simple return | -50.5668% | -1.1335% |
| Log return | -0.7045473753 | -0.0114001947 |

Arithmetic: raw ratio 27.91/56.46, adjusted ratio 2*27.91/56.46; log-return difference exactly log(2). Absolute log-return magnitude ratio approximately 61.8. No claim about any additional same-date entitlement beyond the stated split adjustment.

The recovered v1 ephemeris puts the April 16 Moon in tropical Leo (fixed), Lahiri Cancer (cardinal). This target is in the original training set. Hence raw-price ingestion would place an artificial large negative/absolute return into the tropical fixed category but not the Lahiri fixed category. In addition, the unadjusted jump enters the observed 20-session rolling absolute-return feature at feature closes April 16 through May 14 and five-session momentum April 16 through April 22. Ten eligible centered-extremum windows (April 9 through April 22 target dates) span the split boundary. Four tropical-fixed and four Lahiri-fixed target windows span it. A window spanning a boundary is susceptible to a label change, not proof that its label changes. No price outcomes for the remaining windows were obtained. This is real financial arithmetic with astronomy joined at the original scheduled close, not a model estimate or a peak-frequency result.

## 3. PETR4 cash-entitlement exposure

From [Petrobras investor relations, PETR4 preferred-share rows](https://www.investidorpetrobras.com.br/acoes-dividendos-e-dividas/dividendos-e-jcp/), group installments by the local shareholder position date in 2024–25, not payment date or ADR record date. The ex-date below is derived as the following session in the frozen v1 calendar (not an independent calendar certificate). For example, [April 2024 SEC filing](https://www.sec.gov/Archives/edgar/data/1119639/000129281424001564/pbr20240425_6k1.htm), [June 2024 filing](https://www.sec.gov/Archives/edgar/data/1119639/000129281424002043/pbr20240513_6k.htm), [December extraordinary filing](https://www.sec.gov/Archives/edgar/data/1119639/000129281424004291/pbr20241121_6k1.htm), [December regular filing](https://www.sec.gov/Archives/edgar/data/1119639/000129281424004095/pbr20241107_6k.htm) and [August 2025 issuer release](https://agencia.petrobras.com.br/w/institucional/conselho-de-administracao-da-petrobras-aprova-pagamento-de-dividendos-e-jcp-no-valor-de-r-8-6-bilhoes) corroborate specific dates. This is a bounded event calendar from the issuer's displayed history, not a certified complete corporate-action ledger or a reconstruction of adjusted prices. No dividend amounts copied into a price panel; tax and payment-time indexation conventions remain unresolved.

| Position date | Ex-session | v1 target partition | Tropical Moon | Lahiri Moon |
|---|---|---|---|---|
| 2024-04-25 | 2024-04-26 | train | Sagittarius | Scorpio |
| 2024-05-02 | 2024-05-03 | train | Pisces | Aquarius |
| 2024-06-11 | 2024-06-12 | train | Virgo | Leo |
| 2024-08-21 | 2024-08-22 | train | Aries | Pisces |
| 2024-12-11 | 2024-12-12 | train | Taurus | Aries |
| 2024-12-23 | 2024-12-26 | train | Scorpio | Libra |
| 2025-04-16 | 2025-04-17 | train | Sagittarius | Scorpio |
| 2025-06-02 | 2025-06-03 | holdout | Virgo | Leo |
| 2025-08-21 | 2025-08-22 | holdout | Leo | Leo |
| 2025-12-22 | 2025-12-23 | excluded target | Aquarius | Capricorn |

Ten distinct ex-sessions: four tropical-fixed, six Lahiri-fixed, one both. Within the seven training ex-targets, two tropical-fixed and four Lahiri-fixed; two holdout ex-targets, one tropical-fixed and two Lahiri-fixed. The late December event is outside eligible target dates but can affect centered labels through the final holdout target, December 19. Across all ten entitlement boundaries, 62 unique training and 20 unique holdout centered-extremum windows span at least one boundary (within holdout 5 tropical-fixed, 6 Lahiri-fixed). Counting only the two holdout ex-target events would miss four additional holdout windows spanning the December event. Neither counts nor selected events establish effects, associations, excess prevalence or actual peak changes. Do not remove these dates or refit the frozen protocol.

Two observed shared ex-dates give an ordinary mechanism for apparent synchronous stock moves: [BB August 2024 remuneration announcement reported by Bora Investir](https://borainvestir.b3.com.br/noticias/empresas/banco-do-brasil-bbas3-anuncia-dividendos-de-r-866-milhoes-e-jcp-de-r-1795-bi/) specifies August 22, 2024; [BB May 2025 complementary remuneration disclosure](https://www.mzgroup.com.br/fatosrelevantes/fato-relevante-remuneracao-complementar-aos-acionistas-1o-trimestre-2025/) specifies June 3, 2025. Both coincide with PETR4 cash-entitlement boundaries above. The first has neither fixed lunar exposure; the second has Lahiri-fixed exposure only. Coincident entitlements need not imply identical stock returns, ownership causality or celestial effects. Full BB cash-event ledger not recovered. For gross total-return prices require documented treatment of all entitlement types, not just the stock split. Keep cash-rights adjustments and contemporaneous financial events distinct; when using later institution-index comparisons, qualify total-return convention, constituent weights and sector confounding independently.

## 4. Calculation and decision

Executed local CSV read of exact reproduced 501-row ephemeris SHA-256 `3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05`. Zero-based target indices 21 through 495 inclusive, first 326 training, next six purge, final 143 holdout. For each position date find its following session; classify target Moon by floor(longitude/30) and fixed membership in sign indices {1,4,7,10}. For an ex-session index i, windows centered at j span the boundary iff i-5 <= j <= i+4 (both last cum and first ex within j +/- 5); union eligible centers across events before intersecting partition. Rolling features follow the original runner's return indexing. Calculated reported BB price ratios and counts locally; no market model fitting, no new code dependency or synthetic market demonstration.

Decision: prioritize actual authorized adjusted equity and IBOV input. BovDB's advertised split-factor series alone is not sufficient to assume complete cash-action adjustment; require explicit provider convention and independent spot checks, including the BB split witness and PETR4 dates above. The current study allows a documented corporate-action-adjusted price convention, but a split-only series must not be silently labeled fully adjusted/total return; the owner-selected preferred policy is a gross total-return-consistent equity series. The frozen v1 runner remains unchanged, its private replay not evaluable until real qualified inputs exist. No extra routing system, verification ceremony, or alternative astrofinancial model added. Preserve the December calendar and defer institutional index modeling until independently qualified histories are available.
