# Exact 3424: explicit retained gradients, three public cycles

This evidence records one completed hosted HIA source execution and the unchanged packet's complete semantic data review. It does not establish native or Torch execution, or coverage of every dtype, shape, graph depth, and protocol family.

## Fixed inputs

- Whole HIA source: 11,231,760 bytes, SHA-256 `fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e`.
- Reviewed count-correction packet: Git blob `f6f7154228e90569cc4c04b20089c0d1d50a720f`, 2,335,977 bytes, SHA-256 `fa275893552a226c61515b5583553ce00d05bb0653b65ef7c5bfff0a4d86bd3e`.
- Fixture 0: `f32-three-matmul-shared-internal-ancestor-explicit-nonleaf-retain-three-cycles`.
- The graph is `m = a @ b; y = m @ c; third = y @ m`, with rank-5 F32 inputs and a nonuniform explicit upstream gradient.
- The original initial allocator uses 64 slots and a 131,072-byte pool. The original growth/clone/session machinery handles requested capacity changes.

The HIA source, the mathematical input tensors, the independent reference, and the original session/engine remain unchanged. The reviewed harness corrects decoding of the original packed public-reference count; it retains the duplicate getter, the extra acquired reference, and its independent release.

## Actual completed execution

The original runner returned PASS after **349 public commands, 351 original entry attempts, 111 whole-state witnesses, and 157 complete tensor captures**. The original returned report was frozen before any semantic reader ran. Its exact identity is 12,643,741 bytes, SHA-256 `050617e640c87d3637a333404fcf0bd38ccf2fbbe73897171ab241676c67e866`.

The report is stored in five ordered text fragments. Concatenate them in the order and byte ranges of `complete-report-parts.json`, with no separators. The complete Git blob was created; complete remote readback was verified through all five fragments. Direct whole-blob readback is not claimed.

The trace enables retain_grad on all three nonleaf nodes and runs ordinary public backward with retain flags 1, 1, and 0. It checks:

- Wrong-shape seed refusal and absence of a partial gradient commit.
- First-cycle gradients; after clearing only leaf bindings, second-cycle leaf gradients equal g and retained nonleaf gradients equal 2g.
- Independent fresh nonleaf gradient Storage/Version identities, and unchanged values of gradients already held publicly.
- Clearing all bindings before the third cycle, whose gradients equal g.
- Full Saved-state observations at four lifecycle boundaries, final graph release, and the original freed-graph refusal with whole-transaction rollback.
- Duplicate public getter ownership, every required public release, and all fields of the original final-empty Owner observer.

## Original semantic reader

`semantic-review.json` is the complete returned result of the packet's existing semantic reader. It passed all 349 semantic frames and reexecuted all 157 complete tensor captures, 18 gradient Storage/Version checks, four graph Saved boundaries, the duplicate-public-hold check, and 27 release records. The reader performs data verification; it does not run the HIA VM or Torch again.

The exact invocation and its manifest bind the complete immutable input packet, the original frozen report, and the expected actual counts. No report field was edited to make the reader pass.

## Preserved failures and remaining scope

The original packed-count assertion failure remains Git blob `d3a3a32d8857b6257ca40af591256eb5fac11ef5`. The earlier outer compact-versus-pretty JSON precheck and its exact correction remain `f262aaae7af1ab30da5feec59b7c76e9e8830c11`. Neither is relabeled as a passing execution.

The separately investigated rank-2 legacy protocol failures and public-202 interoperability remain outside this passing fixture. The root independently received and hashed all five original report parts, then reran the unchanged frozen semantic invocation. Its complete 1,307,863-byte output is byte-identical to `semantic-review.json`. The receipt and exact input/output identities are in `root-independent-review.json`. The original summary and execution manifests retain their pre-review flags as historical records. Native qualification and a live Torch comparison remain pending.
