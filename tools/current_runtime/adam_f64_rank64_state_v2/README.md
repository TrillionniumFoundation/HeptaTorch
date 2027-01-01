# F64 Adam / AdamW state admission through rank64

This increment extends the fixed low-rank F64 state implementation to ranks5–64. The exact runtime is `8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd`; its parent is `fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac`.

## HIA changes

Four complete function bodies change in two existing units:

- `owned_rankn_adam_counts` explicitly admits F32 and F64 in its bounded geometry and ownership checks.
- `adam_public_state_command_r46_v1` admits the F64 rank domain through64.
- `adam_public_state_bind_r46_v1` admits the same rank domain while retaining shape, private-handle and dtype checks.
- `adam_public_state_tensor_r46_v1` admits both F32 and F64 ordinary moment tensors before its metadata validation, and applies the F64 rank64 bound.

The source adds nine operations and no new functions or blocks relative to the fixed low-rank parent. It contains4540 functions,44506 blocks,210363 operations across64 units. Full before/after bodies, both complete changed units, the manifest, PROFILE and full source inverse are included.

An intermediate candidate `cdc93a60` changed the rank bounds but retained the F32-only ordinary-moment entry. Its original successful source/build records are preserved. No native application was run on that candidate. The corrected version adds the missing explicit dtype gate before application testing.

The existing F64 arithmetic, eight-byte addresses, typed moment allocation and gradient clearing remain unchanged. A separate complete source reader checks all4540 definitions, exact callers of the width-four helpers and43 complete unchanged dispatch/allocation/geometry bodies. Source checks have their own recorded scope.

## Actual completed checks

| Check | Result |
| --- | --- |
| Original113-file /64-unit source gate | PASS, unique60892,6.189905 child CPU seconds |
| Fresh native65 | PASS, unique84558,64 compilations plus one link,94.883539 seconds |
| New image | 16,445,440 bytes, SHA256 `663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057` |
| Independent MACHINE64 | PASS, unique87664,all64 objects and26,770 imported calls;5.583084 child CPU /5.698077 wall seconds |
| Stack | 466,176 maximum path +4,096 reserve =470,272 required bytes |
| Portable source reconstruction | PASS,all113 exact files;0.872357 CPU /0.892570 wall seconds |
| Fixed new Torch reference | PASS,unique88788,20 F64 cases /180 stages |

Native65 keeps600 seconds aggregate,120 seconds per tool,4GiB address space and all14 original native caps. The independent machine reader keeps600 seconds,4GiB,unlimited CPU and nice19. Local results do not assert aggregate cgroup enforcement.

The subsequent native20 application completed successfully in unique session45596: all20 cases and180 stages,15,027 complete frame pairs,60 updates and180 public53 observations. It used54.492594 child CPU seconds and63.568459 wall seconds under the original90/120/150/2GiB bounds,exited zero and left all owned processes gone. [The complete report](native20/REPORT.json) and [original terminal](native20/TERMINAL.json) are retained. Its full original streams and controls follow as a separate additive delivery. The fixed reference covers ranks5,17,64,Adam/AdamW,AMSGrad,views,empty tensors,gradient clearing and state restoration.

## Restore the exact source package

Start with the complete fixed fce3 parent package. From the repository root:

```sh
python3 -I -S -B tools/current_runtime/adam_f64_rank64_state_v2/APPLY_SOURCE113.v2.py --package /absolute/fce3-parent/package --frozen "$PWD/tools/current_runtime/adam_f64_rank64_state_v2" --output /absolute/new-high-rank-source
```

The parent can be reconstructed using the [preceding low-rank entry](../adam_f64_inline_state_v1/APPLY_SOURCE113.v1.py) and the complete compact38 source package. The high-rank entry reads every parent file, applies full exact bodies in both units, verifies the complete forward and reverse relation, installs the fixed manifest/profile and reads every output byte. Only runtime,two units,manifest and PROFILE change. The entry runs no model,compiler or native image.

## Complete retained records

[CORE_INDEX.json](CORE_INDEX.json) enumerates all original selected files. Raw report and terminal bytes remain unchanged. Complete source proofs for both candidates and the new4,071,708-byte machine proof are carried in `complete-proof/` as exact zlib streams encoded in base64; each carrier fixes both compressed and decoded content and requires complete EOF.

The core retains original controls,all source and machine records,all20 reference case observations,upstream source/license material,the intermediate candidate and complete control inverses. Full native object/image archives and candidate application streams follow as additive records. The default installable bundle remains the separately validated compact38 release. Full target counters and original SOURCE job11116 UNKNOWN remain unchanged.
