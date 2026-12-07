# Thematic and relational astrological interpretation

Use this method when the question benefits from knowing **what** a planetary principle signifies, **how** it is qualified, **where** it is situated and governs, **with what** it interacts, and **when** it becomes relevant. These are distinct symbolic relations, not scientific causal variables by default. Interpret the financial subject independently. A chart of a corporation or a policy release is not a human psyche.

## Qualify the chart before assigning domains

Identify the subject, event (constitution, security listing, policy announcement, ingress or other declared reference), historical source, timestamp/interval, civil-time conversion, location and coordinates, zodiac, ayanamsha if applicable, house system, ephemeris and uncertainty. A timestamp of publication is not the time of a vote, nor a timed event chart the natal chart of its institution. For national ingress charts use a justified capital reference; for a release specify its institutional reference city rather than inventing a room. A shared global sky differs from a location-dependent chart.

Use a separately available, licensed calculation provider with matching conventions. The [pinned Western upstream](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/western.md) uses whole signs; adopt tropical whole signs as a reproducible Western *research convention*, not the only traditional choice. Compare a declared quadrant convention (e.g. Placidus) when it materially changes a reading; keep Ascendant and MC degrees distinct from whole-sign cusps. In Vedic use separately calculated Lahiri Lagna and whole-rashi houses for this Parashari-oriented baseline; do not silently equate them with Bhava Chalit or another cusp system. If no time is known, do not use noon or substitute the Sun/Moon sign as a recovered Lagna. Explicitly declared Moon-relative methods are distinct from actual local houses and require their own source and robust Moon sign.

For supplied longitudes and Ascendant in the **same frame**, run:
`python scripts/house_geometry.py chart.json`
with JSON keys `ascendant` (degrees in [0,360)), `positions` (body-name/degree mapping), and optionally `cusps` (12 ordered quadrant cusps). Without cusps it classifies whole-sign occupation, classical cusp/sign lords and lord-house locations. With cusps it classifies only supplied quadrant geometry; preserve the actual system name in the source record. Empty houses still have rulers. Missing lord coordinates remain null. The script is not an ephemeris, validates arithmetic not historical provenance, and does not mix tropical and sidereal coordinates. Rulership uses the seven classical bodies; modern outer-planet interpretation does not silently replace them. Do not infer house strength, angular proximity, sect or yogas from house number alone.

Sample uncertainty and alternative times/locations and separately compare house systems. Distinguish stable occupation, conditional occupation and unqualified chart factors; do not present a sampled interval as a continuous bound. Near any cusp use full precision. A broad date-only envelope often defeats house claims while leaving useful planet/sign/aspect themes.

## Planetary themes: functions rather than a bullish/bearish lookup

