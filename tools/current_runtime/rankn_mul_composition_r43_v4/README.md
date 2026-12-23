# Native rank-N F64 Mul composition, cumulative V32 V4

This increment adds native backward propagation through composed rank-N F64 Mul graphs and incorporates the independently qualified live-root detach fix. The complete HIA source transform, fixed build tools, cold products, test observers, frozen actual-Torch references, and raw qualification records are included.

## Behavior and implementation

The new work queue merges every incoming contribution before processing a shared Mul node. It processes nodes in descending validated birth order, preserving both the saved-value lifetime and the existing complete graph/reference census. If the validated live prefix contains M Mul nodes, queue capacity is M + 1 and the work bound is 19 M + 1. Validation checks the complete parent prefix before backward; it does not substitute an unconditional admission for the old graph checks.

A scalar output now receives a native F64 unit seed when backward omits the seed. The allocation boundary is recorded before this implicit allocation so cleanup covers that seed and all later temporary objects. A public wrapper may be released while the Mul node is retained by downstream graph references: the release path validates the full Mul state and incoming references before preserving the node.

Five original function bodies change, fourteen helpers are added, and 3,978 original bodies remain byte-identical. The two complete function moves in PATCH.json are checked by the original module parser and import DAG. The cumulative detach body is the same body published in the separate live-root detach increment.

## Fixed products and build

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Native executable | 15208448 | 4ef539c7bfde6532b6974060885ea957834b14d22be43a59b86c1068d6762ebb |
| Aggregate HIA source | 13296446 | d3db4d6ba0c978ba73e15a21e2e4b179145f2687604049d1b5e2598e28bf3979 |
| Source manifest | 8175 | 4f4c6d38bd0e813de80ed7a4e72a19f5175479c729b6cb08d05d262d37345ee8 |

The source contains 3,997 functions across 43 units. All 47 source/build files passed complete forward and inverse byte comparisons. The cold build started 43 compiler processes and one linker process with no object reuse. An independent audit rebound all actual source files, objects, linker request, image, and process streams. External call sites total 32,542 of the unchanged 32,768 limit; 226 remain. The measured maximum stack path is 405,088 bytes, with 4,096 bytes reserved for startup/helpers. All fourteen original tool limits are retained.

The static applier requires the frozen V6 basis at build/source-v31-mixed-grad-query-v6-r2. It reconstructs the complete 47-file source tree and has a checked reverse mode. The source/cold archive includes this basis, the cumulative candidate, static roundtrip products, and cold products. The complete original build.py, stack inspector, compiler and linker snapshots are retained in the evidence.

## Qualification on this exact image

| Population | Result | Evidence |
| --- | --- | --- |
| Independent composition cases | 16/16; lifetime 16/16; wire replay 16/16 | evidence/CORE30.json |
| Implicit scalar seed | 2/2; lifetime and replay 2/2 | evidence/CORE30.json |
| Longer/shared graphs | 4/4, including a 20-Mul chain and 33-Mul shared branches | evidence/CORE30.json |
| Resource failure and rollback | 8/8; all complete owner snapshots unchanged on refusal | evidence/CORE30.json |
| Public version observations | 12/12, including the cumulative detach behavior | evidence/VERSION12.json |
| Original public regression phases | 10/10 on the joint fourteen-module client | evidence/PUBLIC10.json |
| Original numerical compatibility | 2,130 cases, 358,756 fields | evidence/LEGACY2130_PROTOCOL14.json |
| Original protocol population | 14 cases | evidence/LEGACY2130_PROTOCOL14.json |
| Original Node query population | 16/20; lifetime 20/20; replay 20/20 | evidence/NODE20_ORIGINAL.json |

The resource population uses temporary soft address-space limits on the owned native child and replays the exact same external resource schedule. Both tensor/storage capacity failures and atomic backward-plus-allocation failures preserve the complete owner byte-for-byte, including all descriptor words, owner tables, pool bytes, and old held gradients. The atomic controls also show that backward alone succeeds under the same allowance after rollback. Earlier attempts that did not actually trigger capacity failure are separate historical records, not counted as successful failure controls.

