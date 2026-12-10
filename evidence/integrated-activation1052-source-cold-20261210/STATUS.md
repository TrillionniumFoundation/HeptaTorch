# Combined 1052 source and actual cold builds

This publication records a new combined native HIA source and its two successful
cold builds. It does not qualify the combined runtime for all numerical use.

| Obligation | Result at this publication |
| --- | --- |
| Complete component-source projection and inverse to the original 800 runtime | PASS |
| 50 damaged complete-source cases, 100 production refusals | PASS |
| Two independent cold builds, all 22 objects and the final ELF compared | PASS |
| All original component matrices and lifecycle/resource predicates | Running in a separate recorded execution |
| Inherited 33 runtime matrices | Pending; a source-control defect is being repaired in a separate package |
| Mixed operator graphs | FAIL: Tanhshrink followed by Softsign produces root-gradient Version 0 where the actual reference produces 2 |
| Full PyTorch rewrite | Incomplete |

The frozen source SHA256 is
`6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf`.
Its 1052 functions include eight changed parent functions and 25 added functions.
The two independent builds produce ELF SHA256
`4b82f963efe2ea5ce08475de080c940f1c7ede0a96edf29ec62b3718c373e768`.
Both build directories contain 22 actual object units and 46 recorded compiler
and linker process records. The physical reader checks all 46 corresponding
object/image entities between the two directories using their complete bytes and
distinct filesystem identities.

The durable cold-build process `1a25f3e49e1-10ced-282f` terminated successfully
with exit code 0, complete output and empty stderr. The independent first and
second build report SHA256 values are, respectively,
`8129ac970431bb2493bf8f22d3136f4e116782ea80754cce7285068ca3c39004` and
`81e29c1303b5cb9f30e0810fd01d4363c6510fbf2a78debd4c5a3047393ffafb`.

## Complete cold evidence

`index.json` inventories 172 real files totalling 64,876,522 uncompressed bytes.
The associated `source-cold-evidence.tar.xz` is 7,830,936 bytes with SHA256
`b2823125a6a67a2e247855eaa360399ee4f309850aae3a5f810a0ecb76e928e6`.
It contains both complete cold-output directories, source-control reports,
complete projection evidence, original process streams and receipts. The
source-input inventory is included; payload copies of that separately inventoried
source snapshot are not included in this archive. The repository source batch and
its pinned component sources provide the published source material.

## Subsequent orchestration corrections

The 14 source-contract inputs remain frozen. Two defects in their command-line
orchestration have separate successor entry points and preserve the original
failures.

`probe_negative_fixture_v2.py` retains every original assertion and native
request. Its sole correction hashes the complete raw `Owner["bytes"]` payload
instead of passing the surrounding dictionary to the hash function. The
whole-file inverse is recorded in `negative-fixture-derivation-v2.json`.
The original Owner reader fetches the full reported allocation length; both
rollback comparisons still compare the entire Owner byte payload and its
structural metadata. The real single-unknown-operation and successful-prefix
rollback probes, followed by independent physical replay, passed. Their complete
evidence belongs to the later component-qualification evidence set.

`write_observers_v2.py` calls the unchanged frozen generator for all nine workers
and verifies every generated worker through its original production admission.
It corrects only the output-record writer's duplicate `component` keyword.
The first writer failure remains recorded. The new writer and all 36 complete
observer corruption controls passed in process `1a25f69842b-10ced-2d3b`; that
process then started the unchanged five component execution gates.

The mixed-graph failure is a real native ownership or accumulation-path blocker.
It is not waived by the source, cold-build, component-source, or negative-fixture
results. Its original candidate, source identities, case bytes and failure streams
remain frozen. A native correction must create a separately identified candidate
and pass its own numerical gates.
