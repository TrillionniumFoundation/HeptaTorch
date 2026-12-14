# Opcode212: AD-view contract and overlap with207–210

Function counts are composition inventories, not PyTorch operator coverage.

212 consumes an actual public enabled strict leaf and its public op44 differentiable view, with real graph-edge/ViewInfo ownership. The request order is `[212,1,1,view,base,seed,0,0]`. It uses the frozen read-only AD lookup and private original noAD seed validation. It never clears existing AD fields.

|Opcode|Native operands|Geometry and numerical scope|Seed alias|
|---|---|---|---|
|207|noAD,F32/F64/Half/BF16,rank0–64|Canonical C base; conservative nonoverlapping view in visible base; admitted empty derivatives|Allowed|
|208|Same noAD states|Canonical base; positive-stride repeated-address or conservative maybe-overlap view; original typed multiply/add order|Allowed|
|209|Same noAD states|Conservatively nonoverlapping noncanonical base/view; holes/singletons/outside-base projection; empty derivatives|Allowed|
|210|Same noAD states|Input multiplicity division; input≤256/view≤4096; conservative nonoverlapping view|Allowed|
|212|Live enabled leaf/op44 view,Half/BF16,rank5–64|Nonempty C-contiguous base≤262144; arbitrary irrelevant singleton strides; original conservative view nonoverlap and visible bounds|Refused when Storage or Version is shared|

212 returns a fresh independent noAD full-base gradient with canonical strides,offset0,Version0. It zeros untouched positions and copies raw16 seed words. This arithmetic overlaps207/209; it adds no wider dtype or overlap reduction.

Actual AD ownership is the addition: base/view graph references,ViewInfo,Storage and Version are fully audited through derivative export and both release orders. The shared GC/private-base gateway remain unchanged. Late transaction failure restores the entire Owner. No parent acceptance is inherited.

All original24 remain:12 supported and12 implementation refusals. Fresh Torch actually reports22 successes and2 original errors,458 snapshots/7786 fields. Ten refusals are valid Torch calculations:four overlapping-view,two noncontiguous-base,two empty-view,two seed-alias recipes. Two shape mismatches retain Torch errors. Existing208 covers equal-stride positive overlap7/19;209 covers noncontiguous base8/20. Zero-stride varying-axis6/18 need real reduction and remain refused by208. Empty9/21 and alias10/22 need a separate AD bridge to existing numerical support.212's original refusal contract stays frozen.

The24 derivative cases do not bump Version. The source preserves read-only lookup, but this set does not qualify stale-Version derivatives; separate inherited AD4 refresh tests do not replace that experiment.

212 does not pull cotangents from a tape,schedule parents,accumulate leaf .grad,merge edges or build higher derivatives. Typed op44 automatic backward still requires typed dispatch/accumulation ownership,saved-Version mutation checks,graph retention/release behavior and multi-edge tests. Full PyTorch closure is not claimed.

Primary repository basis:the complete207–210 README/HIA components at9417890f015a84467737e4565abf0b009487eeeb and the complete frozen1555 reconstruction in this package. Historical AD4 HOLD text in old READMEs does not supersede actual common1972 AD4 qualification.
