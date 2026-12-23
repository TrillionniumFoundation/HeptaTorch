"""Select public Tensor.mean or the executed package mean export for real tests.

No wire command, metadata override, training flag or numerical operation is added.
The caller supplies the unchanged real NativeAPI/TorchAPI base class.
"""
CALL_FORMS = ("tensor", "functional")


def _call_form(value):
    if type(value) is not str or value not in CALL_FORMS:
        raise ValueError("public mean call_form must be tensor or functional")
    return value


def native_api_class(base, package, *, call_form):
    form = _call_form(call_form)
    tensors = package.tensors
    if (getattr(package, "mean", None) is not tensors.mean
            or package.Tensor is not tensors.Tensor
            or "mean" not in package.__all__):
        raise RuntimeError("execute and verify the complete fixed public package initializer")

    class PublicMeanNativeAPI(base):
        public_mean_call_form = form
        public_mean_package = package

        def mean_public(self, value, *, dim=None, keepdim=False, **kwargs):
            if form == "tensor":
                return value.mean(dim=dim, keepdim=keepdim, **kwargs)
            return package.mean(value, dim=dim, keepdim=keepdim, **kwargs)

        def mean_direct(self, value):
            return self.mean_public(value)

    return PublicMeanNativeAPI


def torch_api_class(base, *, call_form):
    form = _call_form(call_form)

    class PublicMeanTorchAPI(base):
        public_mean_call_form = form

        def mean_public(self, value, *, dim=None, keepdim=False, **kwargs):
            if form == "tensor":
                return value.mean(dim=dim, keepdim=keepdim, **kwargs)
            return self.torch.mean(value, dim=dim, keepdim=keepdim, **kwargs)

        def mean_direct(self, value):
            return self.mean_public(value)

    return PublicMeanTorchAPI
