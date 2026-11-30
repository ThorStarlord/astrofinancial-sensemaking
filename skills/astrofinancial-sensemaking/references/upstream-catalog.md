# Reviewed upstream catalog for optional composition

The following links are pinned source snapshots. Their relevant code or instructions were inspected at pinned revisions. The later bounded upstream execution run exercised selected external packages; this does not establish actual invocation of independently installed Agent Skills or whole-library qualification. The planner IDs are local identifiers, not tool names.

| ID | Source | Role and boundary |
|---|---|---|
| `wvanderen` | [Astrology Skill](https://github.com/wvanderen/astrology-skill/tree/a9339b3c7151313530aa5002572c6612a2cfd59f) | Western interpretation of supplied chart data; do not use its optional AGPL calculator by default |
| `aryaminus` | [Astro](https://github.com/aryaminus/astro/tree/82df4c1c285cb470625373a716bab86c343e4b6e) | Western or Vedic interpretation, independently requested; exact geometry requires separately checked backend |
| `astro-ascendant` | [Ascendant](https://github.com/astro-ascendant/skills/tree/e6ba6ef39b66e0b2949e3593eb2cd99461a8bab9) | Parashari-oriented Vedic interpretation; AGPL, not bundled |
| `tradermonty-market` | [Market environment](https://github.com/tradermonty/claude-trading-skills/blob/7dbb808417af25a379027cb43231418effe8f4cd/skills/market-environment-analysis/SKILL.md) | Dated independent market context; verify data availability; other finance skills selected manually |
| `financial-astrology-pattern-search` | [Financial astrology](https://github.com/wauputr4/financial-astrology-skills/tree/6f60db6be046f4c39bc9127080ab60a17370c432) | Historical event research, not trading signal generation; actual data provenance and leakage checks required |
| `openephemeris` | [OpenEphemeris MCP](https://github.com/openephemeris/openephemeris-MCP/tree/47895e9c5519cf3304cde96a6351c51354076ca3) | Candidate calculation service; verify active endpoint, conventions, cost and permissions; pinned client source does not certify hosted service version |

Bundled components: [Hermetic Alpha](https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48) circular math, forward returns and descriptive event summaries; Aryaminus extracted approximate lunar timing. Optional [Skyfield](https://github.com/skyfielders/python-skyfield/tree/31a6ed7584cd09b6e48e07546a4b5921e1cd5bb4) adapter not executed. See the source headers and original licenses in `scripts/astrofinancial/_vendor/`.

## Executed and reference-only recovery (v0.4.2)

| Source | Observed responsibility and adoption decision |
|---|---|
| [Astronomy Engine](https://github.com/cosinekitty/astronomy/tree/865d3da7d8112bbc7911238052c6af4aaf877181) | MIT, optional externally installed tropical adapter; sampled JPL comparison. No ephemeris kernel or library bundled. |
| [Hermetic Alpha](https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48) | Full selected event-study, validation and provider test modules ran (201 tests) and upstream synthetic workflow executed. Reuse relevant functions after checking conventions; not evidence of live provider access. |
| [Brasa core](https://github.com/wilsonfreitas/brasa/tree/1dc90fd191d26e419517f71eb0824f53c838b799) + [templates](https://github.com/wilsonfreitas/brasa-templates/tree/fc1bb4ede84b6a0b9e32a511eff95a92525115de) | MIT, external local-file and adjustment workflow (15 selected tests passed); real input availability/rights unresolved. |
| [Vedic Astrology Toolkit](https://github.com/chethandvg/vedic-astrology-toolkit/tree/93dc5897e667e485a1cfb73c990cc86d481d7f61) | Reference numerical observations and calculation-profile disagreements; AGPL, no implementation bundled. |
| [PyJHora](https://github.com/naturalstupid/PyJHora/tree/96caab20215b84046c352ee9e1d0b8f73c69c58f) | Seven classical body full-sign contact convention agrees with source-inspected rules and existing case receipts; reference-only, not actual full-engine execution. AGPL. |
| [Anthropic Skill Creator](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/skill-creator) | Reference for paired fresh-agent comparison. No runner or licensed code imported; actual independent comparison not yet executed. |

Execution source: [bounded upstream research run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46512179046). Do not promote a library's passing tests, source-linked method, or installed package into actual agent-to-agent delegation.
