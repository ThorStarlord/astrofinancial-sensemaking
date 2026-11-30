# Canonical repository and source provenance

Decision: the independently usable portable Agent Skill remains the product. `ThorStarlord/astrofinancial-sensemaking` is the canonical development source after integration. The Python package, optional upstream composition, tests and distribution workflow support the skill; do not turn them into a separate financial platform. Read ADR 0003 for the architecture.

## Reconciliation

The initial GitHub pilot was committed at `f1ca59199c7feb9608379accfed765af21cbb6e9`. The integration imports all 72 tracked files from the original local v0.3.0 snapshot (`2cb3c8ca46aa50a40c7c6171a40e416d6f22e69f`, tree `dec464e6abd8fe5164627a6b260cee33fd1c94a6`) without overwriting the pilot. Import commit `bb039514bb268ac4e8ec224a590dde0330c328eb` retains the remote pilot parent; local and remote development histories are unrelated. The three original local commits are preserved in the separately delivered `astrofinancial-v0.3.bundle` (SHA-256 `da129e1437ec176f071c19921ab0fc879ba0b54fe7889caaf0d172044c51acf7`):

- `99933bd0ee65baff8f77f331ef58c5ccb220f070` — portable foundation.
- `e948befb46de233c9532545e3283a01d05cae240` — scoped upstream integration and offline qualification.
- `2cb3c8ca46aa50a40c7c6171a40e416d6f22e69f` — skill-first composition.

Git HTTPS was unavailable from the local workspace; the GitHub connector can import a tracked-source snapshot but cannot directly push the local pack/history. The original three object IDs therefore are not ancestors of the GitHub import. Never reset or overwrite the remote pilot to recover them. Historical qualification receipts retain their original date, scope and then-current access limitations. They are not hosted-CI results.

## Repository operating loop

1. Recover the canonical revision and relevant pilot record, doctrine, registry, and skill instructions.
2. Select one beneficiary task and define the actual capability being improved. Reuse the existing skill and qualified components; distinguish source discovery from execution and scientific evidence.
3. Construct a bounded increment; capture reproducible evidence, including negative or unavailable results. Do not silently repair past evidence or retroactively classify exploratory results as confirmation.
4. Review the changed source, verify relevant paths and publish a scoped PR. Reconcile its results before choosing the next task. Avoid requiring the owner to approve reversible engineering choices; respect rights, credentials, scope and genuine external boundaries.
5. Build the portable skill from tracked files, validate the archive, and record its SHA-256 and source revision. Hosted workflow results must be observed, not inferred from a local pass.

The v0.3.1 patch corrects the pilot-reported hard-coded 2024 scope in the approximate reference comparison and reports actual input date bounds. This is a provenance correction, not improved numerical precision or market validation. New test fixtures use the three retained 2026 USNO reference observations. Older evidence is unchanged. Packaging is deterministic from identical tracked file bytes and explicitly excludes the research archive and any untracked local data.
