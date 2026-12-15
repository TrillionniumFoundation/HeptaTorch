# Contiguous tail-aware pool growth candidate

This is a source candidate for the fixed 20 MiB triangular resource failure in
run [49625264754](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49625264754).
It changes only `storage_capacity`. No allocator, deallocator, Owner transaction,
numerical operation, resource limit or original resource test is changed.

The complete original failure log shows that all 4944 original triangular input
cases and their complete raw replay passed. The first resource session then
failed at `same-process-recovery`: actual status 3, expected 0. The uploaded
original artifact is 16921158251, ZIP SHA
`fd07c43f91a2edef3f44b85ec2e38b6dccf969114a6eb29bd2001e312a3caa71`.
The exact failed 2366 HIA SHA is
`23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7`;
its 8,953,856-byte ELF SHA is
`d6ddf3ec1a1a696e02ca043a187f9b8ce3d7237fa2a0db825301e511e51dbc14`.

The exact-image diagnostic in run
[49632204992](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49632204992)
has now reproduced the failure in all twelve original resource sessions. A
separate fresh session containing only the small source also returned status 3
before any large request. Every recorded boundary after source creation has the
same complete Owner identity and maps identity within its session. This rules
out retained mapping growth between these observed failures as the explanation
for this run; it does not claim a general absence of allocation leaks.

All thirteen sessions held a 699024-byte Owner and reported VmSize 19844 KiB,
leaving 651264 bytes below the unchanged 20 MiB limit. A clone of that Owner
needs a 700416-byte mapping before accounting for the additional 8192-byte
scratch mapping. The clone alone exceeds the remaining address space by 49152
bytes. The complete maps sum is 4096 bytes larger than VmSize because the
vsyscall mapping is present in maps; the budget uses the recorded VmSize.

The complete official log is 660029 UTF-8 bytes with SHA
`95ba4d0e543b0e2341af78b0ec2c67204a0876c33dfea8bb9e1afd17e26680b0`.
Diagnostic artifact 16926074167 is 12745295 bytes, ZIP SHA
`9628c0d7616a03999e76d50844e2c2169ce878e6926f2848883bbccfad92bedc`.
The full log, exact artifact metadata and per-session source analysis are
retained under `reports/extent_tail_growth_v1/`. The original failed result
remains failed.

These actual observations support the clone-budget explanation below. No
failed mmap syscall was directly sampled. The exact failed source's individual
policy bodies must still match this patch's full pinned bodies when the
receiving source is reconstructed. The fresh diagnostic described here uses
one small source; the separately queued two-source control is not claimed as
executed. The candidate has not passed native compilation or numerical/resource
execution. JavaScript literal-inverse and arithmetic-model checks are source
preparation only.

## The source hypothesis

The existing planner first scans the canonical free extents. If none can hold
the aligned request, it doubles the pool until it covers `old_pool + request`.
It does not credit an existing free extent at the end of the pool.

The complete unchanged `so_state_migrate` appends the new pool range through
`so_extent_release`. That function coalesces an adjacent free extent. Thus an
existing trailing free extent can satisfy part of the next contiguous request
without moving any existing Storage or changing any Tensor's address.

For the original rank-64 single-word source, creation allocates 1088 bytes of
geometry before the first 172032-byte descriptor page. Starting from pool 131072,
the remaining 129984-byte trailing extent could cover most of the page. The old
planner requests 524288; a planner accounting for the tail needs 262144. The two
original sources use 174240 pool bytes, leaving 87904 bytes in the smaller pool.
The largest original 64-by-64 recovery output requires 33856 bytes including its
rank-64 geometry, so it fits that pool.

At 64 slots the complete Owner size is `139264 + 552*64 + 144 + pool`.
The original 524288 pool therefore produces a 699024-byte Owner, whose allocation
including the 16-byte native header maps 700416 bytes. Two such Owners plus the
5056-byte scratch buffer map 1409024 bytes. The candidate 262144 pool produces a
436880-byte Owner and a 438272-byte mapping; two Owners plus scratch map 884736
bytes. The potential reduction in this transaction peak is 524288 bytes.

The original 8,953,856-byte ELF, 8,396,800-byte guarded private stack and
2,101,248-byte session I/O mapping were observed in the diagnostic maps. The
initial kernel stack is 135168 bytes and the other accounted kernel mappings
total 32768 bytes. The measured pre-Owner VmSize is 19619840 bytes. Adding the
old two-Owner-plus-scratch peak predicts 21028864 bytes, which exceeds the
20971520-byte limit by 57344 bytes. The smaller-pool candidate would predict
20504576 bytes on this exact image, leaving 466944 bytes. This last number is
a source-supported prediction, not a successful candidate execution. A newer
image must use its own measured ELF and address-space budget.

## Exact change and preserved rules

The replacement reads only the last canonical free extent after the original
full scan has failed. It credits that extent only when its offset is within the
pool, its length equals the remaining distance to the end, and its length is
smaller than the aligned request. Otherwise it preserves the original request.
It then applies the original 1 GiB cap and doubling loop to the uncovered deficit.

No interior hole is added to another hole. There is no compaction and no change
to allocation offsets, slot availability, slot growth, alignment, Storage
release, free-extent coalescing or migration. The complete original function is
recoverable by one declared source substitution. Every other complete receiving
function and the entire source header/order must reverse byte for byte.

The patch additionally requires ten complete current policy bodies to equal
their whole fixed baseline bodies: `so_data_base`, `so_state_size`,
`so_extent_room`, `so_extent_remove`, `so_extent_allocate`, `so_extent_release`,
`so_state_migrate`, `alloc`, `clone_state` and `object_size`. Their four complete
source units are pinned in the ledger. A changed policy cannot silently inherit
this source reasoning.

## Integration contract

`patch.source_check()` reads all complete frozen units, derives and reverses the
entire 5720-byte replacement function, and returns the complete source proof.
`patch.apply(parent_bytes, expected_functions, expected_parent_sha256)` additionally
requires the supplied exact parent identity, full function census and all policy
bodies. It returns `(candidate_bytes, source_proof)` with the function count
unchanged.

This helper does not admit an application or transfer any historical numerical
qualification. A receiving constructor must first reconstruct and admit its
complete parent with its existing independent reader. Its successor builder and
binding must retain the original full artifact/process/cold-pair predicates.
The successor must rerun every original 4944 triangular case, all 12 unchanged
resource sessions under the original 20 MiB soft/hard limit, the original count
corruption control and full raw/Owner replays, plus all inherited same-image
training, layout, mixed/nested AD and dtype populations required by that image.

The fixed 2366 diagnostic remains bound to the unchanged failed image. It must
not be redirected to this candidate or have its original failure evidence
replaced.
