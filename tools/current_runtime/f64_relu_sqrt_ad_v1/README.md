# F64 ReLU and sqrt autograd

This increment adds tracked F64 ReLU and sqrt to the existing native unary forward, Saved-tensor validation, backward and private-parent release paths. It changes five complete HIA functions and adds no helpers. The baseline is the frozen F64 binary candidate `108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e`; its four function replacements and five helpers remain intact. `gradient_get_public` is unchanged.

## Actual result and scope

The same frozen seven F64 unary cases passed 7/7 in the fixed PyTorch 2.15.0+cpu reference. On the original native image `07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003`, five passed and tracked ReLU/sqrt both refused their first forward operation with status 5. The new candidate passes all seven and all 219 unchanged prior regressions: layout 4, mean 41, scalar/view 6, and earlier regressions 168. Every one of the 32 compiler/linker processes exited 0 with complete stdout/stderr EOF and no stderr. No objects were reused.

The successful independent H job is `1a29541c001-d253-cc7`, request digest `9443df04fec4e8b36c394e5fd1733030c75f4a77323469a54bda45d1574c9ea5`. Its authoritative result is succeeded/exit 0, 1,204 stdout bytes, zero stderr bytes, complete durable logs and confirmed terminal publication. The complete controller elapsed time was 25.367206936702132 seconds; all 93 frozen input files and their parent inputs were physically unchanged.

| Product | Exact SHA-256 |
| --- | --- |
| Complete 3,757-function runtime | `049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1` |
| Source manifest, 8,148 bytes | `fdc41148493cebc95fdfbbbd26e88d55138a242dfe39565a2c3649661325673a` |
| Native ELF, 13,869,056 bytes | `ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3` |
| Original-format build report, 48,605 bytes | `63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796` |

These are finite functionality results. Source33, original35, default-runtime, global ownership and full PyTorch compatibility qualification remain false. The independent raw-IEEE/lifecycle matrix is separate work; it is not counted among these 226 cases. The original seven use the already frozen finite inputs and tolerances. Negative-zero and nonfinite boundary coverage is not inferred from them.

## Native changes

- `halfgraph2914_previous_unary` admits operations 5 and 11 into the existing F64 AD branch, preserving all prior dtype/grad/descriptor checks.
- `f64ad_compute` uses the existing native `typed_relu_value` and `l9_f64_sqrt_word` operations. Existing precise tanh and other unary routes are preserved.
- `f64mmad2806_previous_f64ad_node_valid` extends the unary operation set while retaining its complete geometry, binding, Saved and parent checks.
- `f64mmad2806_previous_f64ad_vjp_word` uses the saved ReLU output as the mask and computes the sqrt VJP as `seed / (2 * saved_output)`. It does not overwrite the seed or replace the original record/Saved routines.
- `typedclone2711_previous_tensor_row_release` extends the existing private-held unary case to operations 5 and 11; its reference checks and legacy zero-reference paths remain unchanged.

`delta-v3` contains every complete old and new function, exact text edits, and the whole-runtime inverse. The generator replays these against the exact baseline and checks that all other complete functions are identical.

The module dependency graph requires two whole-function relocations: changed `f64ad_compute` moves from unit 05 to 07, and unchanged `native_f64_sqrt_word` moves from 07 to 05. The materializer records every exact export/import/body splice and reverses every complete unit to its original bytes. The runtime function set is unchanged. `old-new-unit-pins.json` gives all five changed unit identities (03, 04, 05, 07, 18); the other 26 units retain their exact expected object pins.

All 14 original limits remain unchanged. External call sites are 32,553 / 32,768 (baseline 32,547). Unit 03 has 8,175 / 8,192 instructions and unit 07 has 2,554 / 2,560 blocks. The original builder, compiler, linker and stack inspector enforce their existing limits.

## Preserved failed attempts

Successor v1 failed the unchanged source checker because the initial placement introduced a module-import cycle; no compiler ran. Successor v2 passed source admission but unit 07's compiler returned exit 2 with no stdout/stderr because `f64ad_compute` reused an SSA block parameter name. Its eight earlier successful unit compilations and failed ninth compiler record are preserved. Successor v3 changes that block parameter and its uses consistently, with a complete alpha-renaming record. It then performs a new full cold build and all 226 cases. The earlier results are not overwritten or promoted.

`source/controller-derivation.json` records the first controller derivation, whose result was the v1/v2 source pin. `source/controller-v3-derivation.json` then records the sole source-pin replacement used by the actual v3 controller. The historical controllers and all materializer versions are included with their original bytes.

## Verify and reproduce

Run the public reader with a fresh output path. Supplying the exact baseline runtime independently recomputes the whole five-body forward and inverse transformation:

```sh
python -I -B verify.py --basis-source /path/to/108770/runtime.hepta --restore /new/control-records --output /new/reader-report.json
```

The reader checks every public file and all 174 control originals, complete gzip EOF/CRC, tar members, byte lengths, SHA-256 values and modes. Restored files receive new physical identities; historical physical identities are retained only as provenance. It verifies the original source/compile reports, all five finite-test reports, both failed iterations, and 28 full Torch/native tensor observations. Shapes, strides and flags must agree exactly; retained output seeds and signed zero agree byte for byte, while other finite values use the frozen seven-case tolerance.

To materialize the complete 31-unit candidate from an explicit exact baseline:

```sh
python -I -B source/generate.py --basis /path/to/108770/runtime.hepta --output /new/delta
python -I -B source/materialize.py --basis-source /path/to/108770/source --basis-build /path/to/07fa/build.json --builder /path/to/candidate/tools/current_runtime/build.py --delta /new/delta --output /new/candidate/tools/current_runtime/source
```

The baseline directory must contain the exact 108770 runtime, original 31 units and manifest `1ebf06667138b66d7bdb66af983f90e1e999b4e3f1deddcb66aeb33431e87b37`. The original build report must bind 07fa to that source. The public materializer performs the unchanged builder's full source admission, all whole-source/unit inverses and all original resource checks. A normal cold build uses the same original builder, full compiler/linker files and stack inspector; no historical objects are accepted as new build products.

The exact executed H controller is included in `source/run_successor_h.py`; its paths intentionally record its original physical inputs. The original native product is at `ai395:/var/tmp/HeptaTorch-f64-unary-seven-compat-v1/successor-v3/actual-v1/native-first/heptatorch`. The complete source tree is at that attempt's `actual-v1/candidate/tools/current_runtime/source`.

## Custody in this packet

This packet contains the full source increment, frozen seven-case fixture/runner/reference code and bindings, complete durable-process receipts, and 174 complete control/report originals totaling 3,231,159 bytes. Those originals include the actual source admission, original 32-process build report, complete finite-test reports, input/parent identity ledgers and all attempted controller streams. The exact compressed control container is 219,718 bytes / `2cdd3e4d7bbb489f211e71cc10c3302214d855c77847c2714116ddc231286a5f`.

The ELF, all native object/source products and every per-case frame/raw file remain in the distinct H attempt directories and require a subsequent complete-originals packet. This small source packet does not label that larger transfer complete and grants no new qualification to the old inputs or failed attempts.
