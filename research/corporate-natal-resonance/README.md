# Corporate natal harmonics and transit resonance: Ibovespa atlas

**Executed 30 November 2026.** This is an outcome-blind astronomical and symbolic research atlas, not a return model or an investment recommendation. Use the portable [natal-resonance method](../../skills/astrofinancial-sensemaking/references/natal-resonance.md).

## Deliverables and navigation

- [Readable issuer atlas](issuer-atlas.md): all 74 issuers, 76 securities, corporate dates, available trading-date candidates, major and minor aspects, signs, directed Vedic contacts and Moon activation counts.
- [CVM candidate catalog](cvm-candidate-catalog.json) and [supplementary anchors](supplemental-anchors.json): source dates, provenance, joins and exceptions.
- [Atlas index](atlas-index.json): issuer/security links, alternative historical anchors, engine/settings, fingerprints and sector-pair contrasts.
- Detailed date-keyed charts: [1](charts-1.json), [2](charts-2.json), [3](charts-3.json). The same date shares geometry; it does not establish identical economic or legal identity.
- Date-keyed transit activation: [1](resonance-1.json), [2](resonance-2.json). Only issuer and alternative historical dates screened; reported trading-date charts are geometry-only.
- Reproduce using [FCA recovery](recover_cvm_atlas.py) and [atlas calculation](calculate_atlas.py).

## Universe and evidence

Point-in-time current Ibovespa roster, September–December 2026: 76 securities, 74 issuers (PETR3/PETR4 and BBDC3/BBDC4 share corporate identity). The universe was manually transcribed from the official [B3 Daily Bulletin, 19 November 2026](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/boletim-diario-do-mercado/). This is not a historical 2024–25 constituent panel. No automated B3 quotes or exchange-site scraping.

