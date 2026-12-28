# Two same-unit forwarding wrappers

This independent component preserves the frozen 7f855 source's 4,456 function names and ABIs. Two duplicated definitions become one-call wrappers:

| Wrapper | Unchanged canonical function | Unit |
|---|---|---|
| scanad3845_geometry | ranknf64suffix_geometry | scan3920v1_00 |
| ua2019_u1542_rankn_adview_base_valid | tb220_previous_base_valid | alpha_f64_partition_r39_v1 |

Each original pair has byte-identical content after its function header. Each wrapper preserves its original header, arguments, effects and result. Both canonical bodies and all getw aliases remain unchanged. No import, export, module dependency, function or client file is added or removed.

The expected source delta is minus 708 instructions and 27 blocks. The static external-call count decreases by 1 because the eliminated duplicate contains an external dptr call; runtime operations inside the canonical implementation remain identical. Native size and performance remain unmeasured.

## Run

Use a fresh output and a separate Python process inside an independently observed 180-second, 2-GiB source-stage budget:

    python3 -I -S -B materialize.py \
      --base-assembly /COMPLETE_7F855/candidate \
      --base-index /COMPLETE_7F855/STATIC_SOURCE_INDEX.json \
      --output /FRESH_OUTPUT

Only the 110 physical index paths and ancestor locator may differ from the fixed index. Every other field and every complete file identity must match. The original 18,797-byte builder checks all 64 units and 14 limits before and after. All original ABIs, imports, exports, module edges, SSA capacity and declaration uniqueness checks remain.

Both application orders must agree, and both inverse orders restore the parent. The compressed inverse contains all 110 complete before/after byte strings. Up to four original exclusive-write/fsync/full-readback calls may run concurrently; all futures join before admission.

## Relation and actual controls

The proof records every block, typed binding, ordered operation, complete attribute text, callee, branch, edge argument and return. Integer literal text remains exact, including values above 2^53.

Root independently ran the unchanged Python relation and controls: three positive and fifteen negative controls passed in 0.12566370100830682 seconds. The complete stdout and runner are retained. This was an in-memory run with a 30-second CPU limit and a 2-GiB address-space limit, not cgroup MemoryMax source admission. It wrote no candidate and ran no compiler/native process.

The whole relation was generated in that run and its size/SHA recorded; its bytes were not archived then. The source entry regenerates the complete proof and requires exact agreement with that recorded identity. It also reruns all original controls and compares their entire results.

The stack check resolves every import and unit-scoped definition, including private support functions. It checks the whole graph for cycles and computes a conservative path bound from the original maximum frame formula and call/return overhead. The original 8-MiB stack and 4,096-byte reserve remain. The old cold report is bound to all 64 parent source hashes for a separate additive bound. New decoded machine frames remain unset.

## Composition

TRANSFORM.apply_container is available for an explicitly verified complex-source producer. Bind both complete wrapper preimages and canonical bodies in the aggregate and owners, preserve complete inverses, and rerun original 64/14/SSA/ABI gates on the final source. STACK.verify receives that complete graph and omits old7f855 cold when the full parent differs. The standalone entry accepts only frozen7f855 content.

SOURCE execution and new native size/behavior qualification remain unset at this delivery. The small actual relation/control run does not establish those qualifications.
