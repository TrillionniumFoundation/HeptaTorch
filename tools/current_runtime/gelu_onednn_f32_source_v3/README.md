# Qualified GELU HIA source delta

This source capsule contains the ten complete HIA function bodies used by the GELU v3 candidate: four replacements and six additions. It preserves the other 3,843 existing functions. The exact 31-unit source was cold compiled and then passed the fixed 2,944-case ELU, CELU and GELU comparison: 1,403,244 fields, 270,972 complete protocol frames and 2,944 native sessions. The reference has 2,700 returned operations and 244 expected exceptions.

## Execution paths

The erf GELU path follows the pinned oneDNN AVX512 minimax operation order. The native runtime selects the appropriate oneDNN contiguous path and the ATen 32-word vector prefix with a scalar tail. The preceding implementation passed 2,936 of 2,944 cases; the remaining eight involved permuted 24-element inputs and the incorrect vector-prefix boundary. The v3 change corrects that boundary while preserving the fixed plan, reference bytes, comparison rules and all fourteen source/build limits.

The comparison checks exact finite and infinite F32 words and signed zeros, with NaNs compared by class and original raw words retained in the records. It also covers warnings, metadata and storage versions, three backward passes, ownership, module cleanup, and complete exception class and message.

## Reproduce the source

Use Python 3.12 or later and the exact pinned 31-unit parent. The parent source manifest is 6,646 bytes with SHA-256 `d688ecbf8c537a06ef415b3432087127a8b692e07201975e9c49ba5498b1b3fc`; its runtime is 12,524,923 bytes with SHA-256 `d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc`. The parent directory contains `tools/current_runtime/source`, `tools/current_runtime/build.py` and `tools/stack_budget/inspect_stack.py`.

```sh
python3 -I -S -B tools/current_runtime/gelu_onednn_f32_source_v3/apply.py --parent /absolute/pinned/parent --output /absolute/new/gelu-source
```

The output must be absent. The entry verifies the capsule's indexed bytes, invokes the retained source materializer, checks every source file against the actually qualified candidate, and reconstructs the complete original aggregate runtime byte for byte. It also verifies all 31 unit declarations through the pinned source checker and preserves the parent and capsule input bytes and physical identities. The resulting source tree is at `<output>/basis`; the complete entry report is `<output>/capsule-verification.json`.

The output runtime is 12,556,828 bytes with SHA-256 `abb35ea4dcf32735269d58fdb5bc58d147ee112e367425696767943f6f6bc7f0`. Its manifest is 6,669 bytes with SHA-256 `12ead1f5ec63dc6e49053f6c1f43f50dae172c00aa6a75e46c733527577d01d8`. A cold build of these bytes produced a 14,467,072-byte image with SHA-256 `daf32067d62a3467f0b78e681526b9a1355aecf7fed3fe5d24b287abcbdb5f6a`.

## Evidence and scope

The `evidence` directory retains the original source admission, cold build, native qualification and actual ELF relocation census reports. Source admission predates native execution, so its `qualified: false` field is retained as originally recorded. The later native qualification records all 2,944 cases passing and both output streams reaching EOF for each child. Original reference bytes and all nine physical identity fields remained unchanged.

The actual ELF object census counts 32,418 external relocation sites in the parent and 32,463 in GELU v3, an increase of 45. The 32,768-call capacity remains unchanged. The retained `inspect_elf_relocations.py` reads actual ELF relocation and undefined-symbol tables; it does not infer this count from source call expressions.

This publication makes the exact qualified source delta and its original reports reviewable. It requires the pinned parent and does not yet include the complete frozen 2,944-case scientific archive or a self-contained public native qualification entry. The default runtime, source33, original35 and the seventeen full PyTorch contract gates keep their existing statuses. Whole-PyTorch rewrite completion remains false.

Upstream provenance and the required notice are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Capsule entry correction

The first source-capsule entry sorted the JSON keys sent to the unchanged materializer. This reordered the six added function bodies in the aggregate and was correctly rejected by the candidate digest check. The corrected entry preserves the recorded addition order. The first entry and its complete error output are retained under `evidence/entry-v1`; the assembly independently checks that all 3,853 function bodies were identical and only the final six-function order differed. No HIA body, source contract or golden hash was changed for this correction.
