def sub(input, other, *, alpha=1):
    """Subtract a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "sub")
    return _alpha_binary(input, other, alpha, 2)
