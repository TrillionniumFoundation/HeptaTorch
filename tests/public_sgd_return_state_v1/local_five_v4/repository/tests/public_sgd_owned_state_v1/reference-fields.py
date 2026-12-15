"""Original complete Torch observation helpers, without its recipe execution."""
import gc
import warnings

def reference_fields(torch):
    def info(tensor):
        assert tensor.dtype == torch.float32 and tensor.device.type == 'cpu'
        words = tensor.detach().contiguous().reshape(-1).view(torch.int32).tolist()
        return {'shape': list(tensor.shape), 'strides': list(tensor.stride()),
                'storage_offset_bytes': tensor.storage_offset()*tensor.element_size(),
                'storage_bytes': tensor.untyped_storage().nbytes(),
                'dtype': str(tensor.dtype), 'requires_grad': bool(tensor.requires_grad),
                'is_leaf': bool(tensor.is_leaf), 'version': int(tensor._version),
                'binary32_words': [int(word) & 0xffffffff for word in words],
                'values': tensor.detach().reshape(-1).tolist(),
                'tensor_identity': str(tensor._cdata),
                'storage_identity': str(tensor.untyped_storage()._cdata)}

    class WeakStorage:
        def __init__(self, tensor):
            self.token = tensor.untyped_storage()._weak_ref()
        def expired(self):
            gc.collect()
            return bool(torch.UntypedStorage._expired(self.token))
        def close(self):
            torch.UntypedStorage._free_weak_ref(self.token)

    def make(values):
        return torch.tensor(values, dtype=torch.float32, requires_grad=True)

    def backward(parameter, values):
        parameter.backward(torch.tensor(values, dtype=torch.float32).reshape(parameter.shape))

    def sgd(params, **overrides):
        config = dict(lr=.125, momentum=0., dampening=0., weight_decay=0.,
                      nesterov=False, maximize=False, foreach=False, fused=False)
        config.update(overrides)
        return torch.optim.SGD(params, **config)

    def adam(params, decoupled=False):
        constructor = torch.optim.AdamW if decoupled else torch.optim.Adam
        return constructor(params, lr=.125, betas=(.5, .75), eps=.01,
                           weight_decay=.25, foreach=False, fused=False)

    def field(value):
        if isinstance(value, torch.Tensor):
            return {'tensor': info(value)}
        if isinstance(value, (str, bool, int, float, type(None))):
            return value
        if isinstance(value, (tuple, list)):
            return [field(item) for item in value]
        raise TypeError(('unsupported observed state/config value', type(value).__name__))

    def snapshot(params, optimizer=None):
        result = {'parameters': {name: info(tensor) for name, tensor in params.items()},
                  'gradients': {name: None if tensor.grad is None else info(tensor.grad)
                                for name, tensor in params.items()}}
        if optimizer is not None:
            result['optimizer_state'] = {}
            for name, tensor in params.items():
                existing = optimizer.state.get(tensor, {})
                result['optimizer_state'][name] = {'entry_exists': tensor in optimizer.state,
                    'fields': {key: field(value) for key, value in existing.items()}}
            result['state_entries'] = len(optimizer.state)
            result['groups'] = [
                {'parameters': [str(tensor._cdata) for tensor in group['params']],
                 'config': {key: field(value) for key, value in group.items() if key != 'params'}}
                for group in optimizer.param_groups]
        return result

    def invoke(label, function):
        row = {'action': label}
        result = None
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                result = function()
                row['outcome'] = 'SUCCEEDED'
                if result is not None:
                    row['return_type'] = type(result).__name__
            except Exception as error:
                row.update(outcome='RAISED', exception_type=type(error).__name__, message=str(error))
        row['warnings'] = [{'category': item.category.__name__, 'message': str(item.message)} for item in caught]
        return result, row

    def action(label, function, params, optimizer=None):
        before = snapshot(params, optimizer)
        _, result = invoke(label, function)
        result.update(before=before, after=snapshot(params, optimizer))
        return result

    return dict(info=info, snapshot=snapshot, sgd=sgd)
