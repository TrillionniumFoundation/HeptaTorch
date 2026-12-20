# NG3951 trial transactions and semantic-error selection

This independent source package checks owner routing, the intentional semantic-error selector, the actual native publisher call chain, and storage_capacity status propagation. The frozen HIA, historical gates and default runtime are unchanged.

## Completed source results

The complete make_trial body covers failed allocation, empty-owner initialization and cloning. The full step_impl is partitioned at its actual attempt loop: all five admission paths and seven attempt outcomes are checked with typed CFG edges, SSA values, owner tokens, loans, drops and actual call arguments. Every instruction is covered. All three outer tensor_step paths drop scratch and forward the delegated owner result. Distinct tokens are not a physical nonalias or content-preservation theorem.

There are two commits: ordinary success, and a specifically selected semantic error after successful trial-header validation. Both drop the original and return the trial. Allocation failure, failed semantic header, scalar-type error and unretried ordinary error drop the trial. Retry drops the trial before forwarding the original and takes the exact unsigned maximum of each requested capacity and its hint. Neither coordinate decreases; its guard requires one to increase. This does not admit all hints.

Nineteen whole linked functions bind the byte primitives and selection equations. The semantic selector requires an exact 96-byte single command142 request, returned size64, adequate output, a precise reply header with status0, a private marker and captured code6 or10. Producer eligibility independently checks the result, status0 and context markers. The four marker words are cleared before entry. The reply producer suppresses marker and payload on nonzero sticky status. Code3 is excluded by these equations; that alone is not an end-to-end allocation-failure theorem.

The complete call ledger is rebound to all31 units. The native_targeted_grad_command closure contains1,022 functions. Of the seven specific retained_publish variants, only retained_publish_original is reachable, through command -> execute -> apply -> capture -> materialize -> publish_tensor -> retained_publish_original. All six actual connecting calls and whole functions are preserved. This does not declare other writers safe.

Five complete failure suffixes show that a selected callee returning0 is followed by a zero result and no further state write. The callee's arbitrary writes remain explicit. Conditional on actual status3 at the post-apply boundary, execute records3, exits before another node, explicitly clears the live error, then performs cleanup. All cleanup effects remain possible, while every normal result is still0 or captured3.

The full storage_capacity source has27 normal-return and4 loop-boundary paths. Its complete readonly helper closure and terror source are checked. Initial status0 plus normal zero return implies an exact write of error3; normal success1 preserves status0. Preexisting nonzero status takes an immediate zero return without writes. No universal loop-termination claim is made.

## Actual controls and preserved failure

Twenty-one complete source mutations are rejected, covering wrong dropped owners, leaked trials, decreasing retries, inverted semantic guards, missing loan ends, mutation of the original owner, swapped capacities, broadened semantic selection, changed request/reply fields, broken marker clearing, failure-state erasure, wrong captured results, wrong capacity error codes, and an unexpected readonly-helper write. A separate analyzer control retains the mutbuf in argument1 as a possible destination even when argument0 is readbuf.

The first transaction invocation failed at import under isolated Python: exit1, empty stdout,269-byte stderr. Its complete wrapper/request/stdout/stderr/terminal are retained. Its original child source was not snapshotted before this early import failure; the complete original source was recovered from the exact V8-retained initial apply_patch into failed-import-v1, with an explicit recovery receipt and no old physical-identity claim. Version2 explicitly adds its own source directory. The failed execution is not relabeled or overwritten.

## Open obligations

Actual status at each storage_capacity call in the publisher chain remains unproved. Complete single-request entry dispatch, context+72 marker provenance, all owner/descriptor and transient invariants, all48/56 hint sources, the reachable capacity set and universal retry capacity admission remain open. A caller's initial status0 is a condition still to derive, not a new assumption that closes a failure.

Stale descriptor absence, whole source33 admission, all-error rollback and default-runtime promotion remain false. The source-step4096 and guard-depth128 limits are unchanged. Explicit new loop partitions do not transfer any historical GuardVM qualification. No native execution was performed.

## Restore and reproduce

Run with assertions enabled and two new output roots:

```sh
python3 -I -S -B recover.py --output /tmp/trial-transactions-inputs --evidence-output /tmp/trial-transactions-evidence --replay
```

The reader verifies every Base64 chunk, whole XZ and raw tar, exact archive membership, complete bytes and modes. It then executes all five source programs in fresh identities and compares all five complete proofs. The separate archived independent execution is recoverable with reader-evidence-v1/recover.py and fresh output/evidence roots, omitting --replay.

The original archive contains312 files /68,122,234 bytes. Its XZ is2,344,528 bytes /SHA256 4046da7ea0cad8fa9ec61ea0ed5087a4abd554e9502be7e89faf2d5d50a3a62d. The raw tar is68,352,000 bytes /a690d1a1442bb3fe181920970025e83858e56e1ad7ce764d8b1b0018d9e26864. Complete proof and independent execution identities are in qualification.json and both transport indices. Historical physical ledgers remain evidence; no new copy adopts them.

