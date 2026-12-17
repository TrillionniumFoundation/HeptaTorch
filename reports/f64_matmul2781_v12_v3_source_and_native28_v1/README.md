# Native F64 matrix multiplication on the current training source

This increment adds low-rank F64 matrix multiplication to the exact current
2774 parent. HIA implements the contraction, geometry, indexing, allocation,
output storage and lifetime. The normal public opcode32 now admits F64 inputs.
The complete original F32/autograd matmul body is retained as an alias; all
2772 other parent functions are byte-identical.

The new source is `7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147`
(9,217,613 bytes, 2781 HIA functions). Both actual 53-unit cold builds produce
`b3decbe47ef0507d272228062025eecb924094403e65f3a742c186ae10b251ed`;
all 166 complete products are identical.

## Actual finite qualification

The full normal28 execution passed 656 frames and 1312 complete Owner endpoints.
It covers 17 F64 successes, three inherited F32 successes, six shape/dtype
refusals and two explicit F64 autograd refusals. The separate actual parent2774
run retains 25 F64-related refusals and the three F32 successes. These original
results are fully retained in the compressed reports; no rows are omitted.

An independent exact-rational reader compares every successful actual result
to a separately expressed broadcast/contraction model. All **20 supported
cases, 150 output values and 429 products/partial sums** pass. Every product and
partial sum is checked for exact representability in its actual dtype before
the raw output comparison. Complete logical and physical result bytes,
contiguous strides, shape, dtype and all literal input values match.

This is an exact finite numerical comparison, without a PyTorch process in the
reader. The independently collected fixed PyTorch28 comparison is a separate
pending qualification. F64 autograd, rank above four, general floating reduction
rounding and nonfinite behavior are not qualified by this population.

The physical lifetime reader retains the exact pre-operation descriptor-page
hold and Storage identities, all 256 page-pointer entries, all eight row tables,
and all historically allocated descriptor words. Every public Tensor is
inactive after release, and opcode53's original Owner audit succeeds. The
single private descriptor-page allocation is required by the original native
allocator and remains bound to its complete original rows. The earlier
incorrect all-table-zero assertion and the original F64 dispatch refusal are
preserved as failures.

## Source and reproduction

The [production composer](../../../tools/current_runtime/f64_matmul2781_v12_v3/compose.py)
and [complete nine-function HIA delta](../../../tools/current_runtime/f64_matmul2781_v12_v3/complete-nine-function-delta.hepta)
retain full original-function inverses. The nine functions are the two replaced
entries and seven additions. The composer accepts the exact complete2774 source,
which can now be obtained from the unified `clone_view2774` source profile.

The [independent rational reader](../../../tests/f64_matmul28_exact_rational_v1/compare.py)
uses the unchanged [literal28 input plan](../../../tests/f64_matmul28_owner_v2/cases.json).
Its [complete comparison](root-exact-rational150.json) binds the actual native
report, reader and inputs. [Complete original-report identities](root-complete-source-and-report-index.json)
bind both losslessly compressed native reports. Decode a report with standard
Base64 and gzip; the result must match its complete original size and SHA-256.

The new implementation remains a CPU same-dtype forward scope with the
inherited low-rank work bounds. Whole PyTorch contract closure and canonical
runtime promotion remain separate.
