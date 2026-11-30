# Reviewed upstream catalog for optional composition

The following links are pinned source snapshots. Their relevant code or instructions were inspected during Foundation/v0.2. Exact extracted-source qualification is narrower than whole-library qualification. Optional host invocations have not been executed in this workspace. The planner IDs are local identifiers, not tool names.

| ID | Source | Role and boundary |
|---|---|---|
| `wvanderen` | [Astrology Skill](https://github.com/wvanderen/astrology-skill/tree/a9339b3c7151313530aa5002572c6612a2cfd59f) | Western interpretation of supplied chart data; do not use its optional AGPL calculator by default |
| `aryaminus` | [Astro](https://github.com/aryaminus/astro/tree/82df4c1c285cb470625373a716bab86c343e4b6e) | Western or Vedic interpretation, independently requested; exact geometry requires separately checked backend |
| `astro-ascendant` | [Ascendant](https://github.com/astro-ascendant/skills/tree/e6ba6ef39b66e0b2949e3593eb2cd99461a8bab9) | Parashari-oriented Vedic interpretation; AGPL, not bundled |
| `tradermonty-market` | [Market environment](https://github.com/tradermonty/claude-trading-skills/blob/7dbb808417af25a379027cb43231418effe8f4cd/skills/market-environment-analysis/SKILL.md) | Dated independent market context; verify data availability; other finance skills selected manually |
| `financial-astrology-pattern-search` | [Financial astrology](https://github.com/wauputr4/financial-astrology-skills/tree/6f60db6be046f4c39bc9127080ab60a17370c432) | Historical event research, not trading signal generation; actual data provenance and leakage checks required |
| `openephemeris` | [OpenEphemeris MCP](https://github.com/openephemeris/openephemeris-MCP/tree/47895e9c5519cf3304cde96a6351c51354076ca3) | Candidate calculation service; verify active endpoint, conventions, cost and permissions; pinned client source does not certify hosted service version |

Bundled components: [Hermetic Alpha](https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48) circular math, forward returns and descriptive event summaries; Aryaminus extracted approximate lunar timing. Optional [Skyfield](https://github.com/skyfielders/python-skyfield/tree/31a6ed7584cd09b6e48e07546a4b5921e1cd5bb4) adapter not executed. See the source headers and original licenses in `scripts/astrofinancial/_vendor/`.
