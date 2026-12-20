# NG3951 conditional owner memory proof capsule

This additive package preserves the complete inputs, source changes, invalidated reports, control-harness failure, and actual executions of the owner address projection, buffer separation, and slot metadata range proofs. A fresh Primary execution passed all five stages. An independent restoration then recovered all 111 core originals and ran the same five stages again. Every resulting proof file is byte-identical to the sealed Primary result and to its complete hash recorded from H.

The result remains a **conditional partition of writes and a conditional slot range lemma**. It does not establish the global descriptor-kind invariant, capacity stability across arbitrary calls, valid allocation extents for all slots, source33 admission, the original35 qualification, a new default runtime, or completion of the PyTorch rewrite. No native runtime or Torch reference collection is executed by this package.

## Reproduce from a checkout

Use an ordinary CPython with its standard library. The output directory must not already exist and must be outside this package. The proof programs retain their original 300-second limit for each of the five stages. The wrapper adds no separate total wall timeout.

```sh
python3 -I -S -B tools/current_runtime/successor_admission/owner_memory_projection_ng3951_v1/recover.py --output /tmp/heptatorch-owner-memory-independent
```

The command decodes and checks the full compressed transports; checks the complete raw tar streams, including padding and CRC64; restores every logical file; checks original bytes and file modes; and records new physical identities. It verifies the observed H terminals and small reports, the sealed Primary execution and complete streams, the original source closure, and the retained invalidations. It then executes the original five proof stages in a new source directory and compares all five complete output files directly with the sealed originals. The historical independent-review capsule is also restored when present.

The command's final `report.json` must have status `PASS_COMPLETE_ORIGINAL_RESTORATION_AND_FRESH_FIVE_STAGE_REPLAY`. Its restored files have new device, inode, and timestamp identities. These are recorded as restoration identities, not substituted for the original execution identities.

The linked proof is 36,578,314 bytes, SHA-256 `5665a784033216f92067c088f7628504324b46f4ded2d0266e7b098fa13c1a12`. All 31 compiled HIA units and their manifest are included and matched against the recorded H bootstrap population. The complete bootstrap contained 146 files; this package contains the entire 70-file closure required for these owner proofs, including its source bundle and recovery metadata. It does not claim to republish every input of the separate constructor qualification.

## Actual proof sequence and exact outputs

| Stage | Original program | Output bytes | SHA-256 |
| --- | --- | ---: | --- |
| Address projection | `project_write_addresses_v2.py` | 5,960,595 | `0a65756ffffcfe3f105e99a1252c677bdf185a97294f294d430b58d72dd1bc79` |
| Projection controls | `check_projection_soundness_v2.py` | 3,399 | `b0fc02d1d3899b4f4035fa8a7ea52f1b63556d021f0682da24129f341a2ded57` |
| Buffer separation | `prove_buffer_separation_v3.py` | 1,980,162 | `d9bf3c45d90c2bb8d842d37cc042d3f466f0dc90f207c6ff724277aeff969275` |
| Buffer controls | `check_buffer_soundness_v2.py` | 57,239 | `5438189450e623edb5ddc3f361b6e3debb2d160b7a8bb730f3ddefdc22cfb65d` |
| Slot metadata ranges | `prove_slot_metadata_ranges_v2.py` | 56,051 | `6397187fe07ed7ef4a273c0f366332d289ea084966a77e62c64e68ee7fa63c1f` |

The projection-control program writes relative to its own source parent. `replay.py` therefore copies all ten current and retained proof modules into a fresh source directory before execution. The buffer controls receive the retained original buffer-v1 report and the complete independent-review report. Their arguments and assertions are unchanged.

The first Primary replay had five actual successful child terminals, both streams at EOF, no stderr, and no input or executed-source identity changes. Its outer execution took 34.526 seconds. The independent portable recovery took 34.316 seconds internally, with a 34.568-second successful outer terminal. The latter restored 111 core files totaling 74,418,029 bytes before rerunning the five proofs. Full requests, executed sources, stdout, stderr, terminals, physical ledgers, and result reports are archived.

## What the partition establishes

The complete linked source contains 3,775 function definitions. The buffer analysis covers 3,771 reachable functions, 41,625 static call sites, and 72,701 propagation edges, reaching an exhausted deterministic worklist after 38,211 steps. The new sorted worklist preserves the entire old v2 report under an exact schema-only inverse; even the fixed-point step count remains equal.

The original address projection has 3,216 write sites. Of these, 3,212 belong to the whole-step scope and four are outside it. Under the stated ownership premises, 806 whole-step sites definitely target buffers other than the current tensor owner, and 2,406 remain possible writes to that owner. Unknown addresses remain possible aliases. The 806 sites are not evidence that a buffer is disjoint from every owner family; in particular, generator trial ownership has its own scope.

The buffer premises are explicit: request, response, prior-owner, and entropy buffers are disjoint under the HIA ownership contract; successful allocation yields fresh storage; all four failed-allocation paths exclude the failed result from writable use; and a buffer primitive remains inside its designated live buffer or traps. This package does not replace these premises with a global memory induction theorem.

