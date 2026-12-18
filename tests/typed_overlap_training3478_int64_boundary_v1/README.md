# Complete Int64 wrapper boundary on the corrected 3478 HIA source

The actual worker executed against the complete 11,523,263-byte source with SHA-256 `e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921`. It passed all 14 original unsigned input cells and all 22 symbolic path leaves. All six original semantic mutations were rejected by the behavioral proof. No branch was discarded or left unfinished.

The three original proof modules are unchanged byte for byte. Six recorded edits adapt the complete worker to the new source population and two complete gzip parts, add the full 3478-parent byte inverse, and name the separate report. The original mutation block remains unchanged. The full newly computed proof is byte-identical to the original wrapper proof; the new execution report binds it to this complete 3478 source and its exact original parent.

Run `python3 -I -S -B tests/typed_overlap_training3478_int64_boundary_v1/worker.py` from a fresh checkout. It writes `proof.json`, `controls.json`, and `report.json` beside the worker. The published actual results are under `reports/typed_overlap_training3478_int64_boundary_v1/actual/`.

The contract covers the wrapper's ordered calls and returned values for the complete unsigned opcode, position, dtype, rank, and lookup domains. Both effectful delegates keep the full unsigned return domain. The six metadata readers are bound to unchanged whole source bodies. Valid descriptor and Owner memory state remains an explicit premise. Full argument/Owner compatibility and native numerical regression are separate requirements. This run executes neither native HIA nor Torch and transfers no prior numerical qualification.
