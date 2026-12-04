#!/usr/bin/env python3
"""Check retained sign/frac gradients and released public parent handles."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(a, q, project):
    base = a.repository / "tools/current_runtime"
    common, prod, life, count, old, _ = [q.load(base / name, "rounding_retain" + str(i), pin)
                                       for i, (name, pin) in enumerate(q.PINS.items())]
    built, build_inputs = common.admit_build(a.repository, a.build)
    source = project.verify(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
    oracle = a.output / "oracle"
    oracle.mkdir()
    _, checks = prod.observe(a.repository, oracle, a.install_report, [])
    import torch
    wire = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "rounding_retain_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    s = wire.Session(a.build / "heptatorch", directory=a.output / "retained-native")
    count.initialize(prod, wire, s, Memory, life)
    rows = []
    for op, name in q.OPS.items():
        for shape in ((3,), (0,)):
            n = shape[0]
            raw = struct.pack("<3f", -1.5, .5, 2.5) if n else b""
            x = prod.create(wire, s, 0, shape, raw, 1)
            px = old.tensor(torch, 0, shape, raw).requires_grad_()
            y = s.run([(3, op, x)])[0]["value"]
            py = getattr(torch, name)(px)
            assert s.run([(94, y)])[0]["value"] == 0
            assert s.run([(93, y)])[0]["value"] == 1
            py.retain_grad()
            assert s.run([(94, y)])[0]["value"] == 1
            assert s.run([(59, y)])[0]["value"] == 0
            rounds = []
            for index in range(3):
                if index == 2:
                    s.run([(92, y, 0), (92, x, 0)])
                    py.grad = px.grad = None
                    assert s.run([(59, y)])[0]["value"] == 0
                    # Its graph-owned ordinal remains alive even after the
                    # user releases the only public input handle.
                    s.run([(41, x)])
                    s.error([(13, x)], 1)
                seed = struct.pack("<3f", 1. + index, -2. - index, .25 + index) if n else b""
                g = prod.create(wire, s, 0, shape, seed)
                pg = old.tensor(torch, 0, shape, seed)
                assert s.run([(58, y, g, int(index < 2))])[0]["value"] == 0
                py.backward(pg, retain_graph=index < 2)
                assert s.run([(59, y)])[0]["value"] == 1
                gradient_token = s.run([(91, y)])[0]["value"]
                assert gradient_token
                record = s.run([(39, gradient_token, 0, n)])[0]
                s.run([(41, gradient_token)])
                expected = bytes(py.grad.untyped_storage())
                assert record["value"] == n and record["payload"] == expected
                if index < 2:
                    zero = s.run([(11, x)])[0]
                    assert zero["value"] == n and zero["payload"] == bytes(px.grad.untyped_storage())
                s.run([(41, g)])
                rounds.append({"retained_gradient_sha256": sha(expected), "retain_graph": index < 2,
                               "public_parent_released": index == 2})
            s.run([(41, y)])
            rows.append({"operation": name, "shape": shape, "rounds": rounds})
    terminal = old.finish(s, life, Memory)
    assert all(path.read_bytes() == raw for path, raw in build_inputs.items())
    transport = json.loads((a.output / "retained-native/transport.json").read_bytes())
    assert transport["exit_code"] == 0 and transport["executable_sha256"] == built["native_sha256"]
    assert transport["responses_before_stdin_eof"]
    return {"schema": "heptatorch.rounding-autograd-retained.v1", "status": "SCOPED_PASS",
            "source": source, "native_sha256": built["native_sha256"], "oracle_checks": checks,
            "native_executed": True, "pytorch_executed": True, "cases": len(rows),
            "seeded_backward_rounds": 3 * len(rows), "rows": rows, "terminal_counts": terminal,
            "frames": transport["frames"], "transport_sha256": sha((a.output / "retained-native/transport.json").read_bytes()),
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    watched = {str(path): sha(path.read_bytes()) for path in [Path(__file__), HERE / "project.py",
               HERE / "qualify.py", HERE / "sign_backward.hepta", HERE / "frac_backward.hepta", HERE / "source-contract.json", a.install_report]}
    try:
        q = load(HERE / "qualify.py", "rounding_retain_common")
        watched.update({str(a.repository / "tools/current_runtime" / name): pin
                        for name, pin in q.PINS.items()})
        report = run(a, q, load(HERE / "project.py", "rounding_retain_project"))
        assert all(sha(Path(path).read_bytes()) == expected for path, expected in watched.items())
        report["input_pins"] = watched
        (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "seeded_backward_rounds", "frames")}, sort_keys=True))
    except BaseException as error:
        (a.output / "failure.json").write_text(json.dumps({"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()}, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
