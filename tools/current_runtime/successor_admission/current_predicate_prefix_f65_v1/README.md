# F65 predicate prefix checks

This is an independent, conditional source component for projected source F65 (3,752 functions). It preserves the old API and GuardVM refusals. It is not a replacement source33 stage.

The actual checks establish return-zero, read-only **executed prefixes** for dtype codes 1, 2, and 3 in scanad3845_basic and scanad3845_view_state under the premises in [PROOF.md](PROOF.md). The view prefix stops before history/tversion. The entire inherited validator and view-state closure are deliberately not called read-only.

The independent evaluator retains unresolved select expressions, and still refuses unresolved control-flow branches. Its complete inverse returns the unchanged frozen evaluator. No native or Torch process runs in this package.

## Fresh recovery and replay

Run from a checkout. Both output paths must be new.

~~~sh
python -I -S -B tools/current_runtime/successor_admission/current_predicate_prefix_f65_v1/recover_all.py \
  --output /tmp/heptatorch-predicate-prefix-fresh

python -I -S -B tools/current_runtime/successor_admission/current_predicate_prefix_f65_v1/recover_saved.py \
  --basis /tmp/heptatorch-predicate-prefix-fresh/prefix \
  --output /tmp/heptatorch-predicate-prefix-saved
~~~

The first command restores all 178 core originals and executes five preserved runners. It requires the first three to reproduce their actual refusals, and the final two to reproduce the successful prefix and control reports. It also restores all 207 and 226 logical files from two failed reader attempts, using exact-content references for duplicate inputs, and checks both full reader-source inverses.

The second command restores all 975 saved replay files (86,165,735 logical bytes), including complete input identity ledgers, successful and failed outputs, streams, and terminal records. Exact-content references avoid duplicating the same source and archive bytes. All references close within this namespace and the first command's fully recovered input directory. The 81 additional content blobs are fully included.

Recovered files have newly measured physical identities. Original physical metadata is preserved as provenance, not recreated execution identity.

## Actual outcome

- Unchanged original predicate checker: exit 1 at unresolved select.
- Explicit four-kind derivative: exit 1 at unadmitted descriptor field 96.
- Whole-read-only attempt: exit 1 because the dependency closure reaches actual error writes.
- Restricted prefixes: 24/24 cells pass.
- Controls: 18/18 reject their intended counterexamples; 47 expression cells pass.
- Complete core/development recovery and fresh replay: actual exit 0, 8.0597 seconds, both EOFs, zero stderr.
- Saved replay custody recovery: actual exit 0, 1.9353 seconds, both EOFs, zero stderr.

The original four kind regions include both SCAN kinds 63320 and 63321. Its failed first path is not relabeled as a complete 48-cell success. In the successful prefix component, the kind word remains arbitrary over all u64 values.

The reader's first development attempt omitted a required checker argument. Its second assumed an archived empty observed-body directory existed. Both failures, their full source versions, exact fixes, and all original records remain recoverable. The corrected reader checks the exact observed-body inventory, including the empty set.

## Qualification boundary

The old 8556/3632 API assertions and original preflight callback remain untouched. No dictionary from this limited component is wired into the old coordinator as a full-stage success.

Normal return, valid reads, the explicitly stated descriptor/state interpretation, and no concurrent mutation are premises. Global owner geometry, the inherited error frame, the full predicate population, source33, original35, default promotion, and the full rewrite remain HOLD. This F65 component grants no qualification to the newer 108770/07fa source or image.
