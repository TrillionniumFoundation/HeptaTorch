# Native rank-N I64 reductions and inherited regression

The [1353-function HIA source](../../tools/current_runtime/rankn_i64_reduce_v1/README.md)
adds all-axis `sum`, `prod`, `amin` and `amax` for bounded rank-0-to-64 I64 CPU
tensors. Results are fresh scalar tensors with independent Storage and Version.
Sum and product wrap at 64 bits. Empty sum/product yield 0/1; empty min/max
return the specified error. Other dtypes, autograd and dimension-selecting
reductions remain outside this interface.

The [independent numerical and physical qualifier](../../tests/rankn_i64_reduce/README.md)
executed the exact candidate against 1,263 real PyTorch fixtures / 5,052 requested
reductions. Its complete actual reference, native wire records, ownership
observations and independent replay are published in that test package.

| Candidate | SHA-256 |
| --- | --- |
| Complete 1353 HIA source | `ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899` |
| Executed native image | `2dd3f26d8c4137809cecc6127d9ceff8ad77ca92814f599b0fd274d8d3e2e94c` |

## Actual inherited regression on the new image

These are new executions on the 1353 candidate, not transferred results from
the 1347 parent. The original test controllers were used without modification.

| Gate | Actual result |
| --- | --- |
| Full bounded Tensor/ownership matrix | All 1,656 cases, 25,019 frames and 35,123 physical Owner observations passed |
| Main matrix complete rollback comparisons | 1,276,417,824 bytes |
| Main matrix complete read-only comparisons | 8,104,484,256 bytes |
| 1317 baseline / new legacy-only / new mixed coexistence | All 423 frames and 1,494 assertions passed; 18 common numerical observations matched |
| Independent coexistence replay | All 423 raw frames and 85 complete rollback observations passed; 59,417,040 Owner bytes rechecked |

The new source, native image, actual complete cold build and fixed reference
are bound in `tensor-regression.json` and `legacy-regression.json`. The direct
post-run reader result is `legacy-replay.json`. The larger raw inherited
regression directories were retained during this execution and are not
duplicated in this small supplementary report packet. The unchanged matrix
and coexistence controllers can regenerate them; the published parent Tensor
evidence contains the complete independent reference needed for the matrix.

The original 35-group / 16,365-case regression, separate F64-view suite,
general high-rank autograd, other reduction forms and full PyTorch contracts
remain distinct required gates. This evidence does not mark those complete.
