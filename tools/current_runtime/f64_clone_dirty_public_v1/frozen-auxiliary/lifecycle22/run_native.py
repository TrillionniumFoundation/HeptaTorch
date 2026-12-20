"""Actual native F32 scan generic lifecycle regressions, using frozen shape runner transport checks."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import struct
import sys
import traceback


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    if not __debug__:
        raise RuntimeError('assertion checks must remain enabled')
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--bindings', type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve()
    bindings = args.bindings.resolve()
    expected_binary = pin(binary)
    assert expected_binary['sha256'] == args.sha256
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / 'heptatorch/__init__.py'
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((bindings / 'heptatorch').glob('*.py'))}
    sources.update({str(p): pin(p) for p in sorted(root.glob('*.py'))})
    originals = args.output / 'executed-sources'
    originals.mkdir()
    for index, (name, expected) in enumerate(sources.items()):
        raw = Path(name).read_bytes()
        assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected
        (originals / (str(index).zfill(2) + '-' + Path(name).name)).write_bytes(raw)
    rows = []

    def case(name, body):
        row = dict(name=name, status='FAIL')
        try:
            directory = args.output / name
            with ht.TensorSession(binary, expected_sha256=args.sha256,
                                  trace_directory=directory) as session:
                row['result'] = body(session)
                assert session.audit()
            terminal = json.loads((directory / 'transport.json').read_text())
            assert terminal['clean_eof'] and terminal['process_stopped']
            assert terminal['exit_code'] == 0 and not terminal['cleanup_errors']
            assert terminal['binary_before'] == terminal['binary_after'] == expected_binary
            frames = [json.loads(s) for s in (directory / 'frames.jsonl').read_text().splitlines()]
            assert len(frames) == terminal['completed_frames']
            for kind in ('request', 'response'):
                raw = (directory / (kind + 's.frames.bin')).read_bytes()
                at = 0
                for frame in frames:
                    size = frame[kind]['bytes']
                    part = raw[at:at + size]
                    assert len(part) == size and hashlib.sha256(part).hexdigest() == frame[kind]['sha256']
                    assert struct.unpack_from('<Q', part, 8)[0] + 16 == len(part)
                    at += size
                assert at == len(raw)
            row.update(status='PASS', frames=len(frames))
        except BaseException:
            row['error'] = traceback.format_exc()
        rows.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)

    def refuses(kind, operation):
        try:
            operation()
        except kind:
            return
        raise AssertionError('operation accepted invalid input')

    def raw(dtype, values):
        return struct.pack('<' + str(len(values)) + dtype.format, *values)

    def alias_metadata(parent, child, shape, strides):
        p, c = parent.metadata(), child.metadata()
        assert c.shape == shape and c.strides == strides and c.dtype is p.dtype
        assert c.storage_id == p.storage_id and c.version_id == p.version_id
        assert c.storage_offset_bytes == p.storage_offset_bytes
        assert c.requires_grad == p.requires_grad

    from cases import register
    register(case, ht, raw)

    report = dict(schema='heptatorch.f32.scan-generic.lifecycle.actual.v1',
                  status='PASS' if all(r['status'] == 'PASS' for r in rows) else 'FAIL',
                  cases=rows, total=len(rows), passed=sum(r['status'] == 'PASS' for r in rows),
                  sources_before=sources, sources_after={p: pin(Path(p)) for p in sources},
                  native_before=expected_binary, native_after=pin(binary),
                  host_tensor_numeric_fallback=False, full_pytorch_rewrite_complete=False)
    assert report['total'] == 22
    assert report['sources_before'] == report['sources_after']
    assert report['native_before'] == report['native_after']
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'passed', 'total')}, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