Western source: [pinned contemporary archetypes and aspect method](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/western.md), and [mundane ingress/planet significations](https://direct.skyscript.co.uk/ingresses.html). Vedic source: [pinned graha karakas and Bhavas](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/vedic.md#L8-L45), [pinned sign/dignity tables](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/scripts/astro_engine.py#L348-L382). These are contemporary traditional summaries, not authenticated classical editions or evidence of celestial effects. The following are independently composed research prompts, not traditional finance rules:

| Western planetary lens | Differentiated symbolic functions | Candidate financial objects and rival readings |
|---|---|---|
| Sun | identity, authority, coherence, visibility | executive mandate, state authority; decisive leadership versus concentration of decision power |
| Moon | responsiveness, security, habitual needs, public mood | spending, deposit behavior, sentiment; reassurance versus reactive withdrawal |
| Mercury | exchange, classification, reasoning, negotiation | disclosure, transmission, pricing information; clarification versus fragmented information |
| Venus | valuation, attraction, accommodation, tastes | valuation, consumption mix, bargaining; durable desirability versus expensive enthusiasm |
| Mars | initiative, contest, separation, effort | industrial execution, capex, competition; constructive mobilization versus costly conflict |
| Jupiter | growth, confidence, law, generosity, excess | lending, expansion, investment appetite; productive scale versus overextension |
| Saturn | limits, endurance, obligation, time, structure | maturities, regulation, capacity, capital discipline; contraction versus durable construction |
| Uranus | novelty, independence, rupture | adoption, technical substitution; productivity versus instability |
| Neptune | ideals, uncertainty, permeability | narrative, expectations, opacity; coordinated aspiration versus mispricing |
| Pluto | power, concentration, deep restructuring | ownership, governance, institutional transformation; renewal versus coercive concentration |

Vedic natural significations are not functional lordship: Surya (authority, vitality); Chandra (mind, nourishment); Mangala (force, courage); Budha (speech, calculation, trade); Guru (knowledge, wealth, counsel, dharma); Shukra (comfort, relationship, refinement); Shani (effort, delay, endurance, hardship). Rahu/Ketu have traditional amplification/foreignness and separation/release themes, respectively, but require qualified node convention; do not apply them as Western outer planets or infer node drishti from the seven-graha screen. Vedic candidate research may contrast resource stewardship versus excess (Guru), discriminating information versus confusion (Budha), or sustained work versus encumbrance (Shani). Keep the Lagna, each actual lordship and the rashi dignity separate. A natural benefic may rule difficult houses; a natural malefic may rule important constructive domains. Do not turn either into a market verdict or claim full functional beneficence from a label alone.

## Zodiac themes qualify expression, not the domain

In Western tropical work use element/modality with the actual planet, ruler and relations. Fire/action, earth/material consolidation, air/exchange, water/receptivity are lenses. Cardinal initiation, fixed maintenance/resistance, mutable transition/adaptation are dynamics, not outcome signs. More specific prompts: Aries initiation; Taurus retention/resources; Gemini differentiation/exchange; Cancer preservation; Leo visibility/authority; Virgo analysis/refinement; Libra negotiation; Scorpio consolidation/hidden stakes; Sagittarius orientation/expansion; Capricorn organization; Aquarius collective structures; Pisces permeability. These are compact working symbolic descriptions; a planet in Taurus does not thereby occupy house 2.

In Vedic work begin from the actual rashi and classical lord, then consider dignity, relevant natural/functional meanings, Nakshatra and its lord when verified. Movable/fixed/dual qualities and graha relationships may qualify a reading, but do not mechanically copy Western psychological sign interpretations. Sources: [Western sign/element/modality rules](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/western.md#L33-L69), [Vedic rules](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/vedic.md).

## House themes: contextual domains

Western mundane reference: [Skyscript, Ingresses and mundane houses](https://direct.skyscript.co.uk/ingresses.html); [house system and general Western themes](https://www.astro.com/astrowiki/en/Houses). Vedic natal reference: [pinned Bhava descriptions and lordship](https://github.com/aryaminus/astro/blob/82df4c1c285cb470625373a716bab86c343e4b6e/skills/astrology/references/vedic.md#L8-L58); [Bhava groups](https://www.aryapanchang.com/knowledge/houses). The corporate column is a **constructed analogy**, not a classical text or return rule. Reconstruct institutional function rather than mapping a person to a company.

| House | Western mundane inquiry | Vedic natal Bhava themes | Corporate candidate domain |
|---|---|---|---|
| 1 | populace, collective condition | self, embodied life | organization and operative capacity |
| 2 | treasury, financial activity | resources, family, speech | own assets, income, liquidity |
| 3 | transport, communications | effort, siblings, communication | information, logistics, initiatives |
| 4 | land, buildings, internal foundations | home, property, contentment | infrastructure, productive base |
| 5 | education, recreation, speculation | intelligence, children, creativity | innovation, discretionary risk |
| 6 | labor, service, public health | debts, disputes, service | obligations, labor, execution, operating costs |
| 7 | international relations, opponents | partnership, exchange with others | counterparties, contracts, competition |
| 8 | public mortality, external financial relations | inheritance, hidden change, longevity | funding by others, covenants, refinancing, restructuring |
| 9 | legal, educational and international institutions | dharma, teachers, fortune | legal jurisdiction, international activity, strategic knowledge |
| 10 | government, public authority | work, status, public action | governance, management, mandate |
| 11 | legislature and allies | gains, aspirations, connections | realized gains, alliances, distribution networks |
| 12 | confinement, covert affairs, institutions | expenses, loss, withdrawal | expenditures, latent risk, constrained operations |

Mundane ninth-house law and tenth-house authority are not interchangeable. The second/eighth axis distinguishes own resources and obligations involving others; distinguish accounting stock, cash flow, debt, fiscal revenue and market value. Fifth-house risk taking is not the same as eleventh-house gains. Sixth-house service and debts are not synonymous with eighth-house shared capital or twelfth-house expenses. Choose the financially meaningful domain before examining returns.

In the Parashari baseline, distinguish Kendra (1,4,7,10), Trikona (1,5,9), Upachaya (3,6,10,11), Dusthana (6,8,12); the groups overlap and support contextual questions rather than additive good/bad scores. For this event-chart application do not infer individual karma, mortality, destiny, or personal psychological states. Full functional lordship, yoga, cancellation and Shadbala require additional qualified rules and inputs.

## Compose relationships into a reading

Western: select a planet or connected aspect network by relevance to the question; interpret its natural role and sign condition. Read its occupied house, the house(s) whose cusp/sign it rules and their occupants; trace ruler placement/dispositor and relevant aspects, preserving direction of house lord linkage. Separate angular position by degree from angular whole-sign house. Compare alternative meanings and competing configurations; do not treat an isolated house as a universal sector code.

Vedic: calculate Lagna and Lagnesha; identify each relevant graha's natural karaka, the actual Bhavas it governs, occupied Bhava, rashi condition, dispositor and directed Drishti using [event transmission](event-transmission.md). A lord of 2 and 9 in 8 connects both domains to the occupied domain; this is not an eighth-house-only reading. Distinguish Graha Drishti from Western aspects and avoid mechanical transfer of Western mundane mappings. A Vedic reading of a policy event is an explicitly constructed event-chart application, not established natal or mundane doctrine.

A hypothetical Western Saturn in Capricorn in the eighth can suggest durable debt governance or burdensome funding constraints; Jupiter relationship introduces expansion-versus-discipline alternatives. The same Saturn in the tenth can motivate questions about authority, mandates and accountability. Neither indicates a negative return. House lord relationships may be the more informative observation: a tenth lord in the second connects governance to own resources, whereas a second lord in the tenth reverses the relation. The financial counterpart is an investigation of mandate, accounts, decisions and actual transmission rather than proof of astrology.

Whole-chart synthesis: find the question-relevant organizing relations, compare multiple paths from domain to domain, and retain counterweights. Do not concatenate 12 house descriptions or force a single dominant planet. Distinguish what is shared across charts from what could discriminate them. Reuse [integrated synthesis](integrated-synthesis.md) for actual financial observations. If the house branch adds no discriminating theme or is too uncertain, report that result.

## Temporal activation and comparison

A transit in a natal house requires a qualified natal Ascendant/house frame; a planet crossing an event chart's house cusp is not that planet entering a zodiac sign. Determine timing by actual provider geometry, separate exact hits, sampled intervals, station/repeated passes and relevant financial availability. For date-only natal charts use stable sign/aspect contacts and their functions instead. For Vedic Gochar specify the reference Lagna or separately justified Moon-relative convention and directed contact. Dasha/antardasha interpretation, if a sourced exact natal seed and qualified method exist, composes natural signification, functional lordship, occupied Bhava, dignity and transit context; use a qualified upstream timeline rather than inventing periods. No Dasha calculation or qualification is supplied by this increment.

Compare Western and Vedic readings on their own terms before synthesis. Related geometries and similar themes are not independent evidence; disagreements in house or ruler conventions can be informative sensitivity, not something to erase.

For interdependent domains, typed paths, changing chart topology and financial feedback, see [thematic systems](thematic-systems.md). Its schedule-confounding comparison distinguishes relational composition from asset-specific discrimination.

For extended timing use [thematic evolution](thematic-evolution.md), preserving the fixed chart's actual house lordship while tracing the transiting carriers; separate changes in occupied reference domain from changes of event chart.

## Evaluate added interpretive value

First compare the same financial question with and without the new house relations, holding available facts constant. Identify what new domain, relation or competing interpretation results, and whether it changes a research question or merely renames a known fact. Preserve a null result. For empirical work register the chart identity, time/location, convention, selected relation, comparison group, outcome, window, ordinary financial controls and eligible data before reserved outcomes are inspected. Check exclusive exposure and clustered event support before estimation. Distinguish symbolic E0, registered hypothesis and evidence; no trade decisions from the symbolism. See the repository's [worked BB/Petrobras and FOMC case](https://github.com/ThorStarlord/astrofinancial-sensemaking/tree/main/research/thematic-interpretation).
