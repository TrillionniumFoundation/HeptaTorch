# Final observing SOURCE materializer — unbound interface draft

This is a concrete Python component draft. It is intentionally not an executable SOURCE admission. `BATCH`, `FINAL_SOURCE` and `ORIGINAL_OBJECT_INPUT` remain `None`, and every input-reading entry first calls `require_bound()`. No executable `input.json`, final count, final SOURCE identity map or successful runtime receipt is supplied.

## Public interface

`bind(repository, input_path, input_sha256, retained_root)` returns eight slots:

`(root, old_M, old_binding, batch, batch_binding, O, I, input_fact)`.

The original Conv Q binding is `old_binding[2]`, with its unchanged fifteen slots. Both `run_source` and `read_source` accept the eight slots followed by `parent_output, output`. The output must be the exact `observing-source` sibling of the existing source-stage directories.

The readback status is `PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK`; its profile is `main64-final-observing-source-v1`. A separate `source_profile` retains the actual final producer profile. The returned `final_candidate` contains the physical SOURCE summary, full observing82 map and complete external call count. The full original Conv state, final SOURCE readback, object admission, recomputed domain and domain-transfer record are returned separately.

## Complete reads and the authority boundary

The component preserves the original Conv `Q.source_state`. It next calls the real independent batch reader and requires `independent_batch_report_recomputed is True`, then calls original `checked_read` at index 7. The batch v2 draft is interface evidence; its final program and input must be sealed before this component can be bound.

The actual final tree is `SCOPE/closed-round/source82`, with clients at `SCOPE/closed-round/client14`. All 82 SOURCE files are copied to `SCOPE/observing-source/source82`. Only the complete builder changes from fixed 75f3101 to fixed 05c905; the other 81 files and all 14 clients must remain identical.

The original `A.check_sources` runs against both physical trees. The complete aggregate, 64 unit tuples and ABIs, whole manifest, summary and external call count must agree. Explicit final count paths into the sealed final derivation bind the physical result; historical Conv counts are not used as final admission values.

The unchanged object helper admits the actual closed-round tree with a new input that names the final closed-round input, derivation and READY. Its input does not name this materializer or an observing alias. The materializer then recomputes the complete object domain for the observing map and requires full equality. This avoids a content-hash cycle without relabelling the earlier pure input. Both physical roots, both full maps and the equality proof remain in the admission.

## Cold-build boundary and evidence

The original no-cold guard runs before materialization, immediately before admission save, and after its independent readback. The entire object admission is embedded in `SOURCE-ADMISSION.json` before the first cold build. Later pure reads remain usable after cold completion; they do not pretend that cold directories are absent.

The original 14 limits, compiler and linker identities and all 68 retained files are unchanged. No new process or deadline is introduced here. The batch's original 600-second process bound is retained; this draft does not establish that repeated complete reads fit a future enclosing stage. That must be assessed and measured by the final supervised caller.

Failures retain the original exception and the complete computed admission when available. A secondary retention error is attached without replacing the primary failure.

## What remains before binding

The final batch program/input, closed-round program/input/derivation/READY, new closed-round object input, all SOURCE and client identity maps, exact manifest/runtime census paths and the full runtime union must be supplied explicitly. Their values remain null in `input-plan.json`. A later binding must preserve the present complete-read and original-object boundaries; it must not substitute old Conv or pure identities.

## Validation actually performed

The author performed a limited hosted JavaScript source/interface review: 1,607 structural and interface checks across 12 complete selected files, 561,536 bytes. This includes lexical checks, whole component forward/inverse source reconstruction, four preserved helper definitions, original helper signatures and returned field shapes. The replayed finding exactly equals the sealed finding.

This is not CPython compilation or execution, a final SOURCE closure review, a materialization result, a cold build, native execution, a numerical result or a qualification transfer. No large SOURCE aggregate, actual ELF, Actions log or artifact was read for this draft, and no ref was written.

Replay API: `Function(entryRaw)()(IO,H)`, where `entryRaw` is the complete fixed `replay_interface.js`. Immutable blobs are prepared for root review; publication and any later activation remain separate.