The failure-path proof retains every actual allocation site and the unique `make_trial` call-site census. It preserves the full path instructions, the allocation-failure status, the guard directions, and the release or return behavior. Its observed status is `PASS_ALL_FOUR_FAILED_ALLOCATIONS_EXCLUDED_FROM_WRITABLE_USE` within that source model.

## Slot range premise and limit

The slot proof covers every return path of the actual lookup: one nonzero path and eight zero paths. The complete four-function pure closure and all wrapped intermediate expressions are retained. Its conditional interval is:

| Quantity | Bound or premise |
| --- | --- |
| Capacity `S` | `4 <= S <= 65536` |
| Capacity word | Relative byte interval `[16, 24)` |
| Selected field offset | `[0, 56]` |
| Write width | 8 bytes |
| Slot base | At least 128 and at most `512*S + 64` |
| Metadata write end | At most `512*S + 128` |
| Data base | `552*S + 144` |
| Minimum separation | `40*S + 16`, hence at least 176 bytes |
| Absolute owner base used by the layout | 139264 |

The proof requires the same live owner, a stable capacity word, a nonzero successful lookup, and valid owned extents. Its no-wrap arithmetic result is conditional on these bounds. A successful lookup preserves the capacity word; the zero-result case can overlap it. The report explicitly leaves `capacity_stability_across_arbitrary_calls_proved`, `all_allocator_slots_or_extents_validated`, `descriptor_kind_invariant_proved`, and `source33_admitted` false.

## Controls and retained failures

All 17 actual source counterexamples are retained and rejected: three address-folding cases, six mutated allocation/failure-path bodies, and eight slot source mutations. A separate duplicate-caller population mutation is also rejected, for 18 controls total. The buffer controls preserve all 15 actual writer-call repairs and the removal of one actual read-only-source false positive.

The three address controls cover NaN self-comparison, wrapping u8 arithmetic, and a signed i8 wrap followed by a u64 cast. The buffer body mutations cover incorrect allocation status, reversed guards, borrowed failed buffers, and releasing the wrong buffer. The slot controls cover missing bounds, widened populations, reversed guards, excessive row stride, changed capacity words, header overlap, unmodeled narrow arithmetic, and a supposedly read-only helper that writes.

Two old proof versions remain explicitly invalidated. Projection v1 could incorrectly fold floating comparisons and narrowed/signed arithmetic and thereby remove reachable paths. Buffer v1 assumed that every writer helper targeted argument zero, which missed later or multiple mutable arguments. Their complete source, original reports, and `INVALIDATED.json` records are preserved.

The first buffer-control harness also failed with exit code 1 because it assumed that correcting the old classifier could only add writer destinations. The old classifier had incorrectly treated `cg_initialize`'s read-only source as a writer destination. The original failed harness source and its failure record are retained. This harness failure did not invalidate the actual repaired buffer proof.

## H observations and custody

The preserved H constructor job `1a292da620f-774e-c0a5` and owner job `1a292dee9b8-774e-c0b9` both have authoritative success, exit 0, complete durable streams, and terminal publication confirmation. The owner pipeline executed six stages because it ran the buffer proof independently twice. Its two complete buffer outputs were identical. The preserved request contains the actual pipeline source, interpreter, per-stage limits, and requested reference hashes.

The seven H small files were observed completely, with original versions, lengths, hashes, and EOF records. The observations were explicitly non-atomic. The large H proof reports were **not physically downloaded by this publication work**. Their complete byte hashes were instead reproduced by both actual Primary runs. The package records that distinction in its executable verifier and reports. An additional H archive job without a collected authoritative terminal supplies no qualification here.

## Capsule inventory

| Archive | Logical files | Logical bytes | Compressed bytes | Role |
| --- | ---: | ---: | ---: | --- |
| `root-inputs` | 70 | 66,192,052 | 4,076,764 | Full proof input closure, current/retained sources, failures, H observations |
| `primary-replay` | 36 | 8,222,679 | 311,404 | First actual five-stage replay and complete child records |
| `primary-controller` | 5 | 3,298 | 2,308 | Complete first outer controller |
| `independent-review` | 64 | 8,523,314 | 342,584 | Fresh portable execution, all new control records, and coverage ledger |

The final archive preserves 62 unique newly generated evidence files plus its executed sealing source and selection ledger. Its 111 restored core originals and three compressed transport copies are already represented byte-for-byte in the first three archives; the selection ledger accounts for every such materialization and its new physical identity. No new execution record is omitted on the basis that it is reproducible.

`package.json` pins the three core transport indexes and all five core tools. Each archive has a complete original manifest, full sealing readback, and canonical base64 parts with independent encoded and decoded hashes. The top-level publication manifest covers every shipped file. `seal_review.py` preserves the correspondence between the actual independent execution and its publication copies. All file modes and raw tar bytes are verified during restoration; no extracted file receives the original physical execution identity.
