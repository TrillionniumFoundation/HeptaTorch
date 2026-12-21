# Axis reductions, state copy, and MSE: one verified native image

This package records the actual combination of bounded F64 axis/tuple/keepdim
reductions and AD, the state-copy operation used by `Module.load_state_dict`,
and the MSE incoming-gradient fix. The public entry restores complete scientific
records, verifies the source inverse and cold products, and replays the frozen
observers and comparisons. It runs no compiler, linker, native Tensor process,
or Torch reference.

## Exact production identity

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Runtime | 12,460,427 | `dc379c65973cf7fde23fe33eca12188b421a162d879feea4b53bbe3349473aad` |
| Manifest | 6,457 | `d27d390a8827dad664245e127db1f5c8ed99f49891f29f601283589e3a37b800` |
| Native ELF, mode 0500 | 14,381,056 | `b411c04f153e2f2662ac1bd0ba35cbfc6e76ef6841b5df5be01c65ea9c92f385` |
| Build record | 49,648 | `d046c48300ffc64ec940768bb73e1e48d16716537b7d98f0f8a451767076ff40` |

Relative to the pinned 6120 runtime and capacity22 layout, there are 29 changed,
12 added, and 3,800 unchanged bodies: 3,841 functions. Six complete function
moves are separately reversed. All 14 original limits remain unchanged.
There are 32,734 external calls against the 32,768 limit. The checker reads all
31 objects, 32 original tool receipts, 37 prelaunch inputs, the complete link
request, ELF, stack paths, and 66 products. It reconstructs the complete prior
runtime, all 31 prior units and manifest.

## Actual populations on this image

| Frozen population | Cases | Sessions | Frames | Result |
| --- | ---: | ---: | ---: | --- |
| F64 axis reductions, current12 | 122 | 122 | 18,269 | 122/122 under explicit successor policy |
| MSE, current12 | 93 | 93 | 8,426 | 93/93, 28,035 fields |
| State-copy values and loading | 74 | 74 | 11,071 | 74/74, 22,003 fields |
| State-copy atomic refusals | 18 | 18 | 766 | 18/18, 182 checks |
| Cross-session refusal | 1 | 2 | 39 | No copy command sent |
| Existing bounded DAG, frozen11 | 64 | 64 | 8,363 | 64/64 |
| Existing scalar reductions, frozen11 | 65 | 65 | 5,030 | 65/65 |
| RNG successor, frozen11 | 18 | 18 | 1,358 | 18/18, exact bits/state |
| Existing scalar-reduction/view cases | 8 | 8 | 410 | 8/8 |
| Existing extra view cases | 6 | 6 | 207 | 6/6 |
| Original Linear sum/mean cases | 2 | 2 | 164 | 2/2, 316 fields |
| Total | 471 | 472 | 54,103 | All declared current expectations pass |

The current twelve-module client contributes 308 cases, 309 sessions and 38,571
frames. The frozen eleven-module regression clients contribute 163 cases and
15,532 frames. Their client bytes remain distinct. The current client is
reconstructed from the prior MSE/current client by the complete byte and AST
inverse for `Tensor._reduce`; all eleven other modules remain identical.

Axis case 093 remains a policy correction. The original fixture expects
`TypeError` for `(0, True)`, while the unique saved Torch observation accepts
it. The original comparer still exits 1 with 121/122. The explicit successor
changes only this expectation and uses the same input/reference: 122/122 and
59,853 comparisons. This is not counted as native implementation progress.

RNG checks retain zero-tolerance words and five complete 5,056-byte generator
states per case. The older missing RNG18 originals remain a documented gap.
Linear2 reuses the existing 46-case reference; it gives no new qualification
to the other 44 cases.

## Public offline command and immutable ancestors

First obtain the published MSE scientific restoration following
`../nn_mse_loss_v1/README.md`. Its namespace tree is
`184de26d862bb77100aa74f6753282579b2bbf21`, published at
`25cd82b4f225c8c4ecc5e7fc5d8fb4de0356cd4d`. The complete 6,125-file manifest is
4,683,986 bytes, SHA-256
`fced2a23a7cc90059263f54741288dc81e1f6f2d592057a68ef7165dcd5bc153`.
It in turn references the immutable load-state package and 1,397 objects.

```sh
python3 -I -S -B run.py \
  --mse-restored /absolute/mse/core/restore/restored \
  --mse-manifest /absolute/mse/core/restore/manifest.json \
  --output /absolute/new-joint-replay
```

Use a new output directory. The entry verifies all declared public inputs and
reconstructs 4,845 scientific files, 239,249,786 bytes. Every byte, mode and
current physical identity is checked. Ancestor content is checked against its
fixed manifest; only new atoms are stored here. Allow approximately 600 MB of
new output space in addition to the independently restored ancestor.

Standalone axis history remains completely public at
`f7ec33ca6a32b4d89d4826691a6b4da219d8ee85`, namespace
`tools/current_runtime/f64_axis_reduction_ad_v1`, tree
`44cb60618a9f507e089211bec62034a0168ba2c9`. Its complete publication index and
README are pinned under `dependencies/`. Its 18,892 logical files and six
historical populations are not counted as new joint executions. The MSE
ancestor likewise preserves original 0/93 and 87/93 failures, later 93/93
records, and earlier documented rootfs gaps. This entry reuses the required
complete sources/references without repeating those ancestor entries.

## Portable verification

The product adapter is an exact 13-replacement derivative of the original
checker. All non-main functions, fixed pins, source/resource predicates,
runtime/unit/manifest inverses, tool/stack/link checks and original assertions
remain. The original 224-input ledger independently pins historical bytes,
modes and seven exact physical fields. Restored identities are measured
separately. The original before/after37 equality remains historical evidence;
a new inode is not presented as the old file. Complete source, replacements,
patch and inverse are included.

Saved requests are regenerated by each original observer and its exact client.
Every complete response is parsed by the unchanged public parser. Aggregates
are bound to per-case observations. The original comparison policies retain
exception classes, geometry, Storage/Version metadata, IEEE behavior,
tolerances, atomic refusals and lifecycle assertions. The old8 adapter changes
only four historical stat slots after checking full bytes, frames, terminal,
actual stat, mode and link count. Its inverse is included; old6 and Linear2
logic remain unchanged. Each reader has complete argv/cwd, stdout, stderr and
terminal records. Its process/import audit hook is a boundary for the frozen
Python closure, not a general hostile-code sandbox.

## Scientific records and private transport

`EXCLUDED_PRIVATE.json` lists six private files or mixed containers by complete
pin and retained original path. Private H SDK originals remain on H. They are
not uploaded into this namespace. The old numeric complete-originals and input
archives contain such metadata, so their scientific files are selected
individually. The private RNG host launch request is not consumed by offline
replay; the full producer, plan, unique reference and native records remain.

The initial numeric bootstrap used a wrong archive-hash literal and exited 1
before native dispatch. Exact before/after source, single-literal inverse,
complete stdout/stderr, and projected terminal facts are public. Original
private envelopes remain untouched. No failed scientific observation or
native wire frame is omitted under this exclusion.

No original35, source33, full-qualification, default promotion, arbitrary shape
or arbitrary DAG admission is assigned. Future combinations require their own
verification under new identities.
