# Fixed alpha / F64 / view / softmax source and finite client qualification

This package reconstructs one exact HIA source tree and its complete parent inverse. It also carries the separately qualified 13-module Python client, frozen test sources, finite qualification reports, and preserved failures. It does not promote the default runtime or close any of the 17 full-rewrite gates.

## Exact source boundary

The fixed parent is the 3905-function, 36-unit output of `tools/current_runtime/alpha_f64_joint_source_r39_v1`:

- Runtime: 12787170 bytes, SHA256 `d6dd57239d9544796a242e1319ef930452cc6adea4c12e39c5c5cf2e7a72cc40`.
- Manifest: 7974 bytes, SHA256 `ef8edff4c0f2a3d39a773216909dd505f9f365c10d604f0e9d700b4f7e827085`.

This layer replaces six complete functions and adds fifteen. The other 3899 parent functions remain byte-identical. The aggregate runtime is 12877931 bytes, SHA256 `90d0cefd2d4ac8651cc8e429c08154662c9f1b20f52393885b79e50e5797e1d1`. Its manifest is 8420 bytes, SHA256 `c9d9279ebd626cbfee13a693cd61aa514db64bf8497b1b36473222b58699e72f`.

The result has 3920 functions, 40216 blocks, 180434 instructions and 38 units. The carrier records exact aggregate and unit layouts, including complete unchanged support units. Private support functions retain their own scope. Applying it does not rerun the bounded placement search. All original fourteen compiler and linker limits remain unchanged.

Forward reconstruction verifies all 42 output files and the complete 40-file parent inverse. Reverse reconstruction verifies all 40 parent output files and the complete 42-file inverse. These file counts include the fixed builder and stack inspector.

## Offline source replay

First reconstruct the fixed parent using the public `alpha_f64_joint_source_r39_v1` package. Supply its source directory to this entry. Every output directory below must be absent.

```sh
python3 -I -S -B tools/current_runtime/alpha_view_joint_source_r40_v1/apply.py \
  --basis /absolute/fixed-parent/candidate/tools/current_runtime/source \
  --output /absolute/new-view-source

python3 -I -S -B tools/current_runtime/alpha_view_joint_source_r40_v1/apply.py \
  --direction reverse \
  --basis /absolute/new-view-source/candidate/tools/current_runtime/source \
  --output /absolute/recovered-parent
```

The entry binds its complete contract, all encoded carrier parts, every parent source file, every resulting file and the exact old/new whole function bodies. It rejects optimized Python, a different parent, existing output and a corrupted carrier. It requires Python's isolated, no-site and no-bytecode modes. No native compiler, Torch process or numerical test runs during source replay.

To compile the reconstructed source, use the fixed compiler and linker admitted by the recorded cold builds:

```sh
python3 -I -S -B /absolute/new-view-source/candidate/tools/current_runtime/build.py \
  --manifest /absolute/new-view-source/candidate/tools/current_runtime/source/manifest.json \
  --source-root /absolute/new-view-source/candidate/tools/current_runtime/source \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --output /absolute/new-cold-build
```

The compiler SHA256 is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker SHA256 is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. Merely invoking this command does not transfer the recorded qualification to a different toolchain, source, client or product.

## Two actual cold builds

The two recorded builds each performed 38 compilations and one link: 78 real processes in total. Their 42 complete core products were byte-identical and had independent physical identities. Actual ELF relocation inspection counted **32761 external relocations in each build**, including support units. The unchanged limit is 32768, leaving only seven slots. The source count agrees with the actual ELF count.

The final executable is 14798848 bytes, SHA256 `31adfc56109126a866a3a498b4ffbdda36c2923c9a2a1a0cf4b744926a2a506c`. The two `build.json` files retain their respective paths and execution records; they are not expected to be identical. The full cold reports, comparison and input identities are preserved under `receipts/`.

## Qualified client and exact inverse

`qualified-client/heptatorch/` is an explicit client snapshot with all thirteen modules. `CLIENT_INPUTS.json` fixes their complete bytes and the actual native product pins. This snapshot is not installed over the default bindings.

The client parent is the fixed joint alpha/status client with Tensor SHA256 `a821913858857d54364b6a27e469d75eb6f34478a547c556c43803f773c1f4e5`. Relative to that client, only two files change:

