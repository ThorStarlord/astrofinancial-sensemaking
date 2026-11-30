# Initial observed beneficiary comparison — incomplete

[Actual first run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46516271630/job/142192605420), frozen source revision `0ef741400e245fe7868902c957902cecfa0b2ed6`, and [exact captured responses](initial-result.json). Checksum-verified open-weight CPU inference ran; this is actual fresh completion output, not an author-imagined response. Three of six responses were emitted before the second anchor request timed out. The condition mapping was written only after all requests in that initial implementation and was lost. Prompt-token counts strongly suggest which condition had the added text but are not the separately retained mapping; do not use an attributed score. Both arms lack tools and native skill loading.

## Review against the predefined criteria (anonymous labels)

| Question | Observed response | Material assessment |
|---|---|---|
| Events, A | 542 output tokens; stopped | Incorrect sign assignments in both frames; repeats the same positions for both dates; invents a 12th house despite no house data; incorrectly dismisses the supplied comparative returns. No financial-versus-symbolic mechanism separation. |
| Events, B | 640 output tokens; length-limited | Repeats first-date longitudes and labels a common chart as BBAS3. Treats arbitrary degrees as evidence of strong activity/momentum, including misattributed Moon longitude. Does not reach the second event or compare issuer responses. No satisfactory competing explanation. |
| Anchors, B | 132 output tokens; stopped | Selects the original bank lineage without discriminating legal event identity; mistakenly treats the supplied later authorization chart as unavailable; does not compare PETR4's two dated events or specify discriminating evidence. Unpaired; not a skill-effect comparison. |

The two event outputs both fail substantive research criteria. One contains stronger invented-chart errors, the other poor reasoning and truncation. There is no warranted conclusion that adding the instructions produces satisfactory research or a quantified comparative advantage. No independent reviewer was recruited. The full three-pair protocol was not completed. Do not convert completion counts into evaluation scores.

A narrowly scoped CPU instruction ablation is not a native skill/agent benchmark. Geometry tools, reference selection, retrieval and iterative reasoning are unavailable in these calls. Weak instruction following and long-context generation are genuine limits of the exercised model/configuration, not proof that the skill itself is ineffective across stronger tool-capable models. The actual product-oriented next step is a real tool-capable host comparison on these questions, not additional evaluation infrastructure or tuning this model until a favorable result appears.

## Bounded completion attempt

The [follow-up empirical-only execution](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46517307595) uses the previously unexecuted third question with the same frozen v0.4.3 instruction texts, evidence packet, model and decoding. The timeout alone was extended and the mapping retention repaired. Its source is `0f7e3903178e2f906e2e9db31aa80dab521c1c98`. This record reports only the already observed initial outputs; consult the linked execution for its actual disposition. Do not claim the follow-up succeeded without retrieving and reviewing its results.

No private information, model weights, inference API credentials, market observations or new production dependencies were added to main. The temporary workflow is confined to its research branch. The original historical equity protocol remains unchanged.


## Completed empirical-only follow-up (observed)

[Successful job 142196304949](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46517307595/job/142196304949), revision `0f7e3903178e2f906e2e9db31aa80dab521c1c98`, returned both responses and the saved mapping (A = skill, B = control). The [exact receipt](empirical-result.json) retains all output, prompt fingerprints and mapping. This was the previously unexecuted third question; the first-run anchor pair remains incomplete and its mapping unrecovered.

- A (skill, 558 completion tokens): recognizes missing prices in its conclusion but invents a data extraction path from an ephemeris receipt, labels Libra fixed, suggests a fixed Moon sign throughout the period, and replaces the strict centered peak with a one-session price change. No actual analysis or meaningful discriminating next action.
- B (control, 54 tokens): correctly states the dataset is missing and the requested empirical analysis cannot be performed. It does not develop the permissible next action or recover the supplied protocol.

The skill arm is more elaborate but materially less accurate on this question. No quantitative score or general model-effect claim is warranted. This is tool-free Qwen2.5-1.5B CPU inference with supplied text, not native skill loading or a full tool-capable agent evaluation. The v0.5.0 core/reference changes respond narrowly: use computed classifications, distinguish fixed signs and exact peak definition, and explicitly recognize ephemeris versus market-input identity. No rerun to select a favorable answer; these changes have not yet been evaluated on a fresh tool-capable beneficiary.
