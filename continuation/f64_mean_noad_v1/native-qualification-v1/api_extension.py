"""Exercise the new HIA (4, 8, handle) branch through unchanged real APIs.

The caller supplies the already admitted original NativeAPI/TorchAPI classes.
No Tensor, Runtime, Session, metadata, lifecycle or provenance method is replaced.
"""

def native_api_class(base):
    class F64MeanNativeAPI(base):
        def mean_direct(self, value):
            runtime = self.runtime
            with runtime._lock:
                runtime._check_open()
                runtime._drain_locked()
                runtime._require_tensor(value)
                record, = runtime._exchange_locked([(4, 8, value._handle)])
                return runtime._adopt_locked(record)
    return F64MeanNativeAPI


def torch_api_class(base):
    class F64MeanTorchAPI(base):
        def mean_direct(self, value):
            return self.torch.mean(value)
    return F64MeanTorchAPI
