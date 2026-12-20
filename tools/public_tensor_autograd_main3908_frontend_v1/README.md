# Native Tensor and first-order Autograd on main3908

The explicit main3908 Tensor API provides Tensor.sub(other) and left - right for two live Tensor operands in the same Runtime. They send the existing F32 subtraction request to the original native HIA service. The same API retains creation, addition, multiplication, sum, ReLU, negation, absolute value, and the previously bounded matmul and retained-gradient interfaces.

    left = runtime.tensor([[1.0], [-2.0]], requires_grad=True)
    right = runtime.tensor([[0.5, -1.0, 2.0]], requires_grad=True)
    difference = left - right
    equivalent = left.sub(right)
    loss = difference.sum()
    loss.backward()
    left_gradient = left.grad
    right_gradient = right.grad
    left.grad = None
    right.grad = None
    # Both held gradient Tensors remain independently owned until closed.
    left_gradient.close()
    right_gradient.close()
    loss.close()
    equivalent.close()
    difference.close()
    right.close()
    left.close()

The new finite domain is CPU F32, ranks zero through four, Tensor operands, and ordinary first-order gradients. Shape and trailing-dimension broadcasting are enforced by the native service. Python does not compute forward values, gradients, shape broadcasting or a fallback. This addition does not accept scalar operands or alpha and does not add a reverse-scalar operator. Nonfinite-value and higher-order behavior remain outside this new finite qualification.

The public request is [2, 2, left_handle, right_handle], and its tracked graph record is kind2. The original backward route sends the upstream contribution to the left operand and its native sign inversion to the right, using the original broadcast reduction indices. Every actual binary32 value retains its zero sign. Expected signed-zero bytes are explicit where needed; actual values are never normalized.

All 72 pre-existing method definitions remain byte-identical: 30 Tensor methods, 40 Runtime methods including both grad definitions, and two NativeError methods including pairs. The three additions use the existing lock, queued-finalizer drain, same-Owner checks, adoption, metadata and release paths. If metadata fails, the new result is released and a cleanup failure is attached without replacing the original exception. Public91, public92, existing retained matmul, Session closure and the request journal remain unchanged. A subtraction result does not become a new matmul operand or retain_grad target.

The complete planned gate preserves all 48 Autograd cases and eight ordinary Tensor baseline cases and appends eight subtraction cases to each independent cold image. Each side now has 56 cases, 734 actions, 402 captures including the two returned-lifetime observations, 138 explicit grad reads, seven native refusals, and 26 host-only refusals. The eight new cases cover method/operator orientation, signed-zero forward values and seeds, rank2/rank3 broadcasting, untracked rank4 values, empty dimensions, shared parents, repeated backward and cleared held gradients, incompatible shapes with complete Owner rollback, and release/GC before backward.

The same whole fixture feeds the pinned Torch process and the pure complete-value comparison. All eleven original reference provenance predicates and strict empty-stderr custody remain mandatory. The warning repair still performs each actual Tensor.grad read, permits only the precisely specified intentional non-leaf warning, records the complete warning, and restores filters. Its policy, three helpers and 14,030-byte control file are unchanged; no additional intentional non-leaf warning is introduced by these eight cases.

The package binds the existing main3908 source and image, original 64 units, 132 paired cold products, 130 runtime build children, eight linker children, original ELF/stack readers, and 32,732 external call rows. No native source, Owner, compiler, image, default profile or resource limit changes here. The complete original221 interfaces and separate326/getw proof remain. The subtraction source layer binds180 complete functions from34 whole modules plus the entire original Owner; its310 unexpanded callees remain explicit.

This package is SOURCE_ONLY. Complete new source, native application and pinned-reference evidence must be produced and received before the added scope can qualify. Historical failures and all older source layers are preserved; this source package claims no new native or Torch execution.
