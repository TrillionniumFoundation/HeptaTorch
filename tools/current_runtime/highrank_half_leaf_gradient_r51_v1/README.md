# Native high-rank FP16/BF16 leaf gradients

The r50 constructor/stop-gradient cast implementation leaves eight original
highrank196 identity cases failing at backward: dense/empty FP16/BF16 leaves,
ranks 5 and 6, `to(copy=False)` to the same dtype, then three explicit seed
backwards with `retain_graph=True, False, False`. This package implements the
native leaf gradient storage and accumulation needed by those cases. Its
source gate is not native qualification.

Seven new HIA functions validate high-rank half leaves and private gradients,
publish a bound gradient through the existing public reference protocol,
copy the first explicit seed into its own gradient storage, and accumulate
subsequent seeds using external rank-N strides. The first gradient version is
1; each later accumulation increments it once, including empty gradients.
The existing half widening/addition/narrowing primitives perform the numerical
operations. No Python or reference-framework numerical implementation is used.

The strict validator reuses the complete external geometry/storage/version
validator. Its zero-field bitmap checks the exact no-history fields listed in
`PATCH_SPEC.json`; it separately checks private and gradient reference counts,
the bound gradient's incarnation, full shape and dtype equality, and its
absence of history or nested bindings. No existing rank-at-most-four geometry
helper is loosened.

The ten changed complete functions are `backward_command`, `gradient_get_public`,
`rankn_descriptor_valid`, `private_tensor`, `ranknmmad3128_audit_descriptor`,
`scanad3845_grad_get`, `native_half_complex_owned_graph_type_admit_r47_v1`,
`half_dtype_audit`, `ranknmmad3128_audit_private` and
`ranknmmad3128_audit_shape`. The existing query
dispatcher is reused to stay within
the original 256 declaration limit in the saturated public interface module.
One already-unused `valid_f32` import is removed from unit 21. All other
existing HIA function bodies and all 28 public client files are unchanged.

```sh
python3 -I -S -B SOURCE.py --base-assembly BASE --base-index INDEX --output FRESH
```

`SOURCE.py` checks every one of the 110 parent files, all ten exact function
preimages, all 29 reused helper preimages, the complete aggregate/64-unit
partition, the original 14 limits, original native SSA capacity and unique
declarations, and the full source/client inverse. The tested candidate has
4,462 functions, 44,326 blocks and 211,124 instructions; its maximum native SSA
slot remains 2,047. No compiler objects or native qualifications are inherited.

`probe_native.py` checks an independent 12-case population per client: two half
dtypes, ranks 5/6/64, and dense/empty tensors. It checks all three exact gradient
byte sequences and versions, repeated gradient queries, client caching,
release and republication of a privately retained gradient, unchanged source
and seed values, audit and final cleanup. It records the complete request and
response frames and verifies the entire client tree is unchanged. Run it with
`python3 -I -S -B` and an explicit image SHA-256. A separate frozen-original
observer is required to qualify the eight original records and the full 196.

On the actual `95a3fb31175d93247df4e269fdf620d75f56835ab8e5ccef09ce62d29a5b24a9`
parent image, both native probe clients failed 12/12 at the first backward
with status 7. Development evidence, including actual failures, is preserved in
`DEVELOPMENT_EVIDENCE.json` and `DEVELOPMENT_EVIDENCE.zlib.b64`.

The first compiled gradient candidate (`e1412444`) incorrectly used the existing
gradient-only structure validator for tracked leaves, causing a constructor
metadata rejection. The next candidate (`5c8d47c2`) used the pure complete
external geometry validator plus this package's explicit AD fields. It passed
the eight frozen original identity records on each client with zero field
differences and exact wire replay. Its additional live-bound-gradient audit
still failed. The v5 ownership admission and v6 dtype/private-gradient/shape
audit admission did not close that failure; the exact rejecting audit substage
is not qualified by these development records.

The final v6 recipe built successfully with the original 64 units plus one
link, all 14 limits and fresh objects. Its native image is 16,748,544 bytes,
SHA-256 `4c076de041bf4b12346f0e0b4806f5307e1ee9df7a42e3d94f6e1944a6d5c9af`.
Both clients again matched all eight frozen original identity cases, including
all graph/value/version observations and exact wire replay. Both independent
12-case probes still failed at the first live-gradient audit with native
status 9. Their preceding gradient values, versions and republication checks
completed; final cleanup was clean. These results are preserved as failures,
not as a complete lifecycle qualification.

The earlier v6 cold attempt exhausted `/tmp` storage and did not finish. Its
unfinished build receipt and available streams are preserved alongside the
successful fresh workspace retry; no partial image was used.

`verify_development_evidence.py` verifies all 972 complete archived files,
including v3 constructor failures, v4/v5/v6 live-audit failures, the exact
original identity8 successes, complete v5/v6 recipe snapshots and the final
cold-build receipt. Run it with `python3 -I -S -B`. It verifies recorded results
and does not execute native code.

The separate `highrank_half_complete_integrated_r51_v1` successor uses the
existing shared strided gradient path instead of adding this seven-helper
set. On its own freshly built image, its independent 24 leaf-gradient pressure
checks passed, including all 72 live-gradient audits. That result belongs to
the successor's source/image, not this development candidate. Tracked casts,
strided permute views, implicit/mixed-dtype seeds, gradient assignment and full
PyTorch support are not claimed by this leaf-only package.
