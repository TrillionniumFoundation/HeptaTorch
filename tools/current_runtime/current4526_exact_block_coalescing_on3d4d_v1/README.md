# Exact block coalescing on the fixed 3d4d package

## Result and scope

The new source candidate is runtime **fdee6a3ebe44b766783b1164a2ba7a1392e0702d46a65eb128a6961e0bf46b71**, 15,853,498 bytes. Its complete113 package retains all4,526 public function ABIs and all64 original partitions. The original builder observes **4,526 functions, 44,598 blocks and 209,841 instructions**. All14 original limits are unchanged.

This transformation coalesces18 alpha-equivalent blocks in12 functions across9 units. It reduces24 static operation copies (10 call,11 const,3 compare.eq). Every dynamic path still executes the same ordered operations and calls with corresponding typed values. The independent relation includes cycles/nontermination and preserves first traps; block-label/debug identity is outside its stated scope. It does not delete a dynamic call or memory operation.

The entire scan3920v1_24 unit, including all98 of its functions, is excluded and remains byte-identical to3d4d. The complete original runtime and every changed unit have an exact byte inverse. The independent restorer imports neither producer nor optimizer and reconstructs all113 files from the original3d4d package plus the full relation.

## Actual checks

- Complete4,526-function census: exit0,7.142023 total child CPU,7.298480 wall, original60CPU/90wall/2GiB address-space bounds.
- Finite controls:8 valid relations,22 semantic mutations with updated complete pins rejected,38 original-VM before/after observations. These include memory/calls/first traps, SSA shadowing and a manual cyclic relation. Total child CPU0.327616, wall0.353799,10CPU/15wall/256MiB.
- Complete source construction: exit0,5.842082 total child CPU,6.045217 wall,60CPU/90wall/2GiB.
- Independent whole113 reconstruction and original64 gate: exit0,3.892065 total child CPU,4.009300 wall,60CPU/90wall/2GiB.
- Both proof transports:12 canonical base64 parts, strict full zlib EOF/hash/cap inverse,0.288841 total child CPU,1.324724 wall,10CPU/15wall/256MiB.

## Unique new native execution

The new native run was session8915 in source/nativefdee6a3e-exact-blocks-local-v1. It completed once with exit0 and both stream EOFs in171.021739 seconds. All64 objects were compiled freshly and one linker ran. Every original120-second per-tool limit,600-second overall bound,4GiB per-process address-space limit and all14 caps remain unchanged.

The resulting image is16,769,024 bytes, SHA256 **1741fec39d4ac9152d1028b6b699f7900d1039b2a563a262ac37abb073c1136c**. Allocated headroom is8,192 bytes. The exact original linker section-placement reader observes code end16,766,616, data extent0, and2,408 bytes of padding. Compared with3d4d, actual code end decreases2,224 bytes while image file length stays unchanged. Another1,688 bytes of code-end reduction is needed to remove the next4KiB page.

The local run explicitly does not establish aggregate-cgroup qualification, full SOURCE/Core admission, whole-machine-reader qualification or execution of public applications on this new image. The original3d4d application and MACHINE results retain their own exact identities.

## Complete preservation

The native capsule includes every204 original native output files, both exact native controllers/derivation records and the manifest:207 ZIP members,92,379,003 decoded bytes. The16,056,015-byte complete ZIP is split into82 canonical carriers. Whole member CRC/SHA and before/after original physical identity checks passed without rerunning a native tool or image.

The complete source and census relations are independently transported in12 carriers. Their full decoded JSON retains every original function row, all changed complete before/after bodies, all independent block relations, complete64 unit pins, manifests and profile inverse. Reconstruct the source with RESTORE_COMPLETE_BLOCK_CANDIDATE.py using the fixed parent package. Parent whole source/native ledger: d60089f3e26e265bfda3cd9b56a86bacb73f700f. Parent finite application ledger: b12e5aa8ffeb8b3c809ec906e22f852a2f0dbc43.

The new control source and complete before/after derivations were frozen before their corresponding execution. A read-only diagnostic initially requested a nonexistent changed_functions key from the census (the actual key is changed_bodies); it changed no source. One multi-file read transport split a JSON line; the incomplete body was not frozen and the complete individual reread was verified. No application, source-construction or native job was repeated to repair those read-only diagnostics.
