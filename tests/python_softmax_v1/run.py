#!/usr/bin/env python3
"""Execute the public softmax family against the repository-pinned CPU Torch."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import threading
import warnings

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as h
import torch


def pin(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def exact_words(actual, expected, label):
    assert len(actual) == len(expected), (label, len(actual), len(expected))
    for index, (left, right) in enumerate(zip(struct.iter_unpack("<I", actual),
                                            struct.iter_unpack("<I", expected))):
        a, b = left[0], right[0]
        a_nan = a & 0x7f800000 == 0x7f800000 and a & 0x7fffff
        b_nan = b & 0x7f800000 == 0x7f800000 and b & 0x7fffff
        assert a == b or (a_nan and b_nan), (label, index, hex(a), hex(b))


def compare(actual, expected, label):
    meta = actual.metadata()
    assert meta.shape == tuple(expected.shape), (label, "shape")
    assert meta.strides == expected.stride(), (label, "strides")
    assert actual.storage_offset() == expected.storage_offset(), (label, "offset")
    assert meta.dtype is h.float32, (label, "dtype")
    assert meta.requires_grad == expected.requires_grad, (label, "requires_grad")
    assert meta.is_leaf == expected.is_leaf, (label, "is_leaf")
    assert meta.version == expected._version, (label, "version", meta.version, expected._version)
    raw = expected.detach().contiguous().numpy().tobytes()
    actual_raw = actual.to_bytes()
    exact_words(actual_raw, raw, label)
    return {"shape": list(meta.shape), "strides": list(meta.strides),
            "raw_sha256": hashlib.sha256(raw).hexdigest(), "elements": meta.numel,
            "actual_raw_hex": actual_raw.hex(), "reference_raw_hex": raw.hex(),
            "version": meta.version, "requires_grad": meta.requires_grad,
            "is_leaf": meta.is_leaf}


def inputs(session, shape, layout, grad, special):
    n = math.prod(shape)
    values = [((i * 17) % 29 - 14) / 4 for i in range(n)]
    if special:
        values = [special[i % len(special)] for i in range(n)]
    reference = torch.tensor(values, dtype=torch.float32).reshape(shape)
    reference.requires_grad_(grad)
    native = session.from_bytes(reference.detach().numpy().tobytes(), shape,
                                requires_grad=grad)
    ref_leaf, native_leaf = reference, native
    if layout == "transpose":
        reference, native = reference.transpose(0, 1), native.transpose(0, 1)
    elif layout == "offset":
        reference, native = reference.narrow(-1, 1, shape[-1] - 1), native.narrow(-1, 1, shape[-1] - 1)
    elif layout == "expand":
        reference, native = reference.expand(4, shape[-1]), native.expand(4, shape[-1])
    elif layout == "parent":
        reference, native = reference * 0.5, native * 0.5
    return native, reference, native_leaf, ref_leaf


def numerical(binary, output, name, shape, layout, dim, grad, special, module, interface=None):
    with h.TensorSession(binary, trace_directory=output) as session:
        x, r, leaf, ref_leaf = inputs(session, shape, layout, grad, special)
        before = x.metadata()
        if interface == "method":
            y = getattr(x, name)(dim, dtype=h.float32)
            expected = getattr(r, name)(dim, dtype=torch.float32)
        elif interface == "top_level":
            y = getattr(h, name)(x, dim, dtype=h.float32)
            expected = getattr(torch, name)(r, dim, dtype=torch.float32)
        elif module:
            class_name = {"softmax": "Softmax", "log_softmax": "LogSoftmax", "softmin": "Softmin"}[name]
            impl, oracle = getattr(h.nn, class_name)(dim), getattr(torch.nn, class_name)(dim)
            assert repr(impl) == repr(oracle)
            assert impl.state_dict() == oracle.state_dict()
            y, expected = impl(x), oracle(r)
        else:
            y = getattr(h.nn.functional, name)(x, dim=dim, dtype=h.float32)
            expected = getattr(torch.nn.functional, name)(r, dim=dim, dtype=torch.float32)
        result = {"output": compare(y, expected, "output")}
        assert y.metadata().storage_id != before.storage_id, "normalization aliased its input"
        assert x.metadata() == before, "normalization mutated its input"
        if grad:
            seed = torch.tensor([((i * 5) % 9 - 4) / 4 for i in range(expected.numel())],
                                dtype=torch.float32).reshape(expected.shape)
            native_seed = session.from_bytes(seed.numpy().tobytes(), tuple(seed.shape))
            expected.backward(seed, retain_graph=True)
            y.backward(native_seed, retain_graph=True)
            result["gradient"] = compare(leaf.grad, ref_leaf.grad, "gradient")
            expected.backward(seed)
            y.backward(native_seed)
            result["accumulated_gradient"] = compare(leaf.grad, ref_leaf.grad, "accumulated_gradient")
        assert session.audit()
    transport = json.loads((output / "transport.json").read_text())
    assert transport["clean_eof"] and transport["exit_code"] == 0
    result["frames"] = transport["completed_frames"]
    return result


def controls(binary, output):
    checks = 0
    for name in ("Softmax", "LogSoftmax", "Softmin"):
        for dim in (True, 1.2, "0", [], ()):
            observed = []
            for library in (h, torch):
                try:
                    getattr(library.nn, name)(dim)
                except Exception as error:
                    observed.append(type(error).__name__)
                else:
                    observed.append("constructed")
            assert observed[0] == observed[1], (name, dim, observed)
            checks += 1
    with h.TensorSession(binary, trace_directory=output) as session:
        x = session.tensor([[1., 2.], [3., 4.]])
        for name in ("softmax", "log_softmax", "softmin"):
            for dim in (-3, 2, True, 1.5, "0"):
                try:
                    getattr(h.nn.functional, name)(x, dim)
                except (IndexError, TypeError):
                    checks += 1
                else:
                    raise AssertionError("invalid functional dimension accepted")
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                y = getattr(h.nn.functional, name)(x)
                assert len(seen) == 1 and seen[0].category is UserWarning
                y.release()
                checks += 1
        for shape in ((2, 3, 4), (2, 3, 2, 4)):
            a, b, _, _ = inputs(session, shape, "dense", False, None)
            compare(h.nn.Softmax2d()(a), torch.nn.Softmax2d()(b), "Softmax2d")
            assert repr(h.nn.Softmax2d()) == repr(torch.nn.Softmax2d())
            checks += 1
        for name in ("softmax", "log_softmax"):
            for interface in ("method", "top_level"):
                native_call = getattr(x, name) if interface == "method" else getattr(h, name)
                reference_call = getattr(torch.tensor([[1., 2.], [3., 4.]]), name) if interface == "method" else getattr(torch, name)
                for dim in (None, True, -3, 2, 1.5, "0"):
                    outcomes = []
                    for call, tensor in ((native_call, x), (reference_call, torch.tensor([[1., 2.], [3., 4.]]))):
                        try:
                            call(dim) if interface == "method" else call(tensor, dim)
                        except Exception as error:
                            outcomes.append(type(error).__name__)
                        else:
                            outcomes.append("accepted")
                    assert outcomes[0] == outcomes[1], (name, interface, dim, outcomes)
                    checks += 1
        assert session.audit()
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    lock = json.loads((ROOT / "compatibility/pytorch-oracle-lock.json").read_text())["oracle"]
    assert torch.__version__ == lock["version"]
    assert torch.version.git_version == lock["git_commit"]
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert torch.backends.cpu.get_cpu_capability() == "AVX2", "the fixed vector-lane reference requires AVX2"
    profiles = [
        ((), "dense", None), ((0,), "dense", None), ((1,), "dense", None),
        ((7,), "dense", None), ((32,), "dense", None), ((33,), "dense", None),
        ((2, 3), "dense", None), ((2, 3), "transpose", None),
        ((2, 4), "offset", None), ((1, 3), "expand", None),
        ((2, 3, 4), "dense", None), ((2, 2, 2, 3), "dense", None),
        ((2, 0, 3), "dense", None), ((2, 3), "parent", None),
        ((3, 4), "dense", [0., -0., float("-inf"), 1.]),
        ((3, 4), "dense", [float("inf"), -1., 0., 1.]),
        ((3, 4), "dense", [float("nan"), -1., 0., 1.]),
    ]
    report = {
        "schema": "heptatorch.python-softmax.v1", "status": "RUNNING",
        "binary": pin(args.binary), "oracle_version": torch.__version__,
        "oracle_git_commit": torch.version.git_version,
        "cpu_capability": torch.backends.cpu.get_cpu_capability(),
        "policy": "Exact finite/Infinity/signed-zero words; NaN class equality",
        "bindings": {p.name: pin(p) for p in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))},
        "cases": [],
    }
    with (args.output / "cases.jsonl").open("x") as stream:
        for name in ("softmax", "log_softmax", "softmin"):
            for profile, (shape, layout, special) in enumerate(profiles):
                for dim in (0, -1):
                    for grad in (False, True):
                        index = len(report["cases"])
                        case = {"index": index, "operation": name, "profile": profile,
                                "shape": shape, "layout": layout, "dim": dim, "grad": grad,
                                "interface": "Module" if index % 2 else "functional"}
                        try:
                            case["result"] = numerical(args.binary, args.output / f"case-{index:04}",
                                name, shape, layout, dim, grad, special, bool(index % 2))
                            case["status"] = "PASS"
                        except Exception as error:
                            case.update(status="FAIL", error=type(error).__name__ + ": " + str(error))
                        report["cases"].append(case)
                        stream.write(json.dumps(case, sort_keys=True) + "\n")
                        stream.flush()
        # Extra method/top-level trajectories exercise inner vector blocks and
        # scalar tails on every dimension without removing any original case.
        for name in ("softmax", "log_softmax"):
            for interface in ("method", "top_level"):
                for shape in ((17,), (3, 17), (2, 3, 17), (2, 2, 2, 9)):
                    for dim in range(len(shape)):
                        for grad in (False, True):
                            index = len(report["cases"])
                            case = {"index": index, "operation": name, "shape": shape,
                                    "layout": "dense", "dim": dim, "grad": grad,
                                    "interface": interface}
                            try:
                                case["result"] = numerical(args.binary, args.output / f"case-{index:04}",
                                    name, shape, "dense", dim, grad, None, False, interface)
                                case["status"] = "PASS"
                            except Exception as error:
                                case.update(status="FAIL", error=type(error).__name__ + ": " + str(error))
                            report["cases"].append(case)
                            stream.write(json.dumps(case, sort_keys=True) + "\n")
                            stream.flush()
        try:
            report["controls"] = {"status": "PASS", "checks": controls(args.binary, args.output / "controls")}
        except Exception as error:
            report["controls"] = {"status": "FAIL", "error": type(error).__name__ + ": " + str(error)}
    report["passed"] = sum(c["status"] == "PASS" for c in report["cases"])
    report["total"] = len(report["cases"])
    report["frames"] = sum(c.get("result", {}).get("frames", 0) for c in report["cases"])
    report["status"] = "PASS" if report["passed"] == report["total"] and report["controls"]["status"] == "PASS" else "FAIL"
    assert report["binary"] == pin(args.binary), "native executable changed during execution"
    assert report["bindings"] == {p.name: pin(p) for p in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))}, "bindings changed during execution"
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "passed", "total", "frames", "controls")}, sort_keys=True))
    return report["status"] != "PASS"


if __name__ == "__main__":
    raise SystemExit(main())
