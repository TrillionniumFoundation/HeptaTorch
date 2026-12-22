# Fixed 3935-function F32 / F64 fill, view and alpha union

This package reconstructs one exact HIA source tree and its complete 3920-function parent inverse. It carries the explicit thirteen-module client, unchanged finite tests, original qualification reports, preserved source failures and available SDK objects. It does not promote the default runtime. All seventeen full-rewrite gates remain HOLD.

## Source and client boundary

The fixed parent is the public `tools/current_runtime/alpha_view_joint_source_r40_v1` output:

- Runtime: 12877931 bytes, SHA256 `90d0cefd2d4ac8651cc8e429c08154662c9f1b20f52393885b79e50e5797e1d1`.
- Manifest: 8420 bytes, SHA256 `c9d9279ebd626cbfee13a693cd61aa514db64bf8497b1b36473222b58699e72f`.
- 3920 complete functions and 38 units.

This layer replaces seventeen complete functions and adds fifteen. The other 3903 parent functions remain byte-identical. `function-delta.json` identifies every complete before/after body. The lossless source carrier contains all of those bodies and the exact ordered aggregate and unit layouts.

The resulting runtime is 12938614 bytes, SHA256 `60b7dfe2d6912605bc64a903cdcb71511c491f06c868869d29b1cafe329012a2`. Its manifest is 8900 bytes, SHA256 `513cc4d321c352710b43d12a30e4c6b0b39868fea934db7a4302679850961d86`. There are 3935 functions, 40391 blocks, 181236 instructions and 40 units. All original fourteen compiler/linker limits remain unchanged. Private support names retain their own scope; full support files remain byte-identical.

The source union includes the fixed rounding/storage change, the F32 grad-enabled fill and Saved diagnostics, the zero-extra-call Unbind initialization body, and the F64 no_grad retained-view audit/stale-metadata change. The shared `to_view_audit` branch admits F64 no_grad flags only when they are exactly 9 or 11. It preserves the separate F32 multi-output domain instead of admitting F64 flags 17 or 19 through that branch. The included seventeen guard checks interpret this emitted source block; they are explicitly **source checks, not a native full-descriptor qualification**.

The source does not include the independent query-4 native version accessor, the later retained-history branch, or the later F64 requires-false audit repair.

## Offline source reconstruction

First reconstruct the fixed parent using the published `alpha_view_joint_source_r40_v1` chain. Every output directory below must be absent.

```sh
python3 -I -S -B tools/current_runtime/f32_f64_fill_joint_source_r40_v1/apply.py \
  --basis /absolute/fixed3920/candidate/tools/current_runtime/source \
  --output /absolute/new3935

python3 -I -S -B tools/current_runtime/f32_f64_fill_joint_source_r40_v1/apply.py \
  --direction reverse \
  --basis /absolute/new3935/candidate/tools/current_runtime/source \
  --output /absolute/recovered3920
```

Forward replay checks all **44 output files** and the complete **42-file parent inverse**. Reverse replay checks the entire old source tree and the complete inverse back to the new tree. The counts include the fixed builder and stack inspector. The exact placement is replayed; the bounded placement search is not rerun.

The package was exercised in fresh output directories in both directions. A different parent, an existing output directory, a corrupted carrier and optimized Python were each rejected. No existing output was overwritten. These are source-only checks; they do not execute a native compiler or Torch.

To compile the reconstructed source with the admitted toolchain:

```sh
python3 -I -S -B /absolute/new3935/candidate/tools/current_runtime/build.py \
  --manifest /absolute/new3935/candidate/tools/current_runtime/source/manifest.json \
  --source-root /absolute/new3935/candidate/tools/current_runtime/source \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --output /absolute/new-cold-build
```

The compiler is 729088 bytes, SHA256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker is 450560 bytes, SHA256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. This command alone does not transfer the recorded qualification to another source, toolchain or client.

## Two actual cold builds

Each cold build performed forty new object compilations and one link, for **82 real compiler/linker processes** in total. Their forty objects, complete executable, runtime, manifest and link request were compared as **44 whole byte strings** and were identical. The two build reports preserve their own execution records and are not required to be identical.

The executable is 14868480 bytes, SHA256 `fe8f9362e1a8ee9bee4defdd8f0bd0b4b73c701bd6882b8542bc7e85b79da46d`. Actual ELF inspection counted **32765 external relocations in both builds**, including support units. The unchanged hard limit is 32768, leaving only three slots.

