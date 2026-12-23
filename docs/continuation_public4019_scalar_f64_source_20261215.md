# Public Tensor reductions, scalar indices and F64 collector composition

This change integrates the public4019 reductions Runtime with the existing scalar-index implementation and the export-closed two-cold native build. It adds two SOURCE workflows. All changes remain pending actual CPython and native execution until those workflows and the later numerical collectors pass.

The canonical SOURCE fixture is eee4a640e24ab5da889545eaabc6ca01bc7282fd; the shared build fixture is d54737006eef1475f8eb9ae21c19581d671411fc. Both public numeric collectors have their own separate fixture and preserve the canonical SOURCE binding. The original public mean and public11 suites retain 452 planned comparisons, 100 native controls and 10 empty-Owner proofs.

Root independently replayed all seven composition routes, three scalar helper routes, three scalar insertions and both collector SOURCE routes forward and backward. The 9,748-byte original native admission body, 19 complete SOURCE checker definitions and the complete bounded emitter function region are unchanged. All six embedded Python sources match their full workflow bodies. The independent public collector review additionally replays the four complete collector/fixture routes and verifies 61 preserved function regions.

Root checked 513 distinct paths including publication-only proofs and review handoffs against the current Git tree and proposed files. All readable bounded blobs were verified completely. The unchanged 2.2 MiB wheel inventory uses its retained prior full readback plus a fresh current-path binding. The two workflows have exact 485/503 input paths without broad directory triggers. The collector SOURCE gate compiles 196 Python inputs, actually calls the original 155-program preflight, then runs both current SOURCE collectors with the original deadlines and controls.

The unified numerical workflow is being prepared to reuse the same two cold builds for six collector calls covering seven finite suites. Numeric acceptance and the canonical operator, derivative and contract registries are unchanged by this SOURCE integration.
