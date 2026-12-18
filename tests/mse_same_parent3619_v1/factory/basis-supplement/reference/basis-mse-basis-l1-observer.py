"""The twelve Tensor fields exposed by the ordinary native public protocol."""
def observe(t):
    return dict(dtype={"torch.float32":0,"torch.float64":4,"torch.int64":2}[str(t.dtype)],
        element_size=t.element_size(),shape=list(t.shape),strides=list(t.stride()),numel=t.numel(),
        storage_bytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),version=t._version,
        requires_grad=t.requires_grad,is_leaf=t.is_leaf,retains_grad=t.retains_grad,
        logical_hex=t.detach().contiguous().numpy().tobytes().hex())
