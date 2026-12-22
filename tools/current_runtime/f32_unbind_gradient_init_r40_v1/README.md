# F32 Unbind gradient initialization, r40

This is a separate, source-only successor to the fixed F32 grad-fill candidate. It corrects the initial gradient version for the native construction of a directly marked Unbind result. It changes one complete HIA function, `dview_construct_incoming`, and leaves the Python frontend unchanged.

The package binds the **2d48** predecessor from `f32_grad_fill_r40_v1` to the **ea208** candidate. Both sides have 3,903 core functions in 35 units. This package has not been merged into the team's distinct alpha/F64/view/softmax joint sources. Its numerical observations apply only to the exact image and companion described below.

## Fixed products

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Predecessor runtime | 12,761,548 | 2d48a69702be460e2de1f7e004e7617fb6107234cf80af476983531d20d4bbca |
| Predecessor manifest | 7,794 | e3a6f7f661e8e6a92efdc8dccb27a39bb767da1fc953cc05adad344199a29d75 |
| Candidate runtime | 12,763,078 | ea20868ab100d41aaa82025a6a8e2b27e1b3eb9cb783f1cc333568412d8fbd9a |
| Candidate manifest | 7,831 | a375599242c1e3c541e86a06725dd7a65f91f2ea8bbfac1296e67c70640a4924 |
| Independently cold-built image | 14,680,064 | e6c3f147af39a893d701fb39be58378bfce0d15839a971d609e9881fe2c24ff4 |
| Cold build report | 56,235 | 623edfd1c36f0a0b12e912efc70174ecc52276daa11171155e902dd8e575edb6 |
| Unchanged companion _tensor.py | 80,246 | 062d1b9a14554fc0db0efacb9f39ea118aff041bc5ff3e48081a4937309dc378 |

The other twelve companion modules also retain their exact predecessor bytes. The source-only entry neither installs the companion nor substitutes another frontend's qualification.

## Why the change is needed

An independently frozen normal-Unbind AD population exposed the same version difference in both the older v7 baseline and v10. In all 16 cases, the leaf gradient's first and second versions were 1 and 2, while the actual Torch reference recorded 0 and 1. The two native runs' complete observations and difference files were byte-identical. Every other semantic field matched; lifecycle checks and complete saved-frame replay passed in both runs. Those failed runs and their original records remain unchanged.

The inspected upstream implementation of `unbind_backward` returns a functional `stack`. The existing HIA view-contribution constructor instead applied the same first mutation bump used for AsStrided scatter/copy construction. The source inspection used [FunctionsManual.cpp at the fixed upstream pin](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/autograd/FunctionsManual.cpp), whose complete fetched Git object was `94f18a437f6e0edf57d44872d46c011b2b1b6853`, 322,766 bytes.

The new branch runs only after the original `dview_trim_preserve` ownership and initial-version checks and successful scatter initialization. It requires the strict multiple-output provenance low byte 17 or 19 and category 1, the direct Unbind category. For that construction, it keeps the freshly initialized private gradient version at zero. It does not reset or decrement any version counter.

Ordinary AsStrided construction, derived provenance categories 2 through 5, overlap division and its additional bump, error exits, incoming binding, and later gradient accumulation retain their original paths. The new source does not change the global publisher, the gradient getter, the Python observer, any reference value, or general version-increment behavior.

## Apply or reverse the exact source change

Use an absolute existing source root and an absent, disjoint output directory:

~~~sh
/path/to/python3.12 -I -S -B /path/to/f32_unbind_gradient_init_r40_v1/apply.py \
  --basis /path/to/exact_2d48_source \
  --output /path/to/new_ea208_source
~~~

The result contains the complete buildable `tools/` source tree. To reconstruct the exact predecessor:

~~~sh
/path/to/python3.12 -I -S -B /path/to/f32_unbind_gradient_init_r40_v1/apply.py \
  --basis /path/to/new_ea208_source \
  --output /path/to/restored_2d48_source \
  --reverse
~~~

`SOURCE_INPUTS.json` binds six complete executable/carrier files. `FUNCTIONS.json.gz.b64` contains the complete old and new function bodies; `LAYOUT.json.gz.b64` binds the complete layouts, including headers, imports, exports, function order, support units and tools. Both manifest files retain their exact original bytes. Decoding is bounded and checked against the complete decoded size and SHA-256.

Actual forward and reverse invocations each reconstructed all 39 source files byte for byte. One core function changed; 3,902 original core function bodies were preserved. Only unit `scan3920v1_14` changed its body bytes. All 35 units' import and export declarations remain unchanged, no function moved, and no old unused import declaration was removed.

