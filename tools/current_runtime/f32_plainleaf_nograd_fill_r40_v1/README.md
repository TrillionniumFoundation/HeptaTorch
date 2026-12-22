# F32 plainleaf fill under no_grad

This package applies one complete-function delta to the fixed public 3935-function runtime. The change replaces only the `supported` operand in `native_f32_nograd_fill_admit_v1`: `bool.or(f32_scope,f64)` becomes `bool.or(f32,f64)`. All 3934 other aggregate functions remain byte-identical. The thirteen client modules are unchanged from the public 3935 package.

The selected path still requires no_grad, rank at most four, requires_grad exactly one, a live descriptor, the complete ownership audit, a valid tensor binding, a valid shared base for views and a clean native status. Other inputs continue to the original admission path. There is no compiler-capacity increase or runtime-default promotion. All seventeen full-rewrite gates remain HOLD.

## Exact source reconstruction

The fixed parent is the 44-file output of `tools/current_runtime/f32_f64_fill_joint_source_r40_v1` at commit `1776620fdf163ea2d76af2e60495ebf02d0ecd4a`. Follow that package's source chain first. Parent runtime is 12938614 bytes / SHA256 `60b7dfe2d6912605bc64a903cdcb71511c491f06c868869d29b1cafe329012a2`; parent manifest is 8900 bytes / `513cc4d321c352710b43d12a30e4c6b0b39868fea934db7a4302679850961d86`.

Every output below must be absent:

```sh
python3 -I -S -B tools/current_runtime/f32_plainleaf_nograd_fill_r40_v1/apply.py \
  --basis /absolute/fixed3935/candidate/tools/current_runtime/source \
  --output /absolute/new-plainleaf

python3 -I -S -B tools/current_runtime/f32_plainleaf_nograd_fill_r40_v1/apply.py \
  --direction reverse \
  --basis /absolute/new-plainleaf/candidate/tools/current_runtime/source \
  --output /absolute/recovered3935
```

The entry SHA256 is `0c0724d552ad52dbb657398edb456969d9c8666757ecb5bd0fef3662f5573237`; its embedded complete contract SHA256 is `a0e580208f2324d6b1dc626c6d015e432f165b8e304ab55e188f2363c631baf6`. It checks the full 44-file parent and target, the complete inverse, the unchanged fourteen limits, all imports including unused imports, support-local scope, all function-header/entry parameters and the support-inclusive external-call count. Only runtime, manifest and unit22 change. The forty units remain in the same placement. Source replay does not execute native code or transfer numerical qualification.

The resulting runtime is 12938608 bytes / `adcc22b1ecaedfc0863561b7c27673a956ad556fe3b5a4fc6d94439d55056f7d`; its manifest is 8928 bytes / `12ce120f741b291f3a1211554c7ef2f4bf02c33f1c94c6fe9043f8a4949970ca`. It has 3935 functions, 40391 blocks and 181236 instructions.

To perform an independent cold build with the fixed compiler/linker described in the parent package:

```sh
python3 -I -S -B /absolute/new-plainleaf/candidate/tools/current_runtime/build.py \
  --manifest /absolute/new-plainleaf/candidate/tools/current_runtime/source/manifest.json \
  --source-root /absolute/new-plainleaf/candidate/tools/current_runtime/source \
  --compiler /absolute/toolchain/stack-module-compiler \
  --linker /absolute/toolchain/stack-linker-session \
  --output /absolute/new-cold-build
```

Use the unchanged `qualified-client/heptatorch` directory from the fixed parent. `CLIENT_CONTRACT.json` records all thirteen complete module pins, including the 82109-byte Tensor module.

## Actual finite qualification

Two independent cold builds ran 82 compiler/linker processes. All 44 core products matched by full bytes. Each actual ELF census counted 32765 external relocations, leaving three under the unchanged 32768 limit. Both images were 14868480 bytes / SHA256 `1f9d14a9f2b7a4eeb719aa9fe1d6c841954af134ab80db512b2d9c2207c0ebe7`.

| Frozen group | Actual result | Strict semantic fields | Complete frames |
| --- | --- | ---: | ---: |
| Original F32 fill96 | 96/96, lifetime and saved-wire replay PASS | 35048 | 11652 |
| Original Unbind12 | 12/12, lifetime and saved-wire replay PASS | 2499 | 1049 |
| Original protocol54 | 54/54 and complete replay PASS | Original raw assertions | 357 |

Original observers, references and comparers were retained. No new Torch expected values, tolerances or populations were introduced. The separate normal Unbind AD16 population was not rerun here.

The original ROOT24 matrix improved from 13 captured / 11 raised to 22 captured / 2 raised. Exact request/response proof identifies the same ten F32 fill commands changing from native status7 to status0. All twelve original F64 semantic rows remain structurally equal to their previous results. This closes that particular refusal; it does not establish full ROOT24 parity.

The repair still has ten ROOT24 cases with observed differences and 78 unavailable version fields. Fourteen cases have equal available observed fields. More steps now execute, so the unavailable-field count grows from the original45; the query4 version accessor has not been merged. The retained-history, metadata and other independently developed follow-up branches are outside this source identity. The two raised cases and every remaining difference are preserved in the evidence.

## Evidence and preservation

`QUALIFICATION.json` states the exact finite scope. `evidence/EVIDENCE_INDEX.json` pins each complete original report and its lossless carrier. Large reports use gzip/base64 pieces: concatenate the listed pieces in order, decode base64 and gzip, then require the decoded size and SHA256 to match. `SOURCE_INPUTS.json` pins every public package file other than itself.

The eight original H jobs have their exact saved request, raw start, raw read and raw status objects in `sdk-original-objects`: 48 saved objects, complete EOF streams and authoritative successful durable terminal states. The JSON carrier is a new serialization of those preserved objects; original text members are unchanged. Source replay has separate six supervised phase receipts for forward, reverse and four rejection controls.

The earlier diagnostic changes native failures to 65071/65072/65073 solely to locate the rejection. They are preserved under `verification/diagnostic-*` and in diagnostic reports, and are absent from the production runtime. The actual failing stage was the old plainleaf metadata predicate after its binding check. The original failure matrix, diagnostic outcome, source generation and exact controller texts are preserved.

This compact package publishes source replay and finite execution evidence. It does not contain the full scientific request/response archive for every numerical session, and it does not claim a new independent replay of those private archives at installation time. The original complete frames remain bound by the retained reports and their original physical records. Global defaults and all seventeen HOLD decisions are unchanged.
