#!/usr/bin/env python3
"""Compare strided native F32 square and its view gradients with locked Torch."""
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
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xffc01234, 1, 0x80000001)
ORACLE_CHECKS = {"python_matches", "platform_matches", "version_backend_matches",
                 "git_matches_oracle_build_pin", "distribution_version_matches", "direct_url_matches",
                 "direct_url_archive_sha256_matches", "pip_report_url_matches",
                 "pip_report_archive_sha256_matches", "pip_report_version_matches", "pip_report_requested"}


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
    layout = load(runtime / "opt_in_round_strided/qualify.py", "square_layout_helpers")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[n] for n in ("common", "prod", "count", "life", "round"))
    project = load(HERE / "project.py", "square_strided_project")
    built, bound = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admit_source = source_admission or project.verify
    admission = admit_source(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    parent_built, parent_bound = common.admit_build(args.repository, args.parent_build)
    parent_source = (args.parent_build / "runtime.hepta").read_bytes()
    assert parent_source == project.load_parent().project(args.parent_source.read_bytes())
    assert parent_built["source_sha256"] == sha(parent_source)
    watched = {runtime / path: (runtime / path).read_bytes() for path, _ in layout.PINS.values()}
    for path in (Path(__file__), HERE / "project.py", HERE / "source-contract.json",
                 HERE / "opt_in_square_f32.hepta", HERE / "opt_in_square_f32_backward.hepta",
                 HERE / "gradient_word.hepta", args.parent_source, args.install_report,
                 runtime / "opt_in_round_strided/qualify.py", runtime / "opt_in_round_strided/project.py",
                 runtime / "build.py", args.repository / "tests/integer_tensor_review/wire/protocol.py",
                 args.repository / "tests/half_logical/native.py", args.repository / "tests/pytorch_oracle.py",
                 args.repository / "compatibility/pytorch-oracle-lock.json",
                 args.repository / "compatibility/upstream-lock.json"):
        watched[path] = path.read_bytes()
    for directory in (runtime / "native_gradient_layout", runtime / "opt_in_unary_strided",
                      runtime / "opt_in_sign_frac_autograd"):
        for path in directory.iterdir():
            if path.is_file() and (path.suffix == ".hepta" or path.name in ("project.py", "source-contract.json")):
                watched[path] = path.read_bytes()
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    assert set(provenance) == ORACLE_CHECKS and all(value is True for value in provenance.values())
    import torch
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "square_strided_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    geometries = [row for row in layout.layouts() if row["name"] != "empty-high-offset"]
    geometries += [{"name": "canonical-scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
                   {"name": "canonical-vector", "backing": (37,), "shape": (37,), "strides": (1,), "offset": 0}]
    pattern = layout.patterns(0)
    cases, controls, sessions, expected_frames = [], [], {}, []
    actual = wire.Session(args.build / "heptatorch", directory=args.output / "square")
    previous = wire.Session(args.parent_build / "heptatorch", directory=args.output / "parent")
    for session in (actual, previous):
        count.initialize(prod, wire, session, Memory, life)

    def create(session, shape, raw, requires=0):
        return prod.create(wire, session, 0, shape, raw, requires)

    def get(session, handle, n):
        row = session.run([(39, handle, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def release(session, *handles):
        session.run([(41, handle) for handle in handles])

    def empty_owners(session):
        ownership = life.counts(session.owner(), Memory)
        assert ownership["valid_descriptors"] == 0, ownership
        assert all(ownership["live_objects"][i] == 0 for i in (0, 2, 3, 6)), ownership
        return ownership

    expected_path = args.output / "torch-expected.frames.bin"
    expected_stream = expected_path.open("xb")

    def capture(raw, name):
        row = {"name": name, "offset": expected_stream.tell(), "bytes": len(raw), "sha256": sha(raw)}
        expected_stream.write(struct.pack("<Q", len(raw)) + raw)
        expected_stream.flush()
        expected_frames.append(row)
        return row

    try:
        for number, geometry in enumerate(geometries):
            shape, strides, offset = geometry["shape"], geometry["strides"], geometry["offset"]
            size, n = math.prod(geometry["backing"]), math.prod(shape)
            raw = struct.pack("<" + "I" * size, *(pattern[(i + number) % len(pattern)] for i in range(size)))
            for requires in (False, True):
                save(args.output / "current-case.json", {"geometry": geometry, "requires_grad": requires})
                px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
                pv = torch.as_strided(px, shape, strides, offset)
                py = torch.square(pv)
                x = create(actual, (size,), raw, int(requires))
                v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
                bx = create(previous, (size,), raw, int(requires))
                bv = previous.run([old.view_packet(wire, bx, shape, strides, offset)])[0]["value"]
                before, view_meta = (prod.meta(wire, actual, handle) for handle in (x, v))
                y = actual.run([(3, 16, v)])[0]["value"]
                meta = prod.meta(wire, actual, y)
                physical, node = prod.physical(actual, Memory, y, meta)
                expected = bytes(py.untyped_storage())
                expected_logical = bytes(py.contiguous().untyped_storage())
                frame_name = str(number) + ("-grad" if requires else "-forward")
                output_frames = {"physical": capture(expected, frame_name + "-physical"),
                                 "logical": capture(expected_logical, frame_name + "-logical")}
                assert physical == expected, ("physical", geometry, requires, physical.hex(), expected.hex())
                assert get(actual, y, n) == expected_logical
                assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
                assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride()), (geometry, meta, tuple(py.stride()))
                assert meta["storage_bytes"] == 4 * n and meta["numel"] == n
                assert meta["storage_offset"] == meta["version"] == 0
                assert meta["requires_grad"] == int(requires) and node[5] == (51 if requires else 0)
                assert all(meta["storage_id"] != item["storage_id"] and meta["version_id"] != item["version_id"]
                           for item in (before, view_meta))
                parent_owner = previous.owner()
                parent_status, parent_rows = wire.parse(previous.exchange(wire.packet([(3, 16, bv)])))
                formerly_supported = offset == 0 and pv.is_contiguous()
                if formerly_supported:
                    assert parent_status == 0 and len(parent_rows) == 1
                    by = parent_rows[0]["value"]
                    assert get(previous, by, n) == expected_logical
                    release(previous, by)
                else:
                    assert parent_status == 7 and parent_rows == []
                    assert previous.owner() == parent_owner
                release(previous, bv, bx)
                empty_owners(previous)
                gradient_sha = None
                gradient_frame = None
                if requires:
                    seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                    pg = torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed else torch.empty(shape)
                    py.backward(pg)
                    g = create(actual, shape, seed)
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    row = actual.run([(11, x)])[0]
                    expected_gradient = bytes(px.grad.untyped_storage())
                    gradient_frame = capture(expected_gradient, frame_name + "-leaf-gradient")
                    assert row["value"] == size and row["payload"] == expected_gradient, (
                        "view gradient", geometry, row["payload"].hex(), expected_gradient.hex())
                    gradient_sha = sha(expected_gradient)
                    release(actual, g)
                else:
                    owner = actual.owner()
                    actual.error([(3, 16, v), (3, 16, 0)], 1)
                    assert actual.owner() == owner
                assert prod.meta(wire, actual, x) == before
                assert prod.physical(actual, Memory, x, before)[0] == raw
                release(actual, y, v, x)
                ownership = empty_owners(actual)
                cases.append({"geometry": geometry, "requires_grad": requires,
                              "input_sha256": sha(raw), "output_sha256": sha(expected),
                              "output_strides": list(py.stride()), "gradient_sha256": gradient_sha,
                              "expected_output_frames": output_frames, "expected_gradient_frame": gradient_frame,
                              "elements": n, "parent_status": parent_status,
                              "independent_output_ownership": True, "input_unchanged": True,
                              "terminal_counts": ownership})

        # The square graph saves the input value and its storage version. An
        # alias mutation must invalidate the view, and the failed backward must
        # roll back the complete native owner, including temporary gradients.
        for shape, strides, offset, size in (((2, 3), (1, 2), 1, 8), ((3, 3), (1, 1), 2, 8)):
            raw = struct.pack("<" + "f" * size, *(float(i - 3) for i in range(size)))
            x = create(actual, (size,), raw, 1)
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            y = actual.run([(3, 16, v)])[0]["value"]
            seed_raw = struct.pack("<" + "f" * math.prod(shape), *([1.0] * math.prod(shape)))
            seed = create(actual, shape, seed_raw)
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = torch.square(torch.as_strided(px, shape, strides, offset))
            with torch.no_grad():
                px.add_(1.0)
            try:
                py.backward(torch.ones(shape))
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            else:
                raise AssertionError("Torch accepted a changed saved square input")
            actual.run([(95, x, 0x3f800000)])
            assert prod.meta(wire, actual, x)["version"] == 1
            owner = actual.owner()
            actual.error([(29, y, seed)], 6)
            assert actual.owner() == owner
            release(actual, seed, y, v, x)
            controls.append({"name": "saved-view-version", "shape": shape, "strides": strides,
                             "status": 6, "exact_owner_rollback": True, "terminal_counts": empty_owners(actual)})

        # Retain the graph's public result after its input handle is released;
        # two backwards still accumulate into the retained original leaf.
        for shape, strides, offset, size in (((2, 3), (1, 2), 1, 8), ((3, 3), (1, 1), 2, 8)):
            raw = struct.pack("<" + "f" * size, *(float(i - 3) * 0.25 for i in range(size)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            pv = torch.as_strided(px, shape, strides, offset)
            py = torch.square(pv)
            x = create(actual, (size,), raw, 1)
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            y = actual.run([(3, 16, v)])[0]["value"]
            release(actual, v)
            rounds, gradient_frames = [], []
            for value in (0.5, -0.25):
                seed_raw = struct.pack("<" + "f" * math.prod(shape), *([value] * math.prod(shape)))
                g = create(actual, shape, seed_raw)
                py.backward(torch.full(shape, value), retain_graph=True)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                row = actual.run([(11, x)])[0]
                expected_gradient = bytes(px.grad.untyped_storage())
                gradient_frames.append(capture(expected_gradient, "released-view-" + str(len(controls)) + "-gradient-" + str(len(rounds))))
                assert row["value"] == size and row["payload"] == expected_gradient
                rounds.append(sha(row["payload"]))
                release(actual, g)
            release(actual, x)
            retained_output = bytes(py.contiguous().untyped_storage())
            retained_frame = capture(retained_output, "released-view-" + str(len(controls)) + "-output")
            assert get(actual, y, math.prod(shape)) == retained_output
            release(actual, y)
            controls.append({"name": "released-view-two-backwards", "shape": shape, "strides": strides,
                             "gradient_sha256": rounds, "expected_gradient_frames": gradient_frames,
                             "expected_output_frame": retained_frame, "terminal_counts": empty_owners(actual)})
        for label, session in (("candidate", actual), ("parent", previous)):
            sessions[label] = old.finish(session, life, Memory)
    except BaseException:
        save(args.output / "partial-cases.json", cases)
        save(args.output / "partial-controls.json", controls)
        save(args.output / "partial-expected-frames.json", expected_frames)
        for session in (actual, previous):
            if session.poll() is None:
                session.finish()
        raise
    finally:
        expected_stream.close()

    assert common.admit_build(args.repository, args.build)[0] == built
    assert common.admit_build(args.repository, args.parent_build)[0] == parent_built
    assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound, **watched}.items())
    assert admit_source(args.parent_source.read_bytes(), (args.build / "runtime.hepta").read_bytes()) == admission
    assert (args.parent_build / "runtime.hepta").read_bytes() == project.load_parent().project(args.parent_source.read_bytes())
    assert set(provenance) == ORACLE_CHECKS and all(value is True for value in provenance.values())
    transports = []
    for name, build in (("square", built), ("parent", parent_built)):
        directory = args.output / name
        path = directory / "transport.json"
        transport = json.loads(path.read_bytes())
        assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
        assert transport["executable_sha256"] == build["native_sha256"]
        transports.append({"name": name, "frames": transport["frames"],
                           "executable_sha256": build["native_sha256"], "transport_sha256": sha(path.read_bytes()),
                           "requests_sha256": sha((directory / "requests.frames.bin").read_bytes()),
                           "responses_sha256": sha((directory / "responses.frames.bin").read_bytes())})
    expected_index = args.output / "torch-expected.frames.json"
    save(expected_index, {"schema": "heptatorch.torch-expected-frames.v1", "encoding": "little-endian-u64-length-then-payload",
                          "stream": expected_path.name, "stream_sha256": sha(expected_path.read_bytes()), "frames": expected_frames})

    report = {"schema": "heptatorch.strided-square-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "parent_native_sha256": parent_built["native_sha256"], "oracle_checks": provenance,
              "oracle": {"version": torch.__version__, "git": torch.version.git_version,
                         "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(cases), "view_backward_cases": sum(row["requires_grad"] for row in cases),
              "forward_only_cases": sum(not row["requires_grad"] for row in cases),
              "parent_refusals": sum(row["parent_status"] == 7 for row in cases),
              "parent_successes_preserved": sum(row["parent_status"] == 0 for row in cases),
              "geometry_count": len(geometries), "elements": sum(row["elements"] for row in cases),
              "controls": controls, "terminal_counts": sessions,
              "input_pins": {str(path): sha(raw) for path, raw in watched.items()},
              "all_admitted_inputs_unchanged": True, "native_executed": True, "pytorch_executed": True,
              "transports": transports, "frames": sum(row["frames"] for row in transports),
              "torch_expected_stream_sha256": sha(expected_path.read_bytes()),
              "torch_expected_index_sha256": sha(expected_index.read_bytes()), "torch_expected_frames": len(expected_frames),
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "cases.json", cases)
    save(args.output / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(args)
        print(json.dumps({key: report[key] for key in ("status", "cases", "view_backward_cases", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(),
                                           "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
