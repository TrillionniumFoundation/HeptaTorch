# Independent rank-N I64 arithmetic native successor

This package qualifies the separately derived rank-N int64 add/sub/mul client candidate.
The candidate changes one existing Tensor/Tensor dispatch branch; the HIA arithmetic
implementations and the current eight-operation pipeline remain fixed.

## Exact population

The complete original `continuation/i64_signed_divrem_v1/cases.py` is bound by all
three identities. Its complete source still defines 50 rows and 183 actions.
`arithmetic-selection.json` selects eleven unchanged rows and only actions 1, 2,
and 3. Their actual reference producer executes one private child and 33 calls:
add, sub, and mul. This reference is independent of the original division boundary
children. The existing complete 50/183 reference producer is unchanged.

The public gate uses rank 0, 1, 2, 4, 5, 16, 32, and 64 dense inputs, plus the original
same-handle max-stride cases at ranks 1, 5, and 64. Function, method, operator, and
reflected-method forms are selected explicitly. Fifteen operations retain opcode
103 and eighteen use opcode 150, version 1, actions 1 through 3. Each result is a
real Tensor from the unchanged NativeSession and is compared with all nine actual
reference fields: dtype, width, shape, strides, offset, storage byte extent, numel,
complete logical bytes, and complete physical Storage bytes.

All held base/alias input witnesses are retained. Every result has independent
Tensor, Storage, and Version identities. The complete actual native requests,
responses, journal, terminal streams, eleven case records, and 89 whole Owner
observations are retained. The stopped reader consumes all 33 operation records
and all 89 indexed Owner observations and checks every case's complete release.
This success-only gate does not grant new refusal, scalar, inplace, out, or other
dtype qualifications.

## Fixed reference and original private custody

`reference_arithmetic.py` imports the complete fixed parent reference helper
`f38788e16069e69142d6086589b51e72f4d55ae2`. It calls the unchanged original
preparation, private begin/finish/read, original supervisor, and complete terminal
reader. It preserves the original 600-second private-child timeout, zero retries,
original isolated interpreter flags, BASE3 initial environment, eleven provenance
predicates, complete official wheel/member identities, and private installed
before/after evidence. It does not execute the parent producer's division plan.

The existing fixed source target is
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The actual observed wheel must be
`2.15.0+cpu`, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Source-target and actual-wheel
equivalence remains unqualified.

For each call the original observer writes the complete before-call record and
actual result. The new reader rechecks all 66 files against the eleven complete
rows and 33 outputs. It also rereads the exact output inventory, all original
private evidence, both full terminal streams, complete process receipt, and the
entire family file. The family schema is
`heptatorch.i64-rankn-arithmetic.actual-torch-reference.v1`, with success status
`PASS_FIXED_TORCH_I64_ARITHMETIC33_REFERENCE`. Full original row descriptors retain
their original six-action source declaration; only three actual result records
are claimed per selected row.

After the original private installation is prepared, run the following with
CPython 3.12 from the repository cwd, using fresh external output directories:

```text
python3.12 -I -S -B continuation/i64_rankn_arithmetic_client_v1/reference_arithmetic.py source --repository ROOT --input ROOT/continuation/i64_rankn_arithmetic_client_v1/arithmetic-reference-input.json --input-sha256 eb3a0e7d6defee4fdc164ea5f22e97c211e887da9662838f0d9c84dba4dd5538
python3.12 -I -S -B continuation/i64_rankn_arithmetic_client_v1/reference_arithmetic.py run --repository ROOT --input ROOT/continuation/i64_rankn_arithmetic_client_v1/arithmetic-reference-input.json --input-sha256 eb3a0e7d6defee4fdc164ea5f22e97c211e887da9662838f0d9c84dba4dd5538 --reference-root ORIGINAL_PRIVATE_PREPARATION --output FRESH_REFERENCE_OUTPUT
python3.12 -I -S -B continuation/i64_rankn_arithmetic_client_v1/reference_arithmetic.py read --repository ROOT --input ROOT/continuation/i64_rankn_arithmetic_client_v1/arithmetic-reference-input.json --input-sha256 eb3a0e7d6defee4fdc164ea5f22e97c211e887da9662838f0d9c84dba4dd5538 --output COMPLETE_REFERENCE_OUTPUT
```

The parent launches and retains this reference using its original finite supervisor.
The producer itself starts exactly one original supervised private child. The
`read` mode starts no process and imports no Torch.

## Native caller contract

The same-job caller must first replay the complete current source application,
both independent cold builds, and the new independent reference reader. The fixed
current workflow input and stopped reader are recorded in `native-input.json`.
Its required prior numerical evidence is the independent arithmetic reference;
the old division boundary children are not a prerequisite. The old full pipeline's
own requirements remain unchanged.

The caller whole-binds `native_arithmetic_worker.py` in a fresh custody ledger
before importing it. It then uses these exact APIs:

```python
prepared = worker.prepare_client14(A, custody, repository, fresh_client14)

controls = worker.source_controls(A, worker)

actual = worker.run_rankn_native(
    A, custody, repository, binary, expected_binary_pin,
    fresh_client14, reference_path, reference_pin, fresh_native_output,
)
actual = A.decode(A.encode(actual))

stopped = worker.read_rankn_report(
    A, custody, repository, binary, expected_binary_pin,
    fresh_client14, reference_path, reference_pin, fresh_native_output,
)
A.need(A.same(actual, stopped), "entire stopped arithmetic readback")
```

`prepare_client14` executes the fixed root derivation over all fourteen originals,
including its existing 396-route before/after preservation, 56 original arithmetic
controls, 101 candidate controls, and four targeted mutations. It materializes a
separate exact client14 ending in Tensor blob `23277048db2571aef9cbadeb252552b9c654dbb6`.
It does not mutate the frozen eight-operation client or any source ref.

`run_rankn_native` returns a complete stopped-reader object, with status
`PASS_COMPLETE_RANKN_I64_ARITHMETIC_STOPPED_PROCESS_READBACK`; its `report` member is
the entire saved `REPORT.json`, whose success status is
`PASS_COMPLETE_RANKN_I64_ARITHMETIC_NATIVE_FIXED_REFERENCE`. Freeze the return
before any further custody read. The repeat reader returns selected original
input facts and complete retained output values; it does not return a caller's
changing global custody ledger or require the old consumer process to remain alive.

`source_controls` runs 49 parser controls: the real original encoder produces all
33 declared arithmetic frames and one physical metadata inspection frame; fifteen
malformed or out-of-scope frames must be refused. These controls contain synthetic
frames only. They do not execute HIA, observe an Owner, or grant numerical authority.

## Status of this authored package

All payloads are immutable Git blobs with whole readback identities in
`READY-native-successor.json`. Peer review of the preceding worker established the
33-operation/89-Owner interface and original max-stride construction; the final
reference-binding change is explicit. Hosted byte review is not CPython, Torch,
or native execution. Actual SOURCE, private-reference, same-image native, and
stopped-process execution gates are pending the caller's job. No workflow,
existing guard, existing collection budget, or repository ref is changed by this
package.
