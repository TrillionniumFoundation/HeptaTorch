# Conditional b753 source routing proof

This is a finite integer and Boolean review of the three complete HIA functions changed for single-gradient add and subtract. The reviewed source is exactly 11,157,158 bytes, SHA-256 `b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e`. The source transport is reconstructed in full and compared with the actual source file named in `input-config.json`.

The actual source-only run exited 0. It restored the complete fe365 predecessor and replayed all three changes forward, preserving the other 3,397 complete functions and the full ordered 3,400-function population.

## Actual checks

- All 180 unsigned equality classes for `binary.kind`: op 1/2/3/4/other, each parent dtype 4/other, and each parent requires-grad flag 0/1/other. Only four class cells enter the new add/sub single-gradient route.
- All 360 conditional classes for `node_valid.fields` and the unchanged original `f64ad_geometry` entry. The nine original non-policy field predicates and six other geometry predicates remain required conjunctions. Each false conjunction denotes at least one failed old predicate; the proof does not invent a concrete memory row.
- All 11 admitted backward routing cells, including both zero and nonzero results of the abstract negate helper. Original add/add_right/sub_negate/sub_right/multiply/division cutpoints receive the exact state, node, gradient, retain and selected-parent arguments.
- Eight source argument/route corruption controls fail actual route obligations. Source-pin, parser, unsupported-opcode or exploration-budget failures do not count as a rejected semantic control.
- All original terminal and cleanup blocks, Saved-related bodies and helper function bytes remain present. No HIA helper or tensor calculation is executed.

## Scope and premises

This proves conditional branch classification and argument forwarding at the declared cutpoints. The original prior node, seed, Saved, retain, descriptor/parent layout, shape, ownership and Version requirements still apply. Abstract descriptor reads assume the stable fields of normally admitted tensor inputs. The old later node-binding and Owner checks are not discharged by reaching the binding block.

The extra reads are not treated as a proof of memory safety or whole-program effect equivalence. The negate helper may return zero or any nonzero word; its arithmetic and effects remain outside this proof. No native program, Torch, runtime observer, debugger, buffer model or tensor math was run. No numeric qualification, family qualification, default-runtime promotion or complete PyTorch rewrite is claimed.

## Complete evidence

`reports/singlelinear3400_route_proof_r156_v1/actual/report.json` states the result and all premises. The 4,794,177-byte original `details.json` is losslessly preserved as `details.json.gz.base64`, with both compressed and original SHA-256 values in `transport-index.json`. It includes the complete 3,400-function census, original/current block terms, every class cell, every route and every semantic-control mismatch.

`actual/execution.json` preserves the actual exec tool response. That tool returns one merged output string, so no separate stdout/stderr EOF claim is made. `source-publication.json` records all complete pre-execution Git file readbacks. The locally frozen command was `python3 -B review.py --request request.json`; its actual-source pathname is explicit in the immutable configuration. Replaying in another directory requires an explicit new pathname binding and freeze; the source bytes and semantic obligations must remain the same.
