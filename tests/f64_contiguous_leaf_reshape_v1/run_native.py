"""Finite native F64 reshape values, aliases, gradients, and capability bounds.

Expected gradients are the coordinate identity map of a contiguous reshape.
This suite does not execute Torch or qualify source33, original35, or the full
PyTorch contract.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def packed(values):
    return struct.pack('<' + str(len(values)) + 'd', *values)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--bindings', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binary, bindings = args.binary.resolve(), args.bindings.resolve()
    native = pin(binary)
    assert native['sha256'] == args.sha256
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / 'heptatorch/__init__.py'
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((bindings / 'heptatorch').glob('*.py'))}
    sources[str(Path(__file__).resolve())] = pin(Path(__file__))
    originals = args.output / 'executed-sources'
    originals.mkdir()
    for index, name in enumerate(sources):
        (originals / f'{index:02d}-{Path(name).name}').write_bytes(Path(name).read_bytes())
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
            assert terminal['binary_before'] == terminal['binary_after'] == native
            frames = [json.loads(line) for line in (directory / 'frames.jsonl').read_text().splitlines()]
            assert len(frames) == terminal['completed_frames']
            for kind in ('request', 'response'):
                raw = (directory / (kind + 's.frames.bin')).read_bytes()
                at = 0
                for frame in frames:
                    size = frame[kind]['bytes']
                    piece = raw[at:at + size]
                    assert len(piece) == size and hashlib.sha256(piece).hexdigest() == frame[kind]['sha256']
                    assert struct.unpack_from('<Q', piece, 8)[0] + 16 == len(piece)
                    at += size
                assert at == len(raw)
            row.update(status='PASS', frames=len(frames))
        except BaseException:
            row['error'] = traceback.format_exc()
        rows.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)

    def gradient(session, shape, operation, output_shape, *, clones=0, repeat=False,
                 release_parent=False, release_leaf=False):
        count = math.prod(shape)
        values = [(i - 3) / 4 for i in range(count)]
        weights = [((i % 7) - 3) / 8 + (1099511627776.25 if i == 0 else 0) for i in range(count)]
        leaf = session.from_bytes(packed(values), shape, dtype=ht.float64, requires_grad=True)
        assert leaf.is_leaf and leaf.requires_grad and leaf.grad is None
        parent = leaf
        for _ in range(clones):
            parent = parent.clone()
        before = parent.metadata()
        result = operation(parent)
        after = result.metadata()
        assert result is not parent and after.shape == output_shape
        assert after.dtype is ht.float64 and after.requires_grad and not after.is_leaf
        assert after.storage_id == before.storage_id and after.version_id == before.version_id
        assert after.storage_offset_bytes == before.storage_offset_bytes == 0
        assert after.numel == count and result.to_bytes() == packed(values)
        assert parent.metadata() == before and parent.to_bytes() == packed(values)
        if release_parent:
            assert parent is not leaf
            parent.release()
        if release_leaf:
            assert parent is leaf
            leaf.release()
        assert result.to_bytes() == packed(values)
        seed = session.from_bytes(packed(weights), output_shape, dtype=ht.float64)
        result.backward(seed, retain_graph=repeat)
        if not release_leaf:
            grad = leaf.grad
            assert grad is not None and grad.shape == shape and grad.dtype is ht.float64
            assert grad.to_bytes() == packed(weights)
        if repeat:
            result.backward(seed)
            assert leaf.grad.to_bytes() == packed([2 * value for value in weights])
        return dict(input_shape=shape, output_shape=output_shape, count=count, clones=clones,
                    exact_f64_seed_identity=True, alias=True, repeat_accumulates=repeat,
                    released_parent=release_parent, released_leaf=release_leaf)

    specifications = [
        ('direct-reshape-matrix', (2, 3), lambda x: x.reshape(3, 2), (3, 2), {}),
        ('inferred-reshape', (2, 3), lambda x: x.reshape(-1, 2), (3, 2), {}),
        ('flatten-partial-negative', (2, 1, 3, 2), lambda x: x.flatten(-3, -2), (2, 3, 2), {}),
        ('scalar-flatten-explicit', (), lambda x: x.flatten(), (1,), {}),
        ('scalar-reshape-empty-shape', (), lambda x: x.reshape(()), (), {}),
        ('singleton-rank4', (1, 2, 1, 3), lambda x: x.reshape(2, 3), (2, 3), {}),
        ('empty-full', (2, 0, 3), lambda x: x.flatten(), (0,), {}),
        ('empty-partial', (0, 1, 3, 0), lambda x: x.flatten(1, 2), (0, 3, 0), {}),
        ('maximum-256-elements', (16, 16), lambda x: x.reshape(4, 8, 8), (4, 8, 8), {}),
        ('clone-parent', (2, 3), lambda x: x.flatten(), (6,), dict(clones=1)),
        ('clone-chain-repeat', (2, 3), lambda x: x.reshape(3, 2), (3, 2), dict(clones=3, repeat=True)),
        ('leaf-repeat', (2, 3), lambda x: x.flatten(), (6,), dict(repeat=True)),
        ('clone-parent-release', (2, 3), lambda x: x.flatten(), (6,), dict(clones=1, release_parent=True)),
        ('leaf-release-forward-backward', (2, 3), lambda x: x.flatten(), (6,), dict(release_leaf=True)),
    ]
    for name, shape, operation, output_shape, options in specifications:
        case(name, lambda session, shape=shape, operation=operation, output_shape=output_shape, options=options:
             gradient(session, shape, operation, output_shape, **options))

    def special_values(session):
        raw = struct.pack('<6Q', 0x8000000000000000, 1, 0x7ff8123456789abc,
                          0x7ff0000000000000, 0xfff0000000000000, 0x3ff0000000000000)
        leaf = session.from_bytes(raw, (2, 3), dtype=ht.float64, requires_grad=True)
        result = leaf.reshape(6)
        assert result.to_bytes() == leaf.to_bytes() == raw
        seed = session.from_bytes(packed([1, 2, 3, 4, 5, 6]), (6,), dtype=ht.float64)
        result.backward(seed)
        assert leaf.grad.to_bytes() == packed([1, 2, 3, 4, 5, 6])
        return dict(all_forward_bits_preserved=True, gradient_is_seed=True)
    case('special-forward-bits', special_values)

    def refusal(session, shape, transform, request, expected_status):
        values = list(range(math.prod(shape)))
        leaf = session.from_bytes(packed(values), shape, dtype=ht.float64, requires_grad=True)
        parent = transform(leaf)
        before, data = parent.metadata(), parent.to_bytes()
        try:
            request(parent)
        except ht.NativeError as error:
            assert error.status == expected_status
        else:
            raise AssertionError('unsupported or invalid reshape was accepted')
        assert parent.metadata() == before and parent.to_bytes() == data
        assert leaf.grad is None
        return dict(native_status=expected_status, original_data_and_metadata_unchanged=True)

    refusals = [
        ('invalid-numel', (2, 3), lambda x: x, lambda x: x.reshape(5), 2),
        ('invalid-ambiguous-empty', (0, 3), lambda x: x, lambda x: x.reshape(0, -1), 2),
        ('unsupported-contiguous-view-parent', (2, 3), lambda x: x.as_strided((2, 3), (3, 1), 0), lambda x: x.reshape(6), 7),
        ('unsupported-transposed-view-parent', (2, 3), lambda x: x.transpose(0, 1), lambda x: x.reshape(6), 7),
        ('unsupported-257-elements', (257,), lambda x: x, lambda x: x.reshape(257, 1), 7),
    ]
    for name, shape, transform, request, expected_status in refusals:
        case(name, lambda session, shape=shape, transform=transform, request=request, expected_status=expected_status:
             refusal(session, shape, transform, request, expected_status))
    report = dict(schema='heptatorch.f64.reshape.numeric.v1',
                  status='PASS' if all(row['status'] == 'PASS' for row in rows) else 'FAIL',
                  passed=sum(row['status'] == 'PASS' for row in rows), total=len(rows), cases=rows,
                  native=native, sources_before=sources, sources_after={name: pin(Path(name)) for name in sources},
                  torch_executed=False, numeric_interoperability_qualified=False,
                  original35_qualified=False, source33_qualified=False, full_pytorch_rewrite_complete=False)
    assert report['sources_before'] == report['sources_after'] and pin(binary) == native
    (args.output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'passed', 'total')}, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
