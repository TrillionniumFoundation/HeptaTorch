#!/usr/bin/env python3
"""Execute native LeakyReLU, layouts, gradients and lifetimes against locked Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
SLOPES = (0, 0x80000000, 0x3c23d70a, 0x3dcccccd, 0x3f000000,
          0x3f800000, 0xbe800000, 0xc0000000, 1, 0x7f7fffff)
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xffc01234, 1, 0x80000001)
DIRECT_SHAPES = ((), (0,), (1,), (7,), (8,), (15,), (16,), (17,),
                 (31,), (32,), (33,), (37,), (2, 16), (2, 17))
ORACLE_CHECKS = {"python_matches", "platform_matches", "version_backend_matches",
                 "git_matches_oracle_build_pin", "distribution_version_matches", "direct_url_matches",
                 "direct_url_archive_sha256_matches", "pip_report_url_matches",
                 "pip_report_archive_sha256_matches", "pip_report_version_matches", "pip_report_requested"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def operation(slope):
    return (slope << 32) | 65537


def qualify(args, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("qualification requires assertions")
    runtime = args.repository / "tools/current_runtime"
    project = load(HERE / "project.py", "leaky_project")
    executed_inputs = project.verify_inputs(args.repository)
    layout = load(runtime / "opt_in_round_strided/qualify.py", "leaky_layout")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[name] for name in ("common", "prod", "count", "life", "round"))
    built, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    watched = {path: path.read_bytes() for path in HERE.iterdir()
               if path.is_file() and path.suffix in (".py", ".hepta", ".json")}
    watched.update(executed_inputs)
    for path in (args.parent_source, args.install_report, runtime / "build.py", runtime / "partition.py",
                 runtime / "opt_in_round_strided/qualify.py",
                 args.repository / "tests/integer_tensor_review/wire/protocol.py",
                 args.repository / "tests/half_logical/native.py",
                 args.repository / "tests/pytorch_oracle.py",
                 args.repository / "compatibility/pytorch-oracle-lock.json",
                 args.repository / "compatibility/upstream-lock.json"):
        watched[path] = path.read_bytes()
    for relative, _ in layout.PINS.values():
        path = runtime / relative
        watched[path] = path.read_bytes()
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    assert set(provenance) == ORACLE_CHECKS and all(value is True for value in provenance.values())
    import torch
    assert torch.get_num_threads() == 1
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "leaky_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    geometries = [row for row in layout.layouts() if row["name"] != "empty-high-offset"]
    geometries += [{"name": "canonical-scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
                   {"name": "canonical-vector", "backing": (37,), "shape": (37,), "strides": (1,), "offset": 0}]
    pattern = layout.patterns(0)
    rows, controls, sessions = [], [], []
    expected_dir = args.output / "expected"
    expected_dir.mkdir()
    expected_frames = []
    actual = wire.Session(args.build / "heptatorch", directory=args.output / "native")
    sessions.append(actual)
    count.initialize(prod, wire, actual, Memory, life)

    def capture(raw, name):
        path = expected_dir / (name + ".bin")
        path.write_bytes(raw)
        item = {"path": str(path.relative_to(args.output)), "bytes": len(raw), "sha256": sha(raw)}
        expected_frames.append(item)
        return item

    def create(shape, raw, requires=0, dtype=0):
        return prod.create(wire, actual, dtype, shape, raw, requires)

    def release(*handles):
        actual.run([(41, handle) for handle in handles])

    def empty_owners():
        values = life.counts(actual.owner(), Memory)
        assert values["valid_descriptors"] == 0
        assert all(values["live_objects"][index] == 0 for index in (0, 2, 3, 6))
        return values

    def get(handle, n):
        row = actual.run([(39, handle, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def assert_output(y, expected, parents, grad, name):
        meta = prod.meta(wire, actual, y)
        physical, node = prod.physical(actual, Memory, y, meta)
        logical = get(y, expected.numel())
        wanted_physical = bytes(expected.untyped_storage())
        wanted_logical = bytes(expected.contiguous().untyped_storage())
        assert physical == wanted_physical, (name, "physical", physical.hex(), wanted_physical.hex())
        assert logical == wanted_logical, (name, "logical", logical.hex(), wanted_logical.hex())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (name, "strides", meta, expected.stride())
        assert meta["storage_offset"] == meta["version"] == 0
        assert meta["requires_grad"] == int(grad) and node[5] == (58 if grad else 0)
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted_physical)
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        return meta, capture(wanted_physical, name + "-physical"), capture(wanted_logical, name + "-logical")

    try:
        for slope_bits in SLOPES:
            slope = struct.unpack("<f", struct.pack("<I", slope_bits))[0]
            for number, geometry in enumerate(geometries):
                shape, strides, offset = geometry["shape"], geometry["strides"], geometry["offset"]
                size, n = math.prod(geometry["backing"]), math.prod(shape)
                raw = struct.pack("<" + "I" * size, *(pattern[(i + number) % len(pattern)] for i in range(size)))
                for requires in (False, True):
                    case_name = f"slope-{slope_bits:08x}-layout-{number}-grad-{int(requires)}"
                    save(args.output / "current-case.json", {"case": case_name, "geometry": geometry})
                    px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
                    pv = torch.as_strided(px, shape, strides, offset)
                    py = torch.nn.functional.leaky_relu(pv, negative_slope=slope)
                    x = create((size,), raw, int(requires))
                    v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
                    before, view_meta = (prod.meta(wire, actual, handle) for handle in (x, v))
                    y = actual.run([(3, operation(slope_bits), v)])[0]["value"]
                    output_meta, physical, logical = assert_output(y, py, [before, view_meta], requires, case_name)
                    gradient_frame = None
                    if requires:
                        seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                        pg = torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed else torch.empty(shape)
                        py.backward(pg)
                        g = create(shape, seed)
                        assert actual.run([(29, y, g)])[0]["value"] == 1
                        gradient = actual.run([(11, x)])[0]
                        wanted = bytes(px.grad.untyped_storage())
                        assert gradient["value"] == size and gradient["payload"] == wanted, (
                            case_name, "gradient", gradient["payload"].hex(), wanted.hex())
                        gradient_frame = capture(wanted, case_name + "-gradient")
                        release(g)
                    else:
                        owner = actual.owner()
                        actual.error([(3, operation(slope_bits), v), (3, operation(slope_bits), 0)], 1)
                        assert actual.owner() == owner
                    assert prod.meta(wire, actual, x) == before
                    assert prod.physical(actual, Memory, x, before)[0] == raw
                    release(y, v, x)
                    rows.append({"name": case_name, "slope_bits": slope_bits, "geometry": geometry,
                                 "requires_grad": requires, "view": True, "elements": n, "input_sha256": sha(raw),
                                 "physical": physical, "logical": logical, "gradient": gradient_frame,
                                 "input_unchanged": True, "output_fresh": True,
                                 "terminal_counts": empty_owners()})

        # A direct leaf does not run as_strided's scatter/add backward. In
        # particular, it exposes signed zero and signalling-NaN differences
        # that the view gradient path may otherwise transform.
        for slope_bits in SLOPES:
            slope = struct.unpack("<f", struct.pack("<I", slope_bits))[0]
            for number, shape in enumerate(DIRECT_SHAPES):
                n = math.prod(shape)
                raw = struct.pack("<" + "I" * n, *(pattern[(i + number) % len(pattern)] for i in range(n)))
                for requires in (False, True):
                    name = f"direct-{slope_bits:08x}-{number}-grad-{int(requires)}"
                    save(args.output / "current-case.json", {"case": name, "shape": shape})
                    px = (torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(shape)
                          if raw else torch.empty(shape)).requires_grad_(requires)
                    py = torch.nn.functional.leaky_relu(px, slope)
                    x = create(shape, raw, int(requires))
                    before = prod.meta(wire, actual, x)
                    y = actual.run([(3, operation(slope_bits), x)])[0]["value"]
                    _, physical, logical = assert_output(y, py, [before], requires, name)
                    gradient_frame = None
                    if requires:
                        seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                        pg = (torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape)
                              if seed else torch.empty(shape))
                        py.backward(pg)
                        g = create(shape, seed)
                        assert actual.run([(29, y, g)])[0]["value"] == 1
                        gradient = actual.run([(11, x)])[0]
                        wanted = bytes(px.grad.untyped_storage())
                        assert gradient["value"] == n and gradient["payload"] == wanted, (
                            name, "direct-leaf-gradient", gradient["payload"].hex(), wanted.hex())
                        gradient_frame = capture(wanted, name + "-gradient")
                        release(g)
                    assert prod.meta(wire, actual, x) == before
                    assert prod.physical(actual, Memory, x, before)[0] == raw
                    release(y, x)
                    rows.append({"name": name, "slope_bits": slope_bits, "shape": shape,
                                 "requires_grad": requires, "view": False, "elements": n,
                                 "input_sha256": sha(raw), "physical": physical, "logical": logical,
                                 "gradient": gradient_frame, "input_unchanged": True, "output_fresh": True,
                                 "terminal_counts": empty_owners()})

        # Opcode 27 is already round in the preserved wire ABI. Exercise it
        # directly in all three floating encodings so an extension-selector
        # collision cannot be hidden by the new operator's own tests.
        for dtype, torch_dtype, width in ((0, torch.float32, 4), (5, torch.float16, 2),
                                          (6, torch.bfloat16, 2)):
            words = (pattern if dtype == 0 else
                     ((0, 0x8000, 0x3800, 0xb800, 0x3e00, 0xbe00, 0x7c00, 0xfc00, 0x7c01, 0xfe35, 1, 0x8001)
                      if dtype == 5 else
                      (0, 0x8000, 0x3f00, 0xbf00, 0x3fc0, 0xbfc0, 0x7f80, 0xff80, 0x7f81, 0xffe5, 1, 0x8001)))
            raw = struct.pack("<" + ("I" if width == 4 else "H") * 37,
                              *(words[i % len(words)] for i in range(37)))
            for requires in ((False, True) if dtype == 0 else (False,)):
                px = torch.frombuffer(bytearray(raw), dtype=torch_dtype).requires_grad_(requires)
                py = torch.round(px)
                x = create((37,), raw, int(requires), dtype)
                before = prod.meta(wire, actual, x)
                y = actual.run([(3, 27, x)])[0]["value"]
                meta = prod.meta(wire, actual, y)
                physical, node = prod.physical(actual, Memory, y, meta)
                wanted = bytes(py.untyped_storage())
                logical = actual.run([(39 if dtype == 0 else 98, y, 0, 37)])[0]
                public_dtype, public_width, incarnation, leaf = struct.unpack(
                    "<4Q", actual.run([(96, y, 0)])[0]["payload"])
                assert physical == wanted and logical["value"] == 37 and logical["payload"] == wanted
                assert public_dtype == node[72] == dtype and public_width == width and incarnation == node[40]
                assert leaf in (0, 1) and meta["requires_grad"] == int(requires)
                assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
                assert node[5] != 58
                if requires:
                    py.backward(torch.ones(37))
                    g = create((37,), struct.pack("<37f", *([1.0] * 37)))
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    got = actual.run([(11, x)])[0]
                    assert got["value"] == 37 and got["payload"] == bytes(px.grad.untyped_storage())
                    release(g)
                assert prod.physical(actual, Memory, x, before)[0] == raw
                release(y, x)
                controls.append({"name": "preserved-round-opcode27", "dtype": dtype,
                                 "requires_grad": requires, "output": capture(wanted, f"round27-{dtype}-{int(requires)}"),
                                 "terminal_counts": empty_owners()})

        # Backward must retain the original input's version even when a negative
        # slope flips output signs; testing the output sign would be incorrect.
        for slope_bits in (0x3c23d70a, 0xbe800000, 0x80000000):
            raw = struct.pack("<8f", *[float(i - 3) for i in range(8)])
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([(3, operation(slope_bits), v)])[0]["value"]
            g = create((2, 3), struct.pack("<6f", *([1.0] * 6)))
            slope = struct.unpack("<f", struct.pack("<I", slope_bits))[0]
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = torch.nn.functional.leaky_relu(torch.as_strided(px, (2, 3), (1, 2), 1), slope)
            with torch.no_grad():
                px.add_(1.0)
            try:
                py.backward(torch.ones((2, 3)))
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            else:
                raise AssertionError("Torch accepted a mutated saved LeakyReLU input")
            actual.run([(95, x, 0x3f800000)])
            owner = actual.owner()
            actual.error([(29, y, g)], 6)
            assert actual.owner() == owner
            release(g, y, v, x)
            controls.append({"name": "saved-version", "slope_bits": slope_bits,
                             "status": 6, "rollback": True, "terminal_counts": empty_owners()})

        # Seed strides vary independently of the input/output. The view survives
        # its public root release, and repeated backwards accumulate in the leaf.
        for slope_bits in (0x3c23d70a, 0xbe800000):
            slope = struct.unpack("<f", struct.pack("<I", slope_bits))[0]
            raw = struct.pack("<8f", *[float(i - 3) * 0.25 for i in range(8)])
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = torch.nn.functional.leaky_relu(torch.as_strided(px, (2, 3), (1, 2), 1), slope)
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([(3, operation(slope_bits), v)])[0]["value"]
            release(v)
            rounds = []
            for seed_strides, seed_offset, seed_size in (((3, 1), 0, 6), ((1, 2), 1, 8), ((0, 0), 2, 4), ((6, 2), 1, 12)):
                seed_raw = struct.pack("<" + "f" * seed_size, *[float(i - 2) * 0.5 for i in range(seed_size)])
                pg0 = torch.frombuffer(bytearray(seed_raw), dtype=torch.float32)
                pg = torch.as_strided(pg0, (2, 3), seed_strides, seed_offset)
                py.backward(pg, retain_graph=True)
                g0 = create((seed_size,), seed_raw)
                g = actual.run([old.view_packet(wire, g0, (2, 3), seed_strides, seed_offset)])[0]["value"]
                release(g0)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                result = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert result["value"] == 8 and result["payload"] == wanted
                rounds.append({"seed_strides": seed_strides, "seed_offset": seed_offset,
                               "gradient": capture(wanted, f"retained-{slope_bits:08x}-{len(rounds)}")})
                release(g)
            release(y, x)
            controls.append({"name": "retained-input-and-strided-seeds", "slope_bits": slope_bits,
                             "rounds": rounds, "terminal_counts": empty_owners()})

        # Distinct LeakyReLU nodes share one leaf. Each derivative is a fresh
        # owned contribution, including when the incoming seed is an alias.
        raw = struct.pack("<6f", -2, -0.0, 0.0, 0.25, 1, 2)
        px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
        py = torch.nn.functional.leaky_relu(px, 0.5) + torch.nn.functional.leaky_relu(px, -0.25)
        x = create((6,), raw, 1)
        a, b = [row["value"] for row in actual.run([(3, operation(0x3f000000), x), (3, operation(0xbe800000), x)])]
        y = actual.run([(2, 1, a, b)])[0]["value"]
        py.backward(torch.ones(6))
        g = create((6,), struct.pack("<6f", *([1.0] * 6)))
        assert actual.run([(29, y, g)])[0]["value"] == 1
        wanted = bytes(px.grad.untyped_storage())
        assert actual.run([(11, x)])[0]["payload"] == wanted
        release(g, y, a, b, x)
        controls.append({"name": "fanout-owned-contributions", "gradient": capture(wanted, "fanout-gradient"),
                         "terminal_counts": empty_owners()})

        for first, second in ((0x3f000000, 0xbe800000), (0xc0000000, 0xbe800000)):
            slopes = [struct.unpack("<f", struct.pack("<I", bits))[0] for bits in (first, second)]
            raw = struct.pack("<37f", *[float(i - 18) * 0.25 for i in range(37)])
            seed = struct.pack("<37I", *(SEEDS[i % len(SEEDS)] for i in range(37)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = torch.nn.functional.leaky_relu(torch.nn.functional.leaky_relu(px, slopes[0]), slopes[1])
            # Only the original input is saved for LeakyReLU. Mutating its
            # public output must not invalidate backward.
            with torch.no_grad():
                py.add_(1.0)
            py.backward(torch.frombuffer(bytearray(seed), dtype=torch.float32))
            x = create((37,), raw, 1)
            a = actual.run([(3, operation(first), x)])[0]["value"]
            y = actual.run([(3, operation(second), a)])[0]["value"]
            actual.run([(95, y, 0x3f800000)])
            g = create((37,), seed)
            assert actual.run([(29, y, g)])[0]["value"] == 1
            wanted = bytes(px.grad.untyped_storage())
            got = actual.run([(11, x)])[0]
            assert got["value"] == 37 and got["payload"] == wanted, ("composed", first, second,
                                                                    got["payload"].hex(), wanted.hex())
            release(g, y, a, x)
            controls.append({"name": "composed-and-mutated-output", "slope_bits": [first, second],
                             "gradient": capture(wanted, f"composed-{first:08x}-{second:08x}"),
                             "output_mutation_allowed": True, "terminal_counts": empty_owners()})

        for dtype, fmt, values in ((1, "B", [0, 1]), (2, "q", [-1, 2]),
                                   (4, "d", [-1.0, 2.0]), (5, "H", [0xbc00, 0x4000]),
                                   (6, "H", [0xbf80, 0x4000])):
            x = create((2,), struct.pack("<2" + fmt, *values), dtype=dtype)
            actual.error([(3, operation(0x3c23d70a), x)], 7)
            release(x)
            controls.append({"name": "unsupported-dtype", "dtype": dtype, "status": 7,
                             "terminal_counts": empty_owners()})
        x = create((2,), struct.pack("<2f", -1, 1))
        for slope_bits in (0x7f800000, 0xff800000, 0x7f800001, 0xffc01234):
            actual.error([(12, x, 0, 0x3f800000), (3, operation(slope_bits), x)], 7)
            controls.append({"name": "nonfinite-slope", "slope_bits": slope_bits, "status": 7,
                             "rollback": True})
        assert get(x, 2) == struct.pack("<2f", -1, 1)
        stale = x
        release(x)
        actual.error([(3, operation(0x3c23d70a), stale)], 1)
        controls.append({"name": "stale-handle", "status": 1, "terminal_counts": empty_owners()})
        terminal = old.finish(actual, life, Memory)

        # Limit only the native child after its input is resident. Repeated
        # fresh outputs force a real allocator refusal; restore the limit and
        # require that the identical request succeeds without owner changes.
        for requires in (False, True):
            actual = wire.Session(args.build / "heptatorch", directory=args.output / f"resource-{int(requires)}")
            sessions.append(actual)
            count.initialize(prod, wire, actual, Memory, life)
            shape, strides, offset, size = (64, 128), (256, 1), 3, 16259
            raw = struct.pack("<" + "f" * size, *[float((i % 31) - 15) * 0.25 for i in range(size)])
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
            pv = torch.as_strided(px, shape, strides, offset)
            py = torch.nn.functional.leaky_relu(pv, -0.25)
            x = create((size,), raw, int(requires))
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            before, vm = [prod.meta(wire, actual, h) for h in (x, v)]
            command = [(3, operation(0xbe800000), v)]
            packet = wire.packet(command)
            original_limit = resource.prlimit(actual.pid, resource.RLIMIT_AS)
            vm_bytes = int(next(line.split()[1] for line in Path(f"/proc/{actual.pid}/status").read_text().splitlines()
                                if line.startswith("VmSize:"))) * 1024
            allocated = []
            try:
                resource.prlimit(actual.pid, resource.RLIMIT_AS, (vm_bytes + 65536, original_limit[1]))
                for attempt in range(128):
                    owner = actual.owner()
                    status, records = wire.parse(actual.exchange(packet))
                    if status:
                        assert status == 3 and records == [] and actual.owner() == owner
                        break
                    allocated.append(records[0]["value"])
                else:
                    raise AssertionError("no actual LeakyReLU allocation refusal")
            finally:
                if actual.poll() is None:
                    resource.prlimit(actual.pid, resource.RLIMIT_AS, original_limit)
            assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
            assert prod.physical(actual, Memory, x, before)[0] == raw
            y = actual.run(command)[0]["value"]
            assert_output(y, py, [before, vm], requires, f"resource-{int(requires)}-recovered")
            if requires:
                seed = struct.pack("<" + "f" * math.prod(shape), *([1.0] * math.prod(shape)))
                py.backward(torch.ones(shape))
                g = create(shape, seed)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                got = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert got["value"] == size and got["payload"] == wanted
                capture(wanted, "resource-recovered-gradient")
                release(g)
            release(x, v)
            assert_output(y, py, [before, vm], requires, f"resource-{int(requires)}-released-parents")
            release(*allocated, y)
            controls.append({"name": "actual-allocation-refusal", "requires_grad": requires,
                             "status": 3, "failed_attempt": attempt, "limit_bytes": vm_bytes + 65536,
                             "owner_unchanged": True, "identical_request_recovered": True,
                             "backward_after_recovery": requires, "request_sha256": sha(packet),
                             "terminal_counts": old.finish(actual, life, Memory)})

        predecessor_build = getattr(args, "predecessor_build", None)
        if predecessor_build:
            old_build, _ = common.admit_build(args.repository, predecessor_build)
            assert (predecessor_build / "runtime.hepta").read_bytes() == project.predecessor(args.parent_source.read_bytes())
            actual = wire.Session(predecessor_build / "heptatorch", directory=args.output / "predecessor-refusal")
            sessions.append(actual)
            count.initialize(prod, wire, actual, Memory, life)
            for requires in (False, True):
                raw = struct.pack("<37f", *[float(i - 18) for i in range(37)])
                x = create((37,), raw, int(requires))
                for slope_bits in SLOPES:
                    actual.error([(3, operation(slope_bits), x)], 4)
                    controls.append({"name": "predecessor-refusal", "slope_bits": slope_bits,
                                     "requires_grad": requires, "status": 4, "rollback": True})
                release(x)
            controls.append({"name": "predecessor-terminal", "native_sha256": old_build["native_sha256"],
                             "terminal_counts": old.finish(actual, life, Memory)})
    except BaseException:
        save(args.output / "partial-cases.json", rows)
        save(args.output / "partial-controls.json", controls)
        for session in sessions:
            if session.poll() is None:
                session.finish()
        raise
    assert len(rows) == len(SLOPES) * (len(geometries) + len(DIRECT_SHAPES)) * 2
    final_build, _ = common.admit_build(args.repository, args.build)
    assert built == final_build
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    save(args.output / "expected/index.json", expected_frames)
    report = {"schema": "heptatorch.leaky-relu-f32-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "oracle_checks": provenance, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(rows), "view_backward_cases": sum(row["requires_grad"] and row["view"] for row in rows),
              "direct_leaf_cases": sum(not row["view"] for row in rows),
              "backward_cases": sum(row["requires_grad"] for row in rows),
              "geometry_count": len(geometries), "slopes": list(SLOPES), "controls": controls,
              "elements": sum(row["elements"] for row in rows), "terminal_counts": terminal,
              "input_pins": {str(path): sha(raw) for path, raw in watched.items()},
              "expected_frames": len(expected_frames), "expected_index_sha256": sha((args.output / "expected/index.json").read_bytes()),
              "resource_controls": sum(row["name"] == "actual-allocation-refusal" for row in controls),
              "predecessor_refusals": sum(row["name"] == "predecessor-refusal" for row in controls),
              "native_executed": True, "pytorch_executed": True, "all_inputs_unchanged": True,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "cases.json", rows)
    save(args.output / "report.json", report)
    return report


def run(args, source_admission=None):
    """Keep every observation unchanged under a complete shared-source admission."""
    return qualify(args, source_admission=source_admission)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--predecessor-build", type=lambda value: Path(value).absolute())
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
