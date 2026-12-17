# Complete typed training 2962 source profile

This profile combines the corrected Half/BFloat16 leaf and retained-gradient
runtime with native F64 matmul gradients through clone and unary input graphs.
The supported unary inputs are exp, log, sigmoid, and tanh, including shared
leaves and shared intermediate nodes. All tensor arithmetic, allocation,
gradient transitions, and ownership operations execute in HIA.

## Complete source reconstruction

The public build profile is `typed-training2962-v1`, with partition prefix
`hiatraining2962`. It introduces no new aggregate snapshot and requires no
Library download or external parent directory.

`compose.py` authenticates both existing complete ancestor snapshots before
creating output. It invokes the exact `typed_training2908_v1` composer, then
the original2909 leaf-stride and2914 retained-layout composers. It reuses the
actual complete2806 ancestor emitted during that reconstruction to run the
original2845 F64 clone-input and2850 F64 unary-input composers. All original
source gates and complete source inverses are checked again. Every original
composer subprocess has complete process and stream receipts.

| Source | Functions | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Half/typed-view base | 2914 | 9,503,602 | `78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e` |
| F64 donor | 2850 | 9,482,881 | `a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f` |
| Composed runtime | 2962 | 9,680,608 | `4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441` |

## Bounded integration

`graft.py` changes eight base functions and appends 48 complete functions. It
keeps all 2,906 other base functions byte identical and preserves a complete
original alias for every changed function. Removing the added functions and
restoring these aliases recovers every byte of the2914 parent.

The new donor dependency closure contains 41 complete helpers. Forty retain
the exact donor body. The forward F64 clone helper has one explicit call
rebinding: it calls the existing `f64seedversion_original_seed` for its
forward copy. That complete seed body equals the original donor seed after
renaming its declaration. This produces a new forward clone at Version0 while
preserving the current global `f64ad_seed` leaf-gradient Version correction.
Retained unary and clone gradient copies continue through the current seed.

The five existing F64 entry bodies have exact complete equivalents in the
donor's preserved originals. The donor's row-release predecessor also equals
the complete implementation beneath the base's current typed-clone wrapper.
The integration replaces that inner body and retains the outer Half and
typed-view routes. Ordinary matmul32 and clone18 receive bounded F64 admission;
all other inputs follow the complete preserved base routes.

All Half clone helpers, typed-view helpers, leaf-layout helpers, leaf-Version
helpers, and the global F64 seed remain byte identical. The source gate checks
the complete function census, SSA definitions, block arities, native call
arities, acyclic call graph, unchanged nine external call signatures, and
complete read-only F64 validator closure.

## Build and native identity

| Artifact | Identity |
| --- | --- |
| Compilation units | 56 |
| Partition manifest | `826a8f1efa5641e74f6759ab12d0a7da15031976186b2cba0c9bff3125285977` |
| Native executable | `ef84710a882734b793872a94b959f17e84f3d93e5a9e2305aed9c60d74f03725` |

Build the registered profile through the unified entry point:

```sh
python3 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile typed_training2962 \
  --output /tmp/heptatorch-training2962-new \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker-image16
```

For source-only reconstruction, run this directory's `compose.py` under
`python3 -I -S -B` with `--output` naming a fresh directory. Source admission
does not execute the numerical runtime or transfer qualification between
images.

## Same-image F64 qualification

The exact executable above passed the44 unary-input protocol cases, using
4,288 frames and8,576 complete Owner endpoints. Thirty-six successful cases
match the fixed actual Torch reference in logical and storage bytes, shapes,
strides, storage sizes and offsets, Versions, retained-gradient identities,
clear-and-rebind behavior, saved-tensor handling, and public lifetimes.

The eight saved-mutation or freed-graph rejection cases return the expected
statuses and preserve the command57 whole-Owner transaction boundary.
Actual Torch can publish some retained gradients before raising in those
cases. The reports preserve that state difference explicitly;44 protocol
passes are not a claim of44 fully equivalent Torch error states. Work on the
existing partial-command interface is a separate successor.

All54 original clone-input matmul test bodies also passed on this image:
7,994 frames and15,988 complete Owner endpoints. Those original integer-oracle
tests do not independently qualify Version policy or zero signs. The44-case
actual-reference comparison supplies the additional checks within its scope.

The test adapters change only the source hash, executable hash, and expected
function count. Their complete inverse records prove that the original test
logic is unchanged.

This profile does not claim a complete PyTorch rewrite or universal graph
coverage. In particular, typed view211 followed by ordinary Half clone18 is
outside this frozen candidate's implemented graph bridge and remains a
separate successor. Qualification records must identify this exact source
and executable.

## Complete combined-image regression

The same image also passes normal108 (21,060 frames / 42,120 complete Owner
endpoints), layout96 (23,424 / 46,848) and the original typed leaf24
(1,008 frames / 3,816 snapshots). Together with the F64 groups above this is
326 cases, 57,774 frames and 117,348 complete Owner observations. The eight
atomic F64 errors retain the explicitly documented Torch side-effect gap.

A second real cold build through the unified entry point reproduces all 174
compared source/native products. Original source-profile negative controls
pass, and every one of the 27 existing registered profiles is unchanged.
See `reports/typed_training2962_v1/qualification.json` for the exact evidence.
