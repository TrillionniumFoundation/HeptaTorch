# Bounded nested F64 views through command 111

This increment enables ordinary tracked F64 view parents in the existing `as_strided` command and preserves the old `reshape` refusal boundary. It addresses the six tracked nested-view failures in the frozen selection matrix. The complete HIA candidate, basis, two candidate builds, every original successful and failed run, controlled inputs, reference observations, and recovery indexes are preserved by this packet.

## Frozen candidate

| Artifact | Identity |
| --- | --- |
| Basis runtime | 11,948,811 bytes; `5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018` |
| Final runtime | 11,955,363 bytes; `6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7` |
| Final manifest | 8,358 bytes; `f381e12e8f2b9a7654b2a6a544da49cdb48cc570e29cf2f46a9735e0c07cd86e` |
| Native ELF | 13,881,344 bytes; `daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0` |
| Complete build receipt | 47,968 bytes; `c06d91402a474e1f6602616c67585c4396c87110a427141d877dd0c532afcf72` |

The original H root is `/var/tmp/HeptaTorch-numeric-f64-nested-view-v1`. Candidate files are under `candidate-v2`; the ELF and complete build products are under `cold-candidate-v2-v1/native`. The selection image profile is `profiles-v2/selection-new-v2.json`. It explicitly identifies this finite candidate and does not change the default image.

## HIA change

The complete runtime changes exactly three existing functions and adds one helper. Every other function body is byte-identical to the fused basis, including the generic F64 source predicate, reshape, ROOT's integral empty-gradient getter, the five unary bodies, all binary bodies/helpers, and retained-gradient layout support.

| Function | Purpose |
| --- | --- |
| `to_strided_view` | At command 111 only, admit a tracked kind-44 F64 parent after the existing complete view and ancestor validation. |
| `f64permview_relation_v1` | Extend the scalar-only nested relation to the existing bounded ordinary parent domain while retaining captured-root, generation, storage, geometry and address-coverage checks. |
| `f64permview_gradient_v1` | Preserve the old unique-address path and route overlapping parents to the new helper. |
| `f64nestedview_overlap_gradient_v1` | Form a fresh parent gradient by summing child seed contributions at a storage address and dividing by the number of logical parent positions sharing that address. |

For an address appearing in multiple logical parent positions, each position receives its share of the address gradient. The subsequent view scatter therefore preserves the total contribution to the underlying root. Counts are bounded by the existing 256-element domain. Empty geometries, repeated addresses, clone/view chains, retained gradients, repeated backward and released public handles are covered by the frozen cases.

