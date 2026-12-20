# Generator131: complete-source entry exclusion, with six explicit holds

This package implements and executes a conservative source-path analysis over the
original Generator131 population. It contains the complete new implementation,
the admitted 31 HIA units, the exact new reader derivation, all actual analysis
reports and durable job records, negative controls, and independent full-byte
archive verification. It does **not** mark the original population fully
classified or claim general PyTorch capability.

## Actual result

The new pure readback job `1a291869f53-774e-ae7f` on `ai395` exited 0 with complete
1,591-byte stdout and empty stderr. Its request digest is
`0efad0a41dd5c1eb2d8e097fc5b11051b8bd86ab55e3816afb3abe088523db32`.
It revalidated 41,729 complete original input reads and analyzed all 4,113
session-frame and ABI-probe inputs belonging to the original 139 native births.

| Result | Inputs | Meaning |
| --- | ---: | --- |
| `PROVED_NO_CORE_ENTRY` | 4,107 | Every path admitted by the conservative analysis excludes the Core entry. |
| `HOLD_ENTRY_OR_ALLOCATION_PATH` | 3 | A Core-entry path remains possible; allocation success has not been assumed. |
| `HOLD_SOURCE_INTERPRETATION` | 3 | The unchanged 4,096-step bound was reached; no Boolean classification is emitted. |

The six complete records are in `evidence/complete/unresolved-six.json`. They
belong to three existing sessions, `tensor-owner-rejects-cg-create`,
`tensor-owner-rejects-cg-system-seed`, and `empty-cg-stats-then-tensor`. In each
session one empty-owner Tensor request remains allocation-dependent and one
699,024-byte-owner request reaches the interpretation bound. These are real
unresolved inputs, not successful classifications. Unknown output capacity and
both allocation-success and allocation-failure paths remain explicit.

The original all131 result and original independent reader remain unchanged.
The new reader reports `expected_population_classified: false` and
`source_derived_entry_calls: null`. Original native applications and Torch were
not reexecuted by this analysis; its process blocks subprocess launches and
Torch imports and records zero blocked attempts.

## Implementation and provenance

`source/source_graph.py` parses all 31 admitted units and resolves all calls
against 3,660 definitions and 3,643 exports. It checks signatures and arity and
resolves a module's private definitions before external exports. In particular,
the private RNG `getr` and exported Core `getr` remain distinct. Source admission
uses the complete original 399-member preservation manifest, whose full identity
is 253,644 bytes /
`320fd46c5fe4125954bf19d3978a6fe0c16a1d7e6c15159fd9642accc61db31b`.
Every HIA source is checked as whole bytes before and after graph derivation.

`source/entry_exclusion.py` computes reverse reachability from Core entry and
interprets only the source guards needed to exclude entry. Entry-free mutation
is conservatively abstracted by invalidating affected buffer contents. Unknown
branches are explored in both directions. An allocation result remains unknown;
checked arithmetic outside the admitted domain and unsupported interpretation
remain holds. The analysis stops at the Core entry marker and executes no Core
tensor kernels or RNG kernels. It retains 4,096 interpreted steps and depth 128
as explicit interpretation limits. This bounded exclusion engine is not a
general runtime or a total classifier.

`source/analysis_derivation.py` applies six exact edits to the original
31,857-byte population reader and verifies the complete inverse. The new
32,130-byte reader has a different executing identity and a new schema. The
original `__file__` check is replaced by an explicit original-basis plus
new-derivation check; no filename or original qualification is impersonated.
The original reader is retained in `basis/process_population.py`.

`basis/bounded_guard.py` and its complete read receipt preserve the earlier
12,301-byte guard basis for comparison. That earlier program's qualification
has not been transferred to this new implementation.

The original 15 boundary cases and two source-mutation controls passed on
Primary. They check invalid owners, short capacities, invalid request envelopes,
module-local resolution, exact source pins, duplicate exports, unchanged limits,
unresolved-allocation rejection, and the exact reader inverse. Separate complete
subprocess records preserve three actual `-O` rejection checks. The portable
test adds only `chmod(0o600)` to isolated negative-test copies before their
controlled mutations; its 15 cases and two controls were executed again and
passed. Both test sources and both complete reports are retained.

## Complete materials

The actual H preservation job `1a2918cea29-774e-af0a` exited 0. Its archive is
797,588 bytes /
`38683f58ff58d848c7b15e050be9b593f2daf3d6155940f6808854f0c14f0e68`.
It contains all 17 original analysis-source, report, and durable-job members,
totaling 17,442,259 original bytes. Primary independently read every member,
matched every size, SHA-256 and mode, and consumed the complete XZ footer. The
five complete transfer SDK receipts retain all 17 fixed-version transport parts.

The separate 1,560,660-byte working-input archive contains all 31 HIA sources,
the original admission manifest and reader, and the complete derived source
index and callgraph inventory. Its 35 member bindings describe working copies;
historical inode identity is not transferred to restored files. Both archives
are stored as complete, independently checksummed Base64 parts. No abbreviated
report substitutes for either full report: the analysis is 5,454,463 bytes and
the new raw readback is 11,859,306 bytes.

All original H source and report bytes are retained, including the outer
launcher's generated source-manifest formatting. Qualification depends on the
exact executing sources and explicit derivation gates, not on reparsing that
auxiliary launcher manifest.

## Reproduce the independent readback

Use a fresh output directory with approximately 30 MB available. `restore.py`
checks every published file, decodes both complete archives, checks all member
hashes and modes and both XZ footers, then restores the source working inputs.

```sh
python3 -B restore.py /run/generator131-source-entry-exclusion-review
python3 -B source/test_entry_exclusion.py \
  /run/generator131-source-entry-exclusion-review \
  /run/generator131-source-entry-exclusion-review/controls
```

`--verify-only` verifies the same complete archive bytes without expanding the
working inputs. The actual original 4,113-input analysis additionally requires
the fixed original H population, runtime input roots and original report paths
bound by `source/analysis_driver.py`; this package does not invent replacement
executions for those originals.

## Remaining blockers

All six inputs remain pending. The three interpretation holds need further
source-derived read semantics within an explicitly admitted new implementation.
The allocation-dependent paths require a precise treatment of failure and
output capacity before any stronger entry claim. The complete original
three-attempt CAS payload is being transferred separately and is not claimed
complete by this package. `general_classifier_complete`, `whole35_qualified`,
and `full_pytorch_rewrite_complete` remain false throughout.
