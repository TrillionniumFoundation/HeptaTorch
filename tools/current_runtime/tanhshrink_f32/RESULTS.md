# Tanhshrink F32: executed v5 results

The independent 1036-function Tanhshrink candidate completed its declared source,
build, strict numerical, lifecycle/resource and physical replay gates on
2026-12-10. The durable pipeline job was `1a25f29bde4-10ced-25b7`:
exit 0, complete durable stdout/stderr, no truncation, 42,512 stdout bytes and
zero stderr bytes. This records the bounded F32 implementation and its executed
tests; it does not certify full PyTorch equivalence or the later combined 1052
candidate.

## Fixed identity

| Input or result | SHA256 |
| --- | --- |
| Fixed 1027 parent source | `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4` |
| Tanhshrink 1036 source | `01a33335b9fc72a324cba39b204b79ed4f0d588efde0ec27d1af65292f0db3bf` |
| Source contract | `fa9b743b4eaafdc8e42cec4d67008644c3b305c5819132c99913820f62f7ca67` |
| Actual ELF, identical in both cold builds | `107de773266e4442eedfb2e123f71923edefb0763f780040e7fdc2b1d0c9643c` |
| Two-cold report | `b1773e58d5630fe0b02ab6f2a2a814a1bff8197a57e3b71f6dbe700c55d09675` |
| Strict producer report | `dd18f0291b5835aacbd387eb19a34c99d1b2a6339675b6966d215951b3631a86` |
| Independent reader report | `af680a3d50592c47e419f71dc964dc31fa334b386257d1511fea92f727e70fff` |

The operation reserves command 3 / unary selector 65552 / graph 73. It is
derived directly from fixed integrated1027, changing six declared shared
function bodies and adding nine functions. Complete byte reversal restores
the parent and its original800 ancestry. The Softsign candidate is not a source
dependency.

## Executed gates

| Gate | Outcome |
| --- | --- |
| Production source controls | 32 actual corrupted candidates, all refused by each of two production readers: 64 refusals |
| Two fresh cold builds | 1036 functions; 22 compilation units; 46 real compiler/linker processes; independent output files and complete byte equality |
| Hidden saved tanh topology | A separate native Storage and Version is saved; the unpublished temporary node is collected by the runtime finalizer |
| Strict real-reference matrix | 2376 cases, including 928 direct leaves, and 1192 seeded first backwards |
| Lifecycle and unsupported dtype controls | All original 20 controls plus 3 direct-leaf repeated-backward controls |
| Actual allocation failure | Status 3 under a real 16,363,520-byte native address-space limit; exact Owner rollback; successful forward and backward after restoring the limit |
| Independent replay | All 2376 original main-matrix numerical predicates; all 151 process records, 40,423 frames and 13,968 physical Owner files |
| Real Torch custody | All original 11 provenance checks and all 12,567 installed wheel members / 751,277,549 bytes verified |

The producer process was PID 2522692, exit 0, 185.77284640679136 seconds. The
separate reader process was PID 2578830, exit 0, 24.714226813986897 seconds.
The reader imports neither Torch nor a native process. It uses the unchanged
original physical replay module, adapting only its expected ELF hash.

The independently replayed main matrix compared 252,952 words: 90,141 finite,
105,985 NaN-classification, 664 infinity and 56,162 exact zero/sign checks.
Maximum observed finite absolute error was 1.1920928955078125e-7; maximum
relative error was 7.866972639455857e-7. The original premeasurement finite
tolerances remain relative 2e-6 plus absolute 2e-7; zero classification and sign,
NaN classification and infinity sign remain separate exact requirements.

## Closed defects and preserved failures

The first native topology probe rejected an unpublished temporary passed to
the public drop API. The final implementation uses the runtime command
finalizer and the actual independent SavedTensor Storage/Version lifetime.

The initial two-edge derivative routing was corrected to target the actual
parent input node. Both real graph-parent edges remain present: the first
contribution aliases the seed, and the tanh contribution is owned. It does not
collapse their arithmetic or synthesize a public gradient Version.

The v3 candidate completed all 2376 matrix rows but failed the second retained
gradient for shape (2, 1, 3) with input/seed strides (1, 100, 2). Its first
retained strides (3, 3, 1) were correct; the second should be (3, 6, 1). The v5
native incoming merge constructs independent storage through the actual
TensorIterator sum layout. The unchanged original control now observes both
correct layouts, each with Version 0. Direct leaves separately retain Storage
and Version identity across Versions 0 then 1.

The v4 compiler rejected a wrapper whose function formal argument names differed
from its entry block. A pinned compiler diagnostic first reproduced exit 2,
then returned exit 0 for the one-line parameter-name correction. The v5
projection also rejects that invalid entry declaration before compilation.
No numerical or metadata comparison was relaxed.

All original failed sources and records remain in the development archives.
The source-only `evidence/verify_gate_preservation_v5.py` reads the hash-pinned
complete v3/v4 archive and proves that the 2376 inputs, original 20 lifecycle
controls and original comparisons are unchanged; the three direct-leaf
controls are the exact previously executed supplement.

## Evidence and scope

[qualification-v5.json](evidence/qualification-v5.json) contains exact executed
commands, source file hashes, raw report hashes, process terminal status,
numerical counters, the dense singleton regression and real allocation
refusal. Small unmodified reports are under
[evidence/qualified-v5](evidence/qualified-v5).

The complete original execution archive is
`evidence/qualified-v5/complete-native-evidence.tar.xz`, 32,537,496 bytes,
SHA256 `a85b376b8ca20ce6e57155865b1478cfdc56f75734e50d8d2e664b0cbb2e9e33`.
It contains 17,794 original files / 191,219,384 bytes and an embedded complete
manifest. The archive was reopened and every member's full bytes, size and mode
were checked; every original input was rechecked afterwards. The separate
manifest is 7,101,853 bytes, SHA256
`9052693915995e4a5e86726f6241a3b4650e8231d163e530f1d243d757c35f37`.

This archive contains the entire numerical execution directory, entire reader
directory, entire saved-topology directory, exact sealed source inputs, and
complete build reports/logs. Shared wheel bytes and every external cold-build
dependency are not duplicated; their exact physical identities remain bound
in the original custody and read-files manifests.

The independent reader replays the original main-matrix numerical predicates.
It consumes all lifecycle/resource request, response and Owner bytes, but does
not independently re-evaluate those two families' numerical predicates.
Higher-order AD, other dtypes, NaN payload identity and mixed combined-operator
graphs are not claimed here. The fixed observed Torch build is commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; the wider project target remains
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.
