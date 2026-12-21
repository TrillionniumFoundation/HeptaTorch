def sub(input, other):
    """Subtract a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "sub")
    return input - other
