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
    value = _input(input, "mean")
    if dim is _REDUCTION_UNSPECIFIED and isinstance(keepdim, bool):
        raise TypeError(
            "mean() received an invalid combination of arguments - got (Tensor, keepdim=bool), but expected one of:\n"
            " * (Tensor input, *, torch.dtype dtype = None, Tensor out = None)\n"
            " * (Tensor input, tuple of ints dim, bool keepdim = False, *, torch.dtype dtype = None, Tensor out = None)\n")
    return value.mean(dim, keepdim)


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
    """Apply native Hardswish with optional in-place mutation."""
    tensor = _input(input, "hardswish")
    if inplace:
        return tensor._hardswish_inplace()
    return tensor._unary(65544)


def mish(input, inplace=False):
    """Apply native F32 Mish to an owned tensor."""
    tensor = _input(input, "mish")
    if inplace:
        return tensor._mish_inplace()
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
    explicit_dim = dim is not None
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
    if dtype is not None and dtype not in (float32, float64):
        raise NotImplementedError("native normalization currently supports float32 output")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        metadata = tensor.metadata()
        rank = len(metadata.shape)
        if (explicit_dim and operation in (20, 21)
                and metadata.dtype is float32 and dtype in (None, float32)
                and 5 <= rank <= 64 and metadata.numel <= 262144
                and not metadata.requires_grad):
            if not -rank <= dimension < rank:
                raise IndexError(
                    f"Dimension out of range (expected to be in range of [{-rank}, {rank - 1}], "
                    f"but got {dimension})"
                )
            return session._wrap(session.native.command(
                63329, 1, handle, operation, dimension, 0, 0, 0), rankn=True)
        if tensor._rankn or metadata.dtype not in (float32, float64) or len(metadata.shape) > 4:
            raise NotImplementedError("native normalization currently supports float32 rank 0..4")
        bound = max(1, len(metadata.shape))
        if not -bound <= dimension < bound:
            raise IndexError(
                f"Dimension out of range (expected to be in range of [{-bound}, {bound - 1}], "
                f"but got {dimension})"
            )
        if dtype is not None and dtype is not metadata.dtype:
            # Tensor values and their derivatives remain entirely in HIA.
            # Softmin negates the original dtype before its conversion.
            temporaries = []
            try:
                if not is_grad_enabled() and metadata.requires_grad:
                    detached = tensor.detach()
                    temporaries.append(detached)
                    handle = session._handle(detached)
                if operation == 65563:
                    negative = session._wrap(session.native.command(3, 6, handle))
                    temporaries.append(negative)
                    handle = session._handle(negative)
                converted = session._wrap(session.native.command(3, 64162, handle))
                temporaries.append(converted)
                result = session._wrap(session.native.command(
                    21, 20 if operation == 65563 else operation,
                    session._handle(converted), dimension))
                result._native_normalization_cast_backward = True
                return result
            finally:
                for temporary in reversed(temporaries):
                    temporary.release()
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


