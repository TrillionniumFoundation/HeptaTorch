# Getter32 original65 machine readback

This package preserves the actual read-only verification performed after the one successful getter32 original64+link cold build. The original 3503-byte complete65 verification function and 4962-byte stack inspector are unchanged. No compiler, linker, native executable, Torch, or semantic model was executed by this readback.

The actual original runner completed with exit 0 in 12.0394170100044 seconds. It retained its original 180-second wall limit and 2147483648-byte POSIX address-space limit; it explicitly claims no cgroup limit for this read-only process. Its preceding create-only control preparation completed in 0.1156570710008964 seconds.

## Measured result

All 64 source/object pairs and the complete original65 input/output chain were reread and verified. Every native stack path was recomputed using the original inspector. All 32 complete getter bodies were bound to their exact specifications and actual owner source before measuring their complete machine bytes.

| Getter form | Functions | Bytes per function | Decoded frame bytes |
| --- | ---: | ---: | ---: |
| Direct call to canonical getw | 28 | 162 | 640 |
| Existing object_address and so_uget with exact offset conversion | 4 | 278 | 688 |

The original 32 bodies each occupied 942 text bytes and a 992-byte decoded frame. Their combined text changed from 30144 to 5648 bytes, a reduction of 24496 bytes. Their combined frames changed from 31744 to 20672 bytes, a reduction of 11072 bytes. The original spec/body differences are preserved in full, and every new function's complete machine bytes are included as hexadecimal.

The linked image is 16732160 bytes with SHA256 b816ee7fe2e66f1ee99fee671d94ef4f89248a4dc445f69e063d5b58a80d036b. The original 16777216-byte limit leaves 45056 bytes. Maximum stack path remains 459408 bytes; required stack including the original 4096-byte reserve is 463504 bytes; sum of all decoded frames plus call overhead is 9047888 bytes.

## Exact records and scope

All small original files are preserved verbatim, including original JSON number spelling. COMPLETE64_TRANSPORT_INDEX.json describes four raw UTF-8 byte slices of the original 3744426-byte COMPLETE_ORIGINAL64_STACK_RECORDS.json. Concatenating those four files in the listed order yields SHA256 69d72ceda11cf9b983361bf6fb95077e0d89e2a9263d1950fb6e50521b39dbd2 and Git blob identity c8c76e261835e5a951464853aa73a1ac690456eb. The transport operation does not parse or reserialize JSON.

All 8344 per-function stack paths in that complete record were also independently recomputed from its full 64-unit call graph during packaging, and every included getter hex payload and frame was checked again. This does not execute machine code.

The full source/cold binding and complete genuine 600-second/4-GiB cold records are preserved separately in validation/r47-getw32-original65-actual-v1. This package includes its exact completed endpoint for downstream binding; the native image, object files, SOURCE proofs, and large inverse archives are referenced by exact original identities and are not duplicated here.

This machine record package grants no behavior-test score. Earlier getter25 or afcab behavior qualifications are not transferred. The complete new SOURCE and new cold execution have their own original authority; subsequent 344 or 3043 runs must retain their own exact population, comparison, resources, and actual records.
