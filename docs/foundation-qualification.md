# Foundation qualification receipt

Date: 2026-11-30. Scope: starter implementation in local workspace; not a completed production or GitHub integration.

## Work packages

| Work | Status | Evidence / remaining work |
|---|---|---|
| Repository genesis | Local source ready | GitHub target returned 404, installed repo search empty; connector has no create action. Publish only to intended repository. |
| Upstream investigation | Partial Q1 | Eight pinned revisions; selected source and documentation inspected. See upstream registry. No upstream runtime/independent qualification or fork. |
| Licensing | Preliminary | MIT for original code; no imported code/datasets. Swiss Ephemeris excluded from distribution. Individual source rights/transitive audit pending. |
| Astronomy | Scoped local probe | 17 USNO modern UT times and eight legacy TDT dates compared to local Moshier/Swiss 2.10.03. Max absolute timing error ~0.665 min and ~0.100 min respectively. Reference rounding and superseded DE200 constrain claims. No Skyfield/JPL comparison, no absolute longitude or sidereal accuracy result. |
| Financial data | Interface operational | Synthetic data and installed Matplotlib GOOG example; 1,047 XNAS calendar sessions matched. Original vendor, adjustment and redistribution rights not established; no raw data included. EODHD/FMP and global provider access untested. FRED SP500 explicitly requires permission for reproduction. |
| Ontology and doctrine | Implemented minimum | Skill references, JSON templates, manifest and experiment receipts; no knowledge graph or durable agent memory integration. |
| Integrated construction | Scoped execution | Synthetic holdout and historical GOOG probe; phase/Tithi and conventional price-derived features. Full sourced astrology interpretations and fundamental/macro branch remain agent-level instructions, not empirically demonstrated. |
| Portable distribution | Local packaging | Validate with skill-creator validator, run offline CLI/unit checks. Actual ChatGPT installation and local agent host execution not verified. |

## Findings

The synthetic null control generated 2,606 sessions; 776 holdout observations. Integrated relative MSE improvement versus F was negative on return and absolute-return targets. The GOOG example (2004-08-19 to 2008-10-14 raw sessions) used 308 holdout observations and also had negative improvement on both. Both nominal 97.5% exploratory intervals included zero in both probes. These are software/provenance-limited exercises, not evidence against astrology in general and not a financial edge. See research/evidence/ JSON receipts.

## Reproduce local scope

Run `python skills/astrofinancial-sensemaking/scripts/run_research.py demo --output demo.json`. It recreates the synthetic input with fixed seed and hashes. `research/evidence/lunar-reference-comparison.json` gives exact USNO reference values and source links. For the separately licensed local Moshier investigation, an investigator with lawful access can compute apparent geocentric ecliptic Sun/Moon longitudes with the Moshier flag at each reference Julian date; use UT for current USNO tables and terrestrial dynamical time for the legacy circular. Bisect the signed angular difference around each reference (+/- 0.04 day) to obtain phase timing errors. This is not part of the portable runtime. For the historical local exercise, an investigator with permitted access to the same Matplotlib sample can select the `adj_close` column and match dates against exchange_calendars XNAS; convert session close to UTC, calculate phase inputs with the same Moshier convention, and run the CLI with the manifest in the receipt. Raw rows and ephemeris files were temporary. Do not republish market data without explicit rights.

## Next qualification epic

1. Publish private empty canonical repository; connect GitHub; check licenses and distribution policy before public release.
2. In isolated env, pin and run Hermetic Alpha core and compare its actual event-study implementation on known fixtures. Resolve exact timestamp semantics and whether any targeted upstream contribution is warranted.
3. Install Skyfield + JPL BSP with provenance and review transitive licenses. Test against JPL Horizons and USNO over the intended time range; test edge cases and separately verify sidereal conventions against qualified references. Compare Aryaminus engine and document its warranted scope.
4. Acquire appropriately permitted S&P 500 or equivalent market series and point-in-time financial factor/control data; freeze a hypothesis, data hashes, split, error metrics, power and multiple-testing family before inspecting a new holdout. Run the originally proposed experiment and retain nulls.
5. Qualify financial data adapters and independently source actual Western/Vedic interpretations. Add exchange calendars and broader financial baselines to the core when justified.
6. Verify a clean local install, Windows/Linux CI, native local agent invocation and actual ChatGPT skill install/workflow. Do not claim host parity until observed.
