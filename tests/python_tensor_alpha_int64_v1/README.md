# Bounded Tensor alpha and default int64 arithmetic

This increment adds keyword-only `alpha` to `Tensor.add`, `Tensor.sub`, `heptatorch.add`, and `heptatorch.sub` in the explicitly bounded domains below. It also connects ordinary int64 addition, subtraction, and multiplication to the existing typed native command. The latter fixes the default operators, named methods, and top-level functions together.

Only `_tensor.py` and `_functional_binary.py` change. The complete eleven-module parent is the neg-enabled client whose `_tensor.py` SHA256 is `83fedb2da73689a889ec9c7628ddf22a081a1106337cd2c4177389eb8548c970`. The resulting Tensor file has SHA256 `8cefcdd0b264da70aa0dccbaaba041271fa2a4ec813342bb0e78fea584c5c3de`; the resulting functional file has SHA256 `d901ea57871841fb4ab36a699c7a89e363e1b29bf54af42b4a80885ebf9fe598`.

## Public contract

| Entry or operand domain | Supported behavior |
| --- | --- |
| Omitted `alpha`, or exact Python integer `alpha=1` | Delegates directly to the existing add/subtract route. |
| Matching F32 or F64 tensors, or a non-Boolean real scalar; rank 0–4 | Nondefault alpha is limited to `+1` and `-1`. The appropriate existing native add/subtract operation supplies values, broadcasting, layout, and autograd. |
| Matching int64 tensors, or a non-Boolean signed-int64 integral scalar; rank 0–4 | Default add/subtract/multiply use the already implemented typed command 103. Reflected scalar operand order is preserved. |
| The same int64 domain with explicit alpha | Alpha must be a non-Boolean integral value in `[-2**63, 2**63-1]`. Existing native integer multiplication followed by add/subtract implements exact arithmetic modulo `2**64`; both temporary handles are released in nested `finally` blocks. |

The native shape, storage, element-count, and resource admission rules remain in force. This client increment does not enlarge those rules or implement a new HIA arithmetic kernel. It does not expose general floating alpha, complex alpha, mixed-dtype integer promotion, integer division, rank-N integer arithmetic, `out`, `rounding_mode`, or in-place alpha methods. Unsupported nondefault domains raise explicit errors. Boolean alpha and floating alpha on integral inputs have separate argument checks. Released handles and cross-session operands retain the existing public handle checks.

The Tensor AST changes are exactly `_binary`, `add`, and `sub`. The functional AST changes are `add` and `sub`, plus `_alpha_binary`. The other nine modules and the complete `neg`, `__neg__`, `mul`, `div`, and `matmul` method bodies are unchanged. `source/materialize.py` reconstructs every module from the parent and whole-function delta, then proves both entire changed files reverse exactly to the parent.

## Actual final execution and fixed reference

The final native execution used the complete frozen 617 image:

```
bytes: 14000128
SHA256: 617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf
runtime SHA256: 8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7
manifest SHA256: 084a3decae2969d1f05bb3e00b60c15382ced8ba6be237777a1e05f735987543
build.json SHA256: 48b36f1bac0a5bdd324c84e5391cd90dcf17aaab919f2acb119767f0c3e7581e
```

That image was produced by the separate neg-vector full cold build. This alpha package includes the complete build receipt and source/resource reports used to bind the tests; it does not embed the executable or claim a new alpha cold build.

| Frozen group | Actual result | Sessions | Frames |
| --- | --- | ---: | ---: |
| Original alpha group | 36/36 positive cases; 19/20 controls | 56 | 1799 |
| Default int64 routes | 18/18 positive cases; 8/8 controls | 27 | 657 |
| Zero/unit integer alpha and floating IEEE controls | 14/14 positive cases; 1/1 successor control | 15 | 454 |
| Total final execution | 68 positive cases and 28 boundary controls pass; one original incorrect error-status expectation remains failed | 98 | 2910 |

The original `integer_broadcast_failure` fixture expected native status 7. The existing `bshape` body returns status 2 for incompatible non-singleton dimensions. The frozen fixture, raw child exit 1, complete failure traceback, request and response bytes, and failed report remain intact. An independently added successor control explicitly expects status 2 and passes. The public reader reproduces both outcomes; it never relabels the original report as PASS.

One fixed PyTorch execution returned all 68 positive cases. It used the preserved Python interpreter SHA256 `56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574`, installed Torch `2.15.0+cpu`, and runtime Git version `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The authoritative job was `1a2977d6663-d253-2c11`: exit 0, complete stdout/stderr EOF, zero stderr, durable output, and confirmed terminal publication. The interpreter and loaded Torch modules have unchanged full before/after identities. The complete job responses and all 81 original reference files are retained.

The final comparison covers 126 output/gradient observations and 1590 checks, including shape, strides, dtype, offset, gradient flags, values, and repeated backward where selected by the frozen cases. All 68 positive cases match. Integer and finite floating words are exact in this population, zero and infinity signs are exact, and NaNs are compared by classification while both raw payloads remain recorded. This finite result does not assert universal IEEE, NaN-payload, subclass, or failure-prefix equivalence.

## Reproduce the public verification

From a checkout containing this namespace, run:

```sh
python3 -I -S -B tests/python_tensor_alpha_int64_v1/run.py \
  --output /tmp/heptatorch-alpha-int64-review
```

The output directory must not already exist. The entry performs four bounded, recorded Python processes:

1. Decode and verify every archive part and every complete original file, preserving file modes and recording new physical identities.
2. Rebuild all eleven client modules and prove the two whole-file inverses.
3. Re-execute all original Python case assertions against recorded requests and responses. The unchanged parser checks every response; every newly generated request must equal its recorded bytes. Native execution and Torch imports are blocked in this replay.
4. Compare the final 617 observations to the already captured Torch 68 reference. No new reference is sampled.

The entry verifies 13 historical/final groups, 489 sessions, and 12813 frames. The first ten groups preserve the complete 391-session/9903-frame history, including genuine implementation failures, the original observer correction, and the incorrect status-7 expectation. The final three groups add the 98-session 617 execution. Every original terminal, stdout, stderr, trace, input snapshot, fixture, binding module, and result remains recoverable.

`source/production.patch` and `production/` provide the reviewable production delta and final complete files. `source/profile.json` and `source/delta/` bind every before/after whole function. The restored `candidate-v5-profile.json`, three unchanged runners, and their executed source snapshots provide the actual native command and input contract for a future explicitly selected execution with the exact image. The default public entry is an offline record verifier, not a new native or Torch test run.

## Custody and qualification

The archive contains 4127 complete original files totaling 19,507,826 bytes. Its XZ bytes are pinned in `manifest.json`; the compressed index records each original path, complete SHA256, size, mode, and original physical identity. The archive was streamed while every input's complete bytes and physical identity remained unchanged. Restored files receive distinct physical identities and never inherit original physical custody.

The source materializer, raw native runs, actual fixed Torch capture, offline comparison, and complete wire replay are separate records. Their success does not promote the default image or HTOPT067, and does not close source33, original35, owner proofs, the full PyTorch contract, or the overall rewrite.
