#!/usr/bin/env python3
"""Compare native Half strided aliases and retained F32/F64 views with actual Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
import resource
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
MASK = (1 << 64) - 1


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def view_packet(wire, token, shape, strides, offset):
    rank = len(shape)
    values = (rank, *shape, *([0] * (4 - rank)), *strides,
              *([0] * (4 - rank)), offset)
    return (111, token, wire.Payload(struct.pack("<10Q", *(v & MASK for v in values))), 80)


def qualify(args, source_admission=None):
    runtime = args.repository / "tools/current_runtime"
    layout = load(runtime / "opt_in_round_strided/qualify.py", "half_view_layout")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[n] for n in ("common", "prod", "count", "life", "round"))
    project = load(HERE / "project.py", "half_view_project")
    fixtures = load(HERE / "cases.py", "half_view_cases")
    built, bound = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admit = source_admission or project.verify
    admission = admit(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    parent_built, parent_bound = common.admit_build(args.repository, args.parent_build)
    assert (args.parent_build / "runtime.hepta").read_bytes() == args.parent_source.read_bytes()
    watched = {path: path.read_bytes() for path in HERE.iterdir()
               if path.is_file() and path.suffix in (".py", ".json", ".hepta")}
    for path in (args.parent_source, args.install_report, runtime / "opt_in_round_strided/qualify.py",
                 runtime / "opt_in_round_strided/project.py", runtime / "build.py",
                 args.repository / "tests/integer_tensor_review/wire/protocol.py",
                 args.repository / "tests/half_logical/native.py"):
        watched[path] = path.read_bytes()
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    assert len(provenance) == 11 and all(value is True for value in provenance.values())
    import torch
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "half_view_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    expected_path = args.output / "torch-expected.frames.bin"
    expected_stream = expected_path.open("xb")
    expected_frames, cases, controls, transports, resources = [], [], [], [], []
    active = []

    def capture(raw, name):
        row = {"name": name, "offset": expected_stream.tell(), "bytes": len(raw), "sha256": sha(raw)}
        expected_stream.write(struct.pack("<Q", len(raw)) + raw)
        expected_stream.flush()
        expected_frames.append(row)
        return row

    def session(name, build):
        value = wire.Session(build / "heptatorch", directory=args.output / name)
        count.initialize(prod, wire, value, Memory, life)
        active.append((name, value, build))
        return value

    def close_sessions():
        while active:
            name, value, build = active.pop()
            if value.poll() is None:
                terminal = old.finish(value, life, Memory)
                path = args.output / name / "transport.json"
                receipt = json.loads(path.read_bytes())
                assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
                assert receipt["executable_sha256"] == sha((build / "heptatorch").read_bytes())
                transports.append({"name": name, "frames": receipt["frames"],
                                   "receipt_sha256": sha(path.read_bytes()), "terminal": terminal})

    def empty_owners(value):
        owners = life.counts(value.owner(), Memory)
        assert owners["valid_descriptors"] == 0, owners
        assert all(owners["live_objects"][i] == 0 for i in (0, 2, 3, 6)), owners
        return owners

    def make_input(value, row):
        dtype, size = row["dtype"], row["backing"]
        ty = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
        if dtype in (5, 6):
            special = (0, 0x8000, 1, 0x8001, 0x3c00, 0x3f80, 0x7c00, 0xfc00,
                       0x7c01, 0x7e01, 0x7f80, 0xff80, 0x7f81, 0x7fc1, 0xffff)
            words = list(range(65536)) if row.get("exhaustive") else [special[i % len(special)] for i in range(size)]
            assert len(words) == size
            raw = struct.pack("<" + "H" * size, *words)
            reference = torch.frombuffer(bytearray(raw), dtype=ty) if size else torch.empty(0, dtype=ty)
        else:
            raw = struct.pack("<" + ("f" if dtype == 0 else "d") * size,
                              *(float(i + 1) for i in range(size)))
            reference = torch.arange(1, size + 1, dtype=ty).requires_grad_(row.get("requires_grad", False))
        token = prod.create(wire, value, dtype, (size,), raw, int(row.get("requires_grad", False)))
        assert bytes(reference.untyped_storage()) == raw
        return token, raw, reference

    def inspect(value, token, reference, root_meta, raw):
        metadata = prod.meta(wire, value, token)
        physical, node = prod.physical(value, Memory, token, metadata)
        assert tuple(metadata["shape"][:metadata["rank"]]) == tuple(dim & MASK for dim in reference.shape)
        assert tuple(metadata["strides"][:metadata["rank"]]) == tuple(reference.stride())
        assert metadata["numel"] == reference.numel()
        assert metadata["requires_grad"] == int(reference.requires_grad)
        assert metadata["storage_id"] == root_meta["storage_id"]
        assert metadata["version_id"] == root_meta["version_id"]
        assert metadata["version"] == root_meta["version"] == reference._version
        element_offset = reference.storage_offset()
        ordinary_limit = {torch.float64: 1 << 27, torch.float32: (1 << 61) - 1,
                          torch.float16: (1 << 62) - 1, torch.bfloat16: (1 << 62) - 1}[reference.dtype]
        encoded = reference.numel() == 0 and element_offset > ordinary_limit
        expected_offset = ((1 << 63) | element_offset) if encoded else element_offset * reference.element_size()
        assert metadata["storage_offset"] == expected_offset, (metadata, element_offset, expected_offset)
        assert physical == raw == bytes(reference.untyped_storage())
        read = value.run([(98, token, 0, reference.numel())])[0]
        expected = (b"" if reference.numel() == 0 else
                    bytes(reference.detach().clone(memory_format=torch.contiguous_format).untyped_storage()))
        assert read["value"] == reference.numel() and read["payload"] == expected
        assert node[72] == {torch.float32: 0, torch.float64: 4, torch.float16: 5, torch.bfloat16: 6}[reference.dtype]
        capture(expected, "logical-view-" + str(len(expected_frames)))
        return metadata

    rows = list(fixtures.tagged_offset_cases()) + list(fixtures.empty_cases()) + list(fixtures.nonempty_cases())
    total = len(rows)
    if args.first_n:
        rows = rows[:args.first_n]
    try:
        for number, row in enumerate(rows):
            if number % 96 == 0:
                close_sessions()
                actual = session("candidate-%04d" % number, args.build)
                previous = session("parent-%04d" % number, args.parent_build)
            save(args.output / "current-case.json", {"index": number, "fixture": row})
            x, raw, px = make_input(actual, row)
            bx, _, _ = make_input(previous, row)
            shape, strides, offset = row["shape"], row["strides"], row["offset"]
            pv = torch.as_strided(px, shape, strides, offset)
            root_meta = prod.meta(wire, actual, x)
            request = view_packet(wire, x, shape, strides, offset)
            v = actual.run([request])[0]["value"]
            view_meta = inspect(actual, v, pv, root_meta, raw)
            before_parent = previous.owner()
            parent_status, parent_rows = wire.parse(previous.exchange(wire.packet([
                view_packet(wire, bx, shape, strides, offset)])))
            assert parent_status in ((7,) if row["dtype"] in (5, 6) else (0, 3)), (row, parent_status)
            if parent_status:
                assert parent_rows == [] and previous.owner() == before_parent
            else:
                bv = parent_rows[0]["value"]
                inspect(previous, bv, pv, prod.meta(wire, previous, bx), raw)
                previous.run([(41, bv)])
            previous.run([(41, bx)])
            empty_owners(previous)
            gradient = None
            if row.get("requires_grad"):
                seed = torch.ones(shape, dtype=torch.float32)
                pv.backward(seed)
                g = prod.create(wire, actual, 0, shape, bytes(seed.untyped_storage()))
                assert actual.run([(29, v, g)])[0]["value"] == 1
                grad = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert grad["value"] == row["backing"] and grad["payload"] == wanted
                gradient = capture(wanted, str(number) + "-backing-gradient")
                actual.run([(41, g)])
            assert prod.meta(wire, actual, x) == root_meta
            assert prod.physical(actual, Memory, x, root_meta)[0] == raw
            # Creation must be rolled back in the same failed transaction.
            actual.error([request, view_packet(wire, 0, (0,), (1,), 0)], 1)
            actual.run([(41, x)])
            inspect(actual, v, pv, root_meta, raw)
            # A surviving empty alias must retain the actual backing storage,
            # including the ability to create a nonempty child at offset zero.
            child = actual.run([view_packet(wire, v, (row["backing"],), (1,), 0)])[0]["value"]
            child_ref = torch.as_strided(pv, (row["backing"],), (1,), 0)
            inspect(actual, child, child_ref, root_meta, raw)
            actual.run([(41, v)])
            inspect(actual, child, child_ref, root_meta, raw)
            actual.run([(41, child)])
            owners = empty_owners(actual)
            cases.append({"fixture": row, "parent_status": parent_status,
                          "empty": pv.numel() == 0, "view_meta": view_meta,
                          "gradient_frame": gradient, "input_unchanged": True,
                          "root_release_and_child_recreation": True,
                          "transaction_rollback": True, "terminal_counts": owners})
        close_sessions()
        actual = session("controls", args.build)
        for row in fixtures.invalid_cases():
            x, raw, px = make_input(actual, row)
            accepted = None
            try:
                accepted = torch.as_strided(px, row["shape"], row["strides"], row["offset"])
            except (RuntimeError, ValueError) as error:
                error_text = str(error)
            if accepted is not None:
                # The pinned upstream accepts some signed dimensions after
                # an earlier zero dimension. Preserve the actual behavior;
                # do not infer an exception from the requested shape alone.
                v = actual.run([view_packet(wire, x, row["shape"], row["strides"], row["offset"])])[0]["value"]
                inspect(actual, v, accepted, prod.meta(wire, actual, x), raw)
                actual.run([(41, v), (41, x)])
                empty_owners(actual)
                controls.append({"fixture": row, "torch_accepted": True, "native_status": 0,
                                 "signed_empty_shape_preserved": True, "input_unchanged": True})
                continue
            actual.error([view_packet(wire, x, row["shape"], row["strides"], row["offset"])], row["expected_status"])
            assert prod.physical(actual, Memory, x, prod.meta(wire, actual, x))[0] == raw
            actual.run([(41, x)])
            empty_owners(actual)
            controls.append({"fixture": row, "torch_error": error_text, "native_status": row["expected_status"],
                             "owner_rollback": True, "input_unchanged": True})
        # A write through the new view changes the real root storage and shared
        # Version once. A later failed frame must roll both changes back.
        for code in (5, 6):
            row = {"dtype": code, "backing": 16}
            x, raw, px = make_input(actual, row)
            v = actual.run([view_packet(wire, x, (2, 3), (1, 3), 2)])[0]["value"]
            pv = torch.as_strided(px, (2, 3), (1, 3), 2)
            word = 0x3c00 if code == 5 else 0x3f80
            actual.run([(100, v, word, 1)])
            pv.fill_(1.0)
            changed = bytes(px.untyped_storage())
            root_meta = prod.meta(wire, actual, x)
            assert root_meta["version"] == px._version == 1
            inspect(actual, v, pv, root_meta, changed)
            assert prod.physical(actual, Memory, x, root_meta)[0] == changed
            actual.error([(100, v, 0x4000, 1), view_packet(wire, 0, (0,), (1,), 0)], 1)
            assert prod.meta(wire, actual, x) == root_meta
            assert prod.physical(actual, Memory, x, root_meta)[0] == changed
            actual.run([(41, x)])
            inspect(actual, v, pv, root_meta, changed)
            actual.run([(41, v)])
            empty_owners(actual)
            controls.append({"dtype": code, "control": "shared-write-version-and-rollback",
                             "version": 1, "storage_sha256": sha(changed), "released_root_view_survives": True})
        close_sessions()
        for code in (5, 6):
            actual = session("resource-" + str(code), args.build)
            row = {"dtype": code, "backing": 16}
            x, raw, px = make_input(actual, row)
            root_meta = prod.meta(wire, actual, x)
            request = view_packet(wire, x, (2, 3), (1, 3), 2)
            packet = wire.packet([request])
            limit = resource.prlimit(actual.pid, resource.RLIMIT_AS)
            vm = int(next(line.split()[1] for line in Path(f"/proc/{actual.pid}/status").read_text().splitlines()
                          if line.startswith("VmSize:"))) * 1024
            allocated = []
            try:
                resource.prlimit(actual.pid, resource.RLIMIT_AS, (vm + 65536, limit[1]))
                for attempt in range(8192):
                    before = actual.owner()
                    status, records = wire.parse(actual.exchange(packet))
                    if status:
                        assert status == 3 and records == [] and actual.owner() == before
                        break
                    assert len(records) == 1
                    allocated.append(records[0]["value"])
                else:
                    raise AssertionError("no physical Half-view allocation refusal")
            finally:
                if actual.poll() is None:
                    resource.prlimit(actual.pid, resource.RLIMIT_AS, limit)
            y = actual.run([request])[0]["value"]
            reference = torch.as_strided(px, (2, 3), (1, 3), 2)
            inspect(actual, y, reference, root_meta, raw)
            assert prod.meta(wire, actual, x) == root_meta
            actual.run([(41, x)])
            inspect(actual, y, reference, root_meta, raw)
            for token in allocated + [y]:
                actual.run([(41, token)])
            terminal = empty_owners(actual)
            resources.append({"dtype": code, "failed_attempt": attempt, "status": 3,
                              "identical_request_recovered": True, "owner_unchanged_at_failure": True,
                              "request_sha256": sha(packet), "terminal_counts": terminal})
            close_sessions()
    except BaseException:
        save(args.output / "partial-cases.json", cases)
        save(args.output / "partial-controls.json", controls)
        for _, value, _ in active:
            if value.poll() is None:
                value.finish()
        raise
    finally:
        expected_stream.close()
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    assert all(path.read_bytes() == raw for path, raw in bound.items())
    assert all(path.read_bytes() == raw for path, raw in parent_bound.items())
    assert admit(args.parent_source.read_bytes(), source) == admission
    result = {"schema": "heptatorch.half-strided-view-qualification.v1",
              "status": "PARTIAL_DEVELOPMENT" if args.first_n else "SCOPED_PASS",
              "source": admission, "source_sha256": built["source_sha256"],
              "native_sha256": built["native_sha256"], "parent_native_sha256": parent_built["native_sha256"],
              "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance,
              "cases": len(cases), "required_cases": total,
              "empty_cases": sum(row["empty"] for row in cases),
              "view_backward_cases": sum(row["gradient_frame"] is not None for row in cases),
              "newly_accepted_cases": sum(row["parent_status"] != 0 for row in cases),
              "controls": controls, "resource_controls": resources, "transports": transports,
              "newly_accepted_half_cases": sum(row["fixture"]["dtype"] in (5, 6) and row["parent_status"] == 7 for row in cases),
              "exhaustive_cases": sum(row["fixture"].get("exhaustive", False) for row in cases),
              "frames": sum(row["frames"] for row in transports),
              "torch_expected_stream_sha256": sha(expected_path.read_bytes()),
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "cases.json", cases)
    save(args.output / "torch-expected.json", expected_frames)
    save(args.output / "report.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "parent-build", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--first-n", type=int, default=0, help="development subset; never produces a passing full report")
    args = parser.parse_args()
    if sys.flags.optimize or args.first_n < 0:
        raise ValueError("assertions must remain enabled and first-n must be nonnegative")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        result = qualify(args)
        print(json.dumps({key: result[key] for key in ("status", "cases", "view_backward_cases", "frames")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
