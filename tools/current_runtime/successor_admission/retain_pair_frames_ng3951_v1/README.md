# Exact retain effects for descriptor/tensor-row pairing

This source increment derives the complete effects of `so_storage_retain` and `so_version_retain`, including the whole live/lookup helper closures. Both the initial full execution and a separate physical-input replay passed. The complete proof is676,877 bytes / `d1ba6125cb2f1f6ec91c6226859ad7bb6e4866320944698ad46ff31a14d51997`; the14-control semantic report is17,227 bytes / `7c4ef10cd9431fbfd11784bdc2c83f593df9b90657a1ab8f0545dcd4fbd3ce77`. Both reports are byte-identical across the two executions.

The first full child completed in50.627022467 seconds and the independent child in62.321932283 seconds, each with exit0 and empty stderr. Each execution registered42 complete inputs and verified the same physical identities before and after. Raw control reports are preserved separately: they differ only by56 exact source-path prefix replacements. The original300-second outer budget and the existing finite-projection budgets are unchanged. The original4096-step/128-depth GuardVM was not modified.

## Proven local effect

Storage retain calls the actual storage-live helper, then either returns1 without a write for an invalid live handle, returns8 without a write when its reference count reaches `2^32-1`, or increments exactly the selected family2 row's eight-byte word at offset40 and returns0. Version retain has the same complete three-way status partition and updates exactly the family3 row's eight-byte word at offset24.

The full storage-live predicate preserves its reference-count, word48 and flags56 checks. The full version-live predicate preserves its final select and the requirement that row24 be nonzero. Successful increments range from old counts1..`2^32-2` to new counts2..`2^32-1`; they cannot wrap, become zero, or invalidate the proved row predicates. Every reached live/lookup helper is checked through its whole typed call closure and is strictly readonly, including all normal failure prefixes. Neither retain function calls `terror` or changes an error header. An optional caller-side error-header action still needs its own source-path proof.

The exact compiled row formula is `128 + 64*((family-1)*S+index-1)`, translated by the physical prefix139264. With stable admitted capacity4..65536, valid indices1..S and the stated nonwrapping bounds, the only reference write lies after the entire family1 region and before the end of the slot table. The full slot table ends at `139264+128+512*S`; the data arena begins later at `139264+144+552*S`.

Under that explicit owner/descriptor separation contract, every byte of every complete valid descriptor is unchanged, including fields192/216/224 and incoming-gradient fields448/456/464 and496..527. Every byte of every family1 tensor row is also unchanged, including16/24/48. The family3 reference count at row24 is a different object from the family1 row24 paired with descriptor224. Shared storage/version handles are allowed; only the selected shared reference counter changes. A newly allocated or unpublished target descriptor still requires the caller to establish its complete valid672-byte extent and separation.

## Complete checks and original records

The new module's entry is `source/retain_frames.py:prove(definitions, resolutions, exports)`. It consumes the same complete31 linked units, including unit-local symbol resolution, and the fixed NG projected/aggregate source identities. The source checker derives exact read/write event order and predicates; it does not use a hash-only acceptance test for mutated functions.

The14 mutations change live-family selection, the version final select, storage predicate words, partial or wrong reference writes, increment size, the overflow boundary, invalid/limit status returns, a whole-row fill, and hidden capacity writes in both retain and live helpers. Every mutant is linked against all31 units, the entire changed body is type-checked, and then source semantics reject it. Full original/changed bodies, changed units, manifest changes, type maps, all linkage records, raw observations and stable semantic reports are archived.

The first driver launch had a syntax error before any proof/control execution. Its complete stderr and failed source snapshot remain in the366-member archive. The corrected driver and both successful executions remain separate. No failed launch is counted as a pass.

The additional `discovery-cache-record` retains a later Python import cache from a different frozen pair tree, with its exact origin and byte identity. It is not an original pair proof input and grants no qualification. The actual retain runs used isolated `-I -B -S` processes and their copied source/input roots.

## Restore and replay

Run `python3 verify.py --output /absolute/new/directory` to restore all366 originals, all97,504,657 logical bytes, every mode, both42-input ledgers and the complete single CRC64 XZ stream. Add `--replay` to execute the unchanged full driver in a new output directory under the same300-second bound and compare the complete proof, all14 semantic controls and full raw path mapping.

The366-member archive includes the copied complete native/analyzer inputs, all failed/successful sources and controllers, the independent run and every control artifact. Native code was not executed by this proof. Whole-owner admission, exclusive access, complete descriptor/metadata lifetimes, actual integration at each caller and error transactions remain obligations. This local conditional result does not confer source33, native or whole35 qualification. The publisher does not update main or refs.
