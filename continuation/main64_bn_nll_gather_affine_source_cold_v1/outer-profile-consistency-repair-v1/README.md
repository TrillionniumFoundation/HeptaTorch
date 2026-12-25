# Fixed materializer-profile equality in the 4400 outer workflow

This candidate repairs one exact string comparison in the complete outer result reader. The unchanged current materializer returns `main64-bn-nll-gather-affine-observing-source-v1`; Q already requires that value. The previous outer complete_result still required the historical shared-UA materializer profile.

The new outer keeps the strict equality and uses the real current materializer profile. It is exactly 11 bytes longer. Every other byte of the outer is preserved, including 14 complete unchanged functions. Q, QI, PF, M and all SOURCE/cache programs remain byte-identical.

## Complete binding cascade

- The complete W changes only `files`, `programs`, and `full_file_bytes`. Both workflow-program descriptors use the new outer identity; the exact descriptor sum is 134124721 bytes across 1068 files and 161 Python programs.
- The actual YAML changes only the three W SHA256 shell arguments: preflight, supervise and emit. The outer argv uses the same canonical program path. The inline PF, checkout lists, current/retained roots, name, concurrency, seven steps and all other YAML bytes are unchanged.
- The original 536 roles, 209 priorities, 25 required whole roles, 2 MiB console gate, 16 phases, all 14 limits, 600-second SOURCE budget and 211/249-minute workflow budgets remain unchanged.
- Complete literal forward and reverse transformations recover all three original whole files. The D also retains both complete_result functions and every complete function identity.

## Review and activation boundaries

The earlier tail no-blocker conclusion is corrected by the separately preserved context/profile addendum. Its workflow-name analysis found no historical GITHUB_WORKFLOW-name equality gate. Historical READY and peer objects are retained unchanged.

All candidate code was handled as bytes and statically reviewed. No Python, SOURCE, compiler, linker, fixture, actual reader or closed entry was executed. No logs or artifacts were fetched and no refs were written.

The independent small peer is pending at this READY. The separate observed 600-second SOURCE timeout remains unresolved by this profile correction. This candidate does not claim runtime fit or successful cold execution. Activation remains on hold.

## Publication shape

`payload` contains only the review records and safe before/candidate aliases. `activation_payload` identifies the three canonical execution paths for root's later atomic publication. The candidate aliases have the same complete bytes and identities as those execution objects. Root is the sole ref writer.

## Canonical candidate identities

- Outer: continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-source-adapter-v1/workflow.py | db25c825f537964b6b507a70e4cc09741b5a5348 | 43737 | d4e53f7e29beeb1e040f9a9395603773564142eb9e53357517eb0008de5ba486
- W: continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-source-adapter-v1/workflow-input.json | 0fbd048fbbd85e725d7b28c4b4a8b9b405c99780 | 419126 | 1d032bf2db1ecc92d19790b0c0bb9328493922fe4dd024e595540e9f271d4e52
- YAML: .github/workflows/hia-main4396-observing-source-two-cold.yml | f198749d9edd1a5de82c9ed64242dbef2ce935f3 | 256611 | 39d99787ed5a952c1d827d3679504e65cafc79a173cb0b97c99e8168b5a77400

- Full derivation: continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-profile-consistency-repair-v1/complete-repair-derivation.json | afeab4b9ef9770c84befc9fc23d5bc2725292bd6 | 56066 | ae75a2d8162ac8e3ce6f98f6f2332f75837f6ab065741782d0b7b5f3a0b68b4f
