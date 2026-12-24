# Native F32/F64 normalization dtype conversion (R46)

This package reconstructs and qualifies the dtype argument for functional softmax, log_softmax and softmin. HIA performs conversion and differentiation; Python supplies the API and transport. It is an independent successor of the published source6 Saved-message package.

The fixed original conversion population passes **534/534** on private v12 and on a new image rebuilt by this public entry. The source6 baseline remains **234/534**, with its 300 failures preserved. All intermediate failures, the actual reference, raw frames and Owner evidence are retained.

## Scope and source identity

The executable is 16,158,720 bytes, SHA-256 `ab18f7441f785ad7aaf25c187c0fdbcdc724dc39ff892b219ab9d83af15d541f`. The source has 4,233 functions, 52 units, 70 source files and 22,303 ELF external-call relocations. Cold build runs 52 fresh compilers and one linker. The active client is the separately reconstructed 14-file client.

Seven existing whole functions change: unary, f64norm_forward_r46_v1, partial_command, backward_command, publicinspect_typed_body_v1, runtime_saved_failure_command_v1 and f64history_audit_v1. There are 38 new functions in three new units. All 4,195 old function owners and ABIs remain unchanged. The generator and public entry check complete source67/client14 inverses, unchanged remaining bodies, import/export derivation and all 14 compilation limits. The full source6 f64history_release_v1 body is unchanged. The failed v11 compile and v12 SSA-only correction are preserved.

Native command and graph kind 64162 implement the cast node; public grad_fn code 25 names ToCopyBackward0. The fixed population covers dense rank 0 through 4 F32/F64 normalization, tested dense permutation inputs, negation, clone, retained gradients and explicit seeds. Softmin preserves the reference order: negation in the input dtype, followed by conversion.

This is not a general Tensor.to/type/float/double API, arbitrary mixed-dtype DAG qualification or full cross-dtype copy_ contract. The original copy8 observations remain: only two same-dtype plain cases matched. Native workers use -I -B -S and reject Torch/NumPy imports.

## Actual qualifications

| Population | Private v12 | New public execution |
| --- | --- | --- |
| Original dtype conversion | 534/534 | 534/534 |
| Original training and checkpoint restart | 8/8 | 8/8 |
| Original F64 composition | 52/52 | 52/52 |
| Original F32 normalization | 494/494 | Preserved private same-image result |
| Original F64 normalization | 494/494 plus 228/228 | Preserved private same-image results |
| Original Saved24 | 18/24, exit 1 | Preserved private same-image result |

The first three public results are new executions. Training and composition execute the original native and Torch workers again. Public534 uses the complete byte-identical actual Torch reference, without reexecuting Torch. Its plan changes only the physical Owner-helper path, with a complete JSON inverse. The 534 inputs, worker, comparator, numerical/metadata predicates, Owner helpers, timeouts and complete fresh wire replay remain unchanged. The public comparison is byte identical to the private v12 comparison.

The frozen comparator requires exact finite value words, signed-zero words, metadata, gradient identities, versions, exceptions, warnings and retained-gradient effects. It treats two NaNs as equivalent exactly as originally specified; raw words remain preserved. Reference bindings are Python 3.12.16, Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, default AVX512 CPU path and one thread. Native observation uses pinned Python 3.14.4. CONTRACT.json and the raw reference contain the bindings and Torch build record.

### Saved24 remains 18/24

The six output_alias_mutation failures are the existing source6 failures at public out.as_strided entry. They are not new v12 regressions. All 24 original Owner audits and fresh replays pass, while the original comparison exits 1. The comparison is byte identical to the published source6 comparison. The six IDs are softmax_axis0_output_alias_mutation, softmax_axis1_output_alias_mutation, logsoftmax_axis0_output_alias_mutation, logsoftmax_axis1_output_alias_mutation, softmin_axis0_output_alias_mutation and softmin_axis1_output_alias_mutation.

The stopped geometry work was not resumed. Separate Saved scenarios inside the 534 conversion population use their own frozen API inputs and do not qualify the six original Saved24 cases.

## Public reconstruction and execution

