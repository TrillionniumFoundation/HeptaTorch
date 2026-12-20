# Incoming-gradient release frames on fixed NG3951

This source-only increment checks the complete `so_storage_release`, `so_version_release` and `so_slot_drop` bodies and composes their actual effects with `incoming_adopt_gradient`'s retain-before-release order. It reuses the published complete extent-release transition, caller, slot-frame and integer-range proofs. It does not replace the four release loops with sampled executions or enlarge the original 4096-step / 128-depth guard budgets.

The final full execution passed in 169.35087875299905 seconds, with 153 complete source inputs physically unchanged before and after. Its supervising process returned 0 with no stderr. All 20 complete, well-typed source mutations were rejected by source equations after all 31 units were linked. No fixed source hash was used as the rejection reason. The earlier proof-only execution is retained separately: it had 152 inputs and predates the final explicit normal-result composition and control module.

## Exact source identity

This packet applies only to projected source `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` (11,882,484 bytes) and aggregate `7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235` (13,023,463 bytes). The 3,747 projected bodies are compared in full with their actual compiled definitions. The 31-unit linked population has its original unit-local name resolution, including private owners/RNG helpers. No HIA source or native image is changed or executed here. Later numerical candidates require their own source admission.

The original release caller package is immutable commit `9f8927e3f8008dd2d1a3ce7decc04be815f4adb2`, namespace `release_callers_ng3951_v2`; the complete frame composition is commit `482e47f359b2fcf1aedd85c4a26ee8a20f879fe7`, namespace `release_caller_composition_ng3951_v1`. All 86 public files from those two existing packages were completely read and matched their Git manifests before this task's new copies were made. This packet preserves the complete selected inputs and reused proof objects. Its unchanged caller proof and frame/range composition are freshly derived and compared byte for byte. The earlier packages retain their complete earlier failure histories; no historical physical qualification is transferred.

## Checked byte frames and normal return cases

Storage release has all five original source paths. An invalid live handle returns 1 without writes. A reference count greater than 1 is decremented in exactly the eight bytes at family2 `row+40`. A last reference calls extent release using the actual allocated length at `row+32`, not the raw length at `row+24`. A nonzero extent-release status is forwarded before any subsequent caller write. After successful extent release, the complete slot frame makes the owners postread equal to its old positive value. The caller either drops that exact family2 row or performs the five original metadata stores.

Version release has all three original source paths. An invalid live handle returns 1 without writes. Count 1 drops the same valid family3 row; a positive count different from 1 is at least 2 and is decremented in the eight bytes at `row+24`. The complete generic drop clears exactly bytes 8 through 63 and preserves the generation word. Same-handle validity across the preceding readonly operations, or across the checked extent slot frame, makes the respective drop's normal return 0. No successful-row assumption is substituted for the source's final live-word select.

Under the recorded stable owner layout, release writes are contained in:

- The count word `[H+32,H+40)` and free metadata `[H+128+512*S,H+144+528*S)` on the storage last-reference path.
- Bytes 8 through 63 of the selected family2 or family3 row, with narrower exact word writes on decrement paths.

Here `H=139264` and `4<=S<=65536`. Whole affine interval equations establish that these writes avoid every byte of every family1 row. They also avoid any complete descriptor interval in the physical prefix before `H` or wholly within the admitted data pool beginning at `H+144+552*S`. More generally, a complete physical descriptor interval disjoint from the full displayed footprint is unchanged. Full physical descriptor translation, bounds and separation remain premises.

The resulting frame covers **all 672 bytes of both source and target descriptors**, and **all 64 bytes of the selected family1 row**. It includes source incoming fields 448/456/464 and all four stride words at 496 through 527, not only the named pairing fields 192/216/224 and 16/24/48.

## Actual caller ordering and aliases

Every complete caller path is checked against the original imported-call prefix: storage retain, version retain, storage release, version release. On the successful update path, all eight direct pair stores occur strictly after both releases return 0. Each release uses the same owner and the old target handle actually read at descriptor 216 or 224 between the preceding operation and that release. The source and target descriptors may be identical; otherwise the later pair/stride update retains its full descriptor-separation requirement.

If an old handle equals its incoming handle, a successful earlier retain changes `N` to `N+1` for the full domain `1<=N<=2^32-2`. The later release necessarily follows its non-last-reference branch, changes the count back to `N`, and neither drops the row nor releases the storage extent. If the handles differ and both are valid, the complete 24-bit index / 8-bit family / 32-bit generation lookup and nonwrapping row geometry prove that their rows are distinct. The old row's release therefore preserves the new retained metadata row. Storage release also preserves every family3 row; version release preserves every family2 row.

