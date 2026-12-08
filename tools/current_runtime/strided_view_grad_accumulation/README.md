# F32 strided-view gradient accumulation

This component repairs the reduction performed by `view.backward()` for
zero-stride and overlapping F32 views under the repository's pinned CPU AVX2
PyTorch reference. It changes nine existing HIA functions and adds none. The
complete candidate still has 933 functions; 924 predecessor bodies, the public
sum implementation and shared addition helpers remain byte-identical.

The exact parent is the binary64-parameter LeakyReLU phase-fixed source
`49f8dfda01aa293461e2d19765868ad1185ff1fc579ea6a0266638ac783320ce`.
The independent repaired source is
`5824c433428dfac346f112d4e6bdbc4202f670e64c7a7bbfba51db9bf5ee53de`,
with observed executable
`7dc31069a92fda230eba69f88b125fdc655ada2797eb067a9968b0a46f799218`.
This is the component image before the separate Half/BF16 owner repair.

## Native change

The pinned implementation uses eight F32 AVX2 lanes. Its inner reduction,
full-width outer reduction, outer tail, and scalar paths have different
instruction operand orders when partial sums are combined. That order matters
for NaN payloads even when the arithmetic grouping is otherwise identical.

`native.hepta` replaces `to_sum_route`, `to_sum_value0` through
`to_sum_value3`, and `to_sum_lane0` through `to_sum_lane3`. The source contract
records the fixed route, ILP slot and fold-level operand order. Dispatch depends
on the reduction geometry and compiled slot, without choosing a rule from an
observed result or special-casing a NaN payload. `project.py` verifies every
replacement body, all retained functions and a complete byte-for-byte inverse
to the exact parent.

## Actual completed qualification

The unchanged comparison function was executed against the native executable
and pinned PyTorch for all **582 cases**, all **582 backwards**, and all **582
retained gradients**, with **4,074 recorded frames**. Root gradients and retained
gradients were compared as complete raw bytes. Input and seed metadata/storage
were checked before release. Descriptor and the declared live-owner counters
were checked after each case. All eleven original oracle identity checks passed.

The final qualifier is pinned at
`5fd7d8a662cdc2529810b1f072832710a1a14b9cd468cd6ae1895b893775f92e`.
Its fixed matrix consists of the original 326 cases, 144 additional cascade
cases, 16 additional outer-tail cases, and 96 isolated slot/level cases.
The preservation report verifies the old 326-, 470-, and 486-case matrices as
exact prefixes, identical seed words, and the complete unchanged comparison
function. Earlier failures and their outputs remain separate artifacts.

The 48 uniform Torch-only fold probes are included as investigation evidence.
They do not distinguish every inner ILP slot because a later horizontal fold
can hide a slot's operand choice. The additional 96 isolated slot/level cases
were therefore declared and actually executed in the final 582-case native
qualification. The phase probes alone are not a native qualification.

The compact evidence in `evidence/native582-20261208/` contains complete copies
of the reported JSON files and source inspection scripts, with a manifest of
their bytes and SHA256 identities. The authoritative process state was
`succeeded`, exit code 0, with output complete. The full raw case, frame and
build archive is still retained in the execution environment and has **not**
yet been published as a complete replay archive in this directory. The report
digests do not substitute for that archive.

## Reproduction and integration

`project.py --parent-source PARENT --output FRESH_OUTPUT` derives and partitions
the candidate. `source_controls.py --parent-source PARENT --output FRESH_JSON`
checks the complete source boundary and rejected mutations. Compile the
generated source manifest with the unchanged `tools/current_runtime/build.py`
and the repository's pinned native compiler and linker.

Run `qualify.py` under the pinned Torch Python with `--repository`,
`--parent-source`, `--build`, `--install-report`, `--output`, and `--oracle-lock`.
An optional `--second-build` requires matching source, executable and all
seventeen object identities. Output directories must be new. The reusable
`run(args, source_admission=...)` entry accepts the complete integration source
admission callback while preserving every observer byte; its caller owns the
oracle lock.

The final integration must also rerun the original 32 component matrices,
the 216-case LeakyReLU broadcast witness, this complete 582-case matrix, and the
140-case Half/BF16 owner witness on the same source and executable. Those
combined runs are separate qualification gates. This scoped component result
does not grant canonical original35 qualification or full PyTorch rewrite
credit. Full-project status remains **HOLD**.
