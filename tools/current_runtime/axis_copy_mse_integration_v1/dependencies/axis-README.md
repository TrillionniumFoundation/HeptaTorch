# Bounded F64 axis reductions and automatic differentiation

This package implements the supported F64 `sum` and `mean` axis, tuple, and `keepdim` paths and their connection to the existing bounded differentiation graph. It contains the complete changed function bodies, their inverses, the original source and native build evidence, the unique fixed Torch reference, every retained implementation failure, and the complete final capture and necessary regression records.

The package is scoped by the frozen plans and native admission predicates. It does not qualify arbitrary tensor sizes, arbitrary graphs, every PyTorch behavior, or any unrelated source admission population. The original 14 compiler and resource limits remain unchanged.

## Public offline entry

From this directory, run:

```sh
python3 -I -S -B run.py --output /absolute/new-output-directory
```

The output directory must be new. The entry restores complete files from the content archive, independently re-materializes the final source, verifies the original source and native products, and executes the saved-record readers and comparers. It does not launch the native tensor executable, run a compiler, or import Torch. Each subprocess has its complete request, stdout, stderr, and terminal record.

For restoration without the reader sequence:

```sh
python3 -I -S -B restore.py --output /absolute/new-restoration-directory
```

Default restoration expands the current work tree and the checkpoint metadata. All logical historical and ancestor files are still reconstructed and hashed from their complete content atoms. To expand those historical files as well, pass `--all-history`. Restored files have new physical identities; recorded producer identities remain historical records.

## Final production identity

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Runtime source | 12,448,180 | `a94340b667d4c09cc58097b53f2dbf9fce6f0ef213e5d017b09cb5405dd52692` |
| Source manifest | 6,463 | `510fb1b59d361bca6dad9de36a827dc39eace7d00cb491cbd1ba9d5b1e71d143` |
| Native executable | 14,364,672 | `8e758c6168cea39c77b3234a12a6c8f5a9810f0e06ec74cb1aab61e92d80827a` |
| Native build record | 49,486 | `764f705166f308ec51e0dbf86cb2b0c2cd9639f336fd5c17c874cdd4b38ca1fd` |
| Candidate Tensor module | 50,246 | `314f8a07adf7643eec667681ae7705605efb41b27408f5abf4d1c359d9c3834e` |

The native executable has mode 0500. The source contains 3,838 functions: 26 complete existing functions changed and nine helpers were added relative to the fixed runtime basis. The final source has 32,717 external calls against the unchanged limit of 32,768. Unit 03 has 8,092 instructions and 145 signatures; unit 18 has 6,226 instructions and 255 signatures. The source check independently reconstructs the complete prior runtime, all 31 units, and the prior manifest.

The original final cold build executed all 32 tools and produced all 31 objects without object reuse. It completed in 48.297700032 seconds with exit 0, complete stdout and stderr EOF, and no stderr. All 37 declared physical inputs were unchanged. These are the recorded production facts, not claims that a public restoration has the same inode or other physical identity.

The independent final source/product reader completed in 8.084053749 seconds with exit 0 and complete double EOF. It verifies the 66 products, original object inspector results, 32 tool receipts, complete 17,793,796-byte link request, stack and link constraints, source dependencies, complete inverses, and the original limits. The preserved maximum stack path is 386,064 bytes and the required stack allocation is 390,160 bytes.

## Numerical and graph behavior

All F64 numerical loads and stores in the new reduction path use eight-byte lanes. A mean performs a sum followed by one division by the actual reduction count; it is not implemented as repeated means. Empty behavior is represented explicitly. The VJP constructs the real unsqueeze/expand descriptor and preserves the shared Storage, Version, offset, shape, and strides required by that view. Mean gradients use a real division result.

The graph path retains the existing bounded queue and checks actual parent dependencies. It does not treat slot numbers as a general topological order. Full Saved validation happens before ordinary gradient writes. The explicitly supported error prefix has its own tightly matched marker and request/reply contract; it does not widen the prior 142 or 57 error matchers.

The implementation records opcode-111 view provenance explicitly rather than guessing the producing operation from geometry. Successful nonempty scatter operations perform the corresponding real write and version transition. Empty and overlap-normalization cases follow their own operation paths. The existing Linear wrapper is kept from counting the same producer write twice.

First gradient adoption and in-place accumulation are separate decisions. A fresh descriptor sharing Storage can be eligible for first adoption while failing the Storage-private requirement for an in-place merge. The final leaf fix applies the existing gradient layout contract before assignment; when necessary it performs an actual eight-byte logical copy. Existing gradients, nonleaf copies, release ordering, and the established reference checks retain their original paths.

The complete implementation, including exact admission fields and failure boundaries, is in `delta` and the restored materialization request. This explanation does not replace those bounded predicates.

## Fixed 122-case population and policy correction

The original fixture contains 122 cases and 178 variants. There was one fixed Torch capture, with its full inputs, complete outputs, logs, and environment records preserved. No later implementation or policy revision recaptured that reference.

The final production capture returned all 178 variants and recorded 18,269 wire frames. Under the original policy it passes 121 of 122 cases. Under the explicitly versioned successor policy it passes 122 of 122 cases and 59,853 comparisons.

Case 093 is a policy correction, not implementation progress. The original fixture declares a `TypeError` for the tuple dimension input `(0, True)`. The unique actual Torch record accepts that same input. The successor policy corrects only that erroneous expectation and explicitly canonicalizes the Boolean tuple member as an integer axis. The original fixture, original comparer, original failed result, complete before/after policy bodies, inverse, and rationale remain present. Standalone Boolean dimensions retain their separate rejection contract.

