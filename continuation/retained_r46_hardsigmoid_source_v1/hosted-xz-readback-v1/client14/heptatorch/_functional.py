"""Functional tensor operations backed by the owned HIA Tensor session."""
from ._tensor import Tensor, _REDUCTION_UNSPECIFIED


_UNSPECIFIED = object()


def _input(value, operation):
    if not isinstance(value, Tensor):
        raise TypeError(operation + "(): input must be a heptatorch.Tensor")
    return value


def _dimensions(value, name):
    if not isinstance(value, (tuple, list)):
        raise TypeError(name + " must be a tuple or list of integers")
    return value


def as_strided(input, size, stride, storage_offset=None):
    """Return a native storage view with explicit shape, strides and offset."""
    return _input(input, "as_strided").as_strided(
        _dimensions(size, "size"), _dimensions(stride, "stride"), storage_offset)


def flatten(input, start_dim=0, end_dim=-1):
    """Collapse dimensions through the native reshape alias or copy path."""
    return _input(input, "flatten").flatten(start_dim, end_dim)


def permute(input, dims):
    """Return a native storage view with the requested dimension order."""
    return _input(input, "permute").permute(_dimensions(dims, "dims"))


def reshape(input, shape):
    """Infer the requested shape and use the native alias or copy path."""
    return _input(input, "reshape").reshape(_dimensions(shape, "shape"))


def squeeze(input, dim=_UNSPECIFIED):
    """Remove singleton dimensions through the native view commands."""
    tensor = _input(input, "squeeze")
    if dim is _UNSPECIFIED:
        return tensor.squeeze()
    if dim is None:
        raise TypeError("squeeze(): dim must be an integer or tuple of integers")
    return tensor.squeeze(dim)


def t(input):
    """Transpose a matrix or return the native scalar or vector view."""
    return _input(input, "t").t()


def transpose(input, dim0, dim1):
    """Return a native view with two dimensions exchanged."""
    return _input(input, "transpose").transpose(dim0, dim1)


def unsqueeze(input, dim):
    """Insert a singleton dimension through the native view commands."""
    return _input(input, "unsqueeze").unsqueeze(dim)


