# High-rank lowprecision Adam: scoped planner repair

The new candidate is runtime `fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80` (16,095,469 bytes), with 4,627 functions, 44,985 blocks, 212,917 instructions and 64 source units. Its complete 113-file package is derived from the exact `03f1578b` parent that already includes the held-release repair and the Adagrad alpha repair.

## Actual cause and minimal implementation

The prior `bcf7293f` native cohort completed twelve cases, with eight complete successes and four rank5 failures at the first Adam step. Replaying the first 138 original legal public frames reproduced the status9 response. The original source VM reached `owned_adam_plan_group`, whose original `private_tensor(node3, incarnation3)` returned zero after the scoped high-rank preflight had succeeded.

The repair changes one callee in the complete `adam_scalar67_step_loop` body to `adam_rankn_lowp_plan_group_v1`. That new function is an exact clone of the original eleven-block, 39-instruction `owned_adam_plan_group`, with only the function name and its private-tensor callee changed to the existing scoped `adam_rankn_lowp_private_tensor_v1`. All argument order, reads, writes, control edges and other calls are retained. The original planner and the scalar64, scalar65 and scalar66 callers remain byte-identical. The global private-tensor and ownership predicates are unchanged.

Only unit26 changes. The other 63 units and all 4,626 existing signatures are preserved. Unit04 and unit18 retain their exact 256 declarations; the parent held-release and Adagrad repairs are included. All fourteen original limits remain unchanged.

## Complete restoration

The four `scoped-planner-proof-v1/part-*.json` files reconstruct the complete 238,210-byte zlib relation. The decoded 1,347,503-byte proof contains both full-body relations, complete old/new unit26, PROFILE, manifest and ENTRY, and all 113 old/new file pins. The original runtime is transformed by the one full-body replacement and one full-body append, with a complete inverse.

Run the portable restorer against the exact complete `03f1578b` parent:

```sh
python3 -I -S -B RESTORE_SCOPED_PLANNER113.v1.py \
  --parent /absolute/path/to/exact-03f157-package \
  --frozen /absolute/path/to/scoped-planner-proof-v1 \
  --output /absolute/path/to/a-new-output
```

The actual independent restoration passed under the original source limits and ran the original complete 64-unit source gate. The resulting PROFILE is 33,807 bytes, SHA256 `b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0`; the ENTRY is 11,421 bytes, SHA256 `84dcaa627c5daa7f3700430dfdba9d2ec5872bb81b2e7e383df6121a422666d2`.

## Distinct observations and retained failures

The original legal-prefix native capture passed. The original VM reproduced the first rejection, then its diagnostic descriptor reader failed; that original process remains FAIL. The first repaired VM attempt passed the planner but lacked the original `round_f16` provider in its model input and remains FAIL. The second repaired VM included the complete unchanged `round_f16` and `round_bf16` providers from the fixed rng03 source and passed the original legal request. No damaged Owner or malformed wire was generated.

The new source construction and independent restoration passed. Source-owned native session83016 and MACHINE session37865 passed separately. The image is 16,654,336 bytes, SHA256 `992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb`. The complete read-only 113-source/64-object/65-process/link/image binding passed in a new reader process.

The new ordinary public native session10361 completed all twelve original cases and all 108 stages against the unchanged fixed Torch reference. All 108 public53 observations passed. The original resource envelope remained 90 CPU seconds, 120 worker seconds, 150 outer seconds and 2 GiB; observed child CPU was 20.688177 seconds and wall time was 20.9025873280043 seconds. The worker and supervisor exited successfully, both output streams reached actual EOF, and cleanup completed. This cohort covers ranks0,4,5. Root's separate rank5,17,64 layout cohort is a distinct execution.

The earlier bcf cohort remains eight complete passes and four failures. Its complete 90-member custody ledger is `7829d0bbd6c7a0e56744836fac53f330f284e4f5`; no old execution record is rewritten. The new source/VM diagnostic carrier and the new application's complete raw I/O carrier are additive evidence. The core ledger can be installed before those carriers without claiming that their Git transport has already completed.

These results establish this bounded source repair and the named finite public regression. They do not grant arbitrary Owner-state, full SOURCE, aggregate cgroup, whole-PyTorch, or unrelated candidate qualification. All physical observations remain in complete original JSON files; the delivery ledger references their full pins rather than converting 64-bit timestamps through JavaScript numbers.
