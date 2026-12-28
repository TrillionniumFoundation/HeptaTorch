# Getter32: complete original65 machine and stack readback

The complete record-only reader passed in **12.0394170100044 s**, using the original **180 s / 2 GiB POSIX address-space** profile. It did not execute the compiler, SOURCE model, or native test cases. The existing cold build was published at `9289112a21a58998c34cf99a9cee4379698124ed`.

All 35 original package files were read back from Git by the root reviewer, including four ordered UTF-8 slices that reconstruct all **3,744,426 bytes** of `COMPLETE_ORIGINAL64_STACK_RECORDS.json` without JSON reserialization. The full-file SHA256 is `69d72ceda11cf9b983361bf6fb95077e0d89e2a9263d1950fb6e50521b39dbd2`.

Root independently recomputed every one of the **8,344 function-instance path values** across all 64 objects, resolving imports to unique exports and rejecting a cycle. The maximum path is **459,408 bytes**, and the required stack including the original 4,096-byte reserve is **463,504 bytes**. These values exactly match the actual original65 build.

Root also checked all 32 complete source bodies, the complete new machine-code hex and hashes, decoded all stack-frame allocation prologues, and matched all external call targets. The 28 direct forwards have 162 code bytes and 640 frame bytes each; the four owner-reader forwards have 278 code bytes and 688 frame bytes each. The 32 selected bodies total **30,144 → 5,648 code bytes** and **31,744 → 20,672 frame bytes**. The actual linked image is **16,732,160 bytes** (`b816ee7fe2e66f1ee99fee671d94ef4f89248a4dc445f69e063d5b58a80d036b`), leaving **45,056 bytes** under the unchanged 16 MiB limit.

The complete 22-edit reader inverse was checked in both directions. The original runner, independent 4,962-byte stack inspector, and full 3,503-byte original65 verifier remain unchanged. All 14 original build limits are retained. See `ROOT_REVIEW.json` for the exact checks, `MANIFEST.json` and `LOCK.json` for raw identities, and `COMPLETE64_TRANSPORT_INDEX.json` for ordered reconstruction.

This packet closes machine/stack readback for this exact SOURCE and image. It does not add production verifier entries or claim completion of the full PyTorch rewrite. Behavioral qualification is recorded separately by the actual native runs and their complete record collector.
