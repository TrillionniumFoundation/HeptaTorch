# Independent strict JSON equality candidate

This is an isolated experiment. It is **not integrated into a cold reader, pair reader, source consumer or profile**. The actual finite controls passed, but the candidate was slower on both saved real JSON datasets. Preserve the result; do not infer an improvement for a full binding run.

## Exact reference and API

The API is same(left, right) in equality.py. Its fallback original_same preserves the complete return statement and AST of the fixed custody.py::same from commit 825138751bd0462e685ab5b07a1675133a634920.

- Original file: 10,024 bytes, SHA256 de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45.
- Both operands are serialized with sort_keys=True, compact comma/colon separators, and allow_nan=False, in the original left-then-right order.
- The rest of the original custody reader, all file reads and physical checks, and all original predicates are unchanged outside this experiment.

The optimized domain contains exact built-in dictionaries with string keys, lists, strings without surrogate code points, booleans, null, finite floats, and integers of at most 256 bits, with container depth below 64. Unsupported values and deeper structures are delegated to the original function. These limits select an optimization route; they do not reject an input accepted by the original reference.

The candidate examines every eligible node of both operands before returning false. Finding an unsupported value at any point delegates the complete original operands to the original function. This preserves original errors even when an earlier field already differs.

## Equivalence reasoning and boundaries

For the optimized domain, equality uses strict scalar types. It distinguishes bool from int, int from float, and negative float zero from positive float zero. Finite equal nonzero binary64 values have the same round-trip JSON representation. Lists retain order. Dictionaries compare the complete string key set and every associated value.

String handling has a necessary exception: default ASCII JSON encoding maps a supplementary-plane character and its explicit UTF-16 surrogate pair to the same escape sequence. Ordinary Python string equality would distinguish them. Any surrogate in a key or value therefore delegates to the original serializer. Tuple/list equivalence, non-string key coercion and sorting errors, subclasses, cycles, NaN/Infinity, unsupported objects, and large integer conversion limits also use the original function.

This is a normal-result proof for fixed standard-library JSON behavior and non-concurrently-mutated ordinary values. It does not claim equivalence for arbitrary memory exhaustion, arbitrary ambient recursion exhaustion, asynchronous interruption, monkeypatched standard-library functions, or concurrently mutated containers. The depth-1100 and integer-digit-limit controls retain the actual original exceptions. No accepted input domain, native limit, or production qualification is changed.

## Actual finite controls

controls.py executed once in the cloud Python environment, tool chunk 0e31fa, exit 0, in 2.839 seconds. The exact interpreter version and input physical records are in controls-report.json.gz.

- 823 comparisons; 33 selected the original fallback.
- Zero mismatches in return value/type, exception class/message, or recorded subclass side effects.
- Cases include all pairs of 22 scalars, nested/reordered dictionaries, deterministic binary64 values, signed zero, tuple/list, mixed keys, surrogate strings/keys, late non-finite or unsupported values after earlier mismatches, cycles, depths 63/64/65/128/1100, and the actual integer conversion digit limit.
- Source and data inputs were completely hashed and physically read before and after, without changes.
- The process had a 1 GiB address-space limit. It did not import or execute a binding, HIA compiler, native image or Torch.

The complete 266,464-byte report is preserved losslessly as gzip; its original SHA256 is 11349726a5d402b4930349b0add454024300c1ee9d8e64d441f994f1aad0e5da.

## Actual timing observations

Each operand was independently parsed before timing. There were three alternating-order trials per dataset. Parsing and file reading were outside the measured comparison.

| Dataset | Original median | Candidate median | Observation |
| --- | ---: | ---: | --- |
| Actual saved 6178 report, 713,818 bytes | 13.657 ms | 17.728 ms | Candidate slower |
| Actual saved complete 6178 call table, 14,527,428 bytes | 206.680 ms | 244.627 ms | Candidate slower |
| Synthetic long ASCII source bodies, 5,406,994 bytes | 25.886 ms | 0.551 ms | Candidate faster on this synthetic structure |

The third row demonstrates a possible long-string benefit, not a measured benefit on the actual binding's large proof object. This experiment does not justify replacing K.same globally.

Independent reading of all 5,264 original 6178 profiler entries found five code objects for the exact cold custody.same: 1,147 calls, 12.511653 seconds cumulative. The direct bind caller made 34 of those calls with 10.711854 seconds cumulative. All JSON serialization was 50,313 calls and 24.588118 seconds cumulative; the latter cannot all be attributed to K.same. These are profiled observations, not a prediction of unprofiled execution time.

## Read-only object-lifetime review

inspect_saved_profile.py read the fixed source and original saved profiling table; it did not execute any consumer. Its actual report is preserved in source-review-report.json.gz.

In the original binding.py::bind:

- parent_raw has its last read in the completed three-file comparison at line 166.
- composition only supplies shared at line 170; the complete shared-file loop ends at 173.
- saved and child are both last used by the original complete comparison at line 180. Releasing these local references after that successful assertion in each phase would preserve the original order of both reads and both comparisons. Reading child after comparing saved would alter the original failure order and is not proposed.
- plan is last used at 189. The original input-file loop must finish through 156 before releasing original_inputs.
- ending is compared at 207 immediately before returning; releasing it then has little opportunity to lower the earlier peak.
- current, context, native, support, before, and required inverse objects are returned in full and cannot be discarded.

In the fixed source.py::verify:

- The complete raw report bytes are no longer used after the hash and parse through line 180.
- saved_plan is no longer used after the complete comparison at 207; expected is used through the partition process read at 212.
- final is no longer used after the complete equality at 220. It contains freshly read complete FE/source reports.
- supported and partition must remain through both complete partition comparisons at 230.
- factory is needed through the full old replay comparison at 237.
- The returned report, old_replay, replayed, receipts, and before must remain.

These are source-derived local-reference opportunities only. No release statements were inserted, no hooks/globals were removed, and no claim about actual freed RSS was measured.

## Source custody

The original binding/custody and final source/layers files are included verbatim as basis/. The complete original profiling data remain under the independently published a7ae8185034999a09e63e718ed25777ff44889a9 evidence; this package records their whole SHA and physical reads without duplicating the 14.5 MB input.

The actual controls and source-review execution observations are retained. All numerical, original33, original35, pair and full-runtime qualification flags remain false for this experiment.
