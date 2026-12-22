# F32 all-element and single-axis mean candidate

This candidate adds `Tensor.mean(dim=None, keepdim=False)` to the existing F32 dimensioned-sum candidate. It uses existing HIA implementations. The canonical installed package, SOURCE contract, native contract, original Owner/session, and Git refs are unchanged by this package.

The two existing sum methods are preserved byte for byte. The cumulative component has four edits relative to canonical runtime `62d744f943d07914be10c18de2b037db9da32a20`: the original two sum replacements, followed by insertion of `Tensor.mean` and `Runtime._mean`. The separate delta has only those two insertions and reverses exactly to sum candidate `6ecdb6ba9a4785e72a4281ae4d47c986d8ccd4ac`.

## Interface and current scope

An existing native F32 tensor in the isolated candidate Runtime can use:

~~~python
scalar = x.mean()
single_axis = x.mean(dim=-1)
kept_axis = x.mean(dim=0, keepdim=True)
kept_all = x.mean(keepdim=True)
~~~

`dim` is either `None` or one exact Python `int`. Both boolean values of `keepdim` are supported. Boolean axes, floats, and strings raise `TypeError`; an axis outside signed int64 raises `ValueError`. Axis tuples and lists raise an explicit `NotImplementedError`. This increment does not advertise multi-axis mean, F64 mean, dtype conversion, or `out=`.

The original public tensor rank domain is zero through four. Scalar axes 0 and -1 are valid, with scalar output even when `keepdim=True`. For higher-rank input, a negative axis is sent in the original signed64 wire field; the native implementation validates the normalized axis. Out-of-range axes retain native status 2.

Other dtypes receive an explicit `NotImplementedError` from the new public wrapper. Existing F32/F64 no-argument sum and every dimensioned F32 sum behavior are unchanged.

## Existing native operations

| Requested operation | Actual request |
|---|---|
| All-element mean | `(4, 8, input_handle)` |
| Single-axis mean | `(20, 19, input_handle, axis & UINT64_MAX, int(keepdim))` |
| All-element mean with keepdim on a nonscalar input | The all-element mean followed by the unchanged public native view operation 17 to shape `(1,) * input_rank` |

The request layout comes from the complete `softmin_protocol_previous_command` implementation. Mean is not operation 115: operation 115 remains dimensioned sum.

The original `reduce` and `reduce_axis` functions accumulate F32 values and divide by total element count or the single reduced extent. Their graph kinds are 8 and 19. Existing `back_reduce` and `back_axis` implement the corresponding VJP. The all-element keepdim path delegates to the unchanged `Runtime._view`, whose F32 graph kind 16 maps the view gradient to the scalar mean.

The wrapper holds the original reentrant Runtime lock, verifies complete source metadata and Version preservation, and checks independent result Storage/Version and exact output geometry. It does not add retained-gradient flags or broaden `retain_grad` admission.

For all-element keepdim, the returned view keeps the original native dependencies. The temporary scalar public handle is closed before return. If view construction, result metadata, or temporary closing fails, the wrapper attempts cleanup in reverse order and preserves the primary exception with cleanup notes.

## Empty and numerical behavior

All-element mean of an empty tensor produces NaN. Reducing an empty axis can produce a nonempty output filled with NaNs; retaining another zero-sized axis can instead produce an empty output. Existing `divf(0, 0)` returns the canonical F32 NaN word `0x7fc00000`. These are existing backend behaviors, not Python-computed substitute values.

The source controls contain no tensor values or numerical execution. Actual tests must preserve complete native and Torch NaN payloads and compare their semantic classifications separately. They must not apply the sum suite's finite-only reader to mean outputs or silently replace nonfinite observations.

Finite accumulation order and division by non-powers of two may differ from the fixed Torch implementation. Actual differential tests must use the repository's established numerical contract; this SOURCE package does not claim general bitwise equivalence.

## SOURCE controls

`check_source.py` reads six exact complete inputs and requires their Git blob identity, byte count, and SHA256. It compiles the canonical, sum-parent, and mean-candidate Python modules under unoptimized CPython 3.12. It checks the cumulative four-edit inverse, the two-insertion sum-parent inverse, and the complete parent AST after removing exactly the two new mean methods.

The extracted real Python methods then run against an explicitly named nonnumeric call recorder. It records command words, metadata replies, view callbacks, and cleanup. It does not launch HIA/native processes, execute Torch, or model tensor values.

The 49 planned controls are:

| Scope | Count |
|---|---:|
| Whole inverses, AST preservation, public delegation | 4 |
| Fixed scalar/empty/axis/keepdim command and metadata cases | 14 |
| Public argument refusals | 10 |
| Explicit non-F32 dtype refusals | 3 |
| Injected native-axis failure propagation | 2 |
| Rejection and cleanup of malformed committed result metadata | 10 |
| Source metadata, view, and cleanup failure preservation | 6 |

The output is `source-report.json`, schema `heptatorch.public.f32-mean.source-controls.v1`. Successful SOURCE execution reports `PASS_SOURCE_CONTROLS`, 49 unique passing entries, and explicit false native/compiler/Torch/numerical-execution flags. This document does not claim those controls have already run.

The CLI is:

~~~text
python3.12 -I -S -B check_source.py
  --canonical PATH_TO_CANONICAL_62D_TENSORS
  --sum-candidate PATH_TO_SUM_6EC_CANDIDATE
  --sum-component PATH_TO_SUM_8FD_COMPONENT
  --candidate PATH_TO_MEAN_CANDIDATE
  --component PATH_TO_CUMULATIVE_MEAN_COMPONENT
  --delta PATH_TO_SUM_TO_MEAN_DELTA
  --output NEW_OUTPUT_DIRECTORY
~~~

The original 23 sum SOURCE controls still require their original sum candidate/component inputs. They can run unchanged alongside these 49 controls. The cumulative mean candidate must be qualified through an isolated complete package copy only after the original canonical installation and native gates pass.

## Qualification status

Actual CPython SOURCE execution, native mean numerical behavior, fixed Torch comparisons, backward accumulation, empty gradients, the live keepdim view after scalar closure, and original Owner cleanup remain pending actual CI. No canonical production or full PyTorch qualification is granted by these SOURCE artifacts.
