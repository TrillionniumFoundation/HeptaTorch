# Exact current3884 call-forwarder source

This package preserves the original 3,884-function current3884 runtime and its semantic entry points while reducing external call sites through ordinary HIA functions. It adds 24 exported functions with the exact `getw(mutbuf,u64)->u64` ABI and effects. Each new function calls the unchanged original `getw` once and returns its result. The package changes only 7,571 callee-name occurrences in 982 complete original bodies and appends the 24 complete forwarding bodies. All 3,884 original ABIs and 2,902 complete original bodies remain unchanged.

The fixed parent is 12,706,504 bytes with SHA-256 `d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6`. The complete candidate is 12,839,315 bytes with SHA-256 `b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165`.

## Actual source results and remaining runtime work

The hosted source emitter rebuilt all 63 original units from the complete parent, performed whole-body literal and coordinate inverses for all 982 edited bodies, and performed both whole-source inverses. It emitted and reparsed all 64 candidate units. The immutable initial emission and its metadata-interface alignment are preserved separately. CPython execution and native qualification are separate gates.

| Metric | Original current3884 | Candidate |
| --- | ---: | ---: |
| Core functions | 3,884 | 3,908 |
| Scoped definitions including unchanged supports | 3,912 | 3,936 |
| Core units | 61 | 62 |
| Total objects | 63 | 64 |
| Source call assignments including supports | 43,559 | 43,583 |
| External source call assignments | 40,265 | 32,732 |
| Original strict source prediction, less than 32,768 | false | true |
| Original core ABI changes | 0 | 0 |
| Private or duplicate core definitions introduced | 0 | 0 |

The candidate has 35 rows of margin under the strict maximum accepted source count, 32,767. Source counts are not actual ELF relocation rows. The original linker table's ability to store 32,768 rows is distinct from the unchanged planner predicate, which requires strictly fewer than 32,768. The historical current3777/current3870/current3884 predictions of 38,026/39,504/40,265 remain rejected.

The transformation adds 24 static call assignments. Every dynamically redirected `getw` operation executes an extra ordinary call and return through a forwarding function. This can increase instruction count, CPU cost, and stack depth on affected execution paths. No tail-call optimization, stack neutrality, or performance improvement is assumed. The original complete ELF/object/image checks, provider ordering, native stack-path gate, original numerical and error cases, and comparable observed CPU/wall-time measurements must pass on newly built images before runtime qualification. This source package does not inherit any parent image identity.

## Partition and full-body preservation

The fixed partition moves 22 complete original functions into the new last core unit. Their actual original core indegree is zero and none is imported by Owner. The remaining unit membership is preserved except for the corresponding forwarding functions. Every core definition remains exported, every original definition occurs exactly once, every call has an exact provider ABI, and every module dependency is forward in provider order. All scoped function dependencies are acyclic.

The original `build_portable.py` is unchanged. Its private-core, duplicate-definition, complete-body, complete-ABI, source-size, function/signature, instruction, block, argument/result and object limits remain enforced. The fixed packing limits remain 65 definitions, 3,600 instructions and 1,000 blocks; signatures remain bounded by 256 and total objects by 64. The existing source check-only link-size bound and the separately qualified native streamed-linker bounds are not conflated or raised.

The 26,483-byte Owner and 23,515-byte RNG modules remain byte-identical. No optimizer, tensor, gradient, default-scalar, Saved-error, public ABI, fixture, reference, comparison, or Owner transaction body is replaced with a Python implementation.

## CPython production entry

Run the source gate with the exact immutable repository inputs and a fresh output directory outside the source checkout:

```sh
python3.12 -I -S -B tools/current_runtime/main3884_call_forwarders_source_v1/prepare.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3884-call-forwarders-source-preflight/prepared"
```

The wrapper first verifies all 118 fixed inputs and invokes the complete unchanged current3884 `prepare.py` in the same process. That original producer reconstructs its exact parent and candidate, runs its original structural/SSA/call checks, emits the original 63 units, and runs the original check-only builder. Its false 40,265-call prediction is retained in the complete report.

The new composer consumes that actually reconstructed parent, verifies every original full-body fact and old unit identity, performs all exact edits and both inverses, recomputes every candidate fact, executes the unchanged structure/SSA checkers for all 3,936 scoped definitions, and binds every original call/result ABI. The derived partition then emits the fixed 64 units. Finally, the unchanged builder independently checks every complete unit and aggregate without executing a compiler or native program.

The source lock covers every package file. Both the parent and candidate input bytes are reread after execution. Complete reports are retained with ordered UTF-8 sidecars of at most 900,000 bytes. The source preflight records full input custody before and after execution and exports bounded, hashed complete reports. Its result remains source-only with a null native image and runtime qualification on HOLD.

## Reproduction artifacts

- `model.json` records all exact call-name changes, complete forwarding bodies, 22 moves, complete groups and full call graph.
- `compose.js` and `derive.js` preserve the hosted source derivation and emitter.
- `composition-report.json` retains every complete body identity, source offset, call-edit coordinate and inverse.
- `facts.json` and `complete-plan.json` bind all actual source bytes, ABIs, costs and providers.
- `parent-facts.json`, `parent-plan.json` and `parent-inputs.json` bind the complete original producer lineage.
- `source-index.json`, the five complete source parts and all 64 unit bodies preserve the actual candidate source.
- `compose.py`, `prepare.py`, `partition.py`, the unchanged builder and original checkers provide the independent CPython producer.

Historical source-only results, rejected predictions, interface-alignment drafts and actual failures remain separate immutable evidence. No actual ELF, stack, numerical or performance pass is claimed by this package.
