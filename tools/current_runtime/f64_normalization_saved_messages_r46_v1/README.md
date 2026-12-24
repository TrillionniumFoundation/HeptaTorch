# Float64 normalization Saved-error messages (R46)

This is the small source successor of `tools/current_runtime/f64_normalization_r46_v1`. It supplies the names used by the original Saved version-error formatter for native Float64 Softmax and LogSoftmax nodes. Softmin uses the existing Softmax node.

**The complete Saved24 group remains a failure: 18 of 24 pass.** The six output-alias cases still fail and remain in the original comparison. The public Saved24 entry exits with status 1. Successful reproduction of that recorded result does not qualify all 24 cases.

## Exact change

Only the whole native function `runtime_saved_failure_command_v1` changes: node kind 20 maps to Saved message tag 276, and kind 21 maps to tag 277. The Python method `Tensor._saved_failure_message` adds the names `Softmax` and `LogSoftmax` for those tags. Every other one of the 4,194 native functions is byte-identical to the source5 parent. There is no new helper, owner move, import, export or ABI change. The other client code and the numerical kernels are unchanged.

The successor retains 4,195 functions, 49 units, 67 source files, 14 active client files, 21,866 ELF external-call relocations, and all original 14 compilation limits. The frozen executable is 16,007,168 bytes, SHA-256:

`0a6a923c3694b8473f34eb47973e4e3a91c62098f8ec42f1f375b068931486b3`

The full source and client inverses are checked against the source5 parent. The complete original generator, original whole function and method bodies, the private request, and both directions of the changes are in this package.

## Actual public execution

| Entry | Actual result | Scope |
| --- | --- | --- |
| reconstruct.py | Exit 0 | 67 source files and 14 client files reconstructed, complete parent inverse |
| build.py | Exit 0 | 49 fresh compilers and one linker; all 53 complete products match |
| run_saved24.py | Exit 1 | All original 24 cases executed; 18 pass, six output-alias failures remain |

The six output-mutation cases that differed only in their error message on source5 now match the original reference. The earlier 12/24 result and its full evidence are preserved. No previously passing Saved24 case regresses. Both the private and the new public source6 runs produce the same original comparison, byte for byte.

All 24 native sessions perform the original Owner audit, descriptor-page cleanup check and complete fresh wire replay. The frozen actual Torch reference is copied byte for byte and is not reexecuted by this entry. Its CPU profile is the original default AVX512 profile and one thread; the entry rejects an ATEN_CPU_CAPABILITY override. No case, exception predicate, numerical comparison, tolerance, timeout, or original comparison exit rule is relaxed.

The package preserves the original 4,413-byte controller, the root's reversible 5,418-byte source6 binding, and the public binding. The public plan changes only the Owner module's physical path. The original worker, comparator and Owner helper modules are copied unchanged.

## Reproduction

Use an isolated Python interpreter with assertions enabled (`-I -B -S`) on the original Linux execution platform. Provide compiler and linker binaries matching CONTRACT.json. Each output directory must be new and outside all inputs.

First reconstruct the public source5 parent using its own package entry:

`tools/current_runtime/f64_normalization_r46_v1/reconstruct.py`

That package's fixed SOURCE_INPUTS.json is 31,274 bytes with SHA-256 `b90f1b03776ae65c452fbbd3935ca8e93ce005ae2740d3b429db60abc9800d31`. Follow its README for the published 18c dependency and source5 reconstruction. Do not pass a private candidate as the public parent. This successor checks the complete parent source maps, client maps, parent64 inverse and client14 inverse before executing the unmodified source6 generator.

With this package as SAVED_PACKAGE, the public source5 output as F64_PARENT, and the digest of this package's final INPUTS.json as SAVED_INPUTS_SHA:

```sh
python3 -I -B -S "$SAVED_PACKAGE/reconstruct.py" \
  --parent "$F64_PARENT" --output "$SAVED_SOURCE" \
  --inputs-sha256 "$SAVED_INPUTS_SHA"

python3 -I -B -S "$SAVED_PACKAGE/build.py" \
  --source "$SAVED_SOURCE/generated/candidate" \
  --client14 "$SAVED_SOURCE/generated/client14" \
  --compiler "$HEPTA_COMPILER" --linker "$HEPTA_LINKER" \
  --output "$SAVED_COLD" --inputs-sha256 "$SAVED_INPUTS_SHA"

python3 -I -B -S "$SAVED_PACKAGE/run_saved24.py" \
  --source "$SAVED_SOURCE" --native "$SAVED_COLD/native/heptatorch" \
  --output "$SAVED_RESULT" --inputs-sha256 "$SAVED_INPUTS_SHA"
```

The last command is expected to return **1**, with `FAIL_FIXED24_COMPARISON`, passed 18, cases 24. PUBLIC_REPORT.json separately records `REPRODUCED_KNOWN_FIXED24_FAILURE`. The active client is `generated/client14`; the inherited embedded client inside the candidate is not the source6 active client.

The recorded public executions used SOURCE_INPUTS.json (`678b9b201806fe21e859a1ab336bc0be2933dd8b1e83f630acf817f303de36d0`). All of those executable inputs are unchanged in the final package. INPUTS.json also covers the added documentation, authority receipts and complete evidence archive.

## Preserved evidence and limits

QUALIFICATION.json and AUTHORITIES.json give the exact source, cold-build and Saved24 receipts. EVIDENCE.json indexes every file in the public source, public cold build, public Saved24 run, original private source6 Saved24 run, source5 12/24 run, and frozen reference run. The base64 archive parts contain their complete bytes. Restore them in a fresh directory with:

```sh
python3 -I -B -S "$SAVED_PACKAGE/restore_evidence.py" \
  --inputs-sha256 "$SAVED_INPUTS_SHA" --output "$SAVED_EVIDENCE"
```

The archive records the nine original physical fields as provenance. Restoring a file recreates its bytes and mode, not its original inode identity. Raw reports retain their original absolute paths and failure statuses.

This package qualifies the stated source reconstruction, cold build and exact 18/24 Saved24 result. It does not transfer the source5 722-case or other regression results to this image. Source33 and the complete original35 suite are separate and are not closed by this change. The six output-alias failures remain unresolved. Full PyTorch rewrite completion is false.
