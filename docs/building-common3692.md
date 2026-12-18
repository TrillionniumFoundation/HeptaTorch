# Build the integrated MSE and common HIA source

The combined3692 source adds the dedicated MSE graph to common3675, retaining its corrected spatial class-index loss, NaN handling, cumsum and Adagrad/RMSprop paths. The five replaced functions are `command`, `gradient_direct`, `record_body`, `incoming_describe` and `partial_apply_node`. Their complete old implementations remain verified through full inverses; the new branch adds 17 functions.

## Reconstruct the complete source

From a checkout with fresh output directories:

```sh
make -j4 combined-core3692-source
```

This uses the existing `weighted-rmsprop-saved3595-source` dependency, described in [the weighted-loss/RMSprop guide](building-weighted-rmsprop3595.md). The new output defaults to `build/combined-core3692-source`; override `COMBINED_CORE3692_SOURCE_OUTPUT` to choose another fresh destination.

If the complete Saved3595 aggregate is already available, invoke the same composer directly:

```sh
python3 -I -S -B tools/current_runtime/combined_core3692_v5/source-package/compose.py \
  --parent /absolute/path/to/saved3595/aggregate.hepta \
  --output /absolute/path/to/fresh/common3692
```

The parent must be exactly 11,610,531 bytes with SHA256 `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The composer reconstructs both complete branches from the frozen 209 donor files, checks all fifteen whole-source inverses and the complete original parser, call ABI, DAG, SSA and block-argument controls, then writes `aggregate.hepta` and `source-admission.json`. Existing destinations fail the create-only checks; use a new destination for a new run.

The original ceilings remain 2,047 SSA slots and 16 block arguments. The source review retains all 40 Adagrad bodies, all 16 RMSprop mathematical bodies, the corrected ND arithmetic, both common NaN corrections, the MSE contribution contracts, scalar data capacity and explicit edge slots 0 and 1.

## Qualification and execution platform

The [frozen source package](../tools/current_runtime/combined_core3692_v5/source-package) and its source proof concern complete composition. A new paired Linux native build and each unchanged public matrix are still separate requirements. Earlier standalone passes are not transferred to this new image.

The complete common3675 paired build remains recorded with 32 units and 103 identical products per build. The new3692 image has not inherited that build result. Its native image, final partition and numerical behavior require actual new evidence under the original limits.

Mac can execute the portable Python source composer. Darwin/arm64 execution does not qualify Linux ELF code or the original Linux pidfd/process supervisor. The original source and numeric tests are retained in full; no fallback gate or numerical tolerance is introduced here.

## Recorded source execution

The complete Mac source execution is preserved in
[the actual source records](../tools/current_runtime/combined_core3692_v5/evidence/actual-Mac-source-v1/README.md).
Job `1a28b584fce-774e-670f` exited zero with 2,844 complete stdout bytes and zero
stderr bytes. The composed source is 11,877,005 bytes, SHA256
`dc5e18abb348e81a22c59872f10e4794fb6fbc335262ab6be7ab55647b7ebde1`.
All 216 complete source inputs, 15 whole-source inverses and the original
parser, call, ABI and SSA checks passed.

The dedicated MSE3619 predecessor completed the original 192-case native
observer, then failed the unchanged strict comparison with six signed-zero
differences on a target with a removed leading singleton axis. The common source
contains that same direct-gradient predicate. Its source check does not grant
numerical qualification; a separate rank-aware correction is required.
