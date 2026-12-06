#!/usr/bin/env python3
"""Run strided reciprocal forward and view-backward against independent Torch."""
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
OPS = {17: ("reciprocal", 57)}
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
    layout = load(runtime / "opt_in_round_strided/qualify.py", "reciprocal_layout_helpers")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[n] for n in ("common", "prod", "count", "life", "round"))
    project = load(HERE / "project.py", "reciprocal_strided_project")
    built, bindings = common.admit_build(args.repository, args.build)
    parent_directory = getattr(args, "parent_build", None) or args.parent_source.parent / "native"
    parent_build, parent_bindings = common.admit_build(args.repository, parent_directory)
    assert parent_build["source_sha256"] == project.PARENT
    assert (parent_directory / "runtime.hepta").read_bytes() == args.parent_source.read_bytes()
    watched = {str(runtime / path): pin for path, pin in layout.PINS.values()}
    for path in (Path(__file__), HERE / "project.py", HERE / "source-contract.json",
                 HERE / "forward.hepta", HERE / "backward.hepta", args.parent_source, args.install_report):
        watched[str(path)] = sha(path.read_bytes())
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    import torch
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "reciprocal_strided_wire", prod.WIRE)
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
    expected_stream = (args.output / "torch-expected.frames.bin").open("xb")
    expected_rows = []

    def capture(kind, raw):
        at = expected_stream.tell()
        expected_stream.write(struct.pack("<Q", len(raw)) + raw)
        expected_stream.flush()
        expected_rows.append({"kind": kind, "offset": at, "bytes": len(raw), "sha256": sha(raw)})
        return sha(raw)

    for op, (name, graph_op) in OPS.items():
        session = wire.Session(args.build / "heptatorch", directory=args.output / name)
        prior = wire.Session(parent_directory / "heptatorch", directory=args.output / "parent-controls")
        count.initialize(prod, wire, session, Memory, life)
        count.initialize(prod, wire, prior, Memory, life)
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
                    xp = prod.create(wire, prior, 0, (size,), raw, int(requires))
                    vp = prior.run([old.view_packet(wire, xp, shape, strides, offset)])[0]["value"]
                    parent_status = 5 if requires else (7 if offset != 0 or not pv.is_contiguous() else 0)
                    if parent_status:
                        prior.error([(3, op, vp)], parent_status)
                    else:
                        yp = prior.run([(3, op, vp)])[0]["value"]
                        rp = prior.run([(39, yp, 0, n)])[0]
                        assert rp["value"] == n and rp["payload"] == bytes(py.contiguous().untyped_storage())
                        prior.run([(41, yp)])
                    prior.run([(41, vp), (41, xp)])
                    before = prod.meta(wire, session, x)
                    view_meta = prod.meta(wire, session, v)
                    y = session.run([(3, op, v)])[0]["value"]
                    meta = prod.meta(wire, session, y)
                    physical, node = prod.physical(session, Memory, y, meta)
                    expected = bytes(py.untyped_storage())
                    logical = session.run([(39, y, 0, n)])[0]
                    assert physical == expected, (name, geometry, requires, physical.hex(), expected.hex())
                    capture("forward-physical", expected)
                    assert logical["value"] == n and logical["payload"] == bytes(py.contiguous().untyped_storage())
                    assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
                    assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride()), (name, geometry, meta, tuple(py.stride()))
                    assert meta["storage_offset"] == meta["version"] == 0
                    assert meta["requires_grad"] == int(requires)
                    assert node[5] == (graph_op if requires else 0)
                    assert node[35] == node[36] == 0 and bool(node[37]) == requires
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
                        gradient_sha = capture("backing-leaf-gradient", expected_gradient)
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
                                  "parent_status": parent_status,
                                  "parent_refusal_full_owner_rollback": parent_status != 0,
                                  "input_unchanged": True, "terminal_counts": ownership})
            terminals[name] = old.finish(session, life, Memory)
            terminals["parent-controls"] = old.finish(prior, life, Memory)
        except BaseException:
            # Preserve the actual partial streams, failure location and exit;
            # never turn an incomplete operation family into a passing count.
            save(args.output / "partial-cases.json", cases)
            if session.poll() is None:
                session.finish()
            if prior.poll() is None:
                prior.finish()
            expected_stream.close()
            raise
    expected_stream.close()
    save(args.output / "torch-expected.json", expected_rows)
    assert all(path.read_bytes() == raw for path, raw in bindings.items())
    assert all(path.read_bytes() == raw for path, raw in parent_bindings.items())
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    assert common.admit_build(args.repository, args.build)[0] == built
    assert common.admit_build(args.repository, parent_directory)[0] == parent_build
    assert (source_admission or project.verify)(args.parent_source.read_bytes(), source) == admission
    transports = []
    for name in terminals:
        path = args.output / name / "transport.json"
        transport = json.loads(path.read_bytes())
        executable = parent_build["native_sha256"] if name == "parent-controls" else built["native_sha256"]
        assert transport["exit_code"] == 0 and transport["executable_sha256"] == executable
        assert transport["responses_before_stdin_eof"]
        transports.append({"name": name, "frames": transport["frames"], "receipt_sha256": sha(path.read_bytes())})
    report = {"schema": "heptatorch.strided-f32-reciprocal-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "oracle_checks": provenance, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(cases), "view_backward_cases": sum(row["requires_grad"] for row in cases),
              "forward_only_cases": sum(not row["requires_grad"] for row in cases),
              "native_executed": True, "pytorch_executed": True,
              "geometry_count": len(geometries), "elements": sum(row["elements"] for row in cases),
              "parent_native_sha256": parent_build["native_sha256"],
              "parent_refusals": sum(row["parent_status"] != 0 for row in cases),
              "parent_retained_successes": sum(row["parent_status"] == 0 for row in cases),
              "terminal_counts": terminals, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    report.update({"input_pins": watched, "transports": transports,
                   "frames": sum(row["frames"] for row in transports),
                   "torch_expected_stream_sha256": sha((args.output / "torch-expected.frames.bin").read_bytes()),
                   "torch_expected_records_sha256": sha((args.output / "torch-expected.json").read_bytes())})
    save(args.output / "cases.json", cases)
    save(args.output / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--parent-build", type=lambda value: Path(value).absolute())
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
