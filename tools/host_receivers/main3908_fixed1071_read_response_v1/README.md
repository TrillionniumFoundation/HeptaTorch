# Preserve complete failed immutable reads

This source variant changes only the bounded publication reader. Its successful byte checks, complete success journal, 16 MiB single-record cap, and complete publication/unknown-outcome implementation remain unchanged. On a returned response that fails the original body or identity checks, the reader now records the entire tool response before rethrowing the original error. The unchanged original executor includes that response in its full failure-publication payload.

The original window0 read failure and its unavailable first tool response remain recorded at commit 5d19332f36bbc7b6a8193c1098c64d0bc96ec287. This change does not reconstruct that missing response and does not reclassify the original failure.

The new host profile changes exactly one of twelve source pins: bounded_publication. The other eleven source bodies, original producer, plan, receiver, codec, executor and collection join remain fixed. The original b04e9a36 profile remains the profile of the first window and its saved-parts continuation. Future windows may use this explicit new profile after separate admission.

Validation includes 62 finite controls: unchanged complete valid reads and journals, complete tool-error/null-body/identity-refusal responses, unchanged thrown errors and input limits, and propagation through the unmodified executor into a mock failure publication. Every control is explicitly non-native and uses no real Git calls, decoded original streams or original window execution. Complete observed synthetic exception stacks are retained; their bytes are not asserted stable across replay contexts.

The unchanged host loader also completed a metadata-only pending run with 18,443 original plan checks. Its entire 1,172,963-byte output equals the original output after changing only the exact profile pin, bounded-reader source pin and derived input identity. No original window log, byte decoder, state mutation, START, native or Torch execution occurred.

A process-local guard does not provide cross-runtime exactly-once execution. A fresh runtime must recover immutable START, checkpoint, terminal and failure records and must not automatically restart a completed or unresolved window. The original failure-export size limit remains in force; retaining a returned response in the failure journal does not promise that arbitrarily large tool payloads fit that limit.
