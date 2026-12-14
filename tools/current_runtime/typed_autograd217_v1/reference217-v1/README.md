# Independent Torch reference and record comparison for opcode 217

This package observes the four frozen Half/BF16, base-first/view-first automatic-backward cases using the official private Torch runtime. It compares the observations with the complete recorded execution of the independently built 2044 candidate. The reference and comparison have not run at this source freeze.

## Reference collection

Run the collector through the admitted private installation and original custody coordinator:

```sh
python3.12 -I -S -B collect.py --repository /absolute/repository --prefix /absolute/private-prefix --copied-manifest /absolute/copied-manifest.json --output /absolute/new-reference-directory
```

The original coordinator verifies all 12,567 installed members before and after collection, uses the original strict lock, and preserves each child process, its command, terminal status, and full stdout/stderr. The frozen child deadline is 900 seconds. The observer calls real torch.as_strided and Tensor.backward; it does not use the native numerical model to generate expected values. All observed exceptions remain in the records. A complete capture can therefore contain failures and is not a successful comparison.

## Independent comparison

```sh
python3.12 -I -S -B compare-reference.py --native /absolute/2044-qualification --gate /absolute/2044-gate/qualify.py --build /absolute/2044-build/native --reference /absolute/new-reference-directory --repository /absolute/repository --output /absolute/new-comparison-directory
```

The comparison output is a new directory. The reader verifies all native input and output bytes and uses the original gate with an explicit ReplaySession wrapped by the original EventSession. This replays recorded requests, responses, complete Owners, and numerical/lifetime predicates; it never launches the candidate ELF or Torch. The native record adapter has already completed this read-only replay for the four original native cases: 118 frames, 384 Owner observations, 94 case-local unique Owner objects, and 106 snapshots.

The Torch bridge retains the 98 common checkpoints. If all four reference cases complete, their common population contains 466 snapshots and 7,922 values across the original 17 fields. It also compares identity and storage relationships and the wrong-shape error, retaining the actual exception. Native protocol rollback controls remain fully checked by the native replay and are not relabeled as Torch observations.

## Version and scope boundaries

The comparison reads the real Torch _version and requires direct equality with the native Version value. It does not subtract an offset or replace an observed value. The first gradient produced by nonempty as_strided backward may inherit a Version change from its internal copy_ or index_add_. That must be established by the independent reference run. A discrepancy requires a new HIA candidate; it does not permit changing the reference expectation or omitting Version.

The four cases exercise a direct differentiable view of a strict leaf and accumulation into that shared leaf, including repeated backward, held gradients across grad=None, public reacquisition, and both release orders. They do not qualify arbitrary autograd DAGs or other saved-tensor graphs. The existing native finite PASS and local record-replay PASS do not establish official Torch equivalence.

## Durability boundary

The original local static checks and native record replay completed before a local executor outage. Their original tool responses are retained separately. The final source manifest must identify each complete source by byte count, SHA-256, and an actually created and fully read Git blob; a calculated blob ID alone does not prove persistence. Reference and independent-comparison actual fields remain null until their original executions and complete records are verified.

The final collector changes only its default repository path to match this package's actual directory. `reference_records.py` and `compare-reference.py` are explicit recovery revisions; their unavailable earlier bodies are not claimed as byte-identical predecessors. These two modules and the changed collector have not passed a new local AST or execution check. The earlier native replay applies to the unchanged `native_records.py` body only. The final source contract records these boundaries for each file.
