def add(input, other, *, alpha=1):
    """Add a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "add")
    return _alpha_binary(input, other, alpha, 1)
