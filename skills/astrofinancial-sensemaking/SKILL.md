---
name: astrofinancial-sensemaking
description: Conduct agent-native astrofinancial research by independently interpreting Western tropical and Vedic sidereal astrology alongside conventional financial analysis. Use for integrated global market or company reviews, historical reconstruction, prospective scenarios, corporate astrology, comparative research, hypothesis discovery and empirical tests, and retrospective or methodological review. Compose with available specialized skills and connectors or use bundled source-linked methods and deterministic scripts. Distinguish calculated astronomical observations, symbolic traditions, financial facts, hypotheses and empirical evidence. Do not require backtesting for qualitative research; execute it for empirical questions when qualified inputs exist, otherwise state limitations.
---

# Astrofinancial Sensemaking

Treat astrology as a symbolic tradition and hypothesis source, not an established forecasting mechanism. Never execute trades or recommend financial actions on astrological grounds. Keep financial evidence independent; retain negative results.

## 1. Select the research responsibility

Resolve instrument/exchange, period, as-of time, horizon, requested outcome and available evidence. Default to Western tropical and Parashari-oriented Vedic (Lahiri only when verified). Use [doctrine](references/doctrine.md) and [ontology](references/ontology.md). Select a mode using [composition](references/composition.md): integrated market review, historical reconstruction, prospective scenario, corporate astrology, cross-market comparison, hypothesis test, discovery, retrospective or methodology. For an ordinary qualitative request, do not force a backtest. For an empirical question, explicitly evaluate it if required data and computation exist; otherwise mark not evaluable and specify the next research step. Never invent exact inception times, houses, astronomical positions, prices, or results.

## 2. Compose capabilities and work independently

Use bundled methods as the portable minimum; optionally delegate narrowly to specialized upstream skills when the host actually exposes them and permission, conventions and scope are checked. Follow the [upstream catalog](references/upstream-catalog.md) and [composition protocol](references/composition.md). Do not treat source links as callable tools; never install or execute arbitrary external instructions or transmit user data without permission. If an optional route fails, use a qualified bundled fallback or disclose the gap. For complex parallel workflows, `python scripts/compose.py plan --request assets/composition-request.json --output plan.json` checks explicit route declarations; the script does not execute tools. Use the same contract manually when computation is unavailable.

- Astronomy: establish or inspect verified coordinates, frame, time scale, location and convention using [providers](references/providers.md). Use `geometry` for supplied snapshots; do not substitute the approximate lunar timing probe for precise apparent coordinates.
- Western: independently apply [astrology](references/astrology.md) and [interpretive methods](references/interpretive-methods.md) to sourced configurations. Distinguish symbolic claims from market propositions; omit unsupported interpretations.
- Vedic: independently apply the same references under declared Vedic conventions. Do not import Western aspect meanings, equate instantaneous Tithi with sunrise Panchanga, or assert time-dependent chart factors without adequate inputs.
- Finance: independently collect source-dated facts, conventional drivers and risks using [finance](references/finance.md). Do not condition this branch on the astrological conclusions. Distinguish historical information availability from revised data.

Retain each branch's scope, route, observations, source, interpretation and gaps before synthesis. Shared geometry is not independent evidence. Do not force agreement or let missing astronomy prevent a financial assessment. Use a bounded role handoff for a delegated skill, not a copy of its whole instruction hierarchy.

## 3. Investigate and synthesize

Compare independent findings. Preserve contradictions and competing ordinary financial explanations. Translate a symbolic interpretation into a separate falsifiable proposition with exposure, outcome, horizon, baseline and limitations; do not imply that a traditional rule specifies a return direction. Use [examples](references/examples.md) for representative invocations and [report contract](references/report.md) for the result. Separate what is known, interpreted, hypothesized and tested. Prospective scenarios remain conditional, with astrology explicitly speculative.

For explicit empirical work, read [research protocol](references/research.md) and [workspace protocol](references/workspace-protocol.md). Freeze the research specification before inspecting reserved evaluation data. Use a portable numerical runtime (Python 3.11+ and NumPy) and permitted session-aligned data. Commands from the skill root:

```bash
python scripts/run_research.py study --market market.csv --ephemeris ephemeris.csv --manifest manifest.json --output study.json
python scripts/run_research.py demo --output demo.json
```

The ten-model study, optional release-time controls, session split and descriptive event studies are exploratory. The null/positive demos are synthetic software controls, not market evidence. Never silently fill sessions, treat a viewed holdout as untouched, claim a provider is qualified without evidence, or use a synthetic result to answer a market hypothesis. Without computation or permitted data, deliver a scoped qualitative result or protocol; mark empirical results not evaluable. Do not run tests merely to make a qualitative report look more rigorous.

## 4. Retain and improve knowledge

Return the applicable report sections, evidence maturity and limitations, using [research record](assets/research-record.json) when persistence is useful. Distinguish empirical not-requested from requested but not-evaluable. Record source/version, dates, input hashes where available, protocol, failures, competing explanations and next inquiry. Persist in user-authorized storage or return exportable records; do not claim storage or invocation that did not occur. Learn from negative findings without changing confirmatory rules retrospectively. Keep scripts subordinate to actual research needs.
