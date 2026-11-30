# Architecture and product design

Canonical interface: skills/astrofinancial-sensemaking/SKILL.md. Portable Python core: skills/astrofinancial-sensemaking/scripts/astrofinancial. It is also the package source to avoid duplicated scripts. The project is independent of the candidate upstream repositories and owns its orchestration protocol. Detailed doctrine, ontology, methods, provider contract and report contract live in the bundled references.

Data flow: permissioned market and ephemeris CSV + manifest -> normalize UTC, validate finite values and exact join -> shared lunar geometry -> distinct phase and Tithi representations -> financial-only and augmented models -> chronological held-out metrics and descriptive events -> evidence record -> independent symbolic/financial branch synthesis by agent. A shared geometric input never counts as independent cross-tradition confirmation.

Boundary: deterministic computation belongs in the Python core, source-dependent interpretation in agent references and retrieval. No mandatory network, broker, secret or astrology-specific proprietary dependency. Skyfield is optional and pending execution. Local Swiss/Moshier was used only as an investigation instrument, not bundled. Upstream reuse will occur via pinned packages or attributable adaptations after qualification; do not create forks unless actual modifications or maintenance justify them.

Foundation slice: Sun/Moon elongation and instantaneous Tithi, daily single-asset close-to-next-close outcomes, explicit provenance, simple baseline and fixed chronological holdout. Global/multi-asset research, full astrology interpretation, provider APIs, comparative factor models, prospective registry automation, and semantic knowledge persistence are expansion work, not claimed implemented. Local evidence is not a deployed hosted service.

## Workspace evolution (v0.2)

The new minimal upstream modules are contained in `_vendor` with original licenses; adapters enforce stronger input constraints and expose exact scope. The Hermetic event path uses simple session returns and an all-starts descriptive baseline, separate from the log-return prediction models. The Aryaminus approximate lunar probe is deliberately isolated from the precise Skyfield adapter. The data preparation layer can normalize session dates to UTC and bind an optional receipt to input bytes; conventional controls align strictly before session close. Source-grounded interpretive references remain separate from coordinate geometry and empirical claims. No live provider or native host qualification implied. See ADR 0002 and current qualification receipt.

## Skill-first reconciliation (v0.3)

The primary deliverable is the portable Agent Skill, not the CLI/library. The existing numerical core remains one supporting implementation. The agent selects the responsibility, composes available scoped upstreams or uses bundled methods, develops independent branches, then synthesizes. A qualitative invocation does not require backtesting. For empirical questions, numerical research remains conditional on qualified data and a frozen protocol. The optional standard-library composition planner and handoff validator make route selection and gaps inspectable without NumPy or network; they do not execute upstream tools or certify findings. No server, UI, additional database, or brokerage integration. See ADR 0003 and skill composition references.

## Research-driven development (v0.4)

The skill evolves through useful beneficiary research rather than a predetermined feature/pilot checklist. Ordinary agent judgment selects research methods and sources; composition machinery is optional and is not a product objective. The corporate-anchor inquiry made shared-sky versus issuer-specific exposure and date-only uncertainty decision-relevant, so these methods now live in the portable skill. The numerical library remains unchanged except version metadata. The previous fixed-axis protocols and frozen calendar remain independent research records.
