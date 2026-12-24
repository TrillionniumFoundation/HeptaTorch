class Hardsigmoid(Module):
    """Apply native CPU Hardsigmoid."""

    __constants__ = ["inplace"]

    def __init__(self, inplace=False):
        super().__init__()
        self.inplace = inplace

    def forward(self, input):
        return functional.hardsigmoid(input, inplace=self.inplace)

    def extra_repr(self):
        return ""