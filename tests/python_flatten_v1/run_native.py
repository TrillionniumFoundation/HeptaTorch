"""Finite native flatten values, geometry, alias/copy lifetime, and gradients.

Expectations use fixed values and coordinate derivatives. This suite does not
execute Torch and does not establish full upstream or original35 qualification.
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


def main():
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--bindings", type=Path, default=root / "bindings/python")
    args = parser.parse_args()
    binary, bindings = args.binary.resolve(), args.bindings.resolve()
    native = pin(binary)
    assert native["sha256"] == args.sha256
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / "heptatorch/__init__.py"
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(p): pin(p) for p in sorted((bindings / "heptatorch").glob("*.py"))}
    sources[str(Path(__file__).resolve())] = pin(Path(__file__))
    copied = args.output / "executed-sources"
    copied.mkdir()
    for index, (path, expected) in enumerate(sources.items()):
        raw = Path(path).read_bytes()
        assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected
        (copied / f"{index:02d}-{Path(path).name}").write_bytes(raw)
    rows = []

    def raw(dtype, values):
        return struct.pack("<" + str(len(values)) + dtype.format, *values)

    def check_result(parent, result, shape, values, *, strides=None, shares=True, offset=None):
        p, r = parent.metadata(), result.metadata()
        assert r.shape == shape and r.dtype is p.dtype
        assert result.to_bytes() == raw(p.dtype, values)
        assert (r.storage_id == p.storage_id) == shares
        assert (r.version_id == p.version_id) == shares
        assert r.requires_grad == p.requires_grad
        if strides is not None:
            assert r.strides == strides
        if offset is not None:
            assert result.storage_offset() == offset

    def case(name, body):
        record = dict(name=name, status="FAIL")
        try:
            directory = args.output / name
            with ht.TensorSession(binary, expected_sha256=args.sha256,
                                  trace_directory=directory) as session:
                record["result"] = body(session)
                assert session.audit()
            terminal = json.loads((directory / "transport.json").read_text())
            assert terminal["clean_eof"] and terminal["process_stopped"]
            assert terminal["exit_code"] == 0 and not terminal["cleanup_errors"]
            assert terminal["binary_before"] == terminal["binary_after"] == native
            frames = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
            assert len(frames) == terminal["completed_frames"]
            for kind in ("request", "response"):
                data = (directory / (kind + "s.frames.bin")).read_bytes()
                at = 0
                for frame in frames:
                    size = frame[kind]["bytes"]
                    piece = data[at:at + size]
                    assert len(piece) == size and hashlib.sha256(piece).hexdigest() == frame[kind]["sha256"]
                    assert struct.unpack_from("<Q", piece, 8)[0] + 16 == len(piece)
                    at += size
                assert at == len(data)
            record.update(status="PASS", frames=len(frames))
        except BaseException:
            record["error"] = traceback.format_exc()
        rows.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)

    for dtype in (ht.float32, ht.float64, ht.int64, ht.bool):
        values = [False, True, False, True, False, True] if dtype is ht.bool else [1, 2, 3, 4, 5, 6]

        def contiguous(session, dtype=dtype, values=values):
            x = session.from_bytes(raw(dtype, values), (2, 3), dtype=dtype)
            y = x.flatten()
            assert y is not x
            check_result(x, y, (6,), values, strides=(1,), offset=0)
            x.release()
            assert y.to_bytes() == raw(dtype, values)
            y.release()
            return dict(alias=True, survives_parent_release=True)
        case("contiguous-" + dtype.name, contiguous)

        def partial(session, dtype=dtype):
            values = [bool(i % 3) for i in range(12)] if dtype is ht.bool else list(range(12))
            x = session.from_bytes(raw(dtype, values), (2, 1, 3, 2), dtype=dtype)
            for dims in ((1, 2), (-3, -2)):
                y = x.flatten(*dims)
                check_result(x, y, (2, 3, 2), values, strides=(6, 2, 1), offset=0)
                y.release()
            return dict(positive_and_negative_dimensions=True)
        case("partial-" + dtype.name, partial)

        def no_op(session, dtype=dtype, values=values):
            x = session.from_bytes(raw(dtype, values), (2, 3), dtype=dtype).transpose(0, 1)
            before = x.metadata()
            assert x.flatten(1, -1) is x
            assert x.flatten(-2, 0) is x
            assert x.metadata() == before
            return dict(same_object=True, noncontiguous=True)
        case("same-axis-" + dtype.name, no_op)

        def scalar(session, dtype=dtype):
            x = session.from_bytes(raw(dtype, [1]), (), dtype=dtype)
            for dims in ((), (0, 0), (-1, -1)):
                y = x.flatten(*dims)
                assert y is not x
                check_result(x, y, (1,), [1], strides=(1,), offset=0)
                y.release()
            return dict(scalar_is_one_element_alias=True)
        case("scalar-" + dtype.name, scalar)

        def empty(session, dtype=dtype):
            x = session.from_bytes(b"", (0, 1, 3, 0), dtype=dtype)
            y = x.flatten(1, 2)
            check_result(x, y, (0, 3, 0), [])
            x.release()
            assert y.to_bytes() == b""
            z = session.from_bytes(b"", (2, 0, 3), dtype=dtype)
            check_result(z, z.flatten(1, 2), (2, 0), [])
            return dict(explicit_empty_dimension_product=True)
        case("empty-" + dtype.name, empty)

        def transposed(session, dtype=dtype, values=values):
            x = session.from_bytes(raw(dtype, values), (2, 3), dtype=dtype)
            t = x.transpose(0, 1)
            y = t.flatten()
            expected = [values[i] for i in (0, 3, 1, 4, 2, 5)]
            check_result(t, y, (6,), expected, strides=(1,), shares=False, offset=0)
            x.release()
            t.release()
            assert y.to_bytes() == raw(dtype, expected)
            return dict(native_copy=True, survives_source_release=True)
        case("transpose-copy-" + dtype.name, transposed)

        for layout in ("offset", "step2", "zero-stride"):
            def strided(session, dtype=dtype, layout=layout):
                values = [bool(i % 3) for i in range(12)] if dtype is ht.bool else list(range(12))
                base = session.from_bytes(raw(dtype, values), (12,), dtype=dtype)
                if layout == "offset":
                    x = base.as_strided((2, 3), (3, 1), 2)
                    expected, stride, offset = values[2:8], 1, 2
                elif layout == "step2":
                    x = base.as_strided((2, 3), (6, 2), 0)
                    expected, stride, offset = values[::2], 2, 0
                else:
                    x = base.as_strided((2, 3), (0, 0), 1)
                    expected, stride, offset = [values[1]] * 6, 0, 1
                y = x.flatten()
                check_result(x, y, (6,), expected, strides=(stride,), offset=offset)
                x.release()
                base.release()
                assert y.to_bytes() == raw(dtype, expected)
                return dict(layout=layout, alias=True, survives_source_release=True)
            case(layout + "-" + dtype.name, strided)

    for dtype, word_format, words in (
        (ht.float32, "I", [0x80000000, 1, 0x7fc12345, 0x7f800000]),
        (ht.float64, "Q", [0x8000000000000000, 1, 0x7ff8123456789abc, 0x7ff0000000000000]),
    ):
        def special(session, dtype=dtype, word_format=word_format, words=words):
            data = struct.pack("<4" + word_format, *words)
            expected = struct.pack("<4" + word_format, *(words[i] for i in (0, 2, 1, 3)))
            x = session.from_bytes(data, (2, 2), dtype=dtype)
            assert x.transpose(0, 1).flatten().to_bytes() == expected
            assert x.to_bytes() == data
            return dict(all_special_payload_bits_preserved=True)
        case("special-words-" + dtype.name, special)

    for mode in ("leaf", "mul", "cumsum", "cumprod", "cumprod-zero"):
        def gradient(session, mode=mode):
            data = [2, 0, 3, 4, 0, 0] if mode == "cumprod-zero" else [1, 2, 3, 4, 5, 6]
            leaf = session.from_bytes(raw(ht.float32, data), (1, 2, 3), requires_grad=True)
            if mode == "leaf":
                x, forward = leaf, data
            elif mode == "mul":
                x, forward = leaf * leaf, [n * n for n in data]
            else:
                method = "cumprod" if mode.startswith("cumprod") else "cumsum"
                x = getattr(leaf, method)(-1)
                forward = [math.prod(data[start:start + i + 1]) if method == "cumprod"
                           else sum(data[start:start + i + 1]) for start in (0, 3) for i in range(3)]
            y = x.flatten()
            assert y.shape == (6,) and y.requires_grad and not y.is_leaf
            assert y.to_bytes() == raw(ht.float32, forward)
            weights = [1, 2, 3, 4, 5, 6]
            if mode == "leaf":
                expected = weights
            elif mode == "mul":
                expected = [2 * value * weight for value, weight in zip(data, weights)]
            elif mode == "cumsum":
                expected = [sum(weights[start + i:start + 3]) for start in (0, 3) for i in range(3)]
            else:
                expected = [sum(weights[start + j] * math.prod(
                    data[start + k] for k in range(j + 1) if k != i)
                    for j in range(i, 3)) for start in (0, 3) for i in range(3)]
            seed = session.tensor(weights, dtype=ht.float32)
            y.backward(seed, retain_graph=True)
            assert leaf.grad.to_bytes() == raw(ht.float32, expected)
            y.backward(seed)
            assert leaf.grad.to_bytes() == raw(ht.float32, [2 * n for n in expected])
            return dict(mode=mode, weighted_gradient=expected, repeat_accumulates=True)
        case("gradient-" + mode, gradient)

    def f64_gradient(session):
        leaf = session.tensor([[1., 2., 3.], [4., 5., 6.]], dtype=ht.float64, requires_grad=True)
        y = leaf.flatten()
        y.backward(session.tensor([1., 2., 3., 4., 5., 6.], dtype=ht.float64))
        assert leaf.grad.to_bytes() == struct.pack("<6d", 1, 2, 3, 4, 5, 6)
        return dict(f64_weighted_leaf_gradient=True)
    case("gradient-f64-leaf", f64_gradient)

    def rank64_no_op(session):
        x = session.from_bytes(struct.pack("<2q", 1, 2), (1,) * 63 + (2,), dtype=ht.int64)
        assert x.flatten(0, 0) is x and x.flatten(-1, -1) is x
        assert x.to_bytes() == struct.pack("<2q", 1, 2)
        return dict(rank64_identity_only=True, higher_rank_reshape_not_claimed=True)
    case("rank64-same-axis", rank64_no_op)

    def refusals(session):
        x = session.tensor([[1., 2., 3.], [4., 5., 6.]])
        before, data = x.metadata(), x.to_bytes()
        controls = [(RuntimeError, (1, 0)), (IndexError, (2, 2)), (IndexError, (0, -3)),
                    (TypeError, (False, 1)), (TypeError, (0, 1.0))]
        for kind, dims in controls:
            try:
                x.flatten(*dims)
            except kind:
                pass
            else:
                raise AssertionError("expected " + kind.__name__)
        assert x.metadata() == before and x.to_bytes() == data
        x.release()
        attempted = session.native._attempted
        try:
            x.flatten()
        except ht.ProtocolError:
            pass
        else:
            raise AssertionError("released wrapper accepted")
        assert session.native._attempted == attempted
        return dict(caller_controls=len(controls), source_unchanged=True)
    case("caller-refusals", refusals)

    report = dict(schema="heptatorch.python.flatten.native.v1",
                  status="PASS" if all(row["status"] == "PASS" for row in rows) else "FAIL",
                  total=len(rows), passed=sum(row["status"] == "PASS" for row in rows),
                  cases=rows, sources_before=sources,
                  sources_after={name: pin(Path(name)) for name in sources},
                  native_before=native, native_after=pin(binary),
                  torch_executed=False, strict_torch_interoperability_qualified=False,
                  host_tensor_numeric_fallback=False, original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    assert report["sources_before"] == report["sources_after"]
    assert report["native_before"] == report["native_after"]
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "total")}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