[CVM's open FCA dataset](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca) supplies issuer and security candidate dates. The [acquisition run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46518651755) downloaded and joined the 2025/2026 forms using issuer and same document identity/reference/version, with 727 latest issuer filings and no malformed rows. The retained data show 443 unambiguous candidate securities across 331 issuers in the broader inventory; they include index matches, not 443 extra shares, and are not a verified active B3 equity universe. Of the 76 roster entries, 71 matched; five issuer dates recovered separately from issuer filings/bylaws (BPAC11, CEAB3, CMIN3, CSNA3, MBRF3). Their trading dates remain missing. All 74 corporate-date candidates have computed geometry. Sources for the supplementary dates are retained alongside the dates, not inferred from ticker labels.

A declaration of negotiation start is not an independently verified first trading instant. 35 securities have different declared listing and trading dates; eight share trading-date candidates with another security; SBSP3 has a Sunday candidate; BBAS3 and PETR3/PETR4 have historically unresolved actual first trades. CEAB3's older form cannot resolve the missing trading field. Do not promote those dates into exact inception charts. No personal/contact fields were retained. Alternative events have explicitly different legal meanings; an analyst must not select them from outcome fit.

## Geometry and activation

The [actual atlas run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46519038733) executed the calculator on a hosted runner. Run source commit: c77bff80e50366f087fe8224f03bb5cef9b53c6f. Full calculated geometry for 146 distinct event dates: 74 corporate issuer candidates, 71 declared security trading-date references and nine additional event records (some dates coincide). 82 distinct issuer/alternative event dates screened over the same 501 frozen sessions (326 training targets, six purge, 143 holdout targets). Reproduced frozen Moon coordinates within 1e-7 degrees and exact ephemeris SHA-256 3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05. Source and settings recorded in atlas-index.json. No equity prices read or fitted; chronological labels designate the existing protocol partitions, not newly observed returns.

Swiss Ephemeris 2.10.03 Moshier apparent geocentric ecliptic of date; 10 Western bodies, seven classical Lahiri bodies. Sample every 15 minutes from 00:00 UTC through the next day's 06:00 UTC inclusive (121 samples); this is a conservative research envelope, not proof of historical timezone, time of incorporation or continuous interval bounds. Stable means every sample passes; conditional means some pass. 5-degree major and 2-degree minor natal orbs; primitive H1/H2/H3/H4/H5/H6/H7/H8 plus H12 quincunx only. Count aspect relationships, not overlapping harmonic multiples. Vedic directed whole-sign drishti and sign-lord paths are separate; the JSON dignity display prioritizes own-sign labels (e.g. Mercury in Virgo is also in its exaltation sign, even when output says own). It is not an exhaustive strength assessment. No Ascendant, Lagna, houses, dashas, yogas or exact exaltation claims from an unknown inception time.

Joint activation: Moon/Jupiter/Saturn transit must contact both endpoints of the same stable natal edge, excluding natal Moon. For each endpoint one angle stays within orb at all natal samples. Major transit contacts use 0/60/90/120/180 degrees within 3 degrees; H5/H7/H8 use the full grid of each family within 2 degrees. Do not interpret the major contact type as the type of natal edge; the groups describe the latter. Independent Vedic branch requires the same transiting graha to direct full-sign drishti to both endpoints. The Moon's single seventh-sign contact yields structural zero for stable directed edges between different signs, not evidence against a lunar effect. No Western angular aspect repeated as independent sidereal evidence. Slow-body runs are contiguous session runs, not independent observations.

## Observed results

Across 74 declared corporate chart candidates: stable family incidence H1 53, H2 35, H3 59, H4 62, H5 43, H6 67, H7 66, H8 55, H12 30. Five charts contain a stable grand trine, eight a stable T-square. The prevalence of H7 is an important warning: the presence of a harmonic alone is not discriminating; the opportunities for geometric contacts depend on family angles, orb and network size. Counts of major supportive and challenging aspects are not comparable scores or return directions.

Core comparison uses already chosen legal BBAS3 (1853-08-31) and PETR4 (1954-04-02) anchors, with declared ITUB4 (1943-09-09) and PRIO3 (2008-10-13), not the FCA founding dates for BB/PETR. BB's stable Sun–Mars septile and Mars–Saturn semisquare motivate a symbolic question about action/constraint. BB Jupiter–Neptune square can suggest expansion/uncertainty. PETR's Venus–Neptune opposition and Mars–Pluto trine motivate a valuation/collective-aspiration and industrial transformation question. ITUB's Mars–Uranus conjunction and Venus squares to Mars/Uranus suggest innovation/value friction; PRIO's Jupiter–Saturn trine and Saturn–Uranus opposition suggest disciplined expansion/structural change. These are constructed symbolic analogies, not causation, direction or price evidence. Independent fundamentals remain credit, provisioning, cost of capital, policy control, production, realized oil prices and capex.

| Core chart | Stable support | Challenge | Conj | H5 | H7 | H8 | H12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BBAS3 | 3 | 1 | 0 | 1 | 4 | 2 | 1 |
| PETR4 | 7 | 1 | 0 | 0 | 2 | 0 | 0 |
| ITUB4 | 5 | 2 | 1 | 0 | 3 | 1 | 0 |
| PRIO3 | 2 | 2 | 0 | 0 | 5 | 2 | 1 |

The broader envelope makes BB Sun trine Uranus and Sun opposition Neptune conditional, with sampled maximum deviations 5.030447 and 5.001211 degrees respectively, rather than robust at 5 degrees. PETR Venus trine Pluto is conditional; the candidate Venus–Mars–Pluto grand trine is not stable. Both are useful sensitivity findings. BB has reciprocal Jupiter/Saturn drishti on the Scorpio/Taurus axis, with both directing contacts toward Cancer Moon/Mercury. PETR has Saturn in Libra (exaltation sign), Venus in Aries and reciprocal seventh-sign contacts, Saturn toward Mars and Mars toward Sun.

### Anchor sensitivity

Stable Western aspect identity overlap (same planets and aspect, not same longitude):

| Issuer | Declared date vs alternative | Stable edges, declared / alternate | Shared |
|---|---|---:|---:|
| BBAS3 | 1808-10-12 vs 1853-08-31 | 11 / 12 | 1 |
| PETR4 | 1953-10-03 vs 1954-04-02 | 15 / 10 | 3 |
| ITUB4 | 1943-09-09 vs 2008-11-03 | 12 / 15 | 3 |
| VALE3 | 1943-01-11 vs 1942-06-01 | 17 / 11 | 2 |
| WEGE3 | 1961-06-30 vs 1961-09-16 | 17 / 15 | 1 |

BB's shared Sun–Mars septile is a persistent candidate across these two dates only; it does not imply continuous natal identity or market relevance. Meaningful differences persist even when both candidate dates are authentic historical events.

### Transit-resonance feasibility

| Core chart | Moon support | Moon challenge | Moon conjunction | Moon H5 | Moon H7 | Moon H8 |
|---|---:|---:|---:|---:|---:|---:|
| BBAS3 | 15 | 5 | 0 | 6 | 14 | 13 |
| PETR4 | 24 | 11 | 0 | 0 | 15 | 0 |
| ITUB4 | 16 | 8 | 18 | 0 | 24 | 7 |
| PRIO3 | 18 | 13 | 0 | 0 | 20 | 9 |

Counts of active dates in the 143-target reserved window, may overlap. Major-support network BB/PETR: 0 both, 15 BB-only, 24 PETR-only, 104 neither. BB/ITUB: 0 both, 15 BB-only, 16 ITUB-only, 112 neither. PETR/PRIO: 7 both, 17 PETR-only, 11 PRIO-only, 108 neither. The relevant historical exclusive groups in these comparisons fail the earlier requirement of at least 20 dates in each exclusive group and ten runs; slow-body apparent sample sizes can be misleading (PETR Jupiter directed Vedic network activates 110 holdout dates in only two runs). **No predictive test or claim of adequate comparative support.** An expanded time span and predeclared comparison with generic transits, issuer swaps and prevalence/network-size-matched placebos would be required before price-based evaluation. This atlas does not alter the frozen v1 study or December protocol. Prior data/adjustment blockers remain.

## Reproduction and data rights

From repository root, use separately permitted/pinned Swiss Ephemeris and NumPy as in the executed research run. A fresh FCA acquisition changes over time; do not replace the pinned catalog silently.

```sh
python research/corporate-natal-resonance/recover_cvm_atlas.py /private/new-catalog.json
python research/fixed-axis-reentry/reproduce_ephemeris.py --output /private/ephemeris.csv
python research/corporate-natal-resonance/calculate_atlas.py --catalog research/corporate-natal-resonance/cvm-candidate-catalog.json --supplement research/corporate-natal-resonance/supplemental-anchors.json --ephemeris /private/ephemeris.csv --output /private/atlas.json
```

Retained JSON parts and Markdown issuer lookup derive from the executed log records. The database collection (catalog, atlas index, chart/resonance JSONs and readable issuer atlas) is attributed to **Comissão de Valores Mobiliários — CVM, Formulário Cadastral (FCA), 2025/2026** under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Original scripts and skill methods remain under the repository's code license. Supplementary factual dates and source URLs are attributed individually; no third-party document text or full B3 bulletin is relicensed. No raw FCA archives, raw equity series or ephemeris engine redistributed.

Further expansion: first audit the other 443-total candidate inventory for active stock classification, duplicates, units/BDRs and historical ticker identity, then obtain an explicit dated all-B3 roster. The present complete scope is the 76-security Ibovespa roster, not every listed security. Verify missing or anomalous first trade dates from primary records. Financial testing remains separate and contingent on qualified historical data and support.
