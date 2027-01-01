# Combined where and empty leaf source

This package composes the complete public where promotion function with the previously tested empty leaf-gradient path, then repairs a native SSA naming collision in two added leaf-gradient blocks. The final runtime is **15,676,925 bytes**, SHA256 `7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3`: **4,483 functions /44,393 blocks /210,032 assignments**.

## Source changes and actual checks

[The where function](where/after.hepta) retains the fixed mixed-type handling, including Bool/Float and Half/Float promotion. [The final empty leaf function](empty-leaf/after-alpha.hepta) uses unique variable names in `allocate_nonempty` and `allocated`. Its operators, calls, constants, types, branch targets and argument positions are unchanged by this naming repair.

The original whole-unit compiler rejected the preceding empty-leaf body. Three independent diagnostic fixtures returned **2, 0, 0** for the original function, the renamed function and the renamed complete unit. The complete new unit passed the original machine-object inspector. Both whole function versions and the complete two-block inverse are retained.

The two source constructors each read the fixed 113-file parent, change only runtime /one unit /manifest /profile, preserve the other **109 files byte-for-byte**, and run the original complete 64-unit gate. The final constructor used **1.852 CPU seconds /1.853 wall seconds**, under the original 10 CPU seconds /15-second alarm /256 MiB. It retains the preceding complete where function and the same fourteen compiler/link limits.

## Actual complete native build

The final execution `1a2d0002151-17916-6b2` recompiled all **64 objects**, checked every object with the original inspector, and linked successfully. All 65 children exited zero; the original terminal and both durable stream EOFs are retained. Elapsed time was **18.052868093 seconds**, within the original 600-second /4 GiB policy.

The linked image is **16,723,968 bytes**, SHA256 `7c8609e3f71dbf9252c45639f48960273be3b02c8870b143d0c510da4fcee2e7`. It leaves **53,248 bytes** below the unchanged 16 MiB image cap. The original failed unit09 build remains under `native/v1`; the successful build is under `native/v2`.

## Reproduction and custody

`COMPOSE_WHERE.py` and `COMPOSE_ALPHA.py` retain their complete fixed inputs and create-only output directories. The complete function sources, 113-file profile, source/profile inverses, package member census, original process protocols and build records are installed here. The complete 113-member ZIP and every native product remain in their explicit ai395 custody directories:

- Source package: `/tmp/heptatorch-empty-where-composed4483-v2/package`
- Complete source archive: `/tmp/heptatorch-empty-where-composed4483-v2/complete-package.zip`
- Native products: `/tmp/heptatorch-empty-where4483-native-cp169-v2/native/result`

The complete ZIP and every binary product are not claimed to be fully installed in Git by this checkpoint. A rerun on a different path or host requires an explicit path-only derivative with new physical bindings.

## Independent complete machine readback

The actual original reader job `1a2d017723c-17916-888` passed every one of the 64 machine objects, their full source/call matrices, the exact linker payload and the entire final image. It independently reproduced the startup proof and complete longest stack path: **468,752 path bytes +4,096 reserve =472,848 required bytes**. All 110 canonical source/client files and all 65 native products were fully read, with input versions unchanged. CPU and wall time were **1.071 seconds** under the original 600-second /4 GiB policy.

[The complete report](machine/v1/REPORT.json), original process records, source projection, actual build binding and startup proof are installed. The base64 carrier preserves all **406,548 compressed bytes /4,034,329 decoded proof bytes**. Root independently checks complete zlib EOF, Adler32 and both hashes. The reader differs from the pinned original only in six exact identity/count/origin bindings; its complete forward/reverse relation preserves every other byte and all fourteen limits.

The original build report retains its build-only scope. The subsequent independent reader establishes full machine readback for this exact image. New combined public behavior regressions, full SOURCE/Core/Owner admission and whole-PyTorch qualification remain separate work.
