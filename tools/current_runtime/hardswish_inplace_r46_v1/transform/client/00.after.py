def hardswish(input, inplace=False):
    """Apply native Hardswish with optional in-place mutation."""
    tensor = _input(input, "hardswish")
    if inplace:
        return tensor._hardswish_inplace()
    return tensor._unary(65544)