The first cold report is 33912 bytes / `2cbf894080124ea6403a415e40d0dbf978c3a910a4597a8f2b63d95b62991277`; the second is 33908 bytes / `ac62daf8b1eceac367c9a2e1a7f923d0f50d185fabd3852b28432d0ae386a70f`. The combined whole-byte comparison is 82747 bytes / `bd70de24c087a342a94b4bc1a49ad9e44f5676377d674d50fc4ff219e70d48a4`. Full receipts and source/input/output identity records are retained.

## Explicit thirteen-module client

`qualified-client/heptatorch/` contains all thirteen complete modules. Relative to the fixed 3920 client, only `_tensor.py` changes. Its parent is 74110 bytes / `b5c3cc9610ba879f6461444b9790a1ead081cc1d9024911aa573eefccb327063`; its result is 82109 bytes / `d3e0aaf261e7349367f70f9d623b011fefb34ae78d36691fc4b8b677c5976196`.

The changes combine fill/Saved/provenance handling with the dedicated F64 stale-view metadata status 64115. They retain the existing callback-safe warning behavior, alpha support, F32 select/narrow/expand routes, scalar expand payload fix, softmax exports and checkpoint hooks. The other twelve modules are byte-identical.

`frontend-inverse/` carries the complete parent Tensor, exact literal replacements and full file patch. Both forward and inverse application were checked against complete files. `CLIENT_CONTRACT.json` and `CLIENT_INPUTS.json` fix every module. This snapshot is explicit; it is not copied over the default bindings.

## Actual finite qualification on this image and client

| Frozen population | Actual result | Complete native frames |
| --- | --- | ---: |
| Original view / gradient / version suite | 140 / 140 PASS | 5219 |
| Original softmax / log-softmax / softmin suite | 12 / 12 PASS | 360 |
| Original protocol population with its explicit status-6 exception adapter | 36 / 36 PASS | 538 |

The original test sources, numerical comparisons and tolerances are unchanged. The new drivers change only the explicit source/product/client admission and scope labels. Their full byte inverses are included; all original driver function ASTs remain unchanged.

The protocol retains the previously explicit single exception-catch adaptation. It independently parses every complete request, response and event and verifies the native backward refusal status 6. The unadapted original script is retained and is **not** claimed to pass.

The numerical execution performed new complete observations of the pinned Torch installation: 12567 installed members, 751277549 bytes, full file bytes/modes and nine physical identity fields before and after each original test process. The fixed CPU build reports Torch 2.15.0+cpu, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one intra/inter-op thread. The exclusive finite-oracle lock was used. This is bounded installation observation; it is not admission of the original pip install receipt or wheel archive, and it does not mark the production oracle qualified.

Cold jobs, protocol and numerical jobs all have authoritative successful exit-zero status, complete durable output, terminal publication confirmation and full stdout/stderr EOF records. The available original SDK objects are included losslessly. Previous source-merge and bounded-placement failures are preserved rather than rewritten.

## Exact remaining open scope

The independent ROOT24 observation on this same image/client still reports **13 captured cases and 11 raised cases**, **19 cases with observed differences**, and **45 unavailable native-version fields**. Its complete rows, plan, differences, unavailable-field report and observer are included. It does not have full 24-case semantic parity.

The concrete F32 refusal is a requires-grad owned base tensor filled inside no_grad after a retained/transposed view and alpha add have been constructed. The base fill is rejected with native status 7; the corresponding fill through the view succeeds. The source-level plain-leaf routing hypothesis has not been promoted into a fix in this snapshot.

Retained-history behavior remains open. The independent query-4 version accessor and later F64 requires-false audit repair belong to separate source/native candidates. Their results are not transferred into this snapshot. The source-level F64 9/11-versus-17/19 guard controls also do not substitute for a complete native negative matrix.

Only the finite populations above are qualified on this image. Earlier 496/68, 56/992, fill, Unbind, warning, memory-format and other branch qualifications are not silently inherited. They require explicit same-image/client rebinding and execution. All seventeen full-rewrite gates remain HOLD.

## Evidence and archive boundary

`INPUTS.json` lists every public file except itself with its complete size and SHA256. `contract.json` fixes the source carrier. Large reports use gzip/base64 carriers with their decoded size/SHA and exact ordered parts; decoding restores the original bytes, including failures and physical-identity records. `EVIDENCE.json` identifies the actual qualification and source-only reports.

The public package contains all reported source/client deltas and qualifying reports. It is not a new scientific archive of every bulk native frame file or every installed-Torch member. The preserved reports identify those actual run paths and pins. Frozen test sources and exact historical driver requests are provided for review and explicit rebinding; historical absolute paths must not be refilled or treated as their old physical identities.

All reconstruction is offline once the fixed parent and this package are present. No Git ref, default runtime, compiler capacity or full-rewrite gate is changed by the replay entry.
