# Upstream capability recovery through research

2026-11-30. Canonical starting revision `8c23bdf58dbb5df129ddcf06400bb61f8eb8545a`. Preserve the historical [fixed-axis v1](../fixed-axis-v1/README.md) specification, [exact ephemeris reproduction](../fixed-axis-reentry/README.md), corporate and institutional cases, and [December calendar](../fixed-axis-resonance-v2/december-calendar.json). No historical return dataset was acquired or evaluated. This is a reuse experiment, not additional evidence for astrology.

## Observed upstream execution

[Bounded hosted run 46512179046](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046), research branch commit `f90a336beebe6d1ba55cc40fac435ae2bd04cdf1`: read-only checkout, pinned sources, isolated jobs, no credentials or market downloads. Local Git/PyPI DNS unavailable; hosted execution avoided that runtime dependency blocker, not data-access terms.

| Upstream | Executed responsibility | Result and disposition |
|---|---|---|
| [Astronomy Engine](https://github.com/cosinekitty/astronomy/tree/865d3da7d8112bbc7911238052c6af4aaf877181) | [Actual code versus retained JPL longitude values](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046/job/142178126940) | 35/35 within 60 arcseconds; signs 35/35; max 20.629729892209525 arcsec. Optional external adapter, not bundled engine. |
| [Hermetic Alpha](https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48) | [Selected event-study, validation and provider tests; synthetic aspect example](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046/job/142178127720) | 201 passed. Synthetic 10 conjunction events, conditional bullish 1.0, baseline 0.1449275362; no real market evidence. External methods useful when their semantics match. |
| [Brasa](https://github.com/wilsonfreitas/brasa/tree/1dc90fd191d26e419517f71eb0824f53c838b799) | [Selected local-file import and adjustment tests](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046/job/142178127494) | 15 passed. Permitted local inputs still required. |

The upstream reference is [Vedic Astrology Toolkit's JPL DE440s output](https://github.com/chethandvg/vedic-astrology-toolkit/blob/93dc5897e667e485a1cfb73c990cc86d481d7f61/independent_astronomy_results.json), blob `3e1be6febda75041d3f6b0b466374053d59177e1`. The original upstream probe used the recorded UT1 Julian day. Local Swiss Ephemeris 2.10.03 Moshier comparison used the same 35 numerical reference facts transcribed from the fetched file. [Local result](local-comparison.json): 35/35 within original tolerances, max absolute 1.2015391827731037 arcsec; 35/35 signs. Reproduce using `python compare_moshier.py /private/independent_astronomy_results.json` in a locally permitted environment. No fresh JPL kernel execution, independent ayanamsha check, whole historical epoch validation or physical uncertainty certificate. The local Swiss engine and AGPL upstream are not bundled.

The portable adapter `scripts/calculate_tropical.py` delegates to the pinned MIT Astronomy Engine module and emits the existing snapshot input format. It has no mandatory dependency and refuses unknown module fingerprints, timezone-naive inputs, or implicit network fallback. It treats UTC as approximate UT; the research probe checks that actual adapter path against the reference values and our three event snapshots. Keep a separately qualified sidereal route. Source hash verifies normalized module identity, not all possible host dependencies or data.

## Method differences that matter

[Hermetic Alpha labels](https://github.com/wauputr4/hermetic-alpha-library/blob/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48/src/hermetic_alpha/labels/market.py) accept tied centered maxima/minima; our frozen v1 requires strict extrema. Its forward-return labels are simple returns; v1 uses log returns and absolute magnitudes. [Validation functions](https://github.com/wauputr4/hermetic-alpha-library/blob/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48/src/hermetic_alpha/analysis/validation.py) use individual-row bootstrap and pooled random relabeling, and adjacent walk-forward windows without an explicit horizon purge. Reuse compatible exact timestamp joins, descriptive event summaries and reporting, not naïve significance on overlapping outcomes. Its research workflow explicitly documents a synthetic ephemeris fallback: reject it for real-market experiments. No need to import the complete engine into the skill or replace the frozen strict runner.

[PyJHora rule table](https://github.com/naturalstupid/PyJHora/blob/96caab20215b84046c352ee9e1d0b8f73c69c58f/src/jhora/const.py#L562) and [full-sign calculation](https://github.com/naturalstupid/PyJHora/blob/96caab20215b84046c352ee9e1d0b8f73c69c58f/src/jhora/horoscope/chart/house.py#L224-L250) were inspected. Local independent arithmetic agreed for all 1008 classical-body/source-sign/target-sign combinations, and reproduced all five directed contacts across 126 ordered body pairs in the three retained historical event charts. Source rules agree; no PyJHora runtime invocation or AGPL implementation incorporated. Convenience methods may combine Graha and Rashi Drishti; nodes and exact-degree strengths remain separate conventions. [Vedic Toolkit research closeout](https://github.com/chethandvg/vedic-astrology-toolkit/blob/93dc5897e667e485a1cfb73c990cc86d481d7f61/RESEARCH_CLOSEOUT.md) documents strength-method disagreement despite shared ephemerides. Do not harmonize those rules prematurely.

## Brasa: private export route to the frozen experiment

B3's [historical quote page](https://www.b3.com.br/main.jsp?doui_processActionId=setLocaleProcessAction&locale=pt_BR&lumA=1&lumII=2C9E0371634B781701634B7C27111B5F&lumPageId=8A6A8C244DE7C289014DE80C873C130E) prohibits automated collection and describes unadjusted quotes. No automated access or attempt to circumvent those terms was made. Brasa is an external ETL tool, not an entitlement to data. Use authorized files from an entitled source, imported locally via its `import_marketdata`/`brasa import` facility. Pin core and [templates](https://github.com/wilsonfreitas/brasa-templates/tree/fc1bb4ede84b6a0b9e32a511eff95a92525115de); inspect import templates and execute only local input and processing tasks, never a broad download plan. Obtain 2024-25 equity and true index data plus relevant adjustments, document input rights, audit BBAS3 split and distribution adjustments, verify 501-session coverage, and retain records privately. No market data or API access obtained by the probe.

For an already prepared, reviewed Brasa cache, use the nonfilled `b3-equities-adjusted-prices` dataset and the actual `b3-bvbg087-indexes_info` closing level (`close_price`) for IBOV. The [equity-return template](https://github.com/wilsonfreitas/brasa-templates/blob/fc1bb4ede84b6a0b9e32a511eff95a92525115de/templates/b3/equities/b3-equities-returns.yaml) coalesces some missing oscillations to zero; independently audit source return availability, adjustment and corporate-action semantics. Never infer qualified coverage merely from non-null derived prices. Export only specified dates and symbols, retaining refdate as YYYY-MM-DD. Source-inspected example (not executed on a real cache):

```python
from brasa import get_dataset
import pandas as pd
import pyarrow.compute as pc

for template, symbols, price, filename in [
    ('b3-equities-adjusted-prices', ['BBAS3', 'PETR4'], 'close', '/private/equities.csv'),
    ('b3-bvbg087-indexes_info', ['IBOV'], 'close_price', '/private/index.csv'),
]:
    df = get_dataset(template).to_table(columns=['refdate', 'symbol', price],
        filter=pc.field('symbol').isin(symbols)).to_pandas()
    df['refdate'] = pd.to_datetime(df['refdate']).dt.strftime('%Y-%m-%d')
    df = df[df['refdate'].between('2024-01-02', '2025-12-30')]
    df.to_csv(filename, index=False)
```

Then reproduce the original astronomical bytes and align privately:

```sh
python research/fixed-axis-reentry/reproduce_ephemeris.py --output /private/sky.csv
python research/upstream-recovery/prepare_brasa_panel.py --equities /private/equities.csv --index /private/index.csv --ephemeris /private/sky.csv --output /private/market.csv
```

The alignment script accepts only the exact frozen ephemeris hash, 501 complete dated rows per series, expected symbols and positive finite closes; it rejects missing, duplicate, invalid and unexpected rows, refuses overwrite, and copies exact session timestamps. It does not adjust data or certify rights. Locally exercised with the exact regenerated 501-row astronomical file and generated placeholder prices; verified 501-row output and five invalid-input rejection cases (missing price, duplicate, nonfinite, wrong ephemeris hash, overwrite). No synthetic research model or real stock fit. After reviewing actual input source and controls, use the original v0.3.1 worktree as specified in [re-entry](../fixed-axis-reentry/README.md). Do not weaken the version guard or substitute an ETF for IBOV.

## Beneficiary boundary

[Paired fresh-agent comparison](beneficiary-comparison.md) adapts the upstream Skill Creator procedure to three substantive questions. No agent-spawn or independent fresh model facility is available here. The paired evaluation is ready, not executed; no claim that the skill outperforms a generic agent. Avoid new evaluation infrastructure.

The important remaining blockers are actual authorized adjusted market data and independent beneficiary evaluation. Further general computational expansion is not warranted by those blockers. Optional upstream packages stay outside the portable core; no AGPL implementation, raw licensed data, ephemeris kernel, or new mandatory dependency is distributed.

## Executed portable adapter handoff

The actual pinned adapter and the existing geometry interface were exercised in [hosted run 46513138969](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513138969/job/142181504119) at 1620a7e0a9b2b46fe211578ce2d33f361f67bfaa. The UTC-as-UT approximation path matched all 35 JPL reference sign classifications and was within 60 arcseconds for all 35 longitudes (maximum 20.623669 arcseconds). The 21 classical-body positions across the three retained historical snapshots all matched tropical sign and were within 60 arcseconds of Moshier (maximum 6.305042 arcseconds). The hosted test exercised timezone normalization, rejected naive input, and handed a calculated seven-body snapshot to the geometry command without a sidereal offset. See [observed adapter result](adapter-result.json). The temporary one-branch workflow remains in research-branch history, not canonical CI. No broad accuracy or sidereal claim.

Concurrent research at the canonical head also recovered the [corporate-action contamination witness](../corporate-action-contamination/README.md). Preserve that evidence: the BBAS3 split and PETR4 cash-rights boundaries make adjustment semantics consequential for the frozen peak and volatility labels. Brasa is a preparation route, not a substitute for qualifying those actual adjustments or underlying data rights.
