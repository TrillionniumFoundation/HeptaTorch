"""Actual native shape/view behavior, alias lifetime, and weighted gradients."""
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
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--bindings', type=Path, default=root.parents[1] / 'bindings/python')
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
    sources[str(Path(__file__).resolve())] = pin(Path(__file__).resolve())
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

    for dtype in (ht.float32, ht.float64, ht.int64, ht.bool):
        for rank in (2, 5, 63):
            def aliases(session, dtype=dtype, rank=rank):
                values = [False, True, False, True, False, True] if dtype is ht.bool else [1, 2, 3, 4, 5, 6]
                x = session.from_bytes(raw(dtype, values), (1,) * (rank - 2) + (2, 3), dtype=dtype)
                m = x.metadata()
                axes = tuple(range(rank - 2)) + (-1, -2)
                y = x.permute(axes)
                yshape = m.shape[:-2] + (3, 2)
                ystrides = m.strides[:-2] + (m.strides[-1], m.strides[-2])
                alias_metadata(x, y, yshape, ystrides)
                wanted = raw(dtype, [values[i] for i in (0, 3, 1, 4, 2, 5)])
                assert y.to_bytes() == wanted
                z = y.unsqueeze(-1)
                alias_metadata(y, z, yshape + (1,), ystrides + (1,))
                w = z.squeeze(-1)
                alias_metadata(y, w, yshape, ystrides)
                flat = w.squeeze(tuple(range(rank - 2)))
                alias_metadata(y, flat, (3, 2), ystrides[-2:])
                assert flat.to_bytes() == wanted
                x.release(); y.release(); z.release(); w.release()
                assert flat.to_bytes() == wanted
                flat.release()
                return dict(rank=rank, dtype=dtype.name, exact_values=True, lifetime=True)
            case(f'aliases-{dtype.name}-rank{rank}', aliases)

        def rank64(session, dtype=dtype):
            x = session.from_bytes(raw(dtype, [1, 0]), (1,) * 63 + (2,), dtype=dtype)
            y = x.permute(tuple(range(63, -1, -1)))
            assert y.shape == (2,) + (1,) * 63 and y.to_bytes() == raw(dtype, [1, 0])
            refuses(ValueError, lambda: y.unsqueeze(64))
            z = y.squeeze()
            assert z.shape == (2,) and z.to_bytes() == raw(dtype, [1, 0])
            x.release(); y.release(); assert z.to_bytes() == raw(dtype, [1, 0]); z.release()
            return dict(rank64=True, insertion_bound=True)
        case(f'rank64-{dtype.name}', rank64)

        def scalar(session, dtype=dtype):
            x = session.from_bytes(raw(dtype, [1]), (), dtype=dtype)
            aliases = [x.permute(), x.squeeze(), x.squeeze(0), x.squeeze(-1), x.squeeze(())]
            for y in aliases:
                alias_metadata(x, y, (), ())
                assert y.to_bytes() == raw(dtype, [1])
                y.release()
            for dim in (0, -1):
                y = x.unsqueeze(dim)
                alias_metadata(x, y, (1,), (1,))
                assert y.squeeze(0).shape == ()
                y.release()
            refuses(IndexError, lambda: x.squeeze(1))
            x.release()
            return dict(scalar_views=True)
        case(f'scalar-{dtype.name}', scalar)

        def empty(session, dtype=dtype):
            x = session.from_bytes(b'', (2, 0, 1), dtype=dtype)
            y = x.permute(2, 0, 1)
            assert y.shape == (1, 2, 0) and y.to_bytes() == b''
            z = y.unsqueeze(-4).squeeze()
            assert z.shape == (2, 0) and z.to_bytes() == b''
            assert z.metadata().storage_id == x.metadata().storage_id
            return dict(empty_views=True)
        case(f'empty-{dtype.name}', empty)

    for mode in ('leaf', 'mul', 'cumsum', 'cumprod', 'cumprod-zero'):
        for operation in ('permute', 'unsqueeze', 'squeeze', 'reshape', 'view'):
            def gradient(session, mode=mode, operation=operation):
                data = [2, 0, 3, 4, 0, 0] if mode == 'cumprod-zero' else [1, 2, 3, 4, 5, 6]
                leaf = session.from_bytes(raw(ht.float32, data), (1, 2, 3), requires_grad=True)
                if mode == 'leaf':
                    x, forward = leaf, data
                elif mode == 'mul':
                    x, forward = leaf * leaf, [n * n for n in data]
                else:
                    method = 'cumprod' if mode.startswith('cumprod') else 'cumsum'
                    x = getattr(leaf, method)(-1)
                    forward = []
                    for start in (0, 3):
                        for i in range(3):
                            values = data[start:start + i + 1]
                            forward.append(math.prod(values) if method == 'cumprod' else sum(values))
                permutation = (0, 3, 1, 4, 2, 5) if operation == 'permute' else tuple(range(6))
                if operation == 'permute':
                    y = x.permute(0, 2, 1)
                elif operation == 'unsqueeze':
                    y = x.unsqueeze(-1)
                elif operation == 'squeeze':
                    y = x.squeeze(0)
                else:
                    y = getattr(x, operation)(-1)
                assert y.requires_grad and not y.is_leaf
                assert y.to_bytes() == raw(ht.float32, [forward[i] for i in permutation])
                seed_values = [1, 2, 3, 4, 5, 6]
                seed = session.from_bytes(raw(ht.float32, seed_values), y.shape)
                incoming = [0] * 6
                for i, source_index in enumerate(permutation):
                    incoming[source_index] = seed_values[i]
                if mode == 'leaf':
                    expected = incoming
                elif mode == 'mul':
                    expected = [2 * value * contribution for value, contribution in zip(data, incoming)]
                elif mode == 'cumsum':
                    expected = [sum(incoming[start + i:start + 3]) for start in (0, 3) for i in range(3)]
                else:
                    expected = []
                    for start in (0, 3):
                        for i in range(3):
                            expected.append(sum(incoming[start + j] * math.prod(
                                data[start + k] for k in range(j + 1) if k != i)
                                for j in range(i, 3)))
                y.backward(seed, retain_graph=True)
                first = leaf.grad.to_bytes()
                assert first == raw(ht.float32, expected), (mode, operation, struct.unpack('<6f', first), expected)
                y.backward(seed)
                second = leaf.grad.to_bytes()
                assert second == raw(ht.float32, [2 * n for n in expected])
                return dict(mode=mode, operation=operation, weighted_gradient=expected,
                            repeated_backward_accumulates=True)
            case(f'gradient-{mode}-{operation}', gradient)

    for dtype in (ht.float32, ht.float64, ht.int64, ht.bool):
        for layout in ('contiguous', 'transpose', 'step2'):
            def reshape(session, dtype=dtype, layout=layout):
                values = [bool(i % 3) for i in range(12)] if dtype is ht.bool else list(range(12))
                base = session.from_bytes(raw(dtype, values), (12,), dtype=dtype)
                x = base.as_strided((2, 3), (6, 2), 0) if layout == 'step2' else base.as_strided((2, 3), (3, 1), 2)
                wanted = values[::2] if layout == 'step2' else values[2:8]
                if layout == 'transpose':
                    x = x.transpose(0, 1)
                    wanted = [wanted[i] for i in (0, 3, 1, 4, 2, 5)]
                y = x.reshape((-1,))
                assert y.shape == (6,) and y.to_bytes() == raw(dtype, wanted)
                same_storage = y.metadata().storage_id == x.metadata().storage_id
                assert same_storage == (layout != 'transpose')
                if same_storage:
                    assert y.storage_offset() == x.storage_offset()
                    assert y.stride() == ((2,) if layout == 'step2' else (1,))
                x.release(); base.release(); assert y.to_bytes() == raw(dtype, wanted); y.release()
                return dict(layout=layout, inferred=True, copied=not same_storage, lifetime=True)
            case(f'reshape-{dtype.name}-{layout}', reshape)

        def empty_reshape(session, dtype=dtype):
            x = session.from_bytes(b'', (0, 3), dtype=dtype)
            y = x.reshape(-1, 3)
            assert y.shape == (0, 3) and y.to_bytes() == b''
            refuses(ht.NativeError, lambda: x.reshape(0, -1))
            assert x.shape == (0, 3) and x.to_bytes() == b''
            return dict(empty_inference=True, ambiguous_inference_refused=True)
        case(f'empty-reshape-{dtype.name}', empty_reshape)

    for dtype, fmt, words in (
        (ht.float32, 'I', [0x80000000, 1, 0x7fc12345, 0x7f800000]),
        (ht.float64, 'Q', [0x8000000000000000, 1, 0x7ff8123456789abc, 0x7ff0000000000000]),
    ):
        def special_words(session, dtype=dtype, fmt=fmt, words=words):
            original = struct.pack('<4' + fmt, *words)
            wanted = struct.pack('<4' + fmt, *(words[i] for i in (0, 2, 1, 3)))
            x = session.from_bytes(original, (2, 2), dtype=dtype)
            y = x.permute(1, 0).reshape(4)
            assert y.to_bytes() == wanted and x.to_bytes() == original
            return dict(preserved_all_special_bits=True)
        case(f'raw-special-words-{dtype.name}', special_words)

    def caller_refusals(session):
        x = session.tensor([[1., 2., 3.], [4., 5., 6.]])
        before = x.metadata()
        controls = [
            (ValueError, lambda: x.permute(0)),
            (ValueError, lambda: x.permute(0, -2)),
            (IndexError, lambda: x.permute(0, 2)),
            (TypeError, lambda: x.permute(False, 1)),
            (IndexError, lambda: x.unsqueeze(3)),
            (IndexError, lambda: x.unsqueeze(-4)),
            (TypeError, lambda: x.unsqueeze(True)),
            (ValueError, lambda: x.squeeze((0, -2))),
            (IndexError, lambda: x.squeeze(2)),
            (TypeError, lambda: x.squeeze(False)),
            (ValueError, lambda: x.reshape(-1, -1)),
            (ValueError, lambda: x.reshape(-2)),
            (ValueError, lambda: x.reshape(1, 1, 1, 1, 6)),
            (ValueError, lambda: x.view(262145)),
            (TypeError, lambda: x.view(True)),
            (ht.NativeError, lambda: x.reshape(4)),
            (ht.NativeError, lambda: x.transpose(0, 1).view(-1)),
        ]
        for kind, operation in controls:
            refuses(kind, operation)
        after = x.metadata()
        assert before == after and x.to_bytes() == raw(ht.float32, [1, 2, 3, 4, 5, 6])
        return dict(controls=len(controls), source_bytes_and_version_unchanged=True)
    case('caller-refusals', caller_refusals)

    report = dict(schema='heptatorch.python.shape-views.actual.v1',
                  status='PASS' if all(r['status'] == 'PASS' for r in rows) else 'FAIL',
                  cases=rows, total=len(rows), passed=sum(r['status'] == 'PASS' for r in rows),
                  sources_before=sources, sources_after={p: pin(Path(p)) for p in sources},
                  native_before=expected_binary, native_after=pin(binary),
                  host_tensor_numeric_fallback=False, full_pytorch_rewrite_complete=False)
    assert report['sources_before'] == report['sources_after']
    assert report['native_before'] == report['native_after']
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'passed', 'total')}, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
