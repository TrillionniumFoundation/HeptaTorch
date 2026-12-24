# Dtype-only Tensor conversion through existing HIA

This candidate exposes the existing rank-N dtype conversion command through Tensor.to(dtype), Tensor.float(), Tensor.double(), Tensor.long() and Tensor.bool(). It adds five methods in one insertion to the complete public-clone client14 baseline. All original methods, all bytes outside that insertion and the other thirteen modules remain unchanged.

The original HIA conversion functions already exist. The source review did not establish a conversion-kernel defect. This change therefore adds only public protocol routing; every numerical conversion still executes in HIA.

## Accepted calls

Tensor.to accepts one heptatorch DType, either positionally or as dtype=. The four conversion dtypes are float32, float64, int64 and bool. The convenience methods take no arguments and select the corresponding dtype.

After the original live-handle and metadata checks, a request for the tensor's existing dtype returns the original Python object. It does not send the conversion command or create another wrapper. This identity case also preserves an existing autograd graph and supports existing same-dtype objects outside the four conversion dtypes.

A cross-dtype request holds the session gate and sends the existing command (60018, 1, 1, source_handle, target_dtype, 0, 0, 0). The existing HIA preserve-layout mode, admission, allocation, traversal and errors remain authoritative. The result must use a distinct handle and is wrapped as a rank-N tensor.

Cross-dtype inputs with requires_grad are rejected explicitly. This implementation does not detach a graph or emulate differentiable casting. Device, copy, non_blocking, memory_format, other-Tensor overloads and extra arguments are not accepted or silently ignored. The current signature describes this bounded dtype-only API rather than every PyTorch to overload.

## Existing HIA contract

The contract preserves twenty complete dispatch, admission, layout and value functions, each tied to its entire original source unit and exact UTF-8 byte offset. It verifies each unique substring and all three content identities, plus the complete current4211 ownership mapping. None of these functions overlaps the seven function changes in the fixed four-repair composition.

The public route uses the existing 60018/version1/action1 command with mode0. No HIA function, owner implementation, allocation limit, byte width or cast algorithm changes. The full source contract binds the six original units and original preserve-layout helper, not an excerpt reconstructed from an older version.

The upstream source is fixed to 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Whole TensorConversions.cpp and CopyKernel.cpp and the original license are retained. Their same-dtype/no-copy identity and preserve-layout behavior inform this route. A separately installed wheel has its own build identity and must be observed by the actual numeric gate.

Float-to-integer conversions outside the representable domain, including NaN and infinity, do not receive a new portable numerical qualification. Their existing HIA behavior is unchanged. The actual comparison must retain any observed failures or discrepancies. No inference about raw noncanonical Bool clone behavior is imported into dtype conversion.

## SOURCE execution

apply_client.py first derives the complete existing public-clone baseline and executes all original 502 observations and seven mutations. It then verifies the complete one-insertion forward and reverse delta, imports all fourteen actual client modules with their one original alias, and checks that every old callable body is unchanged.

On the new client, it repeats all 277 original candidate-clone observations and requires their complete values to equal the baseline. The new dtype suite has 558 observations: 116 identity returns, 303 protocol conversions and 139 refusals. It exercises the unchanged actual packet encoder and full 96-byte packets, explicit dtype domains, lock/handle ordering, unsupported call forms, lifecycle failures, original NativeError propagation and subsequent recovery calls. Ten actual mutant-call paths must be rejected.

The full SOURCE total is 1337 observations, with the original seven and new ten mutations kept distinct. Metadata and replies in this suite are explicit synthetic fixtures. The suite does not observe an HIA Owner or compute conversion values. It cannot establish that metadata reads leave a real Owner unchanged.

## Actual native acceptance remains separate

Actual native acceptance must bind a fully checked current client14 and HIA image; compare conversion outputs to the fixed actual Torch build; retain all original input and output bytes, layouts and versions; prove same-dtype Python identity and actual Owner effects; and observe independent result lifetime for conversions. Empty tensors, permuted/gapped/broadcast layouts and representable signed I64/F32/F64 boundaries require actual observations.

All actual_HIA, actual_Torch, actual_Owner_observed, native_numeric_qualification and full_PyTorch_qualification fields remain false in this SOURCE package. Hosted source/hash/literal checks are not actual CPython execution. The complete SOURCE executable is supplied for Actions; actual results must be read before any execution qualification is granted.
