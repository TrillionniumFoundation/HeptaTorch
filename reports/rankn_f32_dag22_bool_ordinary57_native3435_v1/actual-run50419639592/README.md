# Actual original22 combined3435 execution: qualification failed

Fixed run 50419639592, job 155566441972, attempt 1, at source head 665af54df3d146bd48b41fa6cb0774b9f5b0d05e completed with failure. The complete terminal job log is 2,038,541 bytes / b2e0df9806d8497eb3cf2ac1e116f0dbb4e2ad06587bc72a6e50843e1a37bb0c. The complete official attempt job response and both original artifact metadata are retained alongside it.

## Actual execution

Both independent 62-unit native cold builds succeeded. The original pinned Torch reference completed all 22 trajectories. Both native images completed all 22 native trajectories. The original native byte/EOF reader passed. These are actual process results in the full job log.

The final original qualifier then failed in torch_case.py compare_trajectory at the exact predicate event["actual_all_leaf_gradients_none"] is True. The exception is: actual Torch negative leaves the same unbound gradients as the native atomicity contract. Native and Torch processes both executed; overall qualification remains HOLD.

The stdout does not identify the first failing negative case or list its complete leaf gradient observations. The two original archives have therefore been retained for strict receipt and diagnosis. Their payloads have not yet been received in this hosted review. The complete original expectations and negative predicates remain unchanged.

## Exact original artifacts

| Archive | ID | ZIP bytes | SHA-256 |
| --- | --- | ---: | --- |
| Native cold builds | 17283484235 | 134226066 | cb4734acb0f24a53aedef0565b2c014ab59fc769a3fe31dfb3299a21a298318d |
| Original22 application | 17284732135 | 697004497 | 20005c8653ac06ceaa085678038be5b0f1c032dbd17e668f66a5965e0027db93 |

The root reviewer checks the exact run/job/head/attempt, all original step outcomes, both artifact metadata and five actual stdout stage objects against the complete original log. It passed 37 checks. It does not replace archive admission or infer the absent Tensor observations. The newer retained-plus-Int64 image has separate source and native gates; this failure is not a result for that image.
