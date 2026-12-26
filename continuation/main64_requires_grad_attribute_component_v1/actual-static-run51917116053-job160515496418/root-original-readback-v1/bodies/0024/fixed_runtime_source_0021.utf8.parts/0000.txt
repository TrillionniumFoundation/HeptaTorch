"""One client-only insertion; existing methods and all HIA bytes are retained."""
ANCHOR = "    @property\n    def requires_grad(self):\n        return self.metadata().requires_grad\n\n"
ADDITION = "    @requires_grad.setter\n    def requires_grad(self, value):\n        if type(value) is not bool:\n            raise RuntimeError(\"requires_grad must be a bool\")\n        with self._session._gate:\n            self._session._handle(self)\n            if self._rankn:\n                raise NotImplementedError(\n                    \"requires_grad attribute assignment is limited to ordinary rank-0..4 tensors\")\n            metadata = self.metadata()\n            if len(metadata.shape) > 4:\n                raise NotImplementedError(\n                    \"requires_grad attribute assignment is limited to ordinary rank-0..4 tensors\")\n            if metadata.dtype.value not in (0, 1, 2, 9):\n                raise NotImplementedError(\n                    \"requires_grad attribute assignment is admitted for float32 and non-differentiable dtypes\")\n            if not self.is_leaf:\n                message = \"you can only change requires_grad flags of leaf variables.\"\n                if not value:\n                    message += (\n                        \" If you want to use a computed variable in a subgraph \"\n                        \"that doesn't require differentiation use var_no_grad = var.detach().\")\n                raise RuntimeError(message)\n            if value and metadata.dtype is not float32:\n                raise RuntimeError(\n                    \"only Tensors of floating point and complex dtype can require gradients\")\n            self.requires_grad_(value)\n\n    @requires_grad.deleter\n    def requires_grad(self):\n        raise RuntimeError(\"requires_grad must be a bool\")\n\n"

def transform(before):
    assert before.count(ANCHOR) == 1
    assert "@requires_grad.setter" not in before
    assert "@requires_grad.deleter" not in before
    after = before.replace(ANCHOR, ANCHOR + ADDITION, 1)
    assert after.replace(ADDITION, "", 1) == before
    return after

def inverse(after):
    assert after.count(ADDITION) == 1
    before = after.replace(ADDITION, "", 1)
    assert transform(before) == after
    return before
