def hardsigmoid(input, inplace=False):
    """Apply native Hardsigmoid with optional in-place mutation."""
    tensor = _input(input, "hardsigmoid")
    if inplace:
        return tensor._hardsigmoid_inplace()
    return tensor._unary(65543)