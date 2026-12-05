#!/usr/bin/env python3
"""Run strided F32 unary forward and view-backward against independent Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
OPS = {18: ("sign", 56), 19: ("trunc", 53), 20: ("floor", 53),
       21: ("ceil", 53), 22: ("frac", 55)}
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xffc01234, 1, 0x80000001)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def qualify(args, source_admission=None):
    runtime = args.repository / "tools/current_runtime"
    layout = load(runtime / "opt_in_round_strided/qualify.py", "unary_layout_helpers")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[n] for n in ("common", "prod", "count", "life", "round"))
    project = load(HERE / "project.py", "unary_strided_project")
    built, bindings = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    import torch
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "unary_strided_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    # Public F32 as_strided keeps the existing storage-offset bound. The
    # separate F64 empty-offset extension is not a F32 constructor fixture.
    geometries = [row for row in layout.layouts() if row["name"] != "empty-high-offset"]
    geometries += [{"name": "canonical-scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
                   {"name": "canonical-vector", "backing": (37,), "shape": (37,), "strides": (1,), "offset": 0}]
    pattern = layout.patterns(0)
    cases, terminals = [], {}
    for op, (name, graph_op) in OPS.items():
        session = wire.Session(args.build / "heptatorch", directory=args.output / name)
        count.initialize(prod, wire, session, Memory, life)
        try:
            for number, geometry in enumerate(geometries):
                shape, strides, offset = geometry["shape"], geometry["strides"], geometry["offset"]
                size, n = math.prod(geometry["backing"]), math.prod(shape)
                raw = struct.pack("<" + "I" * size, *(pattern[(i + number) % len(pattern)] for i in range(size)))
                for requires in (False, True):
                    px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
                    pv = torch.as_strided(px, shape, strides, offset)
                    py = getattr(torch, name)(pv)
                    x = prod.create(wire, session, 0, (size,), raw, int(requires))
                    v = session.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
                    before = prod.meta(wire, session, x)
                    view_meta = prod.meta(wire, session, v)
                    y = session.run([(3, op, v)])[0]["value"]
                    meta = prod.meta(wire, session, y)
                    physical, node = prod.physical(session, Memory, y, meta)
                    expected = bytes(py.untyped_storage())
                    logical = session.run([(39, y, 0, n)])[0]
                    assert physical == expected, (name, geometry, requires, physical.hex(), expected.hex())
                    assert logical["value"] == n and logical["payload"] == bytes(py.contiguous().untyped_storage())
                    assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
                    assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride()), (name, geometry, meta, tuple(py.stride()))
                    assert meta["storage_offset"] == meta["version"] == 0
                    assert meta["requires_grad"] == int(requires)
                    assert node[5] == (graph_op if requires else 0)
                    assert node[35] == node[36] == node[37] == 0
                    assert all(meta["storage_id"] != item["storage_id"] and meta["version_id"] != item["version_id"]
                               for item in (before, view_meta))
                    gradient_sha = None
                    if requires:
                        seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                        pg = torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed else torch.empty(shape)
                        py.backward(pg)
                        g = prod.create(wire, session, 0, shape, seed)
                        assert session.run([(29, y, g)])[0]["value"] == 1
                        row = session.run([(11, x)])[0]
                        expected_gradient = bytes(px.grad.untyped_storage())
                        assert row["value"] == size and row["payload"] == expected_gradient, (
                            "view gradient", name, geometry, row["payload"].hex(), expected_gradient.hex())
                        gradient_sha = sha(expected_gradient)
                        session.run([(41, g)])
                    assert prod.meta(wire, session, x) == before
                    assert prod.physical(session, Memory, x, before)[0] == raw
                    # Exercise transactional rollback after allocating a new
                    # strided output, then receiving an invalid tensor token.
                    if not requires:
                        session.error([(3, op, v), (3, op, 0)], 1)
                    session.run([(41, y), (41, v), (41, x)])
                    ownership = life.counts(session.owner(), Memory)
                    assert ownership["valid_descriptors"] == 0
                    assert all(ownership["live_objects"][i] == 0 for i in (0, 2, 3, 6))
                    cases.append({"operation": name, "geometry": geometry, "requires_grad": requires,
                                  "input_sha256": sha(raw), "output_sha256": sha(expected),
                                  "output_strides": list(py.stride()), "gradient_sha256": gradient_sha,
                                  "elements": n, "independent_output_ownership": True,
                                  "input_unchanged": True, "terminal_counts": ownership})
            terminals[name] = old.finish(session, life, Memory)
        except BaseException:
            # Preserve the actual partial streams, failure location and exit;
            # never turn an incomplete operation family into a passing count.
            save(args.output / "partial-cases.json", cases)
            if session.poll() is None:
                session.finish()
            raise
    report = {"schema": "heptatorch.strided-f32-unary-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "oracle_checks": provenance, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(cases), "view_backward_cases": sum(row["requires_grad"] for row in cases),
              "forward_only_cases": sum(not row["requires_grad"] for row in cases),
              "geometry_count": len(geometries), "elements": sum(row["elements"] for row in cases),
              "terminal_counts": terminals, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "cases.json", cases)
    save(args.output / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(args)
        print(json.dumps({key: report[key] for key in ("status", "cases", "view_backward_cases", "source_sha256", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(),
                                           "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
