# Common CPU controls after the native unary AD extensions

`common_controls.py::controls(wire, session, torch, square_autograd=True)`
replaces the control entry point for the explicitly composed 858-function
candidate. The original `unified_cpu/qualify.py` remains byte-identical at
SHA-256 `4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b`.
Its three numerical matrix functions still execute their complete original
1,093 cases and 95,351 elements.

The original control function contains 23 request recipes. Only the three
F32 gradient requests for operations19–21 have changed outcomes:

| Original request family | Requests | Current required outcome |
| --- | ---: | --- |
| F32 square with gradients, operation16 | 1 | Original actual square backward |
| F32 reciprocal/sign/frac with gradients, operations17/18/22 | 3 | Original status5 and complete owner rollback |
| F32 trunc/floor/ceil with gradients, operations19/20/21 | 3 | Exact original requests now return numerical results and actual reverse gradients |
| Released Tensor handles | 6 | Original status1 and complete owner rollback |
| Transposed no-gradient F32 inputs | 7 | Original status7 and complete owner rollback |
| Invalid copysign dtype pairs | 3 | Original status4 and complete owner rollback |

Each new success uses fresh eager Torch differentiation of the same original
input and seed. The original square gradient remains present in the shared
leaf, so the three later zero contributions must preserve the correct
accumulated gradient. Forward values, metadata, distinct output ownership,
input storage and Version, and complete release are checked on the actual
native process. Each successor also executes a successful-prefix/invalid-
suffix frame and requires the entire owner to roll back. Full owner snapshots
before execution, after backward, and after output release are retained in
compressed form. The final live Tensor/Version/Saved/gradient-Hold counts are
zero. The separate native rounding-AD suite supplies actual allocation-
exhaustion coverage on the same composed image.

There are no F64 refusal controls inside the original common control
function. F64 square/reciprocal/sign and their former layout refusals remain
covered by the separate `opt_in_f64_unary_strided` suite; this adapter does
not invent or remove F64 control slots.

The common coordinator binds the complete candidate through the fixed
`expanded.py::source_report(parent848, candidate858)` before invoking this
entry point. The standalone CLI additionally requires an explicit reviewer
file digest and verifies the complete source report before and after the
actual run. It requires the exact848 parent digest, the complete fresh858
build, all unchanged original numeric matrix functions, all original Torch
provenance checks, and EOF-complete native protocol transcripts.

## Executed expanded858 result

The actual expanded858 ELF
`ca22ffd950f56b380e140ebb8a180544ceae7fe1a5e1cf62d517cf8505196731`
passed the complete original **1,093 cases / 95,351 elements**, all **23**
original control request recipes, and the **three** added whole-owner prefix
rollback checks. All eleven original Torch provenance checks passed. The
process exited0 with empty stderr and complete stdout/stderr EOF; the native
session preserved **11,638 protocol frames**. Its three unmodified numerical
phases ended at exactly6,096,10,524, and11,564 frames before the explicit
successor controls ran.

The complete source was reproduced before and after the run by the frozen
expanded reviewer at SHA-256
`2ab75faafb3ca9fbda2bea68ec79fef05867c77cb4b4f95063c48fc8efc81a8a`.
The final owner had no valid tensor descriptors or live Tensor, Version,
Saved, or gradient-Hold objects. Its eight remaining Storage and legacy
objects were the verified descriptor pages. Complete raw transcripts,
physical owner captures, eager-reference provenance, source/build pins,
and the actual outer process receipt are retained under
[`validation/common858-control-successors-20261204`](../../../validation/common858-control-successors-20261204).

## Current reviewer lookup optimization, 2026-12-05

The current expanded reviewer has SHA-256
`8a166b2908cb56c4472c97dcbe18298cf2d54303cd5928a37730771aab21ee40`.
It pins the indexed F64 function lookup while retaining every dependency,
function-byte, and complete-source inverse check. This is a new tool identity;
the historical execution above retains its original frozen reviewer identity.
The new fixed858 and pre-F64 projections were executed separately and produced
the same complete source bytes. The original 1,712 function lookups, malformed
input comparisons, and new projection receipts are retained in
[`validation/function-index-20261205`](../../../validation/function-index-20261205).
