# Float64 Linear and same-Runtime CPU Generator — finite SOURCE increment

This package adds genuine binary64 HIA affine and uniform initialization to the immutable F32 Linear parent `297d0433dd21be05cdb374dd7c802938ab8bd50b`. All new production paths are isolated. Parent Runtime, Module, optimizer, HIA and qualification records remain unchanged.

## Implemented scope

Native public15 selects the original binary64 matmul arithmetic and the new kind63291 vector-leaf bias node. Forward keeps the original mul64/add64 order. Backward distinguishes captured edges from the leaf's current requires_grad. The mandatory pending comparisons include input, weight and bias disabled after forward, bias enabled only after forward, aliases, noncontiguous layouts, empty dimensions, retained gradients and Saved-Version failures.

The original same-Owner CPU Generator supplies two 32-bit draws for each 53-bit F64 uniform value and the original native FMA64. Empty uniform consumes no random draws but still bumps shared Version; equal bounds on a nonempty tensor still consume draws. This is a typed native implementation, with no F32 staging or Python tensor arithmetic.

The finite F64 AD domain is the original admissible matmul/unary suffix plus the new vector-leaf bias node. General F64 DAGs, chained Linear, F16/BF16 and typed optimizer state remain separate work. The 11 inherited optimizer modules remain in their original F32 domain. Node63291 has its own 16,777,216-element/work bound; the original binary-node validator's 256 bound is unchanged.

## Complete production and limits

The complete production roster has 149 new paths: 93 HIA-source files, 15 low-level native files, 39 public/test files, one source lock and one workflow. The source lock binds 250 physical files. The aggregate runtime is 12,949,240 bytes, SHA256 `57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35`.

There are 3,940 core functions, 3,968 definitions including support, 3,951 exports, 64 objects, 43,937 calls and 32,758 external calls. Six unit texts change and 58 remain byte-for-byte equal to the parent. The qualification-only probe has 32,765 external calls. The strict external-call bound remains less than 32,768; source/object, packing, SSA, stack and image limits remain unchanged. Actual object layout, ELF, stack and resource qualification are pending.

The complete plan is stored as four physical parts. Its whole identity is a logical reconstruction and must not be sent to a Git GET or referenced as a tree blob. The aggregate source uses 18 bounded physical parts. Every tree entry in the production roster is a real frozen blob.

## Bounded replay and complete HIA result

`final-source-replayer.js` exports `createLinearF64FinalReplayer(fullTextIdentity)`. Invoke `replay(fixedInput, "native", readBlobRawString, captureOriginal)` and then the separate `"public"` phase. The fixed input is `final-source-replay-input.json`. The reader receives a SHA string and must use the complete pin allowlist in that input. The capture callback receives the entire original result text before equality. The final independent SOURCE replays passed 59 and 76 checks respectively, reading 19 and 28 complete bodies.

The complete HIA producer return is 20,384,443 bytes, SHA256 `1524318f278a82fc1673da09ae8237f17ede87f107de18de9b5a3a1f61479eb0`. Use `image/complete-original-return.recipe.json`: reconstruct its base metadata from the six physical parts, apply the eight exact metadata edits, then use the pinned restorer with the complete original/current 64 unit sources. Preserve object order and serialize with `JSON.stringify(value, null, 2) + "\n"`. The emitter's complete candidates/placements/typed rewrites are in `image/complete-emitter-arguments.json`; the original plan and definition order are pinned. Complete source inverses and the SSA result/failure histories are present as bounded original pieces. No logical aggregate GET is needed.

A prior caller encoded that same HIA value compactly and compared it with the pretty expected text. The complete unit/metadata comparison found zero differences; pretty reencoding matched the original identity. The subsequent optional compact-report copy was interrupted by runtime replacement. Its 28-piece completion boundary is UNKNOWN, no final manifest was observed, and no old CREATE was retried. This history is preserved explicitly; it is not a native failure, nor a claim that the optional compact copy was fully persisted.

## Actual gates remain pending

The new three-step workflow runs isolated CPython3.12 SOURCE checks and always uploads the full output. It has no native job. In this handoff no CPython, native image or Torch process has run, and no prior image qualification is transferred.

After complete new SOURCE admission, the disabled low-level entry is `tools/current_runtime/main3908_linear_f64_native_v1/native_gate.py`. Its exact interface requires `--contract-sha256`, `--source`, `--compiler`, `--session-linker`, `--runtime-linker`, `--runtime-tool-report`, `--reference-python` and `--output`. It requires its own 130 cold processes, two probe preparations, 110 state-copy cases, 17 original owned-entry cases, 82 exact fixed-reference comparisons and original ELF/stack/resource predicates.

Public installation then uses `tools/public_tensor_linear_f64_main3908_v1/install.py` with its exact independent image admission. The public run entry is `tests/public_tensor_linear_f64_main3908_v1/run.py`, requiring `--contract-sha256`, `--installation`, `--build`, `--dtype-runtime`, `--repository`, `--reference-python` and `--output`. It retains all 27 Module and 17 F32 cases and appends 26 F64 cases, for 70 per side and 140 exact native/reference comparisons. All raw wire, complete snapshots, Generator state, signed zeros, strict stderr and Owner/lifecycle checks remain required.

Root alone publishes refs and controls future activation. This package does not turn any qualification flag on.
