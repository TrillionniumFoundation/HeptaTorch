def add(input, other):
    """Add a Tensor and a Tensor or numeric scalar in the native runtime."""
    input, other = _operands(input, other, "add")
    return input + other