The dependency is the complete published `tools/current_runtime/f64_normalization_saved_messages_r46_v1` package, commit 08d24386004824ef82ee2fc575f6206f11f26cce, scope tree f58d7e4f6cf529fc63019f73ebadc0c0f6b48500. Its INPUTS.json is 16,577 bytes, SHA-256 22961da4902c5a6ddc9ebaff60e7d3ff57121f40f3a7d1fa69b2f27a66c20358.

Follow the parent README to reconstruct its published source5/18c ancestors and produce a real source6 public reconstruction. An arbitrary private candidate is not accepted. Use isolated Python with assertions enabled on the original Linux platform and compiler/linker binaries matching CONTRACT.json. Every output directory must be new and outside all inputs.

With this directory as CAST_PACKAGE, the complete parent package as SAVED_PACKAGE, its public output as SAVED_SOURCE, and this package's final INPUTS.json digest as CAST_INPUTS_SHA:

```sh
python3 -I -B -S "$CAST_PACKAGE/reconstruct.py" --parent-package "$SAVED_PACKAGE" --parent "$SAVED_SOURCE" --output "$CAST_SOURCE" --inputs-sha256 "$CAST_INPUTS_SHA"

python3 -I -B -S "$CAST_PACKAGE/build.py" --source "$CAST_SOURCE" --compiler "$HEPTA_COMPILER" --linker "$HEPTA_LINKER" --output "$CAST_COLD" --inputs-sha256 "$CAST_INPUTS_SHA"

python3 -I -B -S "$CAST_PACKAGE/run534.py" --source "$CAST_SOURCE" --cold "$CAST_COLD" --output "$CAST_534" --inputs-sha256 "$CAST_INPUTS_SHA"

python3 -I -B -S "$CAST_PACKAGE/run_core.py" --source "$CAST_SOURCE" --cold "$CAST_COLD" --torch-python "$TORCH_PYTHON" --torch-source "$TORCH_SGD_SOURCE" --output "$CAST_CORE" --inputs-sha256 "$CAST_INPUTS_SHA" --core-inputs-sha256 1ede92dc9adfaca2acad7f4597d5545a0192ebed31e99c9566fed8fc29356be0
```

All four commands are expected to return 0. The active source and client are CAST_SOURCE/generated/candidate and CAST_SOURCE/generated/client14. The embedded inherited client inside the candidate is not the active client.

Reconstruction uses the original v12 generator byte for byte. It copies the complete verified public-parent source/client into a new base snapshot, retains the original pinned source6 proof as provenance, and rebinds only generator base/output/provenance paths. CONTRACT.json checks all before/after file maps and every changed/new function.

Recorded source/cold/534 execution used frozen SOURCE_INPUTS.json. Public8/52 additionally used CORE_INPUTS.json. All executable inputs remain byte identical in final INPUTS.json; documentation and evidence receipts were added afterward.

## Evidence restoration

All source versions, failed compiles, original baselines, failed/successful observations, raw wire frames, Owner data, public reconstructions, cold objects, complete images and authority logs are preserved in two content-addressed archives. Identical content is stored once per archive. No failed case or comparison is removed.

Bounded UTF-8 base64 parts transport the archives. EVIDENCE.json pins every part, decoded extent, complete archive and complete original member index. Each member retains original path, mode, complete bytes and nine physical fields. Restoration creates new inode identities and does not claim the original physical identity.

```sh
python3 -I -B -S "$CAST_PACKAGE/restore_evidence.py" --output "$CAST_EVIDENCE" --inputs-sha256 "$CAST_INPUTS_SHA"
```

The restore entry verifies every archive member, writes all original files into a fresh tree, then rereads all bytes and modes. The actual independent restoration receipt is reports/evidence-restore.REPORT.json. QUALIFICATION.json and AUTHORITIES.json distinguish private qualification, actual public execution, known failures and archival-tool failures.

This package does not close source33, original35, the six Saved24 alias cases, whole-contract registries or the full PyTorch rewrite. Default runtime and HOLD remain unchanged. Its qualification does not transfer to a later Hardsigmoid/LayerNorm union.
