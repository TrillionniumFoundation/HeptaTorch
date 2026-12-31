# Scalar and TypeMeta full-source branch check

This isolated source check binds the complete thirteen primary files at distinct upstream commits `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` and `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The first seven files and both primary receipts are frozen under ledger `dbce4bcab779f61784084ad68b582593c860edb3`; the six additional definitions and twelve receipts are under `34d4ac3fcacfba52c0275c4fd5058362e58db361`. The files are byte-identical across those commits; this does not equate the whole wheel, binaries, or transitive includes.

## Actual result

The exact 39,856-byte controller ran in the functions V8 execution environment for 2,347 ms and returned `PASS_SOURCE_SCOPE_ONLY`. It consumes every token of 25 complete selected function bodies, binds every complete source file, derives the ordered 48 ScalarType enum values and eight Scalar tags, and checks all 65,536 possible uint16 index values. The four complete branch/write vectors preserve every index outcome. Old default-index, scalar-cache and complex-index are represented by distinct unconstrained symbolic values; failure must preserve the latter two exactly, without reading them. The successful branch is checked for every scalar dtype.

The proof contains all eight tag traces, both includeBool predicates, all 48 helper and category-identity cases, all 384 default/tag normalizations, all 3,072 two-Scalar terms and every actual source mutant. There are 3,044 opaque `promoteTypes` calls among those terms. Seven full-body semantic mutations were parsed and actually rejected, including moving conversion before assignment, clobbering the cache on failure, omitting the initial write, changing the Half complex result, admitting NumOptions, changing the unsigned tag result and omitting symbolic Bool. These are source-model negatives, not native or registry admission tests.

`actual-v1/PROOF_MANIFEST.json` identifies all twenty consecutive UTF-8 parts of the complete 3,781,564-byte proof. Concatenation must give SHA256 `9408b88bb7d4df11f2fb7d277a6f22b05f7125a22ec5d266c9b20991341d3929`. Every part was created as a Git blob and read back in full. No proof row or source body has been omitted.

## Precise state relation

A successful `set_default_dtype(TypeMeta(i))`, for i from 0 through 47, sets default TypeMeta index and cached ScalarType to i, and complex index to 8 for Half, 10 for Double, otherwise 9. The complete source first assigns the new TypeMeta index, then calls `toScalarType`. For a non-scalar index, the source error path therefore retains the new TypeMeta while preserving the old cache and complex dtype. Default-constructed TypeMeta maps to Undefined (47); it is not an example of this unsupported branch.

The stored uint16 domain includes indices that are not allocated registered objects. The check proves the branch projection at those integer representations; it does not create or validate C++ object lifetimes. The uint64 Scalar constructor is separately bound as a whole body and partitioned into the exact two adjacent 64-bit intervals, with payload preservation and no sampled-domain claim.

## Execution and scope

The local execution attempt failed before process creation with `No such file or directory`; no C++ or Python process was started for this check. The later source interpreter actually ran in V8. Actual C++ compilation, the full preprocessed header closure, linked exception behavior and message formatting, object destruction, concurrency and complete frontend qualification remain open. `promoteTypes` is intentionally represented as an opaque call here; its full value/error contract remains owned by the existing separate evidence.

This package makes no production HIA edit, adds no registry profile and changes no command. Global default qualification remains zero. Explicit R53 and current110 each identify the same two declarations and must not be added together. No native image, aggregate runtime or Owner qualification is transferred.
