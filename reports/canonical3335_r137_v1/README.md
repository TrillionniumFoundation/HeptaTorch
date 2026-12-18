# Actual canonical-interface cold builds and original admission

The final 3335 candidate was rebuilt twice with all 29 expected object hashes and the expected native image fixed in the manifest before either compilation. Both real builders were named tools/current_runtime/build.py and recorded their actual full source as an input. Both complete original admit_build calls passed with 129 whole input bindings each.

The source remains 10930800 bytes / 07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad. The native image remains 12349440 bytes / f54485d093ba3cf23b19719e3d4999ba1df3fd02244729ba8af0e8e5afbe016d. The exact manifest is 8148 bytes / 6afb6c6c7d6af8ee10d579b390a7e11a762119917bba6aa50460e68cb0d6b5e8. Both builds freshly compiled 29 units and linked once, with no object reuse.

All 94 products and their modes reproduce between the two builds. Compared with the previously qualified 3335 image's cold build, all 93 non-manifest products are identical, including the entire HIA source, all objects, both native tools, complete linker request and final executable. The sole changed product is the actual manifest containing the newly fixed expected-object/native identities. Both manifests' runtime and unit source records are preserved exactly by the preparation gate.

The complete original builder and its four precise transformations are included in tools/current_runtime/canonical3335_r137_v1. The original canonical qualification differs only in its separately proven Image16 linker identity; the entire admit_build function is byte-identical. Its real checks include the current manifest bytes, actual build.py identity, every unit source and object, complete ELF stack inspection, global call-path bound, compiler/linker process EOFs and exact linker request. No post-hoc build record edits are used.

Durable job 1a286ceec3d-774e-3de2 authoritatively exited 0 with complete durable untruncated stdout of 1893 bytes and empty stderr. The exact launch request was POSTed and completely GET-compared as Git blob 471327138ad2b7309f49fb79db9d23a8a36311c2 before launch. All native, admission, preparation and outer records are preserved here.

This closes the frozen-manifest and actual canonical-builder provenance prerequisites for running the original application suites. It does not itself execute those workloads, change the default runtime, register global acceptance, or claim the full PyTorch rewrite is complete.
