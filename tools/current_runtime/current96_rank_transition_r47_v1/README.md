# Direct retained views across the extended / inline rank boundary

This successor permits a differentiable F32 or F64 native view of an extended
rank tensor to use an inline rank descriptor. Explicit seed backward preserves
the parent Storage and Version aliases and scatters into the original parent
gradient. The fixed qualification covers source ranks 5 and 6, output ranks
0 through 4, overlap, noncontiguous strides, empty outputs, public parent
release, invalid seeds, and out-of-bounds geometry.

The core matrix changes from **0/60 to 60/60 in each of the two clients**.
These are 120 observed old-fail/new-pass executions with complete wire traces.
The new image is a fresh cold build; no diagnostic object reuse is involved.

This is a direct seeded-gradient increment. The four original iteration
sum/add backward cases still fail. The optional chained-view and root-fill
probes also retain three failures. Those failures are recorded below and are
returned as failures by the runner. Full PyTorch qualification remains false.

## Source change and retained checks

`SPEC.json` pins complete function preimages and replacements. The `native/`
directory contains all eight readable HIA replacements. `NATIVE.diff` shows
the smaller source delta for review.

| Function | Change |
| --- | --- |
| `stridedretain60025_make` | Admit output ranks 0–64 using the existing rank-aware descriptor constructor. |
| `r41_rankn_strided_header` | Admit inline descriptors after the existing complete geometry check, while retaining dtype, gradient, generation and live-version checks. |
| `strided60015_gradient_valid` | Admit inline gradient descriptors while retaining the original structural, ownership and storage checks. |
| `strided60015_shape_equal` | Compare exact shape for ranks 0–64. |
| `r41_rankn_external_seed_valid` | Accept inline external seeds while retaining dtype, external/public ownership, graph-free state and geometry checks. |
| `backward_command` | Route a validated retained inline view through the existing retained-view backward implementation. |
| `scanad3845_basic` | Allow a checked inline F64 retained child during leaf/root ownership validation, including its pending construction state. |
| `normalization_cast_permutation_r46_v1` | Reject out-of-domain descriptor indices or unequal/extended ranks before entering the existing effectful inline permutation validator. |

The final guard is necessary because a retained rank-4 view of a rank-5 parent
is not an inline normalization permutation. Calling the inline validator on
that parent set the native error state during an unrelated ownership audit.
The guard returns the existing non-match result; all original checks still
run for equal inline ranks.

One matching-client condition changes: an F64 result with `_rankn=True` keeps
the full native backward route even if its resulting rank is at most 4. The
canonical client already uses that route and remains byte-identical in this
increment. No tensor calculation or derivative is evaluated in Python.

The aggregate delta is **0 functions, 2 blocks and 22 instructions**. All
function signatures, imports, exports and the 14 original resource limits
remain unchanged. `apply.py` verifies the complete 82-file source tree and
both 14-file clients, verifies exact inverse replacement, checks the entire
64-unit typed dependency graph, and reads the inputs and output back before
reporting success.

## Composition and dependency

Apply this package after the iteration, live-dtype-audit, and complex32-storage
successors. The normalization audit prefilter from the latter is an explicit
whole-function dependency: `f64history_audit_v1` must have SHA-256
`b97d9389b3ac36584248168ed0b190072e49dd1cfde6f54b73805ef9c1a9b9e3`.
This package does not rewrite that dependency.

Starting with the fixed complete `build/current96-mish` assembly, use fresh
output directories for every stage:

```sh
python -I -S -B tools/current_runtime/current96_iteration_r47_v1/apply.py \
  --base-assembly build/current96-mish --output build/rank-transition-iteration
python -I -S -B tools/current_runtime/current96_live_dtype_audit_r47_v1/apply.py \
  --base-assembly build/rank-transition-iteration --output build/rank-transition-live
python -I -S -B tools/current_runtime/current96_complex32_storage_r47_v1/apply.py \
  --base-assembly build/rank-transition-live --output build/rank-transition-dtype
python -I -S -B tools/current_runtime/current96_rank_transition_r47_v1/apply.py \
  --base-assembly build/rank-transition-dtype --output build/rank-transition
python -I -S -B build/rank-transition/source82/tools/current_runtime/build.py \
  --manifest build/rank-transition/source82/tools/current_runtime/source/manifest.json \
  --source-root build/rank-transition/source82/tools/current_runtime/source \
  --compiler build/toolchain-r47/stack-module-compiler \
  --linker build/toolchain-r47/stack-linker-session \
  --output build/rank-transition/native
```

