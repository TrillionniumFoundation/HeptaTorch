class HardsigmoidBackward0(_NativeGradNode):
    __slots__ = ()


class CopySlices(_NativeGradNode):
    __slots__ = ()

    def name(self):
        return "torch::autograd::CopySlices"


_GRAD_NODE_TYPES = {