def layer_norm(input, normalized_shape, weight=None, bias=None, eps=1e-5):
    """Normalize trailing dimensions using the native LayerNorm operation."""
    import operator
    import math
    import struct
    from ._tensor import float32, float64
    from ._grad_mode import is_grad_enabled

    tensor = _input(input, "layer_norm")
    dimensions = tuple(operator.index(x) for x in normalized_shape)
    if not dimensions:
        raise RuntimeError(
            "Expected normalized_shape to be at least 1-dimensional, i.e., "
            "containing at least one element, but got normalized_shape = []")
    for parameter, name in ((weight, "weight"), (bias, "bias")):
        if parameter is not None:
            _input(parameter, "layer_norm " + name)
            if tuple(parameter.shape) != dimensions:
                raise RuntimeError(
                    f"Expected {name} to be of same shape as normalized_shape, "
                    f"but got {name} of shape {list(parameter.shape)} and "
                    f"normalized_shape = {list(dimensions)}")
    session = tensor._session
    with session._gate:
        metadata = tensor.metadata()
        shape = tuple(metadata.shape)
        if len(shape) < len(dimensions) or shape[-len(dimensions):] != dimensions:
            suffix = ", ".join(str(x) for x in dimensions)
            raise RuntimeError(
                f"Given normalized_shape={list(dimensions)}, expected input with shape "
                f"[*, {suffix}], but got input of size{list(shape)}")
        if tensor._rankn or len(shape) > 4 or metadata.dtype not in (float32, float64):
            raise NotImplementedError("native LayerNorm supports float32 and float64 rank 1..4")
        for parameter in (weight, bias):
            if parameter is not None:
                session._handle(parameter)
                if parameter.dtype is not metadata.dtype:
                    message = ("mixed dtype (CPU): expect parameter to have scalar type of Float"
                               if metadata.dtype is float32
                               else "mixed dtype (CPU): all inputs must share same datatype.")
                    raise RuntimeError(message)
        epsilon = float(eps)
        if metadata.dtype is float64:
            epsilon_bits = struct.unpack("<Q", struct.pack("<d", epsilon))[0]
        else:
            try:
                packed = struct.pack("<f", epsilon)
            except OverflowError:
                packed = struct.pack("<f", math.copysign(math.inf, epsilon))
            epsilon_bits = struct.unpack("<I", packed)[0]
        result = session._wrap(session.native.command(
            3, 64161, session._handle(tensor),
            0 if weight is None else session._handle(weight),
            0 if bias is None else session._handle(bias),
            len(dimensions), epsilon_bits, int(is_grad_enabled())))
        if result.requires_grad:
            session._requires_partial_backward = True
        return result


