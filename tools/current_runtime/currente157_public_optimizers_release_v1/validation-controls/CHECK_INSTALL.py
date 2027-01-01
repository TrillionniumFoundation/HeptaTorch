#!/usr/bin/env python3
"""Check the complete offline installation and two real public SGD sessions."""
import argparse, hashlib, json, os, resource, signal, stat, struct, sys, time, traceback, types
from pathlib import Path

MANIFEST = (60887, '0b7008ceb498498e69c52e6db9bd22183449fc6dcca660677b814272d57e68fb')
ENTRY = (11421, '63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda')
IMAGE = (16666624, '186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6')

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(path):
    need(not any(p.is_symlink() for p in (path, *path.parents)), 'ordinary installed path')
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode), 'regular installed file')
    return tuple(getattr(s, 'st_' + k) for k in ('dev','ino','mode','size','mtime_ns','ctime_ns'))

def read(path, expected, watched):
    before = physical(path)
    raw = path.read_bytes()
    need(physical(path) == before and (len(raw), hashlib.sha256(raw).hexdigest()) == expected, 'complete fixed input ' + str(path))
    watched[str(path)] = dict(physical=before, content=pin(raw))
    return raw

def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), 'whole outer header')
        observed, size = struct.unpack_from('<8sQ', raw, offset)
        need(observed == magic and offset + 16 + size <= len(raw), 'whole outer frame')
        result.append(raw[offset + 16:offset + 16 + size])
        offset += 16 + size
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('installed', 'entry', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.installed = Path(os.path.abspath(args.installed))
    args.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.nice(0)))
    signal.alarm(120)
    start, cpu, watched = time.monotonic(), time.process_time(), {}
    report = dict(schema='heptatorch.installed-runtime.public-smoke.v1', status='FAIL', cases=[], native_executed=False,
                  Torch_executed=False, source_VM_executed=False, compiler_executed=False, full_PyTorch=False)
    try:
        manifest = json.loads(read(args.installed / 'RELEASE.json', MANIFEST, watched))
        need(manifest['file_count'] == 130 and manifest['source_file_count'] == 113 and manifest['client_file_count'] == 14, 'complete release membership')
        for row in manifest['files']:
            path = args.installed / row['path']
            read(path, (row['bytes'], row['sha256']), watched)
            need(stat.S_IMODE(path.stat().st_mode) == row['mode'], 'installed mode')
        raw = read(args.entry, ENTRY, watched)
        entry = types.ModuleType('fixed_installed_source_entry')
        entry.__file__ = str(args.entry)
        exec(compile(raw, str(args.entry), 'exec', dont_inherit=True, optimize=0), entry.__dict__)
        report['complete_original_source_check'] = entry.check(entry.load(args.installed / 'package'))
        need(report['complete_original_source_check']['status'] == 'PASS_COMPLETE110_SOURCE_ONLY', 'full original source check')
        sys.path.insert(0, str(args.installed / 'client'))
        import heptatorch as h
        specs = [('float32', h.float32, '<2I', [0x3f800000,0x40000000], [0x3f000000,0xbe800000], [0x3f880000,0x3fe80000], [0xbe800000,0x3f400000], 4),
                 ('bfloat16', h.bfloat16, '<2H', [0x3f80,0x4000], [0x3f00,0xbe80], [0x3f88,0x3fe8], [0xbe80,0x3f40], 5)]
        for name, dtype, fmt, pbits, gbits, pexpected, bexpected, version in specs:
            trace = args.output / name
            row = dict(name=name, status='FAIL', shape=[1,2,1,1,1], expected_version=version)
            report['cases'].append(row)
            with h.TensorSession(args.installed / 'bin/heptatorch', expected_sha256=IMAGE[1], trace_directory=trace, timeout=15) as session:
                report['native_executed'] = True
                row['native_pid'] = session.native.pid
                parameter = session.from_bytes(struct.pack(fmt, *pbits), tuple(row['shape']), dtype=dtype, requires_grad=True)
                gradient = session.from_bytes(struct.pack(fmt, *gbits), tuple(row['shape']), dtype=dtype)
                parameter.grad = gradient
                optimizer = h.optim.SGD([parameter], lr=.25, momentum=.5, weight_decay=.25, maximize=True)
                optimizer.step()
                momentum = optimizer.state[parameter]['momentum_buffer']
                row['actual'] = dict(parameter=parameter.to_bytes().hex(), gradient=gradient.to_bytes().hex(), momentum=momentum.to_bytes().hex())
                row['expected'] = dict(parameter=struct.pack(fmt, *pexpected).hex(), gradient=struct.pack(fmt, *gbits).hex(), momentum=struct.pack(fmt, *bexpected).hex())
                need(row['actual'] == row['expected'] and momentum.shape == tuple(row['shape']) and momentum.dtype is dtype, 'exact dyadic values and momentum metadata')
            requests = frames((trace / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
            responses = frames((trace / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
            events = [json.loads(line) for line in (trace / 'frames.jsonl').read_text().splitlines()]
            need(len(requests) == len(responses) == len(events), 'all complete frame pairs')
            updates = 0
            for index, (request, response, event) in enumerate(zip(requests, responses, events)):
                need(event['frame'] == index + 1, 'monotone frame identity')
                count = struct.unpack_from('<Q', request, 8)[0]
                for n in range(count):
                    if struct.unpack_from('<Q', request, 32 + 64*n)[0] == 61130:
                        need(count == 1 and len(request) == 144 and len(response) == 80 and struct.unpack_from('<Q', request, 40)[0] == version
                             and struct.unpack_from('<3Q', response, 8) == (3,1,0) and struct.unpack_from('<2Q', response, 64) == (version,0), 'exact native versioned SGD success')
                        updates += 1
            terminal = json.loads((trace / 'transport.json').read_bytes())
            need(updates == 1 and terminal['process_stopped'] and terminal['clean_eof'] and terminal['exit_code'] == 0 and not terminal['cleanup_errors']
                 and terminal['attempted_frames'] == terminal['completed_frames'] == len(requests), 'native reaped with all replies and clean EOF')
            row.update(status='PASS', frames=len(requests), native_updates=updates, transport=terminal)
        report['status'] = 'PASS_COMPLETE_INSTALL_AND_TWO_PUBLIC_NATIVE_CASES'
    except BaseException as error:
        report.update(error=dict(type=type(error).__name__, message=str(error)), traceback=traceback.format_exc())
    try:
        for name, row in watched.items():
            path = Path(name)
            need(physical(path) == tuple(row['physical']) and pin(path.read_bytes()) == row['content'] and physical(path) == tuple(row['physical']), 'all inputs unchanged')
        report['all_complete_inputs_unchanged'] = True
    except BaseException as error:
        report.update(status='FAIL', final_readback_error=str(error))
    report.update(inputs=watched, CPU_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-start)
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
    with (args.output / 'REPORT.json').open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete report write')
        stream.flush()
    need((args.output / 'REPORT.json').read_bytes() == raw, 'complete report readback')
    print(json.dumps(dict(status=report['status'], report=pin(raw), cases=[{k:r.get(k) for k in ('name','status','frames','native_updates')} for r in report['cases']],
                         error=report.get('error'), CPU_seconds=report['CPU_seconds'], wall_seconds=report['wall_seconds']), sort_keys=True), flush=True)
    signal.alarm(0)
    return 0 if report['status'] == 'PASS_COMPLETE_INSTALL_AND_TWO_PUBLIC_NATIVE_CASES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
