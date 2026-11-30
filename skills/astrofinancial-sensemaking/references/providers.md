# Providers, connectors and portability

Prefer user-permitted CSV inputs (no keys or internet required), then qualified provider adapters. Never assume a free endpoint permits redistribution. Keep API credentials outside records. Read access is not permission to publish data.

| Provider | Scope | Status |
|---|---|---|
| Skyfield + local JPL kernel | Sun/Moon apparent longitude | Optional adapter authored; not executed in initial workspace |
| USNO / JPL Horizons | Reference observations | Sampled lunar phase and retained JPL longitude comparisons; no fresh JPL acquisition |
| Astronomy Engine | Seven-body tropical snapshots | Pinned Python source executed against 35 retained JPL reference values; optional adapter |
| Brasa + reviewed local inputs | Brazilian market import and adjustment | Pinned local-import and adjustment tests executed; no real B3 dataset obtained |
| EODHD / FMP / Twelve Data | Market data and fundamentals | Candidates; plans, exchange coverage and rights not qualified |
| FRED / ALFRED | Macro and release vintages | Candidate; each series has its own rights; SP500 reproduction restricted |
| SEC EDGAR / CVM | Official financial disclosures | Candidate connectors/HTTP interfaces |
| BCB SGS series 1 | Daily BRL per USD selling reference rate | Official API retrieved and used in 2016-2025 study; ODbL |
| Ipeadata GM366_IBVSP366 | True closing Ibovespa index | Retrieved and aligned to 501 reviewed sessions; integer precision and extra dates require review |
| B3 | Brazil market history | Obtain permitted data; confirm adjustment and automation terms |
| CoinGecko | Crypto history | Candidate, check plan and licensing |
| OpenEphemeris MCP | Hosted calculations | Candidate, not connected; check availability and credits |
| Yahoo/yfinance | Exploratory personal use | Optional, not production default |

Provider documentation: https://fred.stlouisfed.org/series/SP500 ; https://fred.stlouisfed.org/docs/api/fred/alfred.html ; https://www.sec.gov/search-filings/edgar-application-programming-interfaces ; https://dados.cvm.gov.br/ ; https://eodhd.com/financial-apis/ ; https://site.financialmodelingprep.com/developer/docs ; https://github.com/openephemeris/openephemeris-MCP/tree/47895e9c5519cf3304cde96a6351c51354076ca3 .

Skyfield requires an externally obtained local BSP kernel and runtime packages; no automatic download is performed. Swiss Ephemeris is AGPL or professionally licensed; do not bundle or import it into the portable core. The original project uses permissive licensing. Selected MIT Hermetic Alpha and Aryaminus code excerpts are bundled with exact license notices; no third-party market dataset or ephemeris kernel is included. Local exchange-calendar normalization has been exercised; the two scoped official data routes below have been exercised, not certified for general availability or all series. Use uploaded data, read-only connectors or available local computation. When a capability is missing, reduce the claim, not the evidence standard.

## Optional tropical astronomy route

[Astronomy Engine](https://github.com/cosinekitty/astronomy/tree/865d3da7d8112bbc7911238052c6af4aaf877181) is MIT licensed; do not vendor it. On a permitted network-enabled host, install the reviewed Python source revision separately, for example:

```sh
python -m pip install 'astronomy-engine @ git+https://github.com/cosinekitty/astronomy.git@865d3da7d8112bbc7911238052c6af4aaf877181#subdirectory=source/python'
python scripts/calculate_tropical.py --timestamp 2024-03-08T20:30:00Z --output positions.json
python scripts/run_research.py geometry --input positions.json --output geometry.json
```

The adapter uses the actual module fingerprint (line-ending normalized) and refuses other source versions. A distribution version alone is not proof of the checked revision. It uses UTC as an approximation to UT and has no independently sourced DUT1. The [hosted research run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046) compared 35 seven-body tropical longitudes at five UT1 epochs from 1900 to 2026 against the [retained JPL reference values](https://github.com/chethandvg/vedic-astrology-toolkit/blob/93dc5897e667e485a1cfb73c990cc86d481d7f61/independent_astronomy_results.json): 35 within 60 arcseconds, all signs agreed, maximum difference 20.63 arcseconds. The local Swiss/Moshier 2.10.03 route reproduced 35/35 upstream tolerances (Moon 30 arcseconds, other bodies 10), maximum difference 1.202 arcseconds. The JPL values are retained observations, not a new kernel execution. These are sampled comparisons, not universal accuracy bounds. No independent ayanamsha, speed, very early epoch or event timing validation. Treat positions near classification boundaries with special care; obtain applicable reference comparisons. Leave sidereal coordinates unavailable without independently sourced ayanamsha. No hidden fallback to synthetic geometry.

## Brazilian market input route

Use [Brasa core](https://github.com/wilsonfreitas/brasa/tree/1dc90fd191d26e419517f71eb0824f53c838b799) and [templates](https://github.com/wilsonfreitas/brasa-templates/tree/fc1bb4ede84b6a0b9e32a511eff95a92525115de) as optional external preparation tools. The isolated hosted local-file import, missing-file/provenance and adjustment tests passed (15 tests). Import previously authorized local files using `import_marketdata` or `brasa import`; do not run a broad download plan. Check acquisition terms, corporate actions and exact adjustment definition. Review the source return/close fields, especially the equity-return template's conversion of some null oscillations to zero. A complete non-null adjusted series can still contain unreviewed missing-source assumptions. Prefer true IBOV closes rather than ETF substitution. Export the required instruments/dates without using filled templates. Software license does not grant underlying data rights. No live provider is qualified by these tests. For the frozen repository study, see the canonical upstream-recovery research record and private export adapter; neither is a requirement for ordinary qualitative work.

## Executed public Brazilian data routes

- **FX reference rates:** Banco Central do Brasil [SGS series 1](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario), ODbL. Use `https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01%2F01%2F2016&dataFinal=31%2F12%2F2020` with appropriate bounded date filters (daily queries limited to ten years); parse `data` as DD/MM/YYYY and `valor` as a finite positive number. Keep source attribution, current historical vintage and response fingerprints; review reuse obligations. Rates are BRL per USD, not a tradable close. Dates do not establish release timestamps; a declared astronomical reference time is not the actual fixing time. Do not use as point-in-time controls without separate availability evidence. The [2016-2025 research run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513855979) retrieved 2,510 observations. None of four fixed-sign model comparisons reached 5% incremental loss reduction; intervals all included zero. Do not generalize to equity instruments.
- **Index reference:** Ipeadata [documented API](https://www.ipea.gov.br/portal/categorias/2-uncategorised/1825-api), series `GM366_IBVSP366`, [usage terms](https://www.ipeadata.gov.br/iframe_direitouso.aspx). Query the dated `ValoresSerie(SERCODIGO='GM366_IBVSP366')` resource with bounded date filters; inspect series metadata, actual precision, source rights and calendar coverage. The [executed 2024-2025 index inquiry](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513797487) recovered 501 expected sessions plus five non-session records, excluded only those independently reviewed calendar dates before fitting, and matched two published year-end levels within one point. Source index levels were integers. No fixed-sign comparison met the 5% threshold. Do not treat rounded levels as tick-exact, automatically discard unfamiliar dates, or infer redistribution rights. This is a route for the true index, not adjusted BBAS3/PETR4 prices.
