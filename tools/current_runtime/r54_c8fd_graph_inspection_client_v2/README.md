# Graph inspection optimization with failure recovery

This full 199,341-byte client candidate supersedes the preserved v1 preparation. Only the exact mode4/mode6 wire shape may avoid a full owner scan, and only after a successful full synchronization established a clean boundary. The default state is dirty. Every request/probe/operation/sync failure invalidates it. An epoch detects nested calls during the outer operation; a failure counter prevents swallowed nested failures during synchronization from restoring clean state.

All original 49 local controls and nine new failure/reentry controls pass. Root replayed the original-to-v2 four-step and v1-to-v2 three-step complete source inverses, including every intermediate hash. The independent GC review in `independent-v1/` explains why successful boundaries are neutral and why the earlier unconditional bypass needed a recovery guard; its exact reviewed candidate is explicitly v1. Independent review of the v2 after-source and fresh SOURCE/cold/original32/original3043 execution remain separate gates.

The original native HIA source, 64 units, 14 limits, Owner captures/replay, 3,043 cases, 24 batches, 48 children and 1,200-second/4-GiB original native limit are retained. No old source or native qualification is transferred to this changed client.
