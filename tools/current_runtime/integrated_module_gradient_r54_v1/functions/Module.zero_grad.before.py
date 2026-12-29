    def zero_grad(self, set_to_none=True):
        _flag(set_to_none, "set_to_none")
        for parameter in self.parameters():
            if parameter.grad is not None:
                parameter.zero_grad(set_to_none=set_to_none)
