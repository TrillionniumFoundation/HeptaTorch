# Bounded pool growth with complete transactional clones

This source successor changes only `storage_capacity` in the exact complete
2413-function source
`7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09`.
It preserves the other 2412 functions, all capacity callers, the separately
compiled Owner transaction, and the existing contiguous tail discount.
No native function is added.

## Actual evidence

Capacity2409 AD run49677131068 passed all906 inputs,3624 backwards and complete
physical replay, then failed the original20MiB resource case at
`no-partial-gradients` with status3 instead of0. Read-only diagnostic49687143762
replayed the retained failure and ran all twelve unchanged original cases.
All six20MiB cases failed at that query; all six128MiB cases returned their
original assertions. This is diagnostic completion, not qualification.

The observed rank2/action1 medium graph increased the pool262144→524288 bytes,
and complete Owner436880→699024 bytes. Only540672 address-space bytes remained
for the next full clone, although221104 pool bytes were free. All thirty
refusal/query boundaries preserved the full Owner pointer/bytes/live and maps.
A fresh control keeping the medium graph but omitting all four earlier failed
requests still failed. Omitting the medium graph too returned all three
absent-gradient values. These traces show committed reservation pressure,
without failure-induced mapping growth.

Full original evidence is in
`reports/capacity2409_triangle_autograd_v1/diagnostic49687143762/`.
The original failure,20MiB/128MiB limits and numerical predicates are frozen.

## One bounded native block

The old planner doubled each candidate pool. This successor retains doubling
through the unchanged initial128KiB pool, then grows by one half with16-byte
alignment. It computes the remaining room below the original1GiB ceiling and
clamps the increment **before** alignment and addition. Because pool and room
are16-byte aligned, rounding cannot exceed that room and addition cannot exceed
1GiB. Exact-cap requests terminate under the original request-limit checks.
Slots retain their original power-of-two rule and doubling.

The complete `so_state_size` and `so_state_header` already admit16-byte-aligned
pools that are not powers of two. Those functions, alignment, clone, migrate,
free and all ten previous allocator policies remain byte-identical.

The observed303280-byte minimum pool predicts393216 under the new source.
This is a source prediction; original resource recovery and expected backward
refusals still require actual execution.

## Complete source admission and required qualification

`body-edit.json` records one full-block edit and its inverse. `patch.py`
reexecutes the entire prior tail-growth source admission, recovers every byte
of the old5720-byte planner, binds twelve whole policy bodies, and checks the
fixed receiving source plus every unchanged capacity caller.

The source checker evaluates the actual new HIA block and complete alignment
helper against an independent closed form. Deterministic cases cover both
sides of the128KiB threshold,16-byte rounding, power-of-two boundaries,
the1GiB cap, exact-cap requests and bounded loop progress. A separate JavaScript
source review evaluated21561 cases with exact BigInt arithmetic and checked
181 unique SSA values. These are source checks, not compiled native tests.

The receiving composer must reexecute all full2413 parents. Its new image
must pass unchanged full4944/resource12 and full906/resource12, including
all expected allocation refusals, Owner rollback, complete physical replay
and count controls. No compiler, native application, Python checker or Torch
reference ran while authoring this package. No qualification transfers from
either frozen2409 or frozen2413.