| Whole function | Bytes | SHA-256 |
| --- | ---: | --- |
| Original dview_construct_incoming | 11,064 | ab398cda27fec9d4e0071bd5e508e42268908965a6a080fd034b7370de218710 |
| Candidate dview_construct_incoming | 12,594 | 2f0811f61e5637f4d9bc3883f2814529ee833d417e8dd985b2dc0a79bc8ca945 |

Four actual refusal controls covered optimized Python, an existing output directory, a wrong predecessor, and a corrupt function carrier. Each child exited with the expected rejection. Original request, terminal record, streams and verified process cleanup were retained. All accepted source and result bytes and all nine physical identity fields were checked again at the end.

The source-only forward/inverse report is 113,398 bytes, SHA-256 `b22af925176630fe4ae09ed39a340afaef745ef3eb86e44102bcad8de2313bd8`. The underlying durable jobs were `1a29e2e49ce-d253-b02b` for source reconstruction and `1a29e30e630-d253-b059` for the four refusal controls; both completed with authoritative exit 0 and complete stdout/stderr EOF.

## Native qualification completed on this candidate

One independent cold build executed 35 compiler processes and one linker. The actual ELF census found 32,761 external call relocations under the unchanged 32,768 capacity. This is one additional external call site relative to the 2d48 predecessor, leaving seven in this independent layout. All fourteen original build limits remain unchanged. The candidate has 40,043 blocks, 179,395 instructions and 3,914 global exports.

The original cold-start tool request timed out at the MCP transport layer. It was preserved. Reconciliation used the identical original idempotency key and returned one actual job with `reused=false`; a second automatic native build was not launched. The resulting cold job `1a29e2a5af7-d253-afcf` completed with authoritative exit 0 and dual EOF.

The fixed tests were then actually executed against the new image and the unchanged 13-module companion:

| Frozen population | Result | Native frames | Native commands |
| --- | --- | ---: | ---: |
| Original fill cases | 96 of 96 semantic and lifecycle checks passed | 11,652 | 16,644 |
| Unbind rejection/provenance cases | 12 of 12 semantic and lifecycle checks passed | 1,049 | 1,541 |
| Normal Unbind AD cases | 16 of 16 semantic and lifecycle checks passed | 1,860 | 2,648 |
| Saved/provenance protocol controls | 54 of 54 controls passed | 357 | 446 |

The total was 124 semantic cases, 54 protocol controls, 126 native sessions, 14,918 frames and 21,279 commands. Complete saved-frame replay matched in every population. The final combined check re-read all accepted outputs by full bytes and nine identity fields, and rechecked each accepted output tree's membership. No frozen input, expected field, observer or comparison was changed.

The normal AD cases cover leaf and clone parents, two output indices, direct outputs and unsqueeze/narrow/transpose descendants, and two backward passes. They do not establish all possible multi-output graphs, dtypes, ranks or execution modes.

The normal AD run was durable job `1a29e2b1307-d253-afdc`, authoritative exit 0, dual EOF 202/0. The subsequent combined acceptance was `1a29e2c8781-d253-b004`, authoritative exit 0, dual EOF 13897/0. The separately completed normal AD run's complete outputs were included in the combined final identity and membership check.

| Accepted report | Bytes | SHA-256 |
| --- | ---: | --- |
| Normal Unbind AD16 | 109,585 | 041caba669632ea3c209cea24ad138038d9a541462454b4d0cae7788cc9728c4 |
| Original fill96 | 378,682 | 05926eb04d799b67219d1b9c2bf2548cb9da2d57c2a772e3f0c45f435ad519fb |
| Unbind rejection12 | 97,151 | e8a616fbaf38cfeee6225cfb519499011f24964097417357c9c9b0925f5965ec |
| Protocol54 | 47,797 | 8ea8a0ad633ee6212ba448e300cb4676aebc2227962f1709784e80668270e11c |

## Limits of the evidence

This source package does not execute Torch or native qualification when applied. Its recorded numerical results are not transferred to a rebuilt or merged image. Joint integration requires exact function-body comparison, module-budget checks, a native build and independent qualification of the integrated products.

The actual reference installation was Torch 2.15.0+cpu, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with fixed AVX2 dispatch and one thread. The installed-tree capture checked all 12,567 members, totaling 751,277,549 bytes, before and after the reference run. That installed git identity is distinct from the upstream source audit pin.

Production oracle qualification remains false. All 17 global HOLD gates remain open. General Unbind compatibility, full PyTorch parity and completion of the full HIA rewrite are not claimed. The earlier v7/v10 AD16 failures remain separate from the new v11 success.
