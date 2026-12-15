# Complete retained-graph Add92 gate

This package retains all 92 fixed inputs, 64 supported cases and 28 explicit native boundaries. The full numerical, 17-field gradient snapshot, Owner, lifetime and failure rollback predicates are unchanged. The production GC successor and both complete 2280/2230 parent pairs remain bound through the complete build reader.

Run python3.12 -I -S -B tests/cross_family_add_v2/run.py with --binary <2281 native/heptatorch>, --build-report <2281 native/build.json>, --reference <complete fresh92 collection>, --original-package <fixed tests/typed_view_vjp_common_v1>, --supervisor <fixed tests/current_runtime_process.py> and --output <new directory>.

The authoritative full run1a27a924fbd-10ced-1df71 passed with 452 backwards, 452 late rollbacks, 6,668 frames and 22,056 Owner observations. The pure reader consumed all 3,075 raw files and checked 164,152 snapshot fields. See [the complete qualification and exact remaining scope](../../reports/cross_family_add_v2/README.md).