**Distinct metadata handles do not prove disjoint payload allocations.** Positive last-reference extent release still requires legal storage ownership and alias accounting, and must not invalidate the incoming allocation or a descriptor allocation. The target can temporarily contain released old handles before the pair commit; that pending state is not declared globally admitted. A zero-length extent has its original immediate success path, and does not create a positive reservation-ownership claim.

Each normally failing release has the stated no-write frame under these same premises. Earlier successful retains or releases can already have changed the owner before a later caller failure. The caller's actual `terror(9)` effect is kept. Neither whole-caller error rollback nor trapping-prefix atomicity is proved. The incoming extent accumulator's overflow and extent admission remain separate duties.

## Complete controls and preservation

The 20 source controls cover wrong drop families, generation clearing, row overrun, partial-word writes, decrement by two, wrong last-reference guards, release of raw instead of allocated length, swallowed failure, invalid-handle success, hidden capacity/fill effects, incorrect incoming handles/fields, and release or pair publication in the wrong order. Each case contains the complete original/changed function, changed unit, manifest, whole-body type proof, complete 31-unit linkage and raw plus path-independent semantic observation. Earlier assumptions and negative source variants are not labeled target-runtime failures.

The final main proof is 2,346,767 bytes, SHA256 `ed93dfa23d76799739f146920edbacf5b046733aa2b26c367572b1f4ce48016a`. The complete 20-control semantic proof is 24,525 bytes, SHA256 `9f21652de713c528941f4b0f6c1e7652ea797e4b09ac00dde63c2bb8cfabd0d9`. Raw tracebacks remain separate and complete.

The initial workspace capture and complete subsequent execution tree contain **584 original files / 107,476,724 bytes**. Their single-CRC64 XZ is **7,227,080 bytes**, SHA256 `65982c40852a97b92a44184840aa440f813a4e4626ac7aeff7a16890784aad84`; the exact raw tar is 108,236,800 bytes, SHA256 `688d428513c8a73ee6204d7c68a7e405003f58b1e697d58d23cccef2ec40dc49`. Every member's full bytes, mode and capture physical identity was reread unchanged. The earlier workspace-to-scratch copy is explicitly a new physical copy. Historical source versions are preserved in complete executed-source snapshots and the initial capture.

## Restore and reproduce

From this namespace, use the recorded CPython 3.12 execution family:

```sh
python3 -I -S -B verify.py --output /absolute/fresh-restoration --replay
```

The destination must be absent. The reader verifies every part, the complete single XZ stream, exact raw tar, all 584 byte/mode pairs and all 305 registered input occurrences from the two original executions. It resolves an earlier source version to its complete executed-source snapshot where appropriate. Restored physical identities are new.

With `--replay`, the reader invokes the unchanged full proof plus all 20 controls with the original 300-second source-process limit. It compares both complete stable proof outputs byte for byte, and separately checks the entire raw traceback output using only the fixed source-root path mapping. Every fresh process receipt and new input ledger is retained. Omitting `--replay` performs complete custody restoration only.

The visible `source/` files are review copies; the complete runnable dependency and input closure is inside the archive. All global-owner, descriptor lifetime, payload alias accounting, pending-state and error-transaction conditions remain explicit. **Source33 admission, original35 qualification, target native execution and default-runtime promotion remain false.**

## Completed public-reader replay and its complete observations

The published reader was actually executed against all 584 originals, then ran the unchanged full source proof and all 20 controls in a newly restored physical directory. Its process returned 0 with zero stderr after 207.95991700499872 seconds. The inner source process returned 0 after 201.0353444049997 seconds. All 153 new input identities were unchanged before and after; both complete stable proof files exactly matched the original pins above. The two full raw traceback records differ only by the explicitly checked source-root prefix, replaced 100 times. Neither raw record is claimed to be byte-identical to the other.

The separate `reader-evidence` container preserves all 237 newly created observation, executed-source, process, script and receipt files, totaling 20,192,048 bytes. Its single-CRC64 XZ is 1,736,688 bytes, SHA256 `09e25daa2f76a056f11f9a25ce60703fe83faf9d69d7a2315eead1ab7c71c42a`. Its full index is 127,916 bytes, SHA256 `071681c28347b8cfcb14616970b020ab796c29b1391dac33d433c253284cca10`. The 584 restored input files are fully represented by the primary container, with their complete new restoration ledger and all fresh input registrations preserved in this second container. No input bytes are available only by an external path.

The following custody-only reader restores those 237 complete observations, reads and verifies every primary original, binds the entire new restoration ledger and 153 fresh inputs to their complete primary members, and rechecks the full stable-output equality and exact raw path mapping:

```sh
python3 -I -S -B verify_observations.py --output /absolute/fresh-observation-restoration
```

This second command does not rerun source controls or execute a native target. Its successful local result is included under `evidence/`. It verifies preserved observations of the earlier fresh process; all historical physical ledgers retain their original meaning.
