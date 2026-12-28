# Post-forward backward diagnostics for the frozen 28-case cluster

Both Python compatibility clients now translate the existing native failure only after a complete physical metadata query validates the relevant condition.

- Status 7 becomes the missing-gradient RuntimeError only when the validated output is a leaf with requires_grad false.
- F64 output seed shape and complex/real mismatch diagnostics use the existing non-rebasing physical metadata helper, including the low-rank partial-backward path.
- The original backward opcode, handles, seed and retain_graph arguments are preserved. Successful native execution is unchanged.

The two complete candidate modules are in candidate/; original/ preserves the exact whole-file preimages. APPLY.py accepts these two pinned preimages and checks both full function inverses and full output file hashes. A fresh output directory is required by its command-line entry.

## Actual bounded model

MODEL.py ran in 9.276337554008933 seconds with a 60-second limit and 2 GiB POSIX address-space limit. It imports the original dtype, metadata and NativeError definitions, executes both original and patched backward functions and the real rank-N metadata decoder, and supplies an explicit bounded wire transport. It does not run the HIA native executable.

Each client matched all 84 backward results from the 28 complete original cases: 240 error fields change to the fixed reference values, with the four successful calls unchanged. Each client also passed 88 unchanged-path controls, 24 requires-grad/leaf negatives, seven malformed/failed-query controls, and six rejected mutations. The matching client additionally passed nine partial-result controls.

The original reference and native records came from the earlier source41fa 3043-case run. They are not results from the current source11000d executable. Full case IDs, difference fields and exact original value hashes are in original/ORIGINAL_240_FIELDS.json. The selected original records remain in validation/r47-half-query-ssa-two16-full3043-root-review-v1 at parent commit 4f8b2ca04a37212d9801884f451ecc9598865beb.

actual/MODEL_COMPLETE.json.zlib.b64 contains all 430240 model bytes without loss. VERIFY.py decodes and hashes the complete model and applies both whole-module changes. Its actual readback passed in 11.637121600011596 seconds, with a 60-second limit and 512 MiB POSIX address-space limit. Run it from a checkout with:

```sh
python3 -B tools/current_runtime/postforward28_client_diagnostics_r47_v1/VERIFY.py
```

The first model attempt failed before any case execution because its harness expected a module-level bool alias. The corrected harness constructs the original DType from its wire code; the product patch and assertions did not change. The failed attempt and exact one-edit harness correction are preserved.

## Qualification and composition

Native qualification of these 28 cases remains pending. The independent source11000d cold build currently fails in its complex normalization unit. A new complex leaf helper contains an unreachable block prohibited by the fixed compiler; the minimal correction and the preserved cold failure are separate. This patch does not change HIA source, the compiler, native limits, the reference observations, or current global completion counters.

The graph-sync and forthcoming FP8 client changes must be composed through exact independent anchors and revalidated. APPLY.py intentionally rejects an already patched or otherwise different complete client. This component alone does not claim full PyTorch compatibility.
