# Typed direct-view retained-clone candidate2743, recovery-v3

This package is new source awaiting its own actual CI result. It does not claim
that candidate2743 compiles, executes, or passes Tensor numerical tests.

The exact complete parent is2732 HIA, 9,043,306 bytes,
SHA25642f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea.
Its independently rebuilt portable capsule is
artifacts/current_runtime/typed_clone2732_v1. The parent's numerical or build
results are inputs/provenance; they do not qualify this new candidate.

## Native scope

The emitter replaces eight original functions while retaining all eight whole
old bodies under distinct aliases. It adds three helpers. The complete expected
successor has2,743 functions; all2,724 other parent functions remain byte-identical.
Composition requires a byte-for-byte inverse of the entire parent source,
complete original-function derivations, unchanged external symbols, all new
blocks reachable, and an acyclic complete2,743-function call graph.

The new path is contiguous Half/BFloat16 leaf, direct differentiable view, then
one or more clones. Leaf size is bounded to256 elements and view size to4,096.
Ranks5 through64 and dtype IDs5/6 retain the existing strict admission. The
existing typed view VJP performs the actual view contribution and leaf
accumulation. Existing clone retained-gradient capture remains unchanged.
Retained gradients on the view itself, view-of-clone, and arbitrary mixed typed
ancestries are outside this candidate's implemented scope.

The new view structure is a reversible specialization of the complete original
view validator. Its only changes are incoming-edge zero-fold replacement with
the existing complete incoming census, read-only version-bound verification, and
the full typed contiguous-leaf validator for the direct base. Pointer,
generation, storage/version geometry, public-reference, held-edge, and ordinary
destructor checks remain part of admission and original release paths.

The collector keeps a private view only after exact dtype/rank/op selection,
public count zero, positive incoming count, and complete structure plus incoming
census validation. Unselected paths call the whole original collector. There
is no exemption for all intermediate rows.

## Earlier real source failures

known-failure-facts.json records the two actual pre-recovery attempts: v1 emission
succeeded but composition found an unreachable zero block; v2 emission succeeded
but composition found a native validator call cycle through private_tensor.
Their observed sizes, hashes, exit codes, and durations are preserved as facts.
The execution host and memory store became unavailable before the original
source/terminal files reached Git. This package does not present the facts
document as a complete stderr file or claim that unavailable raw bytes were
archived. Recovery-v3 is a distinct new authored source, not a claimed exact
recovery of either unpublished emitter.

## Actual CI entry

The dedicated workflow restores all244 original parent-capsule files and runs:

    python3 -I -S -B tools/current_runtime/typed_clone_view_v3/ci-runner.py \
        --capsule /absolute/fresh/restored2732 \
        --output /absolute/fresh/new2743

The driver verifies the whole244-member capsule, stages the59 original project
source files separately, and checks all ten new source files against
source-pins.json by byte count, SHA256, and full Git object SHA1. It uses the
unchanged original process supervisor.

The paired builder is derived reversibly from the exact prior complete builder.
Its process helpers and complete two-build/product-comparison sequence are
unchanged. Both builds use the native HIA compiler and pinned image16 linker.
Every source, object, tool, request, diagnostic, and executable product must be
byte-identical between the two independent cold builds. All original capsule
bytes/modes and all staged source bytes are reread afterward.

The workflow always uploads all available input, source, failure, process, and
build files, even when admission or compilation fails. A successful workflow
qualifies only source composition and new cold compilation. New functional
Tensor/clone/view comparisons and independent pure replay are separate required
steps; no old numerical PASS is transferred, and the full PyTorch rewrite
remains incomplete.
