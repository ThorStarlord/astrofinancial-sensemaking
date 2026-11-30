# Providers, connectors and portability

Prefer user-permitted CSV inputs (no keys or internet required), then qualified provider adapters. Never assume a free endpoint permits redistribution. Keep API credentials outside records. Read access is not permission to publish data.

| Provider | Scope | Status |
|---|---|---|
| Skyfield + local JPL kernel | Sun/Moon apparent longitude | Optional adapter authored; not executed in initial workspace |
| USNO / JPL Horizons | Reference observations | USNO sample phase times inspected; general engine qualification pending |
| EODHD / FMP / Twelve Data | Market data and fundamentals | Candidates; plans, exchange coverage and rights not qualified |
| FRED / ALFRED | Macro and release vintages | Candidate; each series has its own rights; SP500 reproduction restricted |
| SEC EDGAR / CVM / BCB | Official financial/economic disclosures | Candidate connectors/HTTP interfaces |
| B3 | Brazil market history | Obtain permitted data; confirm adjustment and automation terms |
| CoinGecko | Crypto history | Candidate, check plan and licensing |
| OpenEphemeris MCP | Hosted calculations | Candidate, not connected; check availability and credits |
| Yahoo/yfinance | Exploratory personal use | Optional, not production default |

Provider documentation: https://fred.stlouisfed.org/series/SP500 ; https://fred.stlouisfed.org/docs/api/fred/alfred.html ; https://www.sec.gov/search-filings/edgar-application-programming-interfaces ; https://dados.cvm.gov.br/ ; https://eodhd.com/financial-apis/ ; https://site.financialmodelingprep.com/developer/docs ; https://github.com/openephemeris/openephemeris-MCP/tree/47895e9c5519cf3304cde96a6351c51354076ca3 .

Skyfield requires an externally obtained local BSP kernel and runtime packages; no automatic download is performed. Swiss Ephemeris is AGPL or professionally licensed; do not bundle or import it into the portable core. The original project uses permissive licensing. Selected MIT Hermetic Alpha and Aryaminus code excerpts are bundled with exact license notices; no third-party market dataset or ephemeris kernel is included. Local exchange-calendar normalization has been exercised; no provider API is qualified. Use uploaded data, read-only connectors or available local computation. When a capability is missing, reduce the claim, not the evidence standard.
