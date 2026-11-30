# Third-party notices and provenance

The original Astrofinancial Sensemaking code is MIT. Version 0.2 includes narrowly selected third-party MIT code; original notices are included alongside the code and in the built wheel and skill.

## Hermetic Alpha

- Repository: https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48
- Copyright (c) 2026 Hermetic Alpha Contributors. Exact LICENSE blob `e3e88a2c19d728053d20eea9fe82c9cd4a26528f`; retained as `_vendor/HERMETIC_LICENSE.txt`.
- `_vendor/hermetic_math.py`: byte-identical `src/hermetic_alpha/astro/math.py`, verified blob `c3c02d0d8d59f6d6542c51c4ce9c20f8a5ea74c9`.
- `_vendor/hermetic_events.py`: selected functions and result class from `src/hermetic_alpha/labels/market.py` (blob `cd3a41b7f94a83da3dcd537d595bb0b62220a4ad`, lines 22–49), `src/hermetic_alpha/models/market.py` (blob `21857d585d211ce42e9d545c771e88c92be08f7b`), and `src/hermetic_alpha/analysis/event_study.py` (blob `51abf45b5368705ded665df30cbd3f1e4779a851`, lines 365–389, 473–537). Function bodies retained, unused helpers removed and imports consolidated. Not full upstream files or package.

## Aryaminus Astro

- Repository: https://github.com/aryaminus/astro/tree/82df4c1c285cb470625373a716bab86c343e4b6e
- Copyright (c) 2024–2026 Astrology API Contributors. MIT license text plus disclaimer, exact LICENSE blob `8e22c45329b0184c2ca1b3edc2c906f0d47ef986`; retained as `_vendor/ARYAMINUS_LICENSE.txt` (repository metadata NOASSERTION).
- `_vendor/aryaminus_lunar.py`: selected analytic Sun/Moon routines from `skills/astrology/scripts/astro_engine.py` (blob `8282c686a8019774c1574a94c02d2b216934f9e2`, selected lines 468–529 and 577–593). Imports consolidated and unused helpers omitted. No Swiss fallback or other third-party engine bundled. Not full upstream implementation.

Interpretive and financial workflow references are linked and summarized independently; no upstream interpretive corpus or trading code is distributed. Other third-party dependencies are separately installed under their terms. Swiss Ephemeris/pyswisseph (Astrodienst; AGPL/professional licensing) was used only as a local investigation tool for the prior and replayed historical observations; no code or dependency from it is distributed. Matplotlib's historical GOOG sample was used locally; original vendor, adjustment and redistribution rights are not qualified. No raw financial series, ephemeris kernel, or per-event historical data is bundled. USNO reference phase observations are attributed in the original receipt. Full transitive dependency and data-rights audits remain open.