def _hardtanh_bound_word(value, parameter):
    if not isinstance(value, _softplus_numbers.Complex):
        raise TypeError(
            f"hardtanh(): argument '{parameter}' must be Number, not {type(value).__name__}")
    if isinstance(value, _softplus_numbers.Integral):
        if not -(1 << 63) <= value < (1 << 64):
            raise OverflowError("int too big to convert")
        magnitude = abs(int(value))
        converted = float(magnitude)
        # Preserve direct integer-to-F32 rounding if the intervening F64
        # rounding lands exactly on a midpoint between F32 values.
        if magnitude > (1 << 53):
            rounded_integer = int(converted)
            step = 1 << (magnitude.bit_length() - 24)
            if (rounded_integer != magnitude
                    and rounded_integer % step == step // 2):
                word = _softplus_struct.unpack(
                    "<Q", _softplus_struct.pack("<d", converted))[0]
                word += 1 if magnitude > rounded_integer else -1
                converted = _softplus_struct.unpack(
                    "<d", _softplus_struct.pack("<Q", word))[0]
        if value < 0:
            converted = -converted
    elif isinstance(value, _softplus_numbers.Real):
        converted = float(value)
    else:
        if value.imag != 0:
            raise RuntimeError("value cannot be converted to type float without overflow")
        converted = float(value.real)
    return _softplus_struct.unpack("<Q", _softplus_struct.pack("<d", converted))[0]


def hardtanh(input, min_val=-1.0, max_val=1.0, inplace=False):
    """Apply native F32 Hardtanh with its saved bounds and input."""
    if min_val > max_val:
        raise ValueError("min_val cannot be greater than max_val")
    tensor = _input(input, "hardtanh")
    if inplace:
        raise NotImplementedError("native Hardtanh inplace is not implemented")
    lower = _hardtanh_bound_word(min_val, "min_val")
    upper = _hardtanh_bound_word(max_val, "max_val")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        try:
            return session._wrap(session.native.command(
                3, 65540, handle, lower, upper))
        except _SoftplusNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error


def relu6(input, inplace=False):
    """Apply native F32 ReLU6 through the saved-bound Hardtanh graph."""
    tensor = _input(input, "relu6")
    if inplace:
        raise NotImplementedError("native ReLU6 inplace is not implemented")
    return hardtanh(tensor, 0.0, 6.0, False)


def _piecewise_parameter_word(value, operation, parameter):
    if not isinstance(value, _softplus_numbers.Complex):
        raise TypeError(
            f"{operation}(): argument '{parameter}' must be Number, not {type(value).__name__}")
    if isinstance(value, _softplus_numbers.Integral):
        if not -(1 << 63) <= value < (1 << 64):
            raise OverflowError("int too big to convert")
        magnitude = abs(int(value))
        converted = float(magnitude)
        # Preserve direct integer-to-F32 rounding if the intervening F64
        # rounding lands exactly on a midpoint between F32 values.
        if magnitude > (1 << 53):
            rounded_integer = int(converted)
            step = 1 << (magnitude.bit_length() - 24)
            if (rounded_integer != magnitude
                    and rounded_integer % step == step // 2):
                word = _softplus_struct.unpack(
                    "<Q", _softplus_struct.pack("<d", converted))[0]
                word += 1 if magnitude > rounded_integer else -1
                converted = _softplus_struct.unpack(
                    "<d", _softplus_struct.pack("<Q", word))[0]
        if value < 0:
            converted = -converted
    elif isinstance(value, _softplus_numbers.Real):
        converted = float(value)
    else:
        if value.imag != 0:
            raise RuntimeError("value cannot be converted to type float without overflow")
        converted = float(value.real)
    return _softplus_struct.unpack("<Q", _softplus_struct.pack("<d", converted))[0]



def leaky_relu(input, negative_slope=0.01, inplace=False):
    """Apply the native F32 LeakyReLU graph with its saved slope."""
    tensor = _input(input, "leaky_relu")
    if inplace:
        raise NotImplementedError("native LeakyReLU inplace is not implemented")
    return _activation_parameterized_unary(
        tensor, 65541,
        _piecewise_parameter_word(negative_slope, "leaky_relu", "negative_slope"))


def threshold(input, threshold, value, inplace=False):
    """Apply the native F32 threshold graph with both saved parameters."""
    tensor = _input(input, "threshold")
    if inplace:
        raise NotImplementedError("native Threshold inplace is not implemented")
    bound = _piecewise_parameter_word(threshold, "threshold", "threshold")
    replacement = _piecewise_parameter_word(value, "threshold", "value")
    session = tensor._session
    with session._gate:
        handle = session._handle(tensor)
        try:
            return session._wrap(session.native.command(
                3, 65542, handle, bound, replacement))
        except _SoftplusNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error


def prelu(input, weight):
    """Apply native F32 PReLU with a shared or channel-wise Tensor weight."""
    tensor = _input(input, "prelu")
    if not isinstance(weight, Tensor):
        raise TypeError("prelu(): weight must be a heptatorch.Tensor")
    from ._tensor import float32
    if tensor.dtype is not float32 or weight.dtype is not float32:
        raise NotImplementedError("native prelu supports float32 input and weight")
    session = tensor._session
    with session._gate:
        input_handle = session._handle(tensor)
        weight_handle = session._handle(weight)
        try:
            result = session._wrap(session.native.command(
                3, 65556, input_handle, weight_handle))
        except _SoftplusNativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error
        if result.requires_grad:
            session._requires_partial_backward = True
        return result


def conv2d(input, weight, bias=None, stride=1, padding=0, dilation=1, groups=1):
    """Run native CPU F32 convolution and its retained autograd graph."""
    tensor = _input(input, "conv2d")
    _input(weight, "conv2d weight")
    if bias is not None:
        _input(bias, "conv2d bias")
    return tensor._session.conv2d(tensor, weight, bias, stride, padding, dilation, groups)


# NLLLoss uses the existing owned F32 class-loss command and its Saved graph.
import operator as _nll_operator
import struct as _nll_struct
from ._tensor import float32 as _nll_float32, int64 as _nll_int64
from ._native import NativeError as _NllNativeError


def _nll_dtype_name(dtype):
    return {"float32": "Float", "float64": "Double", "float16": "Half",
            "bfloat16": "BFloat16", "int64": "Long", "int32": "Int",
            "int16": "Short", "int8": "Char", "uint8": "Byte",
            "bool": "Bool"}.get(str(dtype).rsplit(".", 1)[-1], str(dtype))


def nll_loss(input, target, weight=None, size_average=None, ignore_index=-100,
             reduce=None, reduction="mean"):
    """Compute F32 negative log likelihood through the native class-loss graph."""
    if size_average is not None or reduce is not None:
        reduction = _mse_legacy_reduction(size_average, reduce)
    reduction_code = _mse_reduction_enum(reduction)
    for value, name, position in ((input, "input", 1), (target, "target", 2),
                                  (weight, "weight", 3)):
        if (value is not None or name != "weight") and not isinstance(value, Tensor):
            raise TypeError(
                f"nll_loss_nd(): argument '{name}' (position {position}) must be Tensor, "
                f"not {type(value).__name__}")
    try:
        ignored = _nll_operator.index(ignore_index)
    except TypeError:
        raise TypeError(
            "nll_loss_nd(): argument 'ignore_index' (position 5) must be int, "
            f"not {type(ignore_index).__name__}") from None
    if not -(1 << 63) <= ignored < (1 << 63):
        raise OverflowError("int too big to convert")
    session = input._session
    with session._gate:
        ih, th = session._handle(input), session._handle(target)
        wh = 0 if weight is None else session._handle(weight)
        im, tm = input.metadata(), target.metadata()
        shape, tshape = tuple(im.shape), tuple(tm.shape)
        rank = len(shape)
        if rank == 0:
            raise ValueError("Expected 1 or more dimensions (got 0)")
        if rank > 4 or input._rankn or target._rankn:
            raise NotImplementedError("native nll_loss supports float32 input of rank 1..4")
        if rank > 1 and (not tshape or shape[0] != tshape[0]):
            batch = tshape[0] if tshape else 1
            raise ValueError(
                f"Expected input batch_size ({shape[0]}) to match target batch_size ({batch}).")
        if rank <= 2 and len(tshape) > 1:
            raise RuntimeError("0D or 1D target tensor expected, multi-target not supported")
        expected_shape = () if rank == 1 else (shape[0], *shape[2:])
        if tshape != expected_shape:
            raise RuntimeError(
                f"Expected target size {list(expected_shape)}, got {list(tshape)}")
        if im.dtype is not _nll_float32:
            raise NotImplementedError(
                f'"nll_loss_out_frame" not implemented for \'{_nll_dtype_name(im.dtype)}\'')
        if tm.dtype is not _nll_int64:
            raise RuntimeError(
                "expected target dtype to be Long or Byte, but got " + _nll_dtype_name(tm.dtype))
        classes = shape[0] if rank == 1 else shape[1]
        if weight is not None:
            wm = weight.metadata()
            if wm.requires_grad:
                kernel = "nll_loss_forward" if rank <= 2 else "nll_loss2d_forward"
                raise RuntimeError(
                    f"The function '{kernel}' is not differentiable with respect to argument "
                    "'weight'. This input cannot have requires_grad True.")
            if wm.dtype is not _nll_float32:
                raise RuntimeError("expected scalar type Float but found " + _nll_dtype_name(wm.dtype))
            if tuple(wm.shape) != (classes,):
                raise RuntimeError(
                    f"weight tensor should be defined either for all {classes} classes or no "
                    f"classes but got weight tensor of shape: {list(wm.shape)}")
        try:
            result = session._wrap(session.native.command(
                63270, 1 if weight is None else 2, ih, th, reduction_code,
                ignored & ((1 << 64) - 1), wh, 0))
        except _NllNativeError as error:
            if error.status == 7 and classes > 0:
                for (label,) in _nll_struct.iter_unpack("<q", target.to_bytes()):
                    if label != ignored and not 0 <= label < classes:
                        raise IndexError(f"Target {label} is out of bounds.") from None
            raise
        if result.requires_grad:
            session._requires_partial_backward = True
        return result


import numbers as _ce_numbers


def cross_entropy(input, target, weight=None, size_average=None, ignore_index=-100,
                  reduce=None, reduction="mean", label_smoothing=0.0):
    """Compute cross entropy with owned HIA normalization and loss operations."""
    if size_average is not None or reduce is not None:
        reduction = _mse_legacy_reduction(size_average, reduce)
    reduction_code = _mse_reduction_enum(reduction)
    reduction = ("none", "mean", "sum")[reduction_code]
    for value, name, position in ((input, "input", 1), (target, "target", 2),
                                  (weight, "weight", 3)):
        if (value is not None or name != "weight") and not isinstance(value, Tensor):
            raise TypeError(
                f"cross_entropy_loss(): argument '{name}' (position {position}) "
                f"must be Tensor, not {type(value).__name__}")
    try:
        ignored = _nll_operator.index(ignore_index)
    except TypeError:
        raise TypeError(
            "cross_entropy_loss(): argument 'ignore_index' (position 5) must be int, "
            f"not {type(ignore_index).__name__}") from None
    if not -(1 << 63) <= ignored < (1 << 63):
        raise OverflowError("int too big to convert")
    if not isinstance(label_smoothing, _ce_numbers.Real):
        raise TypeError(
            "cross_entropy_loss(): argument 'label_smoothing' (position 6) "
            f"must be float, not {type(label_smoothing).__name__}")
    smoothing = float(label_smoothing)
    session = input._session
    temporary = []
    result = None
    def hold(tensor):
        temporary.append(tensor)
        return tensor
    with session._gate:
        session._handle(input)
        session._handle(target)
        if weight is not None:
            session._handle(weight)
        im, tm = input.metadata(), target.metadata()
        shape, target_shape = tuple(im.shape), tuple(tm.shape)
        rank = len(shape)
        probability = shape == target_shape
        if probability and tm.dtype is _nll_int64:
            raise RuntimeError(
                "Expected floating point type for target with class probabilities, got Long")
        if probability and ignored >= 0:
            raise RuntimeError("ignore_index is not supported for floating point target")
        if rank == 0:
            raise ValueError("Expected 1 or more dimensions (got 0)")
        if rank > 4 or input._rankn or target._rankn:
            raise NotImplementedError("native cross_entropy supports float32 input of rank 1..4")
        if im.dtype is not _nll_float32:
            raise NotImplementedError(
                f'"log_softmax_lastdim_kernel_impl" not implemented for \'{_nll_dtype_name(im.dtype)}\'')
        if smoothing > 1.0:
            raise RuntimeError(
                f"label_smoothing must be between 0.0 and 1.0. Got: {smoothing:g}")
        axis = 0 if rank == 1 else 1
        classes = shape[axis]
        if weight is not None:
            wm = weight.metadata()
            if probability and tuple(wm.shape) != (classes,):
                raise RuntimeError(
                    f"cross_entropy: weight tensor should be defined either for all {classes} "
                    f"classes or no classes but got weight tensor of shape: {list(wm.shape)}")
            if not probability and wm.requires_grad:
                kernel = "nll_loss_forward" if rank <= 2 else "nll_loss2d_forward"
                raise RuntimeError(
                    f"The function '{kernel}' is not differentiable with respect to argument "
                    "'weight'. This input cannot have requires_grad True.")
        try:
            logp = hold(log_softmax(input, dim=axis))
            if probability:
                mixed = target
                if smoothing > 0.0:
                    scaled = hold(target * (1.0 - smoothing))
                    mixed = hold(scaled + smoothing / classes)
                product = hold(logp * mixed)
                if weight is not None:
                    w = weight
                    if wm.dtype is _nll_int64:
                        w = hold(session._wrap(session.native.command(
                            108, session._handle(weight), 0, 0, 0, 0, 0, 0)))
                    if rank != 1:
                        w = hold(w.view((1, -1) + (1,) * (rank - 2)))
                    product = hold(product * w)
                if reduction == "none":
                    total = hold(product.sum(axis))
                    result = -total
                elif reduction == "sum":
                    total = hold(product.sum())
                    result = -total
                else:
                    positions = 1
                    for dimension, size in enumerate(shape):
                        if dimension != axis:
                            positions *= size
                    if positions == 0:
                        total = hold(product.mean())
                        result = -total
                    else:
                        total = hold(product.sum())
                        negative = hold(-total)
                        result = session._wrap(session.native.command(
                            63271, 3, session._handle(negative), positions, 0, 0, 0, 0))
            else:
                nll = hold(nll_loss(logp, target, weight=weight,
                                    ignore_index=ignored, reduction=reduction))
                if not smoothing > 0.0:
                    result = nll
                else:
                    product = logp
                    if weight is not None:
                        w = weight
                        if rank != 1:
                            w = hold(w.view((1, -1) + (1,) * (rank - 2)))
                        product = hold(logp * w)
                    total = hold(product.sum(axis, keepdim=True))
                    expanded = hold(total.expand(shape))
                    smooth_reduction = "sum" if weight is not None and reduction == "mean" else reduction
                    smooth = hold(nll_loss(expanded, target, ignore_index=ignored,
                                           reduction=smooth_reduction))
                    if weight is not None and reduction == "mean":
                        negative_ones = hold(session.full(shape, -1.0, dtype=_nll_float32))
                        denominator = hold(nll_loss(negative_ones, target, weight=weight,
                                                    ignore_index=ignored, reduction="sum"))
                        smooth = hold(smooth / denominator)
                    hard_part = hold(nll * (1.0 - smoothing))
                    smooth_part = hold(smooth * (smoothing / classes))
                    result = hard_part + smooth_part
            if result.requires_grad:
                session._requires_partial_backward = True
            return result
        finally:
            for tensor in reversed(temporary):
                if tensor is not result and not tensor._released:
                    tensor.release()


def dropout(input, p=0.5, training=True, inplace=False):
    """Apply CPU dropout through the native generator and tensor graph."""
    from ._tensor import _default_generator, float32
    from ._native import NativeError, ProtocolError
    from ._grad_mode import is_grad_enabled
    import struct
    if p < 0.0 or p > 1.0:
        raise ValueError(f"dropout probability has to be between 0 and 1, but got {p}")
    input = _input(input, "dropout")
    if not isinstance(training, bool):
        raise TypeError("dropout(): train must be bool")
    probability = struct.unpack("<Q", struct.pack("<d", p))[0]
    session = input._session
    with session._gate:
        if input.dtype is not float32:
            raise TypeError("native dropout requires a float32 tensor")
        generator = _default_generator(session)
        try:
            row = session.native.command(
                84 if inplace else 83, session._handle(input),
                generator._checked_handle(), probability, int(training),
                int(not is_grad_enabled()))
            if row.payload:
                if not inplace or row.value != 0 or len(row.payload) != 24:
                    raise ProtocolError("invalid native dropout application result")
                marker, status, phase = struct.unpack("<3Q", row.payload)
                if marker != 1146244946 or phase != 1 or status not in (64110, 64111):
                    raise ProtocolError("invalid native dropout application failure")
                raise NativeError(status)
        except NativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error
        result = session._wrap(row)
        session._requires_partial_backward = True
        return result

def _avg_pool2d_pair(value, name, *, positive):
    import operator
    if isinstance(value, (tuple, list)):
        if len(value) not in (1, 2):
            raise RuntimeError(f"{name} must be a single int or a tuple of two ints")
        values = tuple(value) * 2 if len(value) == 1 else tuple(value)
    else:
        values = (value, value)
    try:
        pair = tuple(operator.index(x) for x in values)
    except TypeError:
        raise TypeError(f"avg_pool2d(): {name} must contain integers") from None
    if any(x < (1 if positive else 0) or x > 262144 for x in pair):
        raise RuntimeError(f"avg_pool2d(): invalid {name}")
    return (pair[0] << 32) | pair[1]


def avg_pool2d(input, kernel_size, stride=None, padding=0, ceil_mode=False,
               count_include_pad=True, divisor_override=None):
    """Apply native CPU average pooling with its actual autograd node."""
    from ._native import NativeError
    from ._tensor import float32
    from ._grad_mode import is_grad_enabled
    import operator
    input = _input(input, "avg_pool2d")
    if not isinstance(ceil_mode, bool):
        raise TypeError("avg_pool2d(): ceil_mode must be bool")
    if not isinstance(count_include_pad, bool):
        raise TypeError("avg_pool2d(): count_include_pad must be bool")
    kernel = _avg_pool2d_pair(kernel_size, "kernel_size", positive=True)
    step = _avg_pool2d_pair(kernel_size if stride is None else stride, "stride", positive=True)
    pad = _avg_pool2d_pair(padding, "padding", positive=False)
    divisor = 0
    if divisor_override is not None:
        try:
            divisor = operator.index(divisor_override)
        except TypeError:
            raise TypeError("avg_pool2d(): divisor_override must be int") from None
        if divisor == 0:
            raise RuntimeError("divisor must be not zero")
        if divisor < -(1 << 63) or divisor >= (1 << 63):
            raise OverflowError("divisor_override is outside signed 64-bit range")
    session = input._session
    with session._gate:
        handle = session._handle(input)
        if input.dtype is not float32:
            raise TypeError("native avg_pool2d requires a float32 tensor")
        if len(input.shape) < 3:
            raise IndexError("avg_pool2d(): input must have at least three dimensions")
        if len(input.shape) != 3 and len(input.shape) != 4:
            raise RuntimeError("avg_pool2d(): expected a 3D or 4D tensor")
        flags = int(count_include_pad) | (int(ceil_mode) << 1) | (int(not is_grad_enabled()) << 2)
        try:
            row = session.native.command(23, 23, handle, kernel, step, pad, flags, divisor & ((1 << 64) - 1))
        except NativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error
        output = session._wrap(row)
        if output.requires_grad:
            session._requires_partial_backward = True
        return output

def _max_pool2d_pair(value, name, *, positive):
    import operator
    if isinstance(value, (tuple, list)):
        if len(value) not in (1, 2):
            raise RuntimeError(f"{name} must be a single int or a tuple of two ints")
        values = tuple(value) * 2 if len(value) == 1 else tuple(value)
    else:
        values = (value, value)
    try:
        pair = tuple(operator.index(x) for x in values)
    except TypeError:
        raise TypeError(f"max_pool2d(): {name} must contain integers") from None
    if any(x < (1 if positive else 0) or x > 262144 for x in pair):
        raise RuntimeError(f"max_pool2d(): invalid {name}")
    return (pair[0] << 32) | pair[1]


def max_pool2d_with_indices(input, kernel_size, stride=None, padding=0,
                            dilation=1, ceil_mode=False, return_indices=False):
    """Pool through the native graph and return its real int64 indices."""
    import struct
    from ._native import NativeError, ProtocolError, Response
    from ._tensor import float32, int64
    from ._grad_mode import is_grad_enabled
    input = _input(input, "max_pool2d_with_indices")
    if not isinstance(ceil_mode, bool):
        raise TypeError("max_pool2d_with_indices(): ceil_mode must be bool")
    kernel = _max_pool2d_pair(kernel_size, "kernel_size", positive=True)
    step = _max_pool2d_pair(kernel_size if stride is None or stride == [] else stride,
                           "stride", positive=True)
    pad = _max_pool2d_pair(padding, "padding", positive=False)
    dil = _max_pool2d_pair(dilation, "dilation", positive=True)
    session = input._session
    with session._gate:
        handle = session._handle(input)
        if input.dtype is not float32:
            raise TypeError("native max_pool2d requires a float32 tensor")
        if len(input.shape) not in (3, 4):
            raise RuntimeError("max_pool2d(): expected a 3D or 4D tensor")
        flags = 8 | (int(ceil_mode) << 1) | (int(not is_grad_enabled()) << 2)
        try:
            row = session.native.command(23, 24, handle, kernel, step, pad, flags, dil)
        except NativeError as error:
            translated = RuntimeError(str(error))
            translated.status = error.status
            raise translated from error
        if not row.value or len(row.payload) != 8:
            raise ProtocolError("invalid native max_pool2d pair response")
        index_handle, = struct.unpack("<Q", row.payload)
        if not index_handle or index_handle == row.value:
            raise ProtocolError("invalid native max_pool2d indices handle")
        output = session._wrap(Response(row.opcode, row.value, b""))
        try:
            indices = session._wrap(Response(row.opcode, index_handle, b""))
            try:
                if (indices.dtype is not int64 or indices.shape != output.shape
                        or indices.requires_grad):
                    raise ProtocolError("invalid native max_pool2d indices metadata")
            except BaseException:
                indices.release()
                raise
        except BaseException:
            output.release()
            raise
        if output.requires_grad:
            session._requires_partial_backward = True
        return output, indices


def max_pool2d(input, kernel_size, stride=None, padding=0, dilation=1,
               ceil_mode=False, return_indices=False):
    """Apply native CPU max pooling with optional genuine indices."""
    output, indices = max_pool2d_with_indices(input, kernel_size, stride, padding,
                                              dilation, ceil_mode, return_indices)
    if return_indices:
        return output, indices
    indices.release()
    return output


def _join_tensors(tensors, dim, out, operation):
    """Join ordinary F32 tensors using the original native join command."""
    from ._native import Payload
    from ._tensor import _integer, float32
    import struct

    if not isinstance(tensors, (tuple, list)):
        raise TypeError(operation + "(): tensors must be a tuple or list of Tensors")
    tensors = tuple(tensors)
    if not tensors:
        raise RuntimeError(operation + "(): expected a non-empty list of Tensors")
    for index, tensor in enumerate(tensors):
        if not isinstance(tensor, Tensor):
            raise TypeError("expected Tensor as element " + str(index) + " in argument 0")
    if out is not None:
        raise NotImplementedError("native " + operation + " out= is not implemented")
    dimension = _integer(dim, "dim")
    session = tensors[0]._session
    with session._gate:
        handles = [session._handle(tensor) for tensor in tensors]
        metadata = [tensor.metadata() for tensor in tensors]
        if any(meta.dtype is not float32 for meta in metadata):
            raise NotImplementedError("native " + operation + " currently supports float32 inputs")
        max_rank = 3 if operation == "stack" else 4
        if any(len(meta.shape) > max_rank for meta in metadata):
            raise NotImplementedError("native " + operation + " currently supports output rank at most four")
        payload = struct.pack("<" + "Q" * (len(handles) + 1), len(handles), *handles)
        opcode = 35 if operation == "stack" else 34
        return session._wrap(session.native.command(opcode, dimension, Payload(payload)))


def cat(tensors, dim=0, *, out=None):
    """Concatenate F32 tensors through the native HIA join and backward path."""
    return _join_tensors(tensors, dim, out, "cat")


def stack(tensors, dim=0, *, out=None):
    """Insert an axis and stack F32 tensors using the native HIA join."""
    return _join_tensors(tensors, dim, out, "stack")


def concat(tensors, dim=0, *, out=None):
    """Alias of cat."""
    return cat(tensors, dim, out=out)


def concatenate(tensors, dim=0, *, out=None):
    """Alias of cat."""
    return cat(tensors, dim, out=out)


from ._activation_rrelu import rrelu
