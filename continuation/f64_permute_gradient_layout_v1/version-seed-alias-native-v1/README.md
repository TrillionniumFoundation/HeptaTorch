# Native permute gradient Version: seed and alias pressure

This entry runs the existing 16-case seed/alias suite through the exact HIA candidate derived by the original54 entry. It uses the 64-unit source composition published at `dbc78c24ee0bc6d914e43017dcad441f972f91f3`. The native collector loads the original Runtime, Session, EventJournal and Owner observation path from that candidate. The NativeAPI changes only its final empty-Owner count from one original27-case batch to one check after each of these 16 cases.

The cases cover ordinary and tracked seeds, mutated seeds, seeds that alias the leaf or its existing gradient, inverse layouts, retained outputs, clone parents, empty and scalar tensors, stale saved versions and repeated backward. The original suite and plan stay byte-identical. Their numerical predictions remain annotations; they are not an oracle or a passing criterion.

## Actual execution and comparison

The integrated workflow retains every one of the main54 base's 49 steps and inserts three steps before its existing archive. It first collects two fresh native executions, then two fresh fixed Torch executions, and finally compares the complete actual observations.

| Population | Planned actual observations |
| --- | ---: |
| Native cold process a | 16 |
| Native cold process b | 16 |
| Fixed Torch process a | 16 |
| Fixed Torch process b | 16 |
| Cross-backend pairs, a/a and b/b | 32 |
| Native cold a/b pairs | 16 |
| Torch cold a/b pairs | 16 |

The original54 entry retains its strict all54 equality gate and its original600-second child supervision. Each additional native/reference child also uses the original600-second supervisor. Reference collection still runs if the extra native collection fails, provided the original dtype prerequisites succeeded. The semantic comparison runs only after both collectors have produced complete validated records.

The new comparison's closed field contract identifies the shared actual observations, including shape, stride, dtype, gradient flags, Version, logical f64 bytes, storage offsets and lengths, and within-case alias relationships. Raw process-specific storage identifiers are retained. They are not compared as pointer values across processes.

Torch's complete physical storage hex and the native Owner files remain in their original records. The native snapshot API supplies actual buffer length and logical bytes; this entry does not assert a complete physical storage byte comparison at every snapshot. Native rejection records retain the actual native status and complete Owner before/after records, while Torch records retain its complete exception. Matching the shared rejection behavior does not assert identical exception text.

## Complete retention

The native collector preserves each supervisor receipt, stdout, stderr, complete child report, per-case result and latest progress before enforcing success. A failure in one child does not suppress the second child or replace the original failure. Cleanup, input checks, report writes and console emission retain their own failures.

The workflow copies every fixed input, the input document itself and the actual invocation workflow into `VERSION_PERMUTE_SCOPE/seed-alias-pressure/complete-fixed-sources`. It checks whole source identities before and after the copy, preserves modes, parses Python source with the actual CPython interpreter and records the current commit. The workflow is captured from the invocation commit without creating an input/workflow hash cycle.

All new source copies, raw collector outputs, comparison records and consoles live under the original VERSION scope. Its existing complete PAX archive and always-on uploads therefore preserve them with the main54 source and native outputs.

## Source and publication boundaries

The main54 package's construction roster describes its original49-step workflow. Its exact body is retained separately as `version-native-qualification-v1/original-main54-workflow.yml.txt`. The sibling workflow integration record names the final52-step workflow and records the complete forward and inverse edits. It replaces only that workflow path in the final publication; all original main54 program and fixture bodies remain unchanged.

Source construction and source review do not grant numerical qualification. The recorded actual runs determine the result of this candidate. This entry does not admit the candidate to the canonical package or claim full PyTorch compatibility.