| Saved production capture | Original policy | Successor policy | Wire frames |
| --- | --- | --- | ---: |
| Fixed baseline | 9/122 | Not assigned | 5,553 |
| v4 | 95/122 | Not assigned | 18,203 |
| v6 | 97/122 | 98/122 | 16,866 |
| v8 | 120/122 | 121/122 | 18,237 |
| v9 | 120/122 | 121/122 | 18,269 |
| v10r1 | 121/122 | 122/122 | 18,269 |

The six saved captures contain 732 sessions and 95,397 frames. The v7 source-only preparation has no invented native or cold result. The public entry binds each aggregate result to the fixture-ordered per-case observations, then binds those observations to all original request and response frames before invoking the numerical comparer.

## Necessary regression evidence

These populations use their existing fixtures, references, runners, and assertions. The explicit production identity changes and any required path mappings have complete inverses.

| Population | Cases / sessions | Wire frames | Final result |
| --- | ---: | ---: | --- |
| Existing bounded DAG | 64 | 8,363 | 64/64 |
| Existing scalar sum/mean | 65 | 5,030 | 65/65 |
| RNG successor population | 18 | 1,358 | 18/18 |
| Existing scalar-reduction/view population | 8 | 410 | 8/8 |
| Existing extra view population | 6 | 207 | 6/6 |
| Two existing Linear reduction cases | 2 | 164 | 2/2 |

The first three groups total 147 sessions and 14,751 frames. The three targeted groups total 16 sessions and 781 frames. Together they provide 163 sessions and 15,532 frames. The two Linear cases reuse the original fixed 46-case reference and compare 316 original fields with zero differences; they do not assign the other 44 cases a new qualification.

The RNG successor checks retain their zero-tolerance bit comparisons, complete 5,056-byte generator state records, and rejection behavior. They remain a separately named population. Historical missing RNG-18 originals were not reconstructed from a summary or silently assigned this successor's evidence.

Combining the six saved axis captures with these necessary regressions yields 895 sessions and 110,929 completely read wire frames. The public entry checks those decomposed counts rather than substituting one group's count for another's.

## Source, client, and custody

The complete old and new HIA bodies, all nine helpers, source materializer, original request, 31-unit inverse, original manifest inverse, and recorded final source report are public. The producer build and toolchain are included as complete file bytes in the archive; their hashes alone are not treated as sufficient evidence.

The frontend delta changes only `Tensor._reduce` relative to the recorded twelve-module parent. The complete old Tensor module, new Tensor module, patch, and AST/whole-file inverse are retained. Other client modules in that fixed capture are unchanged. Integration into a later main client must preserve later unrelated methods and record its own composition; this package does not silently replace those methods.

The content archive uses fixed-size atoms to deduplicate complete files. Every logical file has its full ordered byte reconstruction, mode, size, and SHA-256. Historical snapshots are separate logical members even when they share atoms. The reader checks all atoms, all logical reconstructions, archive EOF, and the full encoded and decoded transport hashes.

Complete physical input ledgers are retained as the original exact Python integers or their lossless decimal representation. A restored file receives a new physical ledger. Neither a hash match nor a new path is presented as retention of the old producer's physical identity.

Private remote-execution SDK records containing private transport details remain separately retained. The public archive contains the complete scientific inputs and outputs, nonsecret execution requests, terminal facts, stdout/stderr, and explicit references to the separately retained private records. The exclusion is not used to omit a failed numerical case or a native wire frame.

## Preserved failures and limits

The archive retains the initial source preparation and compiler failures, intermediate source/cold/capture records, the earlier layout and release failures, the original case-093 policy failure, and the targeted Linear preparer's nonexistent-interpreter failure before native dispatch. The corrected preparer is a new version with a whole-file inverse. The first packet-v2 restoration attempt encountered an older checkpoint metadata schema and stopped before completing restoration. Its full terminal, stderr, original script, corrected script, and exact patch are retained.

The package does not run or claim original35, source33, default-promotion, strict producer-pair, or full-qualification admission. It does not raise any resource limit, replace an original comparator's numerical policy, or count a policy correction as a native implementation success. Later source combinations and whole-function placement candidates are separate identities and require their own checks.


## Packet-v2 recovery boundary

The previous rootfs publication draft became unavailable after an environment reset. Its public entry had not executed and none of its archive parts had been created in Git. Its observed status and immutable draft README are retained explicitly; missing draft files are not represented as recovered originals. This new packet was built from the complete persistent scientific checkpoints under new physical identities.

The new corpus contains 18,892 complete logical files (1,672,012,405 bytes), deduplicated into 8,240 full-content atoms. The selected work tree has 9,080 files (757,642,066 bytes). The 47,402,448-byte XZ transport is split into 322 pinned base64 parts. Default restoration also writes recovery records and checkpoint metadata and requires approximately 1.3 GB of free storage. Historical snapshots can be expanded with `--all-history`. All historical modes are validated as metadata; physical mode checks apply to actually expanded files.

`evidence/input-closure-v2.json` binds all declared project inputs to complete archive members. The interpreter executable and two pinned Torch installation files remain explicitly declared external reference-environment dependencies; the public entry does not need or execute them. Their original before/after hashes are retained with the unique reference records.

The first packet-v2 public entry stopped at the original old8 reader because its original result includes the old inode and timestamps of four trace files. Complete-byte restoration necessarily changed these physical identities. The retained successor reader maps only these exact metadata slots after verifying the new actual stat and unchanged bytes, mode, and link count; all tensor observations and wire assertions remain exact. The original failed entry, original reader, explicit adapter, and complete inverse remain public.
