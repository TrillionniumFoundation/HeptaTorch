# Actual F32 double-matmul graph admission on FMA3351

The source change admits dtype0 alongside the existing dtype4 in exactly ranknf64double_inner and ranknf64double_inner_node. It preserves all3349 other functions, including the corrected fused tanh VJP, and all21 frozen typed arithmetic, layout and allocator bodies. Every original predicate except the intended dtype admission remains byte-identical. The complete source inverse passed.

Two real cold builds passed, each29units. All94 complete build products matched. Source10970992/SHA256720e838403b0d1940ae6818030e6bf510f08fd292a77c4261d25415c19130385; native12386304/SHA2563d21f227cf5d248db6b4f0f3e4c66cf245e0273f8c12d508750250498275b188.

The unchanged38-file frozen double16 observer completed all16 actual cases: rank5/rank64, left/right/shared/two-inner matmul graphs, and both57/58 backward ABIs. It observed1220frames and2440complete Owner endpoints. All public forward operations, two backward cycles, held gradients, after-free responses, full rollback and release assertions passed. The actual controller exited0 with complete child streams and no cleanup error. Complete observation report is4979476bytes/SHA256360e29969815c2146da0827d6f5b19a8624674e001d5091ff81b05d00064382d.

The independent30-file fixed-Torch double16 reference is unchanged from its frozen source capsule. Its first absolute-executable launch is confirmed as desktop job1a2875d9645-774e-430e, request digest473ca2f31baa37b247f6b3944d2fc5645e6c66d483f910a8f0a956738e5ddf05. An earlier relative-executable request was rejected before a job was admitted. Status and stream reads later hit SSH deadlines; the job has not been replayed and its completion is not inferred.

The local execution environment went offline after complete paired-cold reports, first-build metadata and the actual native controller terminal had been read. Those complete records are preserved here. The full4.98MB native observation, full raw native frame archive and final Torch numerical/custody join still require recovery/readback. Native observation success alone does not establish numerical equivalence. No default runtime or global qualification counter is changed. The accepted domain remains this explicit contiguous2x2 double16 population; arbitrary layouts, broadcast and all PyTorch behavior are not claimed.

## Completed actual fixed reference

The original confirmed reference430e subsequently completed with authoritative exit0, complete durable2404-byte stdout and empty stderr. All16 actual fixed-Torch cases and all original11 provenance predicates passed; complete523727-byte native-reference.json was retrieved in eight version-bound chunks and independently SHA256-checked. The original29029-byte custody coordinator report,2341-byte controller report and1522-byte process terminal were also retrieved as complete bytes, with their whole-file hashes verified. Before/after private custody hashes remain identical to the original0e033c51 manifest. The earlier read timeouts remain preserved as transport outcomes. No reference was replayed.

The full native observation/raw-frame archive still needs recovery after the local environment went offline. Accordingly strict native/reference tensor comparison and full private-manifest transport remain pending; numerical qualification stays false.
