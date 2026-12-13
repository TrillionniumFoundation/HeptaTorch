# masked_scatter161: 48 fixed-wheel semantic observations

This publication records one completed fixed-wheel diagnostic, job `1a26da76b16-10ced-1150a`. The process succeeded with 31,945 stdout bytes and no stderr, both complete and durable. The frozen 48 cases produced 40 successful outputs and 8 RuntimeError observations. All 48 input constructions succeeded; all eight refusals occurred in the operator.

## Scope and observations

The complete inputs were frozen before execution. The observer did not assert an initial Version, raw Bool normalization rule, output layout, or numerical result. It retained the original 17-field snapshots and complete fixed-wheel 11-check / 12,567-member before-and-after custody workflow.

All 40 successful outputs were initially Version 0, independently stored, contiguous, and neither views nor aliases of the three inputs. Input snapshots were unchanged by all 48 operations. Output alias mutation and alternating releases were recorded. The 120 zero-length input aliases recorded increments in the actual shared Version group without changing physical input bytes.

The eight 65-element raw Bool cases included noncanonical logical input bytes such as 02, 80 and ff. Their initial output bytes were all 00 or 01, including the all-false-mask cases copying unselected self data. Complete physical and logical bytes appear in `actual/observations.jsonl` and the explicitly extracted eight-case sections of `actual/semantic-findings-v1.json`.

The eight operator refusals comprised six short-source cases, one incompatible broadcast, and one huge-empty input whose output stride calculation overflowed. The source-order, scalar, empty-output, broadcast, and alias observations are recorded individually, rather than replaced by a generalized expected result.

## Limits

This is a finite semantic observation record. It does not qualify a candidate HIA implementation, native executable, the full upstream operator contract, or OOM/resource behavior. No HIA interpreter, compiler, or candidate native binary ran. The earlier 20,640-case masked_select Oracle corpus was generated only for its unchanged source-custody checks; those Oracle cases were not reexecuted.

The raw Bool layout with a contiguous inner dimension and gaps between outer rows, for example shape [2,65] and strides [70,1], is not in these 48 observations. Further tail lengths and that layout belong to the separately reviewed future full matrix. The observed eight-case result must not be presented as an executed exhaustive layout result.

## Source and execution custody

`source/` contains the complete script, frozen inputs, complete whole-file derivation, and exact intent. The derivation restores the actual original masked_select observer with 12 full edits; eight complete helpers are unchanged. The exact root approval and the full original tool receipts are retained. An initial read-only stdout request returned SSH255; that raw error is retained alongside the two successful complete pages. There was one launch and no request replay or replacement key.

All selected physical outputs were read completely with bounded version-pinned reads and checked against independent file_info whole SHA256, size, mode and single-link metadata. Their actual physical mode is 0600; the Git files are ordinary 100644 text blobs, with the physical modes retained in the manifest.

The fixed installation and complete source capture remain on ai395. The two complete installation inventory JSONs (4,956,172 and 4,956,171 bytes) are listed with exact physical identities in `custody/external-installed-inventory-pins.json`; their bodies and the wheel/installed bytes are not duplicated here. This publication is not a full offline wheel archive. The included original receipt reports all original 11 checks and both complete 12,567-member captures. The parent 26-source closure is recoverable from actual Git capsule f651221b81a9fafd32838819ad49030b0644617c, SHA256 3b0d9a8c0f650ba922ebf2ed36dc73c20b97949e0db7c2e66ffac04e9789db38, 2,121,666 bytes.

All Git blobs named in the manifest were actually created or read from existing objects. This payload does not write a tree, commit, or ref.
