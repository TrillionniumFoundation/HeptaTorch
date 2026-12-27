# Complex32 literal import and logical export warnings

The delta changes TensorSession.from_bytes and Tensor.to_bytes in each frozen canonical/matching client. All 82 HIA source members and the other 26 clients remain unchanged.

The original reference uses torch.frombuffer for nonempty seed bytes and torch.empty for an empty seed. A nonempty import now omits the allocation warning; an empty import retains it. The original raw conversion, integer requires_grad guard, literal command builder and native wrapper remain intact.

The reference snapshots logical bytes using detach().contiguous().reshape(-1).view(torch.uint8).tolist(). A noncontiguous complex32 export therefore has the allocation warning. The client now emits that original warning after the original read-only logical export succeeds and releases its session lock. Empty tensors and singleton dimensions use contiguous-layout semantics. The unchanged _values method retains native-read error priority and the original request sequence.

The warning text/category/helper, set_warn_always, shared once-state, and original comparison/capture filters are unchanged. This does not filter or rewrite observed warnings.

The actual pure CPython model checked all original 318 records: per role 1,128 literal calls, 10,469 logical exports, 122 differing warning fields (74 seed and 48 output), and 36 boundary controls. It compared original literal command serialization and original logical-export calls. This is source/model evidence, not native qualification. The original native result remains 235/318 matching, 83 differing, 277 fields per role.

The first model failed because its adapter used public bool as an internal module attribute. The second model changes that expression to bool_dtype; product methods were identical. Both executions and the full revision are preserved with complete actual streams, all 28 client before/after bytes, and exact source/reference identities.

Portable record verification:

    python3 -I -S -B VERIFY_RECORDS.py

Exact client materialization from a frozen parent assembly containing client14 and canonical-client14:

    python3 -I -S -B APPLY_CLIENTS.py --base-assembly /path/to/assembly --output /fresh/output

The apply checks all 28 complete preimages and writes two client directories plus REPORT.json. It does not copy or edit HIA. Any other client changes require explicit composition; unknown preimages are rejected.

Original full numerical records are in validation/r47-case397400-v2-original318-actual-v1, immutable tree449fac624c77d90ad2784220486b5d1b48f05cec. Large original Owner/wire files remain at their original paths. This package preserves source/model records and never claims a new native pass.