The helper follows the storage-address accounting in the pinned upstream `as_strided_backward` reference. The complete upstream `FunctionsManual.cpp` at Torch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` is an archive member at `basis-95b3-inputs-v1/reference/upstream-functions-manual.cpp` (322,787 bytes; SHA256 `a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558`).

This is an ordinary bounded API increment. It does not claim an unrestricted view implementation, general IEEE word equivalence, or a new ownership proof.

## Actual validation

All original assertions and frozen case bytes remain unchanged.

| Population | Actual result on final daf02 |
| --- | --- |
| Original selection matrix | 114/114 cases and 29/29 native controls; 143 sessions, 3,875 frames |
| New independent nested-view matrix | 24/24; 24 sessions, 1,626 frames |
| Existing regression population | 226/226; 226 sessions, 5,458 frames |
| Integral empty-gradient queries | 26/26; 500 frames |
| Integral alias, large chunk and cleanup controls | 6/6; 119 frames |
| Original binary matrix | 32/32 and 12/12 native controls; 44 sessions, 1,240 frames |

The final population contains **469 actual native sessions and 12,818 complete frames**. Every native process closed with exit 0 and a clean EOF. The four controlling jobs reached authoritative exit 0, complete stdout/stderr EOF, zero stderr and confirmed terminal publication. The regression population is the unchanged unary7 + layout4 + mean41 + extra6 + release34 + focused20 + flatten46 + shape68 set.

The 24-case fixture covers transpose, positive offset, overlap, zero strides, three-view chains, overlapping outputs, multiplicity three, empty parent/output geometry, a scalar expanded view, the 256-element boundary, clone parents, public-handle release orders, retained gradients and two backward calls. Independent expected gradients use storage-address multiplicities. The fixture includes wide F64 values.

The selected installed Torch 2.15.0+cpu reference actually passed the same 24 cases. A separate comparison of the saved native and Torch observations checked **202 tensor observations, 20,008 tensor bytes and 1,644 value, metadata and alias comparisons**, with no differences. Both actual runs and the complete comparison are retained. The exact selected interpreter and declared Torch input files are copied with their complete bytes; their preserved copies do not inherit the producer physical identities. The whole installed Torch dependency distribution has not been inventoried or qualified.

The selection runner's control path accepts broad exceptions. Its 29 native control PASS entries are retained as reported; they are not, by themselves, a proof of exact Torch exception classes. ROOT performs a separate complete control comparison during live Python integration. The original binary population also retains the previously observed four complex-promotion differences from Torch; native 12/12 does not erase those differences.

## Preserved failures and corrections

The fused a4 basis failed all 24 new cases during nested-view construction with status 5. Those complete 24 sessions and 100 frames are retained.

The first nested candidate, source `82f750a4...` and image `7ebecb84...`, passed the new 24 and original selection matrix but scored **225/226** in the existing regressions. It broadened the shared source predicate and thereby accepted the original focused20 `unsupported-contiguous-view-parent` reshape case. The failure remains verbatim. The final candidate restores the shared predicate byte-for-byte and places the additional admission only at command 111; unchanged focused20 is now 20/20.

The first new test runner had a one-space lexical error before import or numerical execution. Both native and Torch SyntaxError attempts, the original runner, and the exact one-space inverse are retained.

The first independent manifest verifier omitted the newly recorded measured object pin of unchanged unit25. It failed at that explicit comparison. The corrected verifier derives every unchanged object pin from the complete pinned a4 build, compares all 28 unchanged object bytes, and reverses the complete manifest back to its original bytes. No HIA, ELF, test or acceptance flag was changed to resolve this verification-script error.

A tool-runtime reset discarded V8-only raw SDK cache. Two earlier empty transfer parts and their incorrect proposed manifest remain as real failed transfer artifacts. The 1,062,473-byte proposed raw cache was not successfully persisted and is not claimed recovered. All source, build, matrix and physical-input files on H remained intact. The earlier parsed 27-job observation file was already durable; 29 authoritative job states and complete streams were subsequently read again into `durable-reobservations-v1-batch-*.json`, explicitly marked as new observations. No old computation was rerun. The physical reconciliation and this limitation are included in the packet.

## Source and resource checks

The final candidate has 31 compilation units, 3,758 projected functions, 3,786 actual local definitions and 3,769 global exports. The independent verifier reconstructs the complete original runtime and every original unit, checks the complete manifest inverse, and validates the exact bytes of all 31 objects, 32 complete tool receipts, the link request, ELF and original toolchain. All 37 producer inputs remained physically unchanged.

There are **32,573 external calls against the unchanged 32,768 limit**. Unit03 has **8,177 instructions against 8,192**. The complete link request is 17,281,292 bytes. Maximum stack path is 361,920 bytes; required stack including the original 4,096-byte reserve is 366,016 bytes. All 14 original builder limits remain in force. There is one successful cold build for the final source; the first candidate has its own distinct build and evidence.

The declared-input recovery index maps 338 unique producer/test input paths to complete preserved bytes and modes. An independent peer review also reconstructs the three-body-plus-helper change in both directions and preserves its actual extraction/review evidence.

## Recovery and review

Run the public reader from this directory:

```sh
python3 -I -S -B restore.py --output /new/empty/nested-view-originals --report /new/nested-restore.json
python3 -I -S -B verify_source_products_v2.py --root /new/empty/nested-view-originals --report /new/nested-products.json
```

The output directory must not already exist. Every encoded part, compressed byte, tar member, complete file hash and original mode is checked. Restored files are new physical objects. The source/product verifier executes neither the compiler nor the native image.

For a streaming comparison against existing originals, use `restore.py --verify-only --compare-root ORIGINAL_ROOT --report NEW_REPORT`. `--compressed` may select the complete preserved XZ instead of the public encoded parts; all part identities are still checked.

Complete raw reports remain inside the recovery archive. Small review copies and complete HIA deltas are exposed alongside the indexes. The materializers and requests are preserved as actually executed with their original absolute paths. The recovered complete candidate can be rebuilt using its unchanged builder and copied compiler/linker in a fresh output directory, with new physical identities recorded.

**Strict producer-pair, source33, original35, default-image promotion and full PyTorch rewrite qualification remain false.** The original failure history and prior qualification boundaries are not transferred to this new source.
