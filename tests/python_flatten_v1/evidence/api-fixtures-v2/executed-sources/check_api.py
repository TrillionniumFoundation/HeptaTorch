"""Finite flatten routing fixtures; this file performs no numerical execution."""
import argparse
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import traceback


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bindings", type=Path, default=root / "bindings/python")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    bindings = args.bindings.resolve()
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == bindings / "heptatorch/__init__.py"
    sources = {str(p): pin(p) for p in sorted((bindings / "heptatorch").glob("*.py"))}
    rows = []

    class Index:
        def __init__(self, value):
            self.value = value

        def __index__(self):
            return self.value

        def __repr__(self):
            return f"Index({self.value})"

    class IntOnly:
        def __int__(self):
            return 0

    class Probe:
        """Observe only API routing; no Tensor values or native process exist."""
        flatten = ht.Tensor.flatten

        def __init__(self, shape, released=False):
            self.shape = shape
            self.released = released
            self.calls = []
            self._session = SimpleNamespace(_gate=nullcontext(), _handle=self.handle)

        def handle(self, tensor):
            assert tensor is self
            if self.released:
                raise ht.ProtocolError("released fixture")
            self.calls.append(("handle",))
            return 1

        def metadata(self):
            self.calls.append(("metadata",))
            return SimpleNamespace(shape=self.shape)

        def reshape(self, *shape):
            # Match reshape's public tuple/unpacked call convention, not its math.
            shape = tuple(shape[0]) if len(shape) == 1 and isinstance(shape[0], tuple) else shape
            self.calls.append(("reshape", shape))
            return ("native-reshape-request", shape)

    # These expected shapes are explicit pinned-upstream examples, not computed
    # through the production flatten implementation.
    valid = [
        ("scalar-default", (), (), (1,)),
        ("scalar-negative", (), (-1, -1), (1,)),
        ("scalar-zero", (), (0, 0), (1,)),
        ("vector-same-object", (6,), (), None),
        ("whole", (2, 3, 4), (), (24,)),
        ("suffix", (2, 3, 4), (1, -1), (2, 12)),
        ("prefix", (2, 3, 4), (0, 1), (6, 4)),
        ("negative-range", (2, 3, 4), (-2, -1), (2, 12)),
        ("same-axis-normalized", (2, 3, 4), (1, -2), None),
        ("empty-outside-range", (0, 1, 3, 0), (1, 2), (0, 3, 0)),
        ("empty-inside-range", (2, 0, 3), (1, 2), (2, 0)),
        ("two-empty-axes", (0, 0), (), (0,)),
        ("rank64-noop", (1,) * 63 + (2,), (0, 0), None),
        ("integer-protocol", (2, 3, 4), (Index(-2), Index(-1)), (2, 12)),
    ]
    invalid = [
        ("reversed-range", (2, 3, 4), (2, 1), RuntimeError),
        ("negative-reversed-range", (2, 3, 4), (-1, -2), RuntimeError),
        ("start-outside-rank", (2, 3), (2, 2), IndexError),
        ("end-outside-rank", (2, 3), (0, -3), IndexError),
        ("scalar-start-outside-rank", (), (1, 0), IndexError),
        ("scalar-end-outside-rank", (), (0, -2), IndexError),
        ("bool-axis", (2, 3), (False, 1), TypeError),
        ("float-axis", (2, 3), (0, 1.0), TypeError),
        ("string-axis", (2, 3), ("0", 1), TypeError),
        ("int-without-index", (2, 3), (IntOnly(), 1), TypeError),
    ]
    for name, shape, dims, expected in valid:
        row = dict(name=name, status="FAIL")
        try:
            probe = Probe(shape)
            result = probe.flatten(*dims)
            if expected is None:
                assert result is probe
                assert all(call[0] != "reshape" for call in probe.calls)
            else:
                assert result == ("native-reshape-request", expected)
                assert probe.calls[-1] == ("reshape", expected)
                assert sum(call[0] == "reshape" for call in probe.calls) == 1
            row.update(status="PASS", input_shape=shape, dimensions=[repr(dim) for dim in dims],
                       output_shape=shape if expected is None else expected,
                       returns_original_object=expected is None)
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
    for name, shape, dims, kind in invalid:
        row = dict(name=name, status="FAIL")
        probe = Probe(shape)
        try:
            try:
                probe.flatten(*dims)
            except kind:
                pass
            else:
                raise AssertionError("expected " + kind.__name__)
            assert all(call[0] != "reshape" for call in probe.calls)
            if kind is TypeError:
                assert not probe.calls
            row.update(status="PASS", exception=kind.__name__, reshape_not_called=True)
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
    probe = Probe((2, 3), released=True)
    try:
        probe.flatten()
    except ht.ProtocolError:
        assert not probe.calls
        rows.append(dict(name="released-wrapper", status="PASS"))
    else:
        rows.append(dict(name="released-wrapper", status="FAIL"))
    report = dict(schema="heptatorch.python.flatten.api-fixtures.v1",
                  status="PASS" if all(row["status"] == "PASS" for row in rows) else "FAIL",
                  passed=sum(row["status"] == "PASS" for row in rows), total=len(rows),
                  cases=rows, sources_before=sources,
                  sources_after={name: pin(Path(name)) for name in sources},
                  native_executed=False, torch_executed=False,
                  numeric_interoperability_qualified=False,
                  full_pytorch_rewrite_complete=False)
    assert report["sources_before"] == report["sources_after"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as out:
        out.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "total")}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
