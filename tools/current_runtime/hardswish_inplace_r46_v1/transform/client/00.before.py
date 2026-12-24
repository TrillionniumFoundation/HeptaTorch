def hardswish(input, inplace=False):
    """Apply native F32 Hardswish and its saved-input backward graph."""
    tensor = _input(input, "hardswish")
    if inplace:
        raise NotImplementedError("hardswish inplace requires native mutation support")
    return tensor._unary(65544)
