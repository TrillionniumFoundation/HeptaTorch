# Query96: direct loop edge for an ordinary scanned row

This component changes the existing `native_f32_graph_external_owner_r46_v1` function in `scan3920v1_27`. After the original three ordered calls, it computes the next index with a total u64 wrapping addition. An ordinary row branches directly to `life_owner_loop`; the lease path retains its original target and arguments. The existing `life_owner_next` block remains unchanged and reachable from the two other original predecessors.

Exactly one block changes. No function, import, block, callee site or ABI is added. The static assignment count increases by one. Each ordinary scan executes one fewer block, while a lease scan executes the same number. All original reads, calls, errors and externally visible state transitions are retained by the component relation.

## Actual verification

The finite root run passed in **1.182732011 seconds**, under 60 CPU seconds / 2 GiB / a 70-second wall alarm. It executed four exhaustive symbolic truth assignments for the two read comparisons. Calls are opaque ordered events with arbitrary u64 results, and each possible call failure prefix is compared. It also executed **2304 concrete cut controls**, including wrap boundaries and all three call failure positions, and rejected **six explicit semantic mutations**. This is a typed cut-point proof with modeled calls; it is not a full HIA Owner run or native performance measurement.

The unchanged original builder parsed both real parent variants and their in-memory component results. On getter32 the unit changes **8030 → 8031 assignments**; on getter32 plus payload unroll it changes **8095 → 8096**, leaving **96** of the original 8192 slots. Signatures remain 256, blocks remain 1626, and all 4458 other runtime bodies, imports and exports are identical. The two full runtime transformations and two unit transformations have exact inverses. Applying the query change and the payload-unroll change in either order produces identical runtime and unit bytes.

The combined runtime result is 15,629,705 bytes / `011e378b43b36e08a425ce6d315d7d09bab5bede37a64e9cd9d17967567e7c44`; its unit is 697,173 bytes / `6f359e4820ef168f49d03f1d5f43a6662c933b0f46a622dff85a5ed2614438ec`. These identify the transformed source and do not inherit any earlier cold or native result.

## Records and portable use

`source/SPEC.json` preserves both complete function bodies and the exact forward/inverse edit. `source/VERIFY.py` is the independent typed region verifier; `source/TRANSFORM.py` performs only the exact whole-body replacement. The unchanged original unroll specification is retained for the two-order relation. Original root controls, report and terminal record are included. The complete 4,707,820-byte proof is losslessly encoded in `records/COMPLETE_PROOF.json.zlib.b64` with compressed and decoded identities in the original report.

`python3 -I -S -B READ_PACKAGE.py` verifies all package records and freshly recomputes the symbolic/concrete cut proof. The default reader does not repeat the original physical source parsing. The actual root run above is the executed verification; this newly packaged convenience reader has not yet been run separately.

Full physical SOURCE, fresh cold compilation, stack/image checks and the original native populations remain required for any candidate that adds this component. The original source budgets, original3043 population and performance limits remain unchanged.
