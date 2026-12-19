# Reuse the actual free tail when growing an Owner storage pool

The immutable 3844 program has a real 24 MiB regression. A public rank-64
broadcast tensor is created, an oversized concat returns the expected status 3,
and releasing the original tensor also returns status 3. The saved Owner is
699,024 bytes before and after the failed concat. Its actual wrapper clones the
entire Owner before every Tensor command, including release; failed trials are
dropped. These records do not demonstrate a memory leak.

The concrete excessive allocation occurs in `storage_capacity`. Creating the
first descriptor allocates 1,088 bytes of geometry and then requests 172,032
bytes for the original 256-descriptor page. The initial 131,072-byte pool has
129,984 free bytes at its end. The old growth calculation adds all 172,032 bytes
to 131,072 and doubles to 524,288. The existing `so_state_migrate` already merges
newly added space with this free tail. Growing to 262,144 is sufficient.

This successor changes one call site in the complete `storage_capacity` body.
The new read-only helper walks the whole free-extent table. It checks the exact
Owner length, slot and pool bounds, alignment, table population, nonempty
extents, bounds, strict ordering and coalescing. Only a verified free interval
ending at the pool boundary discounts the incremental request. Other free holes
cannot be combined with the new pool suffix. Invalid or inconsistent inputs
conservatively retain the original full incremental request. Existing allocation
admission, the 1 GiB pool ceiling, power-of-two growth, all slot limits and all
existing state/error predicates remain in the original body.

All 3,843 other original core functions, the Owner wrapper, full trial cloning,
commit, rollback, release and public wire behavior are unchanged. `derive.py`
checks the full immutable parent and reverses the complete function and source.
The new helper adds one definition, for 3,845 complete core definitions.

`focused_check.py` executes complete HIA call bodies over byte-buffer
primitives, including the original allocator, state migration, free-extent
coalescing and allocations after migration. Its capacity expectations are
independent integer calculations. `build_focused.py` and
`run_focused_native.py` build and run complete before/after closures with the
fixed native compiler/linker and compare every returned fixture byte.
`whole_source_check.py` invokes the complete original parser, SSA and call-DAG
checks in an isolated source-only child.

Component/source results do not qualify the whole runtime or the original
24 MiB resource controls. A separate complete paired build and the unchanged
resource, transaction and numerical regressions are still required. This
change also does not promise that a transaction clone can always be allocated
under arbitrary memory pressure.
