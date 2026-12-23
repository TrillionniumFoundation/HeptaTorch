"""Native cached-gradient and republished-handle ownership regression checks."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def stale(api, session, handle):
    try:
        session.native.command(96, handle, 4)
    except api.NativeError as error:
        need(error.status == 1, 'stale public handle must return exact native status 1')
    else:
        raise AssertionError('released public handle survived: cached getter references leaked')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--client', type=Path, required=True)
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--sha256', required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--ranks', default='0,1,2,3,4,5,64')
    a = p.parse_args()
    need(hashlib.sha256(a.binary.read_bytes()).hexdigest() == a.sha256, 'pinned native image')
    sys.path.insert(0, str(a.client))
    import heptatorch as api
    a.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for dtype in (api.float32, api.float64):
        for rank in map(int, a.ranks.split(',')):
            name = f'{dtype.name}-rank{rank}'
            trace = a.output / name
            s = api.TensorSession(a.binary, expected_sha256=a.sha256, trace_directory=trace)
            row = {'case': name, 'status': 'FAIL'}
            try:
                shape = () if rank == 0 else (1,) * (rank - 1) + (2,)
                values = (3.25,) if rank == 0 else (3.25, -2.)
                raw = struct.pack('<' + str(len(values)) + dtype.format, *values)
                target = s.from_bytes(raw, shape, dtype=dtype, requires_grad=True)
                gradient = s.from_bytes(raw, shape, dtype=dtype)
                target.grad = gradient
                for _ in range(16):
                    need(target.grad is gradient, 'cached getter preserves Python identity')
                    need(not gradient._released, 'balancing preserves the cached Tensor')
                old_handle = gradient._handle
                gradient.release()
                stale(api, s, old_handle)
                need(s.audit(), 'private gradient binding survives public release')
                republished = target.grad
                new_handle = republished._handle
                need(new_handle != old_handle, 'private gradient gets a fresh public generation')
                need(republished.to_bytes() == raw, 'republished gradient bytes')
                for _ in range(16):
                    need(target.grad is republished, 'republished getter preserves cached identity')
                held = republished.metadata(), republished.to_bytes()
                target.grad = None
                need(target.grad is None, 'gradient binding cleared')
                target.release()
                need((republished.metadata(), republished.to_bytes()) == held,
                     'one public reference survives target release')
                republished.release()
                stale(api, s, new_handle)
                stale(api, s, old_handle)
                need(s.audit(), 'released references and handles audit')
                row.update(status='PASS', old_handle=old_handle, new_handle=new_handle,
                           cached_getters=32, stale_status=1)
            except Exception as error:
                row['error'] = {'type': type(error).__name__, 'message': str(error),
                                'traceback': traceback.format_exc()}
            finally:
                s.close()
                t = json.loads((trace / 'transport.json').read_text())
                clean = (t['clean_eof'] and t['process_stopped'] and t['exit_code'] == 0
                         and not t['cleanup_errors'] and t['attempted_frames'] == t['completed_frames']
                         and t['binary_before'] == t['binary_after'])
                row['clean_transport'] = bool(clean)
                if not clean:
                    row['status'] = 'FAIL'
                rows.append(row)
    report = {'native_sha256': a.sha256, 'cases': rows, 'total': len(rows),
              'passed': sum(x['status'] == 'PASS' for x in rows),
              'clean_transports': sum(x['clean_transport'] for x in rows)}
    (a.output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'cases'}))
    for row in rows:
        if row['status'] != 'PASS':
            print(json.dumps(row))
    return 0 if report['passed'] == report['total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
