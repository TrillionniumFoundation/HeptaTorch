# F64 no_grad view source delta (r39, v6)

This package reconstructs ten complete HIA function replacements on the fixed merged-peer parent. It retains 3,879 other core function bodies and moves two unchanged complete functions, `to_view_edge_flag_at` and `taddr`, into the existing `f64_view_dag_low_v1` unit. The result has 3,889 core functions and the same 35 unit paths and original 14 build limits.

The changes preserve no_grad view provenance, distinguish logical requires-grad metadata from an actual gradient edge, reject direct backward on a view with no edge, and retain an owned F64 binary root until its view references are released. The release census still checks exact graph and root-reference counts, live descriptors, root incarnation, and the admitted view metadata. The existing shared incoming-reference validator is unchanged.

## Fixed identities

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Parent runtime | 12717530 | 73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586 |
| Parent manifest | 7725 | a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c |
| Target runtime | 12723921 | 7e8709870271e8eab224194ae83fb1847aa2e2d47699cc4ce97b6e8aaa43be36 |
| Target manifest | 7745 | 741eb8cdef88876cd8830321e8f8987667cd3e71f3c2b9ba7f0432eea43e5e91 |
| Qualified cold image | 14635008 | e034745cbcfd5b558669fd6358f57aa0c93206fcc5c074e5a5377d1d87f5ff40 |

Both independent builds executed 35 compilers and one linker. All 39 complete products, including every object, the image, runtime, manifest and link request, are compared byte for byte in `receipts/two-cold-report.json`. Both actual ELF censuses contain 32707 external relocations, leaving 61 entries below the unchanged 32768 limit.

## Source reconstruction

Run from the repository root with an isolated, unoptimized Python interpreter. Each output directory must be new. The public parent chain is:

```sh
python3 -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/build.py --source-only --output /tmp/heptatorch-f64-grad-source
python3 -I -S -B tools/current_runtime/f32_nograd_fill_r39_v1/apply.py --basis /tmp/heptatorch-f64-grad-source/source --output /tmp/heptatorch-f64-fill-source
python3 -I -S -B tools/current_runtime/gradient_layout_warning_r39_v1/apply.py --basis /tmp/heptatorch-f64-fill-source --output /tmp/heptatorch-f64-warning-source
python3 -I -S -B tools/current_runtime/merged_peer_source_r39_v1/apply.py --basis /tmp/heptatorch-f64-warning-source --output /tmp/heptatorch-f64-parent-source
python3 -I -S -B tools/current_runtime/f64_no_grad_view_r39_v1/materialize.py --basis /tmp/heptatorch-f64-parent-source/tools/current_runtime/source --output /tmp/heptatorch-f64-nograd-source
```

A previously reconstructed parent may be supplied directly to `--basis`; its complete manifest, runtime, units, builder and stack inspector are checked. The entry reconstructs the complete target into `OUTPUT/candidate`, checks all 39 files against the fixed target contract, and writes `materialize-report.json`. It saves the ten whole old/new function pairs, exact literal changes, full old aggregate runtime, old manifest, and every changed old unit. Both forward replacement and full inverse equality are mandatory.

`functions.json.gz.b64` contains complete old/new function text and the exact source recipe. `contract.json` records both parent pins and all target file pins. The materializer verifies the encoded carrier, compressed bytes, decoded bytes, synthesizer, and contract before executing the source recipe. It rejects optimized Python and existing outputs. It does not invoke a compiler or Torch.

A native build can be made from the resulting `candidate/tools/current_runtime/build.py` using its explicit `--manifest`, `--source-root`, `--compiler`, `--linker`, and fresh `--output` arguments. The established compiler SHA256 is b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f; linker SHA256 is 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.

## Finite evidence and limits

The fixed bc480 client has 13 modules; its Tensor source is 73375 bytes with SHA256 bc480d9d33569df06dd7e748de18d72f34e0fb4ca78eff40d46c34ab9bcda338. The original 24 F32 controls and original 32 view cases were rerun on the new image. All 56 match the unchanged frozen observations, and every lifecycle check is clean. The view set contains 16 F32 and 16 F64 cases. Its eight F64 direct-view cases now reject backward as the original reference requires; the eight computed-source cases release cleanly. No Torch expectations were regenerated.

The original 976 plus 16 zero-axis F64 regression population is a separate qualification with its own native execution receipts; source replay and cold identity do not transfer that qualification. The old 44b9/35d6 result remains attributed to its original client/image pair. Historical source failures, the v3/v5 compiler refusals, and the v4 numerical failure remain preserved separately. The unavailable older counterexample 0016 identity is not reconstructed or claimed recovered.

This is a bounded source and compatibility increment. The 17 full-rewrite gates remain HOLD. The default runtime and default client are unchanged.
