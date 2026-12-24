# Local lazy parsing candidate for the fixed readonly classifier

This package is an independent SOURCE library candidate. It does not replace the production source model, the joint verifier, the original SOURCE input, or a workflow.

## Exact change

The complete original `classifier_case` function is retained with three literal edits: four regular-expression match sites call an invocation-local cache; JSON decoding calls a local helper; the two local helpers and their dictionaries are initialized at the original instruction-loop entry.

Parsing happens only when the original interpreter reaches that instruction. Operand lookup still precedes JSON decoding. The original 20,000,000 instruction bound, each instruction visit, every branch, every Owner byte read, all helper calls and final ownership/result predicates remain. No packet, Owner, environment, argument or execution result is cached.

Only parsed JSON dictionaries whose values are immutable primitive values are reused. Nested dictionaries/lists and other decoded values keep the original fresh-decode behavior. The cache exists for one classifier invocation. All other 17 top-level functions and all bytes outside this complete function are identical to the fixed original module.

The copied candidate deliberately retains the old module's CLI constants. It is a verification library, **not an alternate CLI claiming the original module identity**.

## Executable comparison

`compare_classifier.py` loads the original and candidate complete modules as distinct libraries. It executes all 138 ancestor fixtures, all 254 current fixtures and the eight exact original Owner mutations. Each full result or refusal—including instruction count, visited blocks, helper-call counts and first refusal position—is compared.

Fourteen separately labelled synthetic parser boundaries cover unreachable invalid instructions, invalid JSON reached or bypassed, operand refusal before JSON parsing, exact original error types/messages, mutable JSON decoding on each of three visits, and a second invocation with a fresh local cache. They are SOURCE tests, not native fixtures.

The observers call the original regex/JSON functions through module-local proxies and restore them in `finally`. Failed JSON attempts are counted before the actual decoder call. Every retained candidate JSON value is compared recursively with its snapshot after the full invocation. No native process or Torch call is made.

The observation file stores every complete regex pattern/source line and JSON text once in an ordered catalog. Every original and candidate case retains its complete ordered ID/count tables and all other fields. The run checks a full encode/decode roundtrip; the stopped reader expands and checks the same complete observations. Compact JSON avoids copying source strings hundreds of times and preserves the original 32MiB write/read limit. A deliberately oversized synthetic storage fixture (all source lines, all four regex patterns, both versions, all 400 cases and the step-limit count on every entry) occupies 11,382,868 bytes; it is not an interpreter result.

All eleven fixed inputs are completely read and all six Python files compiled before execution. The five output files are retained in full. The separate stopped reader reads the exact output roster, full results, original mutation identities, all parser tables, all fourteen boundary outcomes and the complete original input custody. It does not rerun the interpreter. The run mode does not claim that this separate read mode has already executed.

From the exact repository root, with the supplied files at their declared paths:

```text
/usr/bin/python3.12 -I -S -B continuation/joint_classifier_lazy_parse_v1/compare_classifier.py run --repository ROOT --input ROOT/continuation/joint_classifier_lazy_parse_v1/input.json --input-sha256 eaa68a7c9a9008b6208e5822f8166ba8eceaf8f34ea98d164aba0a82e98acc59 --output FRESH_EXTERNAL_DIRECTORY
/usr/bin/python3.12 -I -S -B continuation/joint_classifier_lazy_parse_v1/compare_classifier.py read --repository ROOT --input ROOT/continuation/joint_classifier_lazy_parse_v1/input.json --input-sha256 eaa68a7c9a9008b6208e5822f8166ba8eceaf8f34ea98d164aba0a82e98acc59 --output SAME_EXTERNAL_DIRECTORY
```

The caller must supply an existing canonical external parent directory. No CI workflow is added by this package.

## Verification and limits

The hosted review replays complete whole-file identities, all three forward/inverse edits and the unchanged 17 functions. Its 81 construction checks read 12 complete files (470,073 bytes). It has not run CPython, the 400 model controls or the fourteen synthetic boundaries.

The separate aggregate-parse reuse experiment previously produced no measured speedup. This package makes no timing claim. The current full-verifier cProfile run is captured by the root coordinator; actual profiling and the real comparison must guide any later integration.

This library comparison alone grants no complete joint-verifier equivalence, HIA/Torch execution, numerical qualification or successful truth79 run. Any later integration must bind the new verification-library identity explicitly while retaining original producer and source-image identities and all physical reads.
