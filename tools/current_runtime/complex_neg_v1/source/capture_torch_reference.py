"""Capture native negative operations, complete traffic, and process termination."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import struct
import sys
import time

def digest(data):
    return hashlib.sha256(data).hexdigest()

def identity(path):
    data = path.read_bytes()
    s = path.stat()
    return {'bytes': len(data), 'sha256': digest(data),
            'physical': [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode, s.st_nlink]}

def save(path, value):
    data = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with path.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

def snap(tensor):
    meta = tensor.metadata()
    return {'handle': tensor._handle, 'shape': list(meta.shape), 'strides': list(meta.strides),
            'dtype': meta.dtype.name, 'numel': meta.numel,
            'requires_grad': meta.requires_grad, 'is_leaf': meta.is_leaf,
            'incarnation': meta.incarnation, 'storage_id': meta.storage_id,
            'version_id': meta.version_id, 'version': meta.version,
            'storage_offset_bytes': meta.storage_offset_bytes, 'storage_bytes': meta.storage_bytes,
            'raw_hex': tensor.to_bytes().hex()}

def capture_one(spec, category, ht, image, image_pin, out):
    folder = out / 'cases' / spec['id']
    folder.mkdir(parents=True, exist_ok=False)
    row = {'id': spec['id'], 'category': category, 'status': 'CAPTURED', 'observations': [], 'released_handles': [], 'audits': []}
    def observe(label, tensor):
        data = snap(tensor)
        row['observations'].append({'label': label, **data})
        return data
    def release(tensor):
        if not tensor._released:
            handle = tensor._handle
            tensor.release()
            row['released_handles'].append(handle)
    with ht.TensorSession(image, expected_sha256=image_pin['sha256'], trace_directory=folder / 'trace') as session:
        owned = []
        try:
            dtype = getattr(ht, spec.get('source_dtype', spec['dtype']))
            x = session.from_bytes(bytes.fromhex(spec['raw_hex']), spec['shape'], dtype=dtype,
                                   requires_grad=category == 'real_ad')
            owned.append(x)
            observe('literal', x)
            for index, transform in enumerate(spec.get('transforms', [])):
                x = getattr(x, transform['op'])(*transform['args'])
                owned.append(x)
                observe('view-' + str(index), x)
            if 'complex_product' in spec:
                x = x * complex(*spec['complex_product'])
                owned.append(x)
                observe('complex-product', x)
            original = observe('input-before', x)
            row['input'] = original
            if category == 'positive':
                y = ht.neg(x) if spec['call'] == 'function' else x.neg()
                first = observe('negative', y)
                z = ht.neg(y)
                second = observe('double-negative', z)
                row.update(negative=first, double_negative=second)
                row['input_after'] = observe('input-after', x)
                for parent in reversed(owned):
                    release(parent)
                row['negative_after_input_release'] = observe('negative-after-input-release', y)
                row['double_after_input_release'] = observe('double-after-input-release', z)
                release(y)
                release(z)
            elif category == 'real_ad':
                y = -x
                owned.append(y)
                row['negative'] = observe('negative', y)
                loss = y.sum()
                owned.append(loss)
                loss.backward()
                grad = x.grad
                assert grad is not None
                owned.append(grad)
                row['gradient'] = observe('gradient', grad)
            else:
                label = spec['label']
                handle = x._handle
                if label == 'expired-handle':
                    release(x)
                try:
                    if label == 'old-neg':
                        response = session.native.command(3, 6, handle)
                    elif label == 'reserved':
                        response = session.native.command(3, 60123, handle, 1)
                    elif label == 'same-frame-double':
                        responses = session.native.request([(3, 60123, handle), (3, 60123, ht.reference(1))])
                        y, z = (session._wrap(v) for v in responses)
                        owned.extend((y, z))
                        row['negative'] = observe('negative', y)
                        row['double_negative'] = observe('double-negative', z)
                    else:
                        response = session.native.command(3, 60123, handle)
                    row['native_status'] = 0
                except ht.NativeError as error:
                    row['native_status'] = error.status
                if not x._released:
                    row['input_after'] = observe('input-after', x)
            row['audits'].append(session.audit())
        except Exception as error:
            row.update(status='ERROR', exception_type=type(error).__name__, exception_message=str(error))
            if isinstance(error, ht.NativeError):
                row['native_status'] = error.status
            if owned and not owned[-1]._released:
                row['input_after_error'] = observe('input-after-error', owned[-1])
        finally:
            for tensor in reversed(owned):
                release(tensor)
    terminal = json.loads((folder / 'trace/transport.json').read_bytes())
    assert terminal['exit_code'] == 0 and terminal['clean_eof'] and terminal['process_stopped']
    assert terminal['error'] is None and not terminal['cleanup_errors'] and not terminal['automatic_request_retry']
    assert terminal['attempted_frames'] == terminal['completed_frames']
    expected_image = {k: image_pin[k] for k in ('bytes', 'sha256')}
    assert terminal['binary_before'] == terminal['binary_after'] == expected_image
    assert (folder / 'trace/stderr.bin').read_bytes() == (folder / 'trace/stdout-after-responses.bin').read_bytes() == b''
    row['terminal'] = {'exit_code': 0, 'clean_eof': True, 'frames': terminal['completed_frames']}
    save(folder / 'result.json', row)
    return row

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bindings', type=Path, required=True)
    ap.add_argument('--image', type=Path, required=True)
    ap.add_argument('--image-sha256', required=True)
    ap.add_argument('--frozen', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True, exist_ok=False)
    files = sorted(a.bindings.glob('*.py'))
    assert len(files) == 11
    inputs = files + [a.image, Path(__file__)] + sorted(a.frozen.glob('*.json'))
    before = {str(p.resolve()): identity(p) for p in inputs}
    assert identity(a.image)['sha256'] == a.image_sha256
    sys.path.insert(0, str(a.bindings.parent))
    ht = importlib.import_module('heptatorch')
    assert Path(ht.__file__).resolve().parent == a.bindings.resolve()
    cases = json.loads((a.frozen / 'cases.json').read_bytes())
    original = json.loads((a.frozen / 'basis-fixture.json').read_bytes())
    controls = [x for x in original['native_controls'] if x['label'] in
                ('oversized', 'old-neg', 'reserved', 'expired-handle', 'same-frame-double')]
    for dtype in ('float32', 'float64'):
        fmt = 'f' if dtype == 'float32' else 'd'
        controls.append({'id': 'private-kind-' + dtype, 'dtype': dtype, 'shape': [2],
                         'raw_hex': struct.pack('<2' + fmt, 1.0, -2.0).hex(),
                         'label': 'noncomplex-private-kind', 'expected_status': 5})
    reals = [{'id': 'real-ad-' + dtype, 'dtype': dtype, 'shape': [3],
              'raw_hex': struct.pack('<3' + fmt, -2.0, 0.0, 3.0).hex()}
             for dtype, fmt in [('float32', 'f'), ('float64', 'd')]]
    save(a.output / 'executed-cases.json', {'positive': cases, 'controls': controls, 'real_ad': reals})
    image_pin = identity(a.image)
    save(a.output / 'profile.json', {'image': image_pin, 'bindings': {p.name: identity(p) for p in files},
                                    'torch_executed': False, 'comparison_reference': 'Fixed actual Torch observation; capture performs no numerical comparison'})
    started = time.monotonic()
    rows = [capture_one(case, kind, ht, a.image, image_pin, a.output)
            for kind, group in [('positive', cases), ('control', controls), ('real_ad', reals)] for case in group]
    after = {str(p.resolve()): identity(p) for p in inputs}
    assert before == after
    save(a.output / 'inputs-before.json', before)
    save(a.output / 'inputs-after.json', after)
    save(a.output / 'results.json', rows)
    report = {'schema': 'heptatorch.complex-neg.native-capture.v1', 'status': 'COMPLETE_CAPTURE',
              'positive_cases': len(cases), 'controls': len(controls), 'real_ad_cases': len(reals),
              'sessions': len(rows), 'frames': sum(x['terminal']['frames'] for x in rows),
              'captured_error_ids': [x['id'] for x in rows if x['status'] == 'ERROR'],
              'all_inputs_unchanged': True, 'native_executed': True, 'torch_executed': False,
              'elapsed_seconds': time.monotonic() - started,
              'default_promoted': False, 'full_rewrite_complete': False}
    save(a.output / 'report.json', report)
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
