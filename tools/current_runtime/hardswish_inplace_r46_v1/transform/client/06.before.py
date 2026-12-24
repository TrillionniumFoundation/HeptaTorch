class Hardswish(Module):
    """Apply native F32 Hardswish to an owned tensor."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.hardswish(input, inplace=self.inplace)

    def extra_repr(self):
        return "inplace=True" if self.inplace else ""