The legacy postcheck independently rehashed 194,354 raw frames, 13,031 accepted products, 26 tree memberships, and 221 inputs. It did not rerun numerical computation or change expectations. Wire replay is a transport consistency check; the numerical comparisons use the frozen independent actual-Torch observations.

The four original Node query differences are retained. That original native observer constructs an owning tensor, whereas the actual-Torch observer constructs a leaf view over a hidden untracked base. A separate construction-bound investigation and its ensuing leaf-view AD fixes are being developed independently; their outcomes are not substituted into this original population.

## Complete evidence delivery

Three original archives retain 443, 3,469, and 13,074 selected payload files respectively, plus an embedded MANIFEST.json in each archive. The archive producer reread every member's full bytes and mode and rechecked all source bytes and nine physical identity fields. This is archive readback verification, not a claim that every archive was freshly restored and rerun.

The source/cold archive is delivered as two ordered parts because its complete 19,442,860-byte blob exceeds the connector request size. REASSEMBLY.json records each part and the exact full-archive identity. Concatenate the two parts in the listed order into a fresh output file:

```python
from pathlib import Path
import hashlib

evidence = Path("tools/current_runtime/rankn_mul_composition_r43_v4/evidence")
parts = evidence / "source-cold-split-v1"
raw = b"".join((parts / name).read_bytes() for name in (
    "source-cold-v4.tar.xz.part001",
    "source-cold-v4.tar.xz.part002",
))
assert len(raw) == 19442860
assert hashlib.sha256(raw).hexdigest() == (
    "dced42cfde2dbd36ee5da21d74eb5deec78bc745c7d5bb3c63deb06e1e3dfb44"
)
with (evidence / "source-cold-v4.tar.xz").open("xb") as stream:
    stream.write(raw)
```

The core and legacy archives are directly available as evidence/core30-public-v4.tar.xz and evidence/legacy-v4.tar.xz. The full original source/cold archive remains unchanged at its execution location. DELIVERY_INDEX.json maps the 104 delivered payload files to their sizes, SHA-256 values, and Git blob identities.

## Supplementary compatibility and development history

The supplementary evidence was qualified on the same 4ef539c7... native image; these results are separate from the original populations listed above.

| Population | Result | Evidence |
| --- | --- | --- |
| Original layout, graph, error, distinct operand, adoption and strided cases | 62/62; lifetime and wire replay 62/62 | evidence/supplement/ORIGINAL62.json |
| Mixed backward and view rebase phases | 58 cases across five passing phases; original inputs unchanged | evidence/supplement/MIXED_REBASE58.json |
| Original tracked leaf, tracked view and computed seeds | 18/18; lifetime and wire replay 18/18 | evidence/supplement/ORIGINAL_SEED18.json |
| Original compatibility groups | Five phases pass; selfmul16 and leaf16 each retain six refusal-expectation differences | evidence/supplement/ORIGINAL7_WITH_HISTORICAL_REFUSALS.json |

The complete 32 selfmul/leaf result records and complete 20 original Node query result records are identical to the V6 records. Their original observers and expectations remain unchanged. HISTORICAL_DIFFERENCE_COMPARISON.json records this equality; it does not reclassify the differences as passing original tests.

The remaining-compat-v4.tar.xz archive retains 3,780 selected payload files and their embedded manifest, including original inputs, raw native observations, wire replays and process records. The development-history-solid.tar.xz archive retains all selected earlier development records, including compiler and static refusals, release and implicit-seed failures, controller path failures, non-triggering resource experiments, and actual resource refusals with retries. Its complete 540,979,200-byte decoded tar stream was compared byte-for-byte against the original verified archive. The original archive and source records remain unchanged.

SUPPLEMENT_DELIVERY_INDEX.json maps all thirteen supplementary payload files to exact sizes, SHA-256 values and Git identities. SUPPLEMENT_ROOT_REVIEW.json records the independent terminal-status readbacks and review scope. Archive member readback and lossless recompression are verified; fresh restoration and execution of these archives are not claimed.

The qualified source here is a concrete native rewrite increment; full PyTorch coverage and remaining integration blockers stay open.
