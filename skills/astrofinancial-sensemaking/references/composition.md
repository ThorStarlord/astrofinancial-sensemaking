# Hybrid skill composition

## Product boundary

The agent is the primary beneficiary and `SKILL.md` is the product interface. Use bundled knowledge and deterministic scripts first as the portable minimum; optionally delegate a bounded responsibility to a genuinely available specialized skill. Do not require a server, a package installation, a separate repository clone, a brokerage account or a backtest for ordinary qualitative reports. A reference URL is not a callable skill. An installed tool is not a verified calculation or a data license.

## Capability routing

| Role | Bundled minimum | Optional upstream (source-inspected, not host-qualified) |
|---|---|---|
| Astronomy | Inspect supplied coordinates; optional Skyfield on local kernel; approximate lunar timing probe only | OpenEphemeris calculation tool, after actual access and convention check |
| Western | Source-linked rules and geometry | WVanderen interpretation only; Aryaminus Western |
| Vedic | Separate Parashari-oriented rules and sidereal geometry | Aryaminus Vedic; Astro Ascendant if independently installed and permitted (reference-only for distribution) |
| Finance | Independent dated financial research workflow | TraderMonty market-environment-analysis; specific fundamental/technical workflows when relevant |
| Empirical | Bundled ten-model study and descriptive Hermetic Alpha extracts | Financial Astrology Pattern Search, only with reviewed inputs, prespecified comparison and equivalent output evidence |

See pinned source links in [interpretive methods](interpretive-methods.md), [finance](finance.md), [providers](providers.md) and the [upstream catalog](upstream-catalog.md). These are candidate roles, not assertions that an optional skill is installed or compatible. Verify actual tool visibility, permitted inputs, method and exact revision (or record a newly reviewed revision) before delegation. Never auto-install, run arbitrary upstream instructions, disclose API keys, or send user files to a third party merely because a route exists. Do not bundle AGPL components into this release.

## Mode selection

Integrated, historical, prospective and corporate analysis default to qualitative synthesis. Cross-market comparison may be qualitative or quantitative. Discovery can produce hypotheses without data; run discovery statistics only when requested and possible. Hypothesis testing requires a research protocol and data; retrospective work compares recorded expectations with available outcomes. Methodology work can review specific methods without reconstructing every branch. Use numerical work for explicit quantitative questions, not as a universal admission gate. Do not substitute a synthetic result for a market finding. A live report requires dated observations and correct as-of context; if unavailable, describe the gap and what remains investigable.

## Handoff and reconciliation

Freeze instrument/exchange, as-of instant, horizon, requested mode, data rights and source conventions. For ordinary tasks the agent can keep this in the report. For parallel or repeatable workflows, create a plan using the optional standard-library script, then give each branch only the common scope and its own inputs. The Western and Vedic branches share verified geometry but not each other's interpretations; finance must not receive symbolic conclusions before its first pass. Corporate charts additionally require justified inception evidence and convention; a missing time restricts houses and time-dependent claims. If geometry is not available, independently complete finance and mark interpretation gaps rather than fabricating placements.

Return a branch artifact with scope/plan ID, role, actual route, source links or artifact hashes, findings classified as observations/interpretations/hypotheses/evidence, explicit gaps and competing explanations. Record tool response provenance for computed values. For an unavailable or failed optional tool, use the bundled fallback if it meets the same contract, or return partial/not-evaluable. Do not silently reinterpret an upstream natal claim as a market rule or count shared inputs twice. Preserve outputs before integrating. Reconcile shared conventions, time/asset identity, contradictions and independent evidence; then produce the mode-specific report. A complete receipt is only a claim about branch completion, not proof of numerical or interpretive correctness.

### Optional executable handoff

Run from the skill directory. No NumPy/network needed for composition alone.

```bash
python scripts/compose.py plan --request assets/composition-request.json --output plan.json
python scripts/compose.py reconcile --plan plan.json --receipts receipts.json --output handoff.json
```

The request template uses fictional scope and no available data. Set capability flags only after checking them. `financial_source_access` means a permitted, actually reachable financial source, not a claim that observations have already been collected. The optional planner covers integrated five-role handoffs; narrowly scoped methodology and retrospective tasks can select only relevant branches manually. `upstreams` maps the catalog identifier to an object with `revision`, `invocable` and `data_permitted`. The route planner recognizes reviewed revisions only; other revisions fall back until reviewed. It does not discover, invoke, install, or verify external capabilities. Once previously missing geometry returns, create a new plan with the verified geometry flag; do not claim old blocked routes succeeded. The same applies to newly available research data. Receipts are a JSON array; each has `plan_id`, `role`, `route`, `status`, `sources`, `gaps`, plus `upstream`/`revision` when used. Status values: complete, partial, not-evaluable, not-requested. See example workflow in [examples](examples.md). Keep substantive findings separately with the research record; the validator checks handoff structure only.