def sum(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
    """Reduce values with the native Tensor sum command."""
    return _input(input, "sum").sum(dim, keepdim)


def mean(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):
    """Reduce values with the native Tensor mean command."""
    return _input(input, "mean").mean(dim, keepdim)


def cumsum(input, dim):
    """Compute an inclusive sum along a dimension in the native runtime."""
    return _input(input, "cumsum").cumsum(dim)


def cumprod(input, dim):
    """Compute an inclusive product along a dimension in the native runtime."""
    return _input(input, "cumprod").cumprod(dim)


def detach(input):
    """Return a native storage alias without an autograd relationship."""
    return _input(input, "detach").detach()


def numel(input):
    """Read the logical element count from native Tensor metadata."""
    return _input(input, "numel").numel()


def linear(input, weight, bias=None):
    """Execute the existing native affine linear command in the input session."""
    tensor = _input(input, "linear")
    _input(weight, "linear weight")
    if bias is not None:
        _input(bias, "linear bias")
    return tensor._session.linear(tensor, weight, bias)


def movedim(input, source, destination):
    """Move dimensions while preserving their native storage alias."""
    return _input(input, "movedim").movedim(source, destination)


def moveaxis(input, source, destination):
    """Alias for movedim."""
    return _input(input, "moveaxis").moveaxis(source, destination)


def swapdims(input, dim0, dim1):
    """Exchange dimensions through the native transpose operation."""
    return _input(input, "swapdims").swapdims(dim0, dim1)


def swapaxes(input, axis0, axis1):
    """Alias for swapdims."""
    return _input(input, "swapaxes").swapaxes(axis0, axis1)


import warnings as _mse_warnings
from ._tensor import float32 as _mse_float32
from ._tensor import float64 as _mse_float64


def _mse_legacy_reduction(size_average, reduce):
    if size_average is None:
        size_average = True
    if reduce is None:
        reduce = True
    if size_average and reduce:
        reduction = "mean"
    elif reduce:
        reduction = "sum"
    else:
        reduction = "none"
    _mse_warnings.warn(
        "size_average and reduce args will be deprecated, please use "
        "reduction='{}' instead.".format(reduction), stacklevel=2)
    return reduction


def _mse_reduction_enum(reduction):
    if reduction == "none":
        return 0
    if reduction == "mean":
        return 1
    if reduction == "elementwise_mean":
        _mse_warnings.warn(
            "reduction='elementwise_mean' is deprecated. "
            "Please use reduction='mean' instead.", stacklevel=2)
        return 1
    if reduction == "sum":
        return 2
    raise ValueError(f"{reduction} is not a valid value for reduction")


def _mse_f64_unweighted(input, target, reduction_code, input_shape, target_shape):
    """Execute bounded native F64 MSE with dedicated reduction and backward."""
    rank = max(len(input_shape), len(target_shape))
    input_count = 1
    target_count = 1
    output_count = 1
    for size in input_shape:
        input_count *= size
    for size in target_shape:
        target_count *= size
    left = (1,) * (rank - len(input_shape)) + input_shape
    right = (1,) * (rank - len(target_shape)) + target_shape
    for a, b in zip(left, right):
        output_count *= b if a == 1 else a
    if rank > 4 or max(input_count, target_count, output_count) > 256:
        raise NotImplementedError("F64 mse_loss supports ranks zero through four and at most 256 elements")
    session = input._session
    return session._wrap(session.native.command(
        60121, 1, 1, session._handle(input), session._handle(target),
        reduction_code, 0, 0))


def _mse_weighted_native(input, target, weight, reduction):
    """Compose weighted floating MSE using owned native Tensor operations."""
    if reduction not in ("none", "mean", "sum"):
        raise ValueError(
            f"Invalid reduction mode: {reduction}. Expected one of 'none', 'mean', 'sum'.")
    session = input._session
    temporary = []
    def hold(tensor):
        temporary.append(tensor)
        return tensor
    try:
        if input is target and input.metadata().dtype == _mse_float32:
            target = hold(target.clone())
        difference = hold(input - target)
        squared = hold(difference.square())
        weighted = hold(squared * weight)
        if reduction == "none":
            temporary.pop()
            return weighted
        total = hold(weighted.sum())
        if reduction == "sum":
            temporary.pop()
            return total
        denominator = hold(weight.sum())
        return total / denominator
    finally:
        for tensor in reversed(temporary):
            tensor.release()


def mse_loss(input, target, size_average=None, reduce=None, reduction="mean", weight=None):
    """Compute MSE using owned native Tensor operations.

    Unweighted F32 and bounded F64 tensors use the dedicated broadcast,
    reduction and backward command. Weighted F32 and F64 tensors compose
    native subtraction, square, multiplication and reduction operations. F64 inputs
    support ranks zero through four and at most 256 broadcast elements.
    """
    input = _input(input, "mse_loss")
    target = _input(target, "mse_loss target")
    session = input._session
    with session._gate:
        input_handle = session._handle(input)
        target_handle = session._handle(target)
        input_meta, target_meta = input.metadata(), target.metadata()
        input_shape, target_shape = input_meta.shape, target_meta.shape
        if input_shape != target_shape:
            _mse_warnings.warn(
                f"Using a target size (torch.Size({list(target_shape)})) that is different "
                f"to the input size (torch.Size({list(input_shape)})). "
                "This will likely lead to incorrect results due to broadcasting. "
                "Please ensure they have the same size.", stacklevel=2)
        if size_average is not None or reduce is not None:
            reduction = _mse_legacy_reduction(size_average, reduce)
        rank = max(len(input_shape), len(target_shape))
        for offset in range(1, rank + 1):
            left = input_shape[-offset] if offset <= len(input_shape) else 1
            right = target_shape[-offset] if offset <= len(target_shape) else 1
            if left != right and left != 1 and right != 1:
                raise RuntimeError(
                    f"The size of tensor a ({left}) must match the size of tensor b "
                    f"({right}) at non-singleton dimension {rank - offset}")
        if weight is not None:
            weight = _input(weight, "mse_loss weight")
            session._handle(weight)
            weight_meta = weight.metadata()
            if weight_meta.shape != input_shape:
                raise ValueError("Weights and input must have the same size.")
            if (input_meta.dtype == target_meta.dtype == weight_meta.dtype
                    and input_meta.dtype in (_mse_float32, _mse_float64) and rank <= 4):
                if input_meta.dtype == _mse_float64:
                    input_count = target_count = output_count = 1
                    for size in input_shape:
                        input_count *= size
                    for size in target_shape:
                        target_count *= size
                    left = (1,) * (rank - len(input_shape)) + input_shape
                    right = (1,) * (rank - len(target_shape)) + target_shape
                    for a, b in zip(left, right):
                        output_count *= b if a == 1 else a
                    if max(input_count, target_count, output_count) > 256:
                        raise NotImplementedError(
                            "weighted F64 mse_loss supports at most 256 input, target and broadcast elements")
                return _mse_weighted_native(input, target, weight, reduction)
            raise NotImplementedError(
                "weighted mse_loss requires native F32 or F64 tensors of rank at most four")
        reduction_code = _mse_reduction_enum(reduction)
        if input_meta.dtype == target_meta.dtype == _mse_float32 and rank <= 4:
            return session._wrap(session.native.command(
                60121, 1, 1, input_handle, target_handle, reduction_code, 0, 0))
        if input_meta.dtype == _mse_float64 and target_meta.dtype == _mse_float64:
            return _mse_f64_unweighted(input, target, reduction_code, input_shape, target_shape)
        if reduction_code == 1:
            return session.mse_loss(input, target)
        raise NotImplementedError("mse_loss none and sum require native F32 tensors of rank at most four")


def _l1_owned_native(input, target, weight, reduction):
    """Evaluate L1 through native subtraction, abs and reduction graphs."""
    temporary = []
    def hold(tensor):
        temporary.append(tensor)
        return tensor
    try:
        if input is target and input.metadata().dtype == _mse_float32:
            target = hold(target.clone())
        difference = hold(input - target)
        absolute = hold(difference.abs())
        if weight is None:
            if reduction == 0:
                temporary.pop()
                return absolute
            return absolute.mean() if reduction == 1 else absolute.sum()
        weighted = hold(absolute * weight)
        if reduction == "none":
            temporary.pop()
            return weighted
        total = hold(weighted.sum())
        if reduction == "sum":
            temporary.pop()
            return total
        denominator = hold(weight.sum())
        return total / denominator
    finally:
        for tensor in reversed(temporary):
            tensor.release()


def _l1_f64_domain(input_shape, target_shape):
    """Check the native F64 graph bounds before allocating intermediates."""
    rank = max(len(input_shape), len(target_shape))
    input_count = target_count = output_count = 1
    for size in input_shape:
        input_count *= size
    for size in target_shape:
        target_count *= size
    left = (1,) * (rank - len(input_shape)) + input_shape
    right = (1,) * (rank - len(target_shape)) + target_shape
    for a, b in zip(left, right):
        output_count *= b if a == 1 else a
    if rank > 4 or max(input_count, target_count, output_count) > 256:
        raise NotImplementedError(
            "F64 l1_loss supports ranks zero through four and at most "
            "256 input, target and broadcast elements")


def l1_loss(input, target, size_average=None, reduce=None, reduction="mean", weight=None):
    """Compute L1 through native F32/F64 subtraction, abs and reduction.

    Both dtypes support ranks zero through four. F64 inputs, targets and
    broadcast outputs are bounded to 256 elements by the native graph.
    """
    input = _input(input, "l1_loss")
    target = _input(target, "l1_loss target")
    session = input._session
    with session._gate:
        session._handle(input)
        session._handle(target)
        input_meta, target_meta = input.metadata(), target.metadata()
        input_shape, target_shape = input_meta.shape, target_meta.shape
        if input_shape != target_shape:
            _mse_warnings.warn(
                f"Using a target size (torch.Size({list(target_shape)})) that is different "
                f"to the input size (torch.Size({list(input_shape)})). "
                "This will likely lead to incorrect results due to broadcasting. "
                "Please ensure they have the same size.", stacklevel=2)
        if size_average is not None or reduce is not None:
            reduction = _mse_legacy_reduction(size_average, reduce)
        rank = max(len(input_shape), len(target_shape))
        for offset in range(1, rank + 1):
            left = input_shape[-offset] if offset <= len(input_shape) else 1
            right = target_shape[-offset] if offset <= len(target_shape) else 1
            if left != right and left != 1 and right != 1:
                raise RuntimeError(
                    f"The size of tensor a ({left}) must match the size of tensor b "
                    f"({right}) at non-singleton dimension {rank - offset}")
        if weight is not None:
            weight = _input(weight, "l1_loss weight")
            session._handle(weight)
            weight_meta = weight.metadata()
            if weight_meta.shape != input_shape:
                raise ValueError("Weights and input must have the same size.")
            if reduction not in ("none", "mean", "sum"):
                raise ValueError(
                    f"Invalid reduction mode: {reduction}. Expected one of 'none', 'mean', 'sum'.")
            if (input_meta.dtype == target_meta.dtype == weight_meta.dtype
                    and input_meta.dtype in (_mse_float32, _mse_float64) and rank <= 4):
                if input_meta.dtype == _mse_float64:
                    _l1_f64_domain(input_shape, target_shape)
                return _l1_owned_native(input, target, weight, reduction)
            raise NotImplementedError("weighted l1_loss requires native F32 or F64 tensors of rank at most four")
        reduction_code = _mse_reduction_enum(reduction)
        if (input_meta.dtype == target_meta.dtype
                and input_meta.dtype in (_mse_float32, _mse_float64) and rank <= 4):
            if input_meta.dtype == _mse_float64:
                _l1_f64_domain(input_shape, target_shape)
            return _l1_owned_native(input, target, None, reduction_code)
        raise NotImplementedError("l1_loss requires native F32 or F64 tensors of rank at most four")


def tanhshrink(input):
    """Apply the existing native F32 Tanhshrink forward and backward."""
    if not isinstance(input, Tensor):
        raise AttributeError(
            f"'{type(input).__name__}' object has no attribute 'tanh'")
    return input._unary(65552)


def softsign(input):
    """Apply Softsign through the native F32 unary and backward graph."""
    return input._unary(65551)


import numbers as _shrink_numbers
import struct as _shrink_struct
from ._native import NativeError as _ShrinkNativeError


def _shrink_parameterized(input, lambd, operation, code):
    tensor = _input(input, operation)
    if not isinstance(lambd, _shrink_numbers.Complex):
        raise TypeError(
            f"{operation}(): argument 'lambd' must be Number, not {type(lambd).__name__}")
    if isinstance(lambd, _shrink_numbers.Integral):
        if not -(1 << 63) <= lambd < (1 << 64):
            raise OverflowError("int too big to convert")
    if isinstance(lambd, _shrink_numbers.Real):
        value = float(lambd)
    else:
        if lambd.imag != 0:
            target = "double" if operation == "softshrink" else "float"
            raise RuntimeError(
                f"value cannot be converted to type {target} without overflow")
        value = float(lambd.real)
    parameter = _shrink_struct.unpack("<Q", _shrink_struct.pack("<d", value))[0]
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        try:
            return session._wrap(session.native.command(3, code, handle, parameter))
        except _ShrinkNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error


def hardshrink(input, lambd=0.5):
    """Apply native F32 Hardshrink with its saved threshold and backward."""
    return _shrink_parameterized(input, lambd, "hardshrink", 65546)


def softshrink(input, lambd=0.5):
    """Apply native F32 Softshrink with its saved threshold and backward."""
    return _shrink_parameterized(input, lambd, "softshrink", 65547)


import numbers as _softplus_numbers
import struct as _softplus_struct
from ._native import NativeError as _SoftplusNativeError


def _softplus_parameter_word(value, name):
    if not isinstance(value, _softplus_numbers.Complex):
        raise TypeError(
            f"softplus(): argument '{name}' must be Number, not {type(value).__name__}")
    if isinstance(value, _softplus_numbers.Integral):
        if not -(1 << 63) <= value < (1 << 64):
            raise OverflowError("int too big to convert")
    if isinstance(value, _softplus_numbers.Real):
        converted = float(value)
    else:
        if value.imag != 0:
            raise RuntimeError("value cannot be converted to type float without overflow")
        converted = float(value.real)
    return _softplus_struct.unpack("<Q", _softplus_struct.pack("<d", converted))[0]


def softplus(input, beta=1.0, threshold=20.0):
    """Apply native F32 Softplus with saved beta, threshold and backward."""
    tensor = _input(input, "softplus")
    beta_word = _softplus_parameter_word(beta, "beta")
    threshold_word = _softplus_parameter_word(threshold, "threshold")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        try:
            return session._wrap(session.native.command(
                3, 65549, handle, beta_word, threshold_word))
        except _SoftplusNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error


def logsigmoid(input):
    """Apply native F32 LogSigmoid with its saved backward buffer."""
    return _input(input, "logsigmoid")._unary(65550)


def silu(input, inplace=False):
    """Apply native F32 SiLU with its saved-input backward graph."""
    tensor = _input(input, "silu")
    if inplace:
        return tensor._silu_inplace()
    return tensor._unary(65548)


def hardsigmoid(input, inplace=False):
    """Apply native Hardsigmoid with optional in-place mutation."""
    tensor = _input(input, "hardsigmoid")
    if inplace:
        return tensor._hardsigmoid_inplace()
    return tensor._unary(65543)


def hardswish(input, inplace=False):
    """Apply native F32 Hardswish and its saved-input backward graph."""
    tensor = _input(input, "hardswish")
    if inplace:
        raise NotImplementedError("hardswish inplace requires native mutation support")
    return tensor._unary(65544)


def mish(input, inplace=False):
    """Apply native F32 Mish to an owned tensor."""
    tensor = _input(input, "mish")
    if inplace:
        raise NotImplementedError("native Mish inplace is not implemented")
    return tensor._unary(65553)


def selu(input, inplace=False):
    """Apply native F32 SELU to an owned tensor."""
    tensor = _input(input, "selu")
    if inplace:
        raise NotImplementedError("native SELU inplace is not implemented")
    return tensor._unary(65555)


def _activation_alpha_word(value, operation):
    if not isinstance(value, _softplus_numbers.Complex):
        raise TypeError(
            f"{operation}(): argument 'alpha' must be Number, not {type(value).__name__}")
    if isinstance(value, _softplus_numbers.Integral):
        if not -(1 << 63) <= value < (1 << 64):
            raise OverflowError("int too big to convert")
    if isinstance(value, _softplus_numbers.Real):
        converted = float(value)
    else:
        if value.imag != 0:
            raise RuntimeError("value cannot be converted to type float without overflow")
        converted = float(value.real)
    return _softplus_struct.unpack("<Q", _softplus_struct.pack("<d", converted))[0]


def _activation_parameterized_unary(tensor, operation, parameter):
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        try:
            return session._wrap(session.native.command(3, operation, handle, parameter))
        except _SoftplusNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error


def elu(input, alpha=1.0, inplace=False):
    """Apply native F32 ELU with its saved alpha and backward graph."""
    tensor = _input(input, "elu")
    if inplace:
        raise NotImplementedError("ELU inplace requires native mutation support")
    return _activation_parameterized_unary(
        tensor, 65545, _activation_alpha_word(alpha, "elu"))


def celu(input, alpha=1.0, inplace=False):
    """Apply native F32 CELU with its saved alpha and backward graph."""
    tensor = _input(input, "celu")
    if inplace:
        raise NotImplementedError("CELU inplace requires native mutation support")
    return _activation_parameterized_unary(
        tensor, 65558, _activation_alpha_word(alpha, "celu"))


def gelu(input, *, approximate="none"):
    """Apply native F32 GELU in exact or tanh approximation mode."""
    tensor = _input(input, "gelu")
    if not isinstance(approximate, str):
        raise TypeError(
            f"gelu(): argument 'approximate' must be str, not {type(approximate).__name__}")
    if approximate not in ("none", "tanh"):
        raise RuntimeError("approximate must be either 'none' or 'tanh'")
    return _activation_parameterized_unary(
        tensor, 65559, 0 if approximate == "none" else 1)


def _normalization_f32(input, dim, dtype, operation, name, _stacklevel=3):
    from ._tensor import float32, float64, _integer
    from ._grad_mode import is_grad_enabled

    tensor = _input(input, name)
    if dim is None:
        import warnings
        warnings.warn(
            f"Implicit dimension choice for {name} has been deprecated. "
            "Change the call to include dim=X as an argument.",
            stacklevel=_stacklevel,
        )
        rank = tensor.dim()
        dim = 0 if rank in (0, 1, 3) else 1
    dimension = _integer(dim, "dim")
    if dtype is not None and dtype is not float32 and not (dtype is float64 and tensor.dtype is float64):
        raise NotImplementedError("native normalization currently supports float32 output")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        metadata = tensor.metadata()
        if metadata.dtype is float64 and dtype is float32:
            raise NotImplementedError("native normalization dtype conversion is not yet supported")
        if tensor._rankn or metadata.dtype not in (float32, float64) or len(metadata.shape) > 4:
            raise NotImplementedError("native normalization currently supports float32 rank 0..4")
        bound = max(1, len(metadata.shape))
        if not -bound <= dimension < bound:
            raise IndexError(
                f"Dimension out of range (expected to be in range of [{-bound}, {bound - 1}], "
                f"but got {dimension})"
            )
        if operation == 65563:
            return session._wrap(session.native.command(
                140, handle, dimension, int(is_grad_enabled())))
        detached = None
        try:
            if not is_grad_enabled() and metadata.requires_grad:
                detached = tensor.detach()
                handle = session._handle(detached)
            return session._wrap(session.native.command(
                21, operation, handle, dimension))
        finally:
            if detached is not None:
                detached.release()


def softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Normalize an F32 tensor in HIA, with explicit or legacy implicit axis."""
    return _normalization_f32(input, dim, dtype, 20, "softmax", _stacklevel)


def log_softmax(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native F32 log-softmax with explicit or legacy implicit axis."""
    return _normalization_f32(input, dim, dtype, 21, "log_softmax", _stacklevel)


def softmin(input, dim=None, _stacklevel=3, dtype=None):
    """Apply native F32 softmin with graph and gradient-mode ownership."""
    return _normalization_f32(input, dim, dtype, 65563, "softmin", _stacklevel)