The pinned original builder compiles every object and links the result. It
performs its existing whole-image stack and input-identity checks. This
successor adds no binary patch, alternate runtime or raised compiler limit.

## Fresh native evidence

| Evidence | Observed result |
| --- | --- |
| Full source | 4,415 functions, 44,834 blocks, 210,365 instructions, 64 units |
| Source SHA-256 | `0d55061a928575573f8ad727cbdb2bf49a5c1886ab10046d7e77d13cbe4fc8af` |
| Cold native SHA-256 | `afb53adbeb772b5595e82cd65b4df2ec02635babd80c66a59c10d46e3c21c0b6` |
| Native bytes | 16,457,728 |
| Objects reused | false; 64 compiler children and one linker child |
| Longest stack path | 457,552 bytes; 461,648 bytes including original reserve |
| Before, matching client | 0/60 direct cases passed |
| Before, canonical client | 0/60 direct cases passed |
| After, matching client | 60/60 direct cases passed |
| After, canonical client | 60/60 direct cases passed |
| Optional probes, each client | 1/4 passed; three failures reported, process exits 1 |
| Existing iteration matrix, matching client | 140/144 passed; four graph-composition failures reported |

The preimage image is the freshly built composed dtype predecessor, SHA-256
`1dc617de03c2b59633a72573c28fe8745c644a13ae7816f8c1e9769d47f9930d`.
The before clients have the same existing iteration/dtype composition, without
this successor. Both before runs fail the direct retained view construction
with native status 7.

`EVIDENCE.json` pins the assembly, cold-build report, client files, runner,
complete qualification reports, wire-trace sets and observed failed cases.
The build claim and actual execution claim are separate. The frozen broad
regression is tracked by the repository's regression runner; these 60 cases
are not a replacement for it.

The direct matrix includes 52 layout/gradient cases and eight lifetime/error
recovery cases. Nonuniform seeds check actual scatter-add behavior, including
overlap; a second backward checks accumulation. Version values are captured
before and after accumulation, but are observations rather than a new PyTorch
version-equivalence claim. No PyTorch import or execution is involved.

```sh
python -I -S -B tests/current96_rank_transition_r47_v1/qualify.py \
  --client build/rank-transition/client14 \
  --native build/rank-transition/native/heptatorch \
  --native-sha256 afb53adbeb772b5595e82cd65b4df2ec02635babd80c66a59c10d46e3c21c0b6 \
  --output build/rank-transition/direct-matching
```

Repeat with `canonical-client14` and a new output directory for the second
client. Add `--include-open-probes` to run all 64 cases. That broader invocation
currently exits 1 and records every failure; there is no expected-failure
filter or exclusion after execution.

## Remaining graph boundaries

The optional probes expose these unresolved cases in both clients:

| Case | Observed failure |
| --- | --- |
| F32 retained views chained from rank 4 through scalar, then intermediate public release and backward | Native status 7 |
| F64 retained views chained from rank 4 through scalar, then intermediate public release | Native status 9 during intermediate release |
| F32 high-rank parent `fill_` under `no_grad`, followed by view backward | Native status 7 at the existing high-rank fill boundary |

The equivalent F64 root-fill probe passes. In the existing 144-case iteration
matrix, F32/F64 rank-5 iteration followed by a single row sum or the sum of
both rows still fails with status 7. This patch makes direct retained rank
transitions available; it does not complete composition with the inline
reduction/add backward engines, shared unbind provenance, higher-order
autograd, all ranks/layouts, or the repository's full compatibility goals.
