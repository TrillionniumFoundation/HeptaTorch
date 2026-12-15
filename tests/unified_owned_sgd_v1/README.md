# Unified F32 owned SGD — validation pending

This checkpoint is incomplete. It has not produced a full native21 plus actual
Torch numerical PASS. The local environment reset during validation and erased
the temporary native records, reference records, wheel, environment and partial
archives. Authored code was reconstructed from the tool records; all 22 original
files and source-manifest SHA a5e8d1b39512459aa84576422ae5497716c69c943d7ba2ab5112021de37764fe
were restored exactly from persistent history. No missing result is manufactured.

The gate preserves original selected SGD cases 1–13, 15, 18, 19, and five schedules
of 64, 64, 64, 64 and 32 steps. Dyadic values, metadata, Versions, ownership,
reclamation and identity relationships retain their original exact predicates.
All long-schedule values require the original actual Torch isclose predicate
(rtol=5e-5, atol=5e-6, equal_nan=True). There is no numerical fallback.

Before the reset, actual fixed Torch observed all original24 and long5/288 steps.
The serial native/pure attempt completed original16 and four long schedules
(256 steps); the 300-prefix worker was SIGKILLed without a numerical assertion.
These are partial observations, not complete qualification. A third streaming
attempt has unknown final state and is not counted as passing.

The new workers run serially and release memory between cases. stream_store.py
keeps every structural row on disk, compares rows in their original order, and
streams the unchanged original JSON format. The original replay has one explicit
image-name binding substitution; its census has one I/O substitution from an
unused returned byte buffer to complete streaming hashing. All original source
files, numerical, metadata and Owner predicates remain unchanged. Streamed JSON
matched all 605285 bytes of a real original case before the reset; the complete
streaming gate still requires validation. All 42 worker receipts are retained.

Native/pure Python observers additionally enforce RLIMIT_AS=768 MiB. Their native
children keep the original 64 MiB limit; the separate actual-Torch processes do
not inherit the observer cap. Memory exhaustion fails the worker and cannot
produce a passing gate. The complete streaming run remains pending.

Reference collection verifies the complete official Torch2.15.0+cpu wheel and
12567 immutable installed members before/after. Shared-support venvs are allowed;
complete_private_reference_custody and original_qualification_replayed stay false.
This gate does not establish typed optimizers, all optimizers, the historical
full35 suite, or a complete PyTorch rewrite.

Run collect.py with --torch-python --wheel --output. Then run.py requires
--binary --expected-source-sha --expected-native-sha --reference --torch-python
--wheel --output. Use Python3.12 -I -S -B for those coordinators. The selected
native ELF must retain its complete source, build manifest, tools, objects and
process receipts. All output roots must be absent. Only
PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH is a final passing status;
PASS_CURRENT_NATIVE21_AND_COMPLETE_PURE_REPLAY alone is insufficient.
