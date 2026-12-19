#!/usr/bin/env python3
"""Observe public cumulative products using the fixed Torch CPU process."""
import traceback
import warnings

FIELDS = ['dtype', 'element_size', 'shape', 'strides', 'numel', 'storage_bytes',
          'storage_offset', 'version', 'requires_grad', 'is_leaf', 'is_view',
          'retains_grad', 'logical_hex', 'storage_hex']

def need(value, message):
    if not value:
        raise ValueError(message)

def execute(torch, spec):
    snapshots = 0
    def snapshot(tensor):
        nonlocal snapshots
        need(tensor.dtype in (torch.float32, torch.float64) and tensor.device.type == 'cpu',
             'actual CPU floating Tensor')
        snapshots += 1
        raw = bytes(tensor.detach().reshape(-1).view(torch.uint8).tolist())
        result = dict(dtype={torch.float32: 0, torch.float64: 4}[tensor.dtype],
                      element_size=tensor.element_size(), shape=list(tensor.shape),
                      strides=list(tensor.stride()), numel=tensor.numel(),
                      storage_bytes=tensor.untyped_storage().nbytes(),
                      storage_offset=tensor.storage_offset(), version=tensor._version,
                      requires_grad=tensor.requires_grad, is_leaf=tensor.is_leaf,
                      is_view=tensor._is_view(), retains_grad=tensor.retains_grad,
                      logical_hex=raw.hex(), storage_hex=bytes(tensor.untyped_storage()).hex())
        need(set(result) == set(FIELDS), 'all fourteen original Tensor fields')
        return result

    record = dict(index=spec['index'], name=spec['name'], case=spec, observations=[],
                  backward=[], error=None, status='FAIL_COMPLETE_REFERENCE_OBSERVATION')
    stage = 'factory'
    captured = []
    try:
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            dtype = torch.float32 if spec['dtype'] == 0 else torch.float64
            integer = torch.int32 if spec['dtype'] == 0 else torch.int64
            bits = 32 if spec['dtype'] == 0 else 64
            values = [int(value, 16) for value in spec['storage_words']]
            signed = [value if value < (1 << (bits-1)) else value - (1 << bits) for value in values]
            base = torch.tensor(signed, dtype=integer).view(dtype).reshape(spec['base_shape']).clone()
            need(base.is_leaf and not base._is_view() and not base.requires_grad and base._version == 0,
                 'fresh untracked completely initialized base')
            source = base
            for operation in spec['operations']:
                if operation['kind'] == 'transpose':
                    source = source.transpose(*operation['axes'])
                elif operation['kind'] == 'as_strided':
                    source = source.as_strided(operation['shape'], operation['strides'], operation['offset'])
                else:
                    raise ValueError('unknown frozen layout operation')
            def capture(label, role, tensor):
                record['observations'].append(dict(stage=label, role=role, tensor=snapshot(tensor)))
            stage = 'before_cumprod'
            capture(stage, 'base', base)
            capture(stage, 'input', source)
            result = source.cumprod(spec['dim'])
            stage = 'after_cumprod'
            capture(stage, 'input', source)
            capture(stage, 'result', result)
            del source, base
            stage = 'after_all_source_release'
            capture(stage, 'result', result)
            need(snapshots == spec['expected_snapshot_count'] == 5, 'all five complete observations')
            del result
        need(not captured, 'no unexpected reference warnings')
        record['status'] = 'PASS_COMPLETE_REFERENCE_OBSERVATION'
    except BaseException as error:
        record['error'] = dict(stage=stage, type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc())
    record.update(warnings=[dict(category=w.category.__name__, message=str(w.message)) for w in captured],
                  snapshots=snapshots, snapshot_count=snapshots, successful_backward=0, saved_error_count=0)
    return record
