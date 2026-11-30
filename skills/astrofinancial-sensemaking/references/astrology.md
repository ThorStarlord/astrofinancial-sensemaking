# Independent tradition analysis

## Shared astronomical inputs

Use geocentric apparent ecliptic longitudes of date, degrees, UTC observation times. Lunar elongation is (Moon - Sun) modulo 360. Western phase and Vedic instantaneous Tithi share that quantity. For non-lunar work, verify frame, speed, nodes and epoch before interpretation.

## Western

Default to tropical zodiac. For a given Sun-Moon elongation, distinguish exact primary phases (0, 90, 180, 270 degrees) and intervening intervals. Use named traditional or modern source conventions; do not claim financial consequences solely from them. Mundane or corporate chart interpretations require a sourced method and, for houses, known event location/time.

## Vedic

Default to Parashari-oriented sidereal practice with a documented Lahiri ayanamsha where relevant. Instantaneous Tithi is floor(elongation / 12) + 1; first 15 are Shukla, last 15 Krishna. It does not require an ayanamsha because both longitudes shift equally. For Nakshatra, require verified sidereal lunar longitude and declared convention; for sunrise-based Panchanga, require location and sunrise. Dashas need a qualified chart and method. Do not substitute Western aspects for Graha Drishti. The initial implementation computed phase and instantaneous Tithi only; v0.2 adds supplied-coordinate classifications.

## Source candidates (full interpretive workflows not bundled or runtime-qualified)

- Aryaminus Astro: https://github.com/aryaminus/astro/tree/82df4c1c285cb470625373a716bab86c343e4b6e — separate calculations from sourced interpretation. Check the specific reference and license before using.
- WVanderen: https://github.com/wvanderen/astrology-skill/tree/a9339b3c7151313530aa5002572c6612a2cfd59f — retrieval-first Western interpretations; calculator is separately AGPL.
- Astro Ascendant: https://github.com/astro-ascendant/skills/tree/e6ba6ef39b66e0b2949e3593eb2cd99461a8bab9 — source investigation only, AGPL.
- USNO primary phase observations: https://aa.usno.navy.mil/data/MoonPhases — astronomical reference, not interpretive evidence.

Retrieve applicable sources when possible. If unavailable, give the computed classifications and say interpretive claims are unsourced/not evaluated; do not invent traditional doctrine or financial mappings.

## v0.2 source and geometry extension

See [interpretive methods](interpretive-methods.md) for specific pinned source passages and bounded Western/Vedic research use. The snapshot interface now supports supplied multi-body tropical geometry and optional supplied sidereal offset; it does not qualify the input engine. The extracted Aryaminus Sun/Moon timing probe remains separate from precise-coordinate calculations.
