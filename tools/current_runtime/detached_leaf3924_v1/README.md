# Detached F64 and rank-N leaf runtime

This cumulative candidate repairs four native HIA functions in the tracked3924
runtime. It retains the complete 3,924-function source and its 3,720-function,
31-unit executable projection.

| Native function | Repaired behavior |
| --- | --- |
| `rankndetach3227_previous_detach` | A detached low-rank F64 node owns its own descriptor while sharing the source Storage and Version. Gradient tracking can then be enabled on the new leaf. |
| `leaf_requires_grad` | A reference to an earlier command in the same frame resolves to the canonical public Tensor handle before the result is returned. |
| `scanad3845_previous_gradient_get_public` | An admitted, untracked floating rank-N leaf returns no gradient through the rank-N route. |
| `backward_command` | An admitted floating rank-N leaf reaches the existing scan AD leaf backward path, with the existing seed and graph checks. |

The [exact source changes](../rank5_leaf_dispatch_v1/source-change-v3.json)
name every changed function and compilation unit. The
[cold builder](../f64_detach_owner_v1/build_candidate.py) checks the complete
source inverse, function signatures, imports, exports and original partition.
Its fixed [baseline contract](../f64_detach_owner_v1/baseline-contract.json)
checks source, toolchain, all fourteen limits and all 31 source/object pairs
without depending on an old build report's physical paths. New reports retain
their own actual identities.

## Build from the public source package

On Linux x86-64, run from a complete repository checkout and choose a fresh
output directory:

```sh
make native3924-leaf-build \
  HT3924_LEAF_OUTPUT=/tmp/heptatorch-leaf-build
```

The entry first executes the complete existing tracked3924 public build. That
stage restores all 177 immutable inputs, executes the original source gates
and produces both 31-unit native builds. The successor then cold-compiles all
31 units with the four declared repairs. Its executable is:

```text
/tmp/heptatorch-leaf-build/native/heptatorch
```

Build and execute the unchanged detached-leaf50, canonical-reference24,
rank-N26 and Tensor21 matrices in one command:

```sh
make native3924-leaf-reproduce \
  HT3924_LEAF_OUTPUT=/tmp/heptatorch-leaf-reproduction
```

The direct entry also accepts `--basis-build /absolute/completed3924-build`
to reuse a completed public tracked3924 build after checking its actual report,
full source and executable. This option records that the basis was reused.
Both routes retain all controller streams, compiler/linker outputs, execution
sources and native request/response traces in the output directory.

## Observed native result

The four-function cold build produces a 13,643,776-byte ELF image with SHA256
`ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151`.
The complete source SHA256 is
`3355d616dec4a6cc4e4ab3e896cf64352e14bbeaf232d880805656659657558f`.
All 27 unaffected object files match the baseline byte for byte. The maximum
decoded native stack path is 354,192 bytes; the candidate has 31,909 external
calls and retains every original resource limit.

| Executed matrix | Baseline / intermediate result | Four-function candidate |
| --- | --- | --- |
| Detached leaves, 50 unchanged cases | Original 24/50; owner-only repair 46/50 | 50/50 PASS |
| Same-frame canonical handles, 24 unchanged cases | Owner-only repair 8/24 | 24/24 PASS |
| Existing rank-N Python transport | 26/26 on the predecessor | 26/26 PASS |
| Existing Tensor regression | 21/21 on the predecessor | 21/21 PASS |

The four final matrices cover 122 clean native processes and 2,725 complete
request/response frame pairs. The detached matrix includes F32/F64 leaves,
tracked and untracked sources, rank 0 through 5, empty tensors, noncontiguous
aliases, release lifetime, gradient reset, repeated tracking transitions and
transaction refusal. Canonical-handle cases also cover rank 64. Original
failure reports remain part of the evidence.

## Public execution records

The [fresh public execution](evidence/actual-public-entry-v1/fresh-entry-report.json)
reconstructed the complete baseline and passed all four matrices. A second
[execution of the final entry](evidence/actual-public-entry-v1/final-entry-report.json)
reused that verified baseline, rebuilt all 31 successor units, captured all six
active Python binding modules, and passed the same 50/24/26/21 cases. Each
report retains its actual executed source identities and physical paths.

The [observation archive](evidence/actual-public-entry-v1/index.json) preserves
1,752 files and 30,072,715 bytes: controller records, executed source snapshots,
every test request/response trace, both rounds of results, the complete
generated-product inventory, and the initial packaging disk-space failure.
Generated HIA, objects, link packets and executable products have full size,
SHA256 and mode records. The public source package and the earlier
[complete-v3 native archive](../../../tests/f64_detach_leaf_v1/evidence/complete-v3/)
provide the reconstruction inputs.

All observation members were restored into a new directory and checked for
exact bytes and modes. To repeat that archive readback:

```sh
python3 -I -S -B tools/current_runtime/detached_leaf3924_v1/restore.py \
  --bundle tools/current_runtime/detached_leaf3924_v1/evidence/actual-public-entry-v1 \
  --index-sha256 a852f89365acc603f2a59e1db861f814a96e7ed20d73119728819b421af9e4ff \
  --output /absolute/new-public-entry-observations
```

## Acceptance scope

These finite results qualify the listed behavior on this exact image. Later
separate candidates implement [F32 rank-N alias fill](../alias_mutation_dispatch_v1/)
and [tracked F64 all-element sum](../f64_sum_ad_v1/), with their own source,
image and execution records. F64 tracked views and root lifecycle still need
further work, and the combined candidate needs its own full regression run.
The public default is 3844, and the complete 17-subsystem acceptance ledger
remains HOLD.
