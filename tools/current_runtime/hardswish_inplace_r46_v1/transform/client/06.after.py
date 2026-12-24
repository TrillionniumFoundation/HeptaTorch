class Hardswish(Module):
    """Apply native CPU Hardswish."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.hardswish(input, inplace=self.inplace)

    def extra_repr(self):
        return ""
