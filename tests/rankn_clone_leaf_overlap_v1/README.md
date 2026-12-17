# Overlapping direct-leaf clone compatibility

The initial probe uses eight exact F32 inputs: rank 5 and 64, zero stride on
a nonsingleton axis and positive-stride overlap, each with preserve and
contiguous clone modes. It reuses the entire frozen original clone reference
observer, which captures complete physical and logical bytes, geometry,
Storage/Version identities, graph flags, four literal backwards, accumulation,
and gradient clearing. Fixed CPU Torch executes 40 calls successfully.

The unchanged common2699 executable rejects all eight clone requests with
status 7. It also rejects releasing those overlap leaves with status 9.
All three failed commands per case (clone, retained view, and leaf release)
preserve the complete committed Owner and its pointer. The first native probe
stopped at its unexpected release failure; its source, report and streams
remain intact. The separate `probe_native_v2.py` preserves the entire first
probe through a complete inverse and records the additional release failure.
Neither result is a numerical pass for the planned successor.

`cases.py` declares 300 distinct direct overlapping-leaf recipes. They cover
every rank from 5 through 64, both clone formats, zero and positive overlaps,
multiple-axis aliases, transposed/permuted layouts, storage offsets and holes,
and the exact 256-element limit. All eight initial recipes are byte-identical
members of that full population. The formal reference is not yet executed.

The new runtime lives in
`tools/current_runtime/rankn_clone_leaf_overlap_v1`. Its source inverse and
real HIA parser are verified; native compilation and the fresh-successor
numerical gate remain pending. Existing retained60025 overlap restrictions,
old clone getter/clear refusals outside the newly overlapping domain, and
the existing finite-seed restrictions remain explicit boundaries.
