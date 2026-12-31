# Scalar unit 24: actual compiler diagnostic

The original fixed compiler b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f compiled the single changed unit in 0.282979059 seconds, exit 0, both output EOFs, empty stderr. The diagnostic retained the original 120-second native call timeout, all fourteen source/object/image/stack caps and nice 19. Its per-process address-space limit is recorded explicitly; no aggregate MemoryMax admission is claimed.

The complete restored package contains 112 physical files: 110 profile-bound files, PROFILE.json and the complete build wrapper. The private copy changes exactly the aggregate runtime, unit 24, the source manifest and the profile; all other 108 physical files and the original parent package remained byte-for-byte unchanged. The original check_sources validated all 4,482 core bodies and all 64 units. Source units 00 and 25 were unchanged.

The unit's actual ELF .text decreases from 124,943 to 123,947 bytes, saving 996 bytes. purescalar_type_v1 saves 595 bytes and purescalar_default_command_value_v1 saves 401 bytes. No other function changes size. The original complete stack inspector checked both full objects and all functions. The new object is 171,368 bytes with SHA256 70676ebf15d993baea5548b11639152ac29b88cb1e10bed4d5441dbf544195e4.

Whole-runtime source counts are 4,482 functions, 44,482 blocks and 210,571 assignment instructions. The builder counts assignments; the independent source checker also counts terminators. Therefore its extension-only count of 219 to 215 total instructions is compatible with an increase of eight assignments in the whole-runtime manifest.

The 996-byte saving does not close the original 5,576-byte text overflow. Other candidates require exact combined layout and a new original-budget complete build. This diagnostic ran one compiler process, no linker, no runtime image, and no Torch. It establishes neither a fresh65 gate nor a machine64 or live Owner gate.

## Complete custody

The 11,554,880-byte ZIP contains 129 files and 40,320,363 decoded bytes. All member CRCs, SHA256 values, Git content identities and EOFs were read. It includes the entire private source package, complete before/after inverses for all four changed files, original and new objects, the exact compiler snapshot, complete old/new object inspections, requests, resource observation, output and terminal. Fifty-nine transport parts retain the whole ZIP. The separate NEW_OBJECT_TRANSPORT.json provides the exact new object for bounded reconstruction.

The whole source-equivalence proof is a separate completed delivery, ledger 20bb1ecb48d5344d97244a8d84770f1630cd8d6a. Original f16 image qualification is not transferred to this candidate. Original profiles and all global qualification counts remain unchanged.
