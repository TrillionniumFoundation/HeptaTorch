# Current adjoint model integration

The complete current adjoint relation retains the original model and VM and reexecutes all **1,115 original checks**: **1,100 ordinary cases, 10 expected failures and 5 original mutants**. It also retains **745 complete historical trace matches** and passes **17 additional independent relation negatives**.

Actual job `1a2c0a78bbc-49c7-12ffd` passed in **15.840704 seconds**, using **9.085024 CPU seconds** and **265,408 KiB maximum RSS**, within the frozen **30 CPU / 60 wall seconds / 2 GiB** diagnostic profile.

## Complete relation

The current semantic runtime is `d259a980…` (15,708,918 bytes). The relation reconstructs the complete current model base and admits exactly five result fields for normalization: runtime identity, specification identity, and the changed primitive's complete byte count, SHA256 and body. All other result fields must equal the entire preceding e09 result. Its original two source-identity changes to the historical result remain separately checked. The scalar primitive relation covers dtype tags **0 and 4** with exact symbolic operands, callees and return flow; the added complex32 branch receives no qualification from this scalar relation.

The root reviewer decoded both complete zlib payloads (**2,297,863 bytes**), compared every result field using lossless numeric tokens, checked all eight scalar callee bodies, and verified the original process receipts. Whole original compressed and decoded bytes are preserved without JSON reserialization.

## Contents and scope

`controls/` contains all four frozen controls. `actual/` contains the actual report, complete composed specification, all 17 negatives, input/output readback, complete model result and complete relation proof. `receipts/` preserves the original MCP text. [ROOT_REVIEW.json](ROOT_REVIEW.json) records exact scope and identities.

The separate 7,433,835-byte whole-source relation remains referenced by its actual host path and SHA256; it was fully read and checked by the actual diagnostic controller, and its 32,818,875 decoded bytes are not embedded in this packet or claimed as downloaded by the root. This model diagnostic is not the complete physical SOURCE execution, native numerical execution or full3043 qualification. Those gates continue on the canonical page-cursor endpoint.
