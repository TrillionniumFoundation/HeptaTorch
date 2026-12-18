# Broadcast168 fixed-reference source preparation

This checkpoint constructs literal input recipes and complete provenance. The frozen pure input producer actually returned exit 0 (5f6dfb). It did not import or run Torch, the reference worker, COLLECT, a runtime observer or native code. The completed reference capsule is a later source step.

The full action census is 168 cases, 480 events, 444 backward calls, 15 declared Saved/freed errors, 24 mutation actions and 12 release actions. The 120 geometry cases are ten geometries × four operations × left/right/both gradient flags. The 48 lifecycle cases cover release, left mutation, right mutation and freed graphs for every operation/flag combination. Release recipes preserve all four original actions, including all three backwards. The earlier 468/432 estimate was corrected before the fixture was produced.

The ten geometries are original row/column, original vector/scalar, an extra leading dimension of size one, rank-three cross expansion, rank-four cross expansion, transpose, gapped strides with offsets, zero stride, scalar/vector in the reverse order, and a [16,1] × [1,16] output of 256 elements. Shapes have positive dimensions, rank at most four and input/output element counts at most 256. Every declared physical address lies inside the literal input bytes.

Original96 cases 84, 90, 85 and 91 map to new IDs 2, 8, 14 and 20 respectively. Their entire rows are retained in provenance; only id and the explicit current scope differ in these four rows. The multiplication vector/scalar left-gradient case is labeled as an existing-route regression. No reference tensor values, Versions or layouts are synthesized.

The original 46-file source packet is retained as full bytes. Primary fixed215 InputMetadata and ExpandUtils source files are included for the reduction-domain review. Extra leading dimensions, including size-one leading dimensions, enter sum_to; actual gradient values and Versions remain to be observed by the unchanged collector in a separately authorized future reference execution.

The source-only population construction does not grant native, whole-runtime, current-installation or default qualification. The old reference population and all historical evidence remain unchanged.