- `_tensor.py`: the complete `select`, `narrow` and `expand` methods. The rank-zero F32 expand request always sends an explicit payload, including the empty shape. The unrelated legacy expand branch remains unchanged.
- `_functional.py`: four appended functions, `_normalization_f32`, `softmax`, `log_softmax` and `softmin`. They validate the finite interface and dispatch native commands. They do not compute tensor values in Python.

The other eleven modules are byte-identical. The final Tensor is 74110 bytes, SHA256 `b5c3cc9610ba879f6461444b9790a1ead081cc1d9024911aa573eefccb327063`. The final functional module is 23714 bytes, SHA256 `45d07233f7707ecef4d3a27b78ad33ef84126ea5026c0f4bd59c4ad462211708`.

`frontend-inverse/` contains the complete two parent files, the exact whole-method replacements, the functional append and the full file patch. The new normalization exports have an explicit dimension and bounded F32 rank-zero-through-four interface. Other unsupported dtype, rank or implicit-dimension combinations are not claimed as qualified.

The view commands use wire IDs 60136 and 60137. Internal graph IDs 60131, 60132 and 60133 remain unchanged. This keeps resize, warning and alpha command routes intact.

## Actual finite verification

All rows below use the recorded executable and the final client above. Original numerical comparisons, populations and tolerances are unchanged.

| Verification | Actual result | Complete native frames |
| --- | --- | ---: |
| Original view, gradient and version suite | 140 of 140 passed | 5170 |
| Original softmax / log-softmax / softmin suite | 12 of 12 passed | 348 |
| Protocol suite with the explicit status-6 exception adapter | 36 of 36 passed | 534 |

These are distinct scopes. The numerical job completed with authoritative exit zero, durable and complete output, terminal publication confirmation, and stdout/stderr EOF at 1403/0 bytes. The protocol compatibility job independently completed with authoritative exit zero and EOF at 728/0.

The protocol adaptation is precisely one exception-catch line. The current Tensor API maps native status 6 to the exact RuntimeError text recorded in `receipts/status6-exception-delta.json`; the old script caught NativeError instead. All 36 cases and other assertions remain unchanged. An independent frame parser verifies the complete request and response, including the real opcode-57 status-6 rejection. **The unadapted original protocol script remains a preserved 35-pass / 1-fail run.**

The first full numerical execution is also preserved: 133 of 140 view cases passed; seven rank-zero request cases failed with native status 100. The first softmax attempt stopped at a missing export before completing a numerical case. The thin client corrections above were then tested against the unchanged original suites. The HIA runtime and machine image did not change between those client attempts.

Earlier placement attempts that exceeded the fixed call limit, the wrapper syntax failure before Torch, the first protocol failure and all captured failed numerical observations remain present in the evidence. No failed population was removed or relabeled.

## Torch observation boundary

The two final numerical suites each used a fresh fixed Torch 2.15.0+cpu process, upstream commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. For each process the guard read all 12567 installed distribution members, totaling 751277549 bytes, before and after execution, and checked complete bytes, modes and nine physical identity fields. It also retained the actual import, process maps and distribution metadata observations.

This is a finite installed-distribution observation. The original eleven-check production oracle gate was not executed, the original pip-install receipt was not admitted, and the wheel archive itself was not read in these runs. `production_oracle_qualified` remains false. The complete guard reports state this boundary explicitly.

## Evidence and remaining scope

`frozen-tree/` contains the exact original test and oracle-lock sources. `verification/` preserves the actual numerical and protocol controller sources and requests, including their original host bindings. These are reproducibility evidence; rebinding them requires a new explicit product/client contract and fresh output, not editing the frozen request in place.

Large report and tool-object records are losslessly gzip/base64-carried with whole decoded pins and complete inverse checks. The tool snapshot contains only the explicitly enumerated available request and raw-response objects. It is not a claim of original transport-wire capture; missing older records are not manufactured.

This is a minimal source and finite-evidence package, not a complete archive of every large raw native wire file or compiled object. The accepted reports retain full pins and exact paths for those originals. It does not transfer earlier branch qualifications to this image, and it does not close the separately tracked alpha/view lifetime or F32 fill integration work. All seventeen full-rewrite gates remain HOLD and the default runtime remains unchanged.
