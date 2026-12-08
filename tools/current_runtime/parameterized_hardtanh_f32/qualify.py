#!/usr/bin/env python3
"""Execute binary64-parameterized native F32 Hardtanh against locked CPU Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
import itertools
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
# Each parameter group runs the complete layout/scalar/seed suite.
# Bounds remain raw binary64 words throughout wire and graph assertions.
BOUNDS = (
    (0xbfd8000000000000, 0x4002000000000000),  # [-0.375, 2.25]
    (0x7ff8000000000042, 0x3fe8000000000000),  # [qNaN, 0.75]
    (0xbfe8000000000000, 0xfff00000000000ef),  # [-0.75, -sNaN]
    (0x3ff0000010000001, 0x4000000000000000),  # just above a F32 RNE tie
)
KINDS = tuple(range(len(BOUNDS)))
EXPECTED_CASES = {
    "cases": 3160,
    "view_backward_cases": 564,
    "direct_leaf_cases": 2176,
    "backward_cases": 1784,
    "backward_attempts": 1828,
    "forward_refusals": 288,
    "backward_refusals": 44,
    "retained_view_gradient_cases": 564,
    "bound_direct_cases": 1440,
    "delayed_view_cases": 16,
    "bound_pairs": 40,
    "geometry_count": 101,
    "resource_controls": 8,
    "predecessor_refusals": 8
}
EXPECTED_CONTROLS = {
    "preserved-round-opcode27": 4,
    "preserved-leaky-selector65537": 2,
    "preserved-fixed-activations": 4,
    "request-local-parameter-words": 2,
    "forward-error-atomic-rollback": 4,
    "backward-error-atomic-recovery": 2,
    "saved-version": 4,
    "retained-input-and-strided-seeds": 4,
    "fanout-owned-contributions": 1,
    "composed-and-mutated-output": 2,
    "unsupported-dtype": 20,
    "noncanonical-operation-word": 4,
    "stale-handle": 4,
    "actual-allocation-refusal": 8,
    "predecessor-refusal": 8,
    "predecessor-terminal": 1
}
FORWARD_REFUSALS = {"reverse", "reverse-infinities", "lower-barely-overflow",
                    "upper-barely-overflow", "lower-large-overflow", "upper-large-overflow",
                    "reverse-overflow", "reversed-rounded-equal"}
BACKWARD_REFUSALS = {"min-qnan-max-overflow", "min-overflow-max-qnan"}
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


def f64(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]


def make_command(kind, handle):
    assert kind in KINDS
    return (3, 65540, handle, *BOUNDS[kind])


def activation(torch, value, kind):
    lower, upper = BOUNDS[kind]
    return torch.nn.functional.hardtanh(value, min_val=f64(lower), max_val=f64(upper))


def qualify(args, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("qualification requires assertions")
    runtime = args.repository / "tools/current_runtime"
    project = load(HERE / "project.py", "parameterized_hardtanh_project")
    executed_inputs = project.verify_inputs(args.repository)
    probe = load(HERE / "probe_bounds.py", "parameterized_hardtanh_bound_cases")
    layout = load(runtime / "opt_in_round_strided/qualify.py", "parameterized_hardtanh_layout")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[name] for name in ("common", "prod", "count", "life", "round"))
    built, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    second_build = getattr(args, "second_build", None)
    if second_build:
        second, _ = common.admit_build(args.repository, second_build)
        assert second["source_sha256"] == built["source_sha256"]
        assert second["native_sha256"] == built["native_sha256"]
        assert [(u["name"], u["object_sha256"]) for u in second["units"]] == [
            (u["name"], u["object_sha256"]) for u in built["units"]]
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
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "parameterized_hardtanh_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    geometries = [row for row in layout.layouts() if row["name"] != "empty-high-offset"]
    geometries += [{"name": "canonical-scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
                   {"name": "canonical-vector", "backing": (37,), "shape": (37,), "strides": (1,), "offset": 0}]
    # Preserve every original geometry and append the discovered empty_like
    # regressions. Raw element strides must not be multiplied before sorting.
    geometries += [
        {"name": "huge-singleton-gapped", "backing": (54,), "shape": (1, 2, 17),
         "strides": (1 << 61, 32, 1), "offset": 1},
        {"name": "huge-singleton-dense", "backing": (40,), "shape": (1, 2, 17),
         "strides": (1 << 61, 17, 1), "offset": 1},
        {"name": "max-singleton-gapped", "backing": (54,), "shape": (2, 1, 17),
         "strides": (32, (1 << 63) - 1, 1), "offset": 1},
        {"name": "empty-huge-singleton", "backing": (54,), "shape": (0, 2, 17),
         "strides": (1 << 61, 32, 1), "offset": 1},
    ]
    pattern = (
        0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
        0xbf800001, 0xbf800000, 0xbf7fffff, 0x3f7fffff, 0x3f800000, 0x3f800001,
        0x40bfffff, 0x40c00000, 0x40c00001, 0x3f000000, 0xbf000000, 0x40000000,
        0xc0000000, 0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
        0x7f800001, 0xff800001, 0x7fc00000, 0xffc00000, 0x7fc01234, 0xffc01234,
        0x00800000, 0x80800000, 0x40400000)
    assert len(pattern) == 32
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

    def assert_output(y, expected, parents, grad, name, bound_words=None):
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
        assert meta["requires_grad"] == int(grad) and node[5] == (61 if grad else 0)
        if grad:
            assert tuple(node[22:24]) == tuple(BOUNDS[kind] if bound_words is None else bound_words), (
                name, "original-binary64-saved-bounds", node[22:24], bound_words)
        dtype, width, incarnation, leaf = struct.unpack("<4Q", actual.run([(96, y, 0)])[0]["payload"])
        assert dtype == node[72] == 0 and width == 4 and incarnation == node[40] and leaf in (0, 1)
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted_physical)
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        return meta, capture(wanted_physical, name + "-physical"), capture(wanted_logical, name + "-logical")

    def assert_retained(handle, expected, name):
        # Setter93 is explicit at view creation. Getter91 publishes an owned
        # Tensor, flag59 verifies retain_grad, and release41 closes that owner.
        answer = actual.run([(91, handle), (59, handle)])
        gh = answer[0]["value"]
        assert gh and answer[1]["value"] == 1 and expected is not None
        meta = prod.meta(wire, actual, gh)
        physical, _ = prod.physical(actual, Memory, gh, meta)
        logical = get(gh, expected.numel())
        want_physical = bytes(expected.untyped_storage())
        want_logical = bytes(expected.contiguous().untyped_storage())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (name, "retained-strides", meta, expected.stride())
        assert physical == want_physical and logical == want_logical, (
            name, "retained-gradient", physical.hex(), want_physical.hex(), logical.hex(), want_logical.hex())
        release(gh)
        return {"physical": capture(want_physical, name + "-retained-physical"),
                "logical": capture(want_logical, name + "-retained-logical"),
                "shape": list(expected.shape), "strides": list(expected.stride())}

    def witness(name, shape, raw, seed, geometry=None, seed_geometry=None, family="scalar"):
        save(args.output / "current-case.json", {"case": name, "shape": shape, "geometry": geometry})
        size, n = len(raw) // 4, math.prod(shape)
        px = torch.frombuffer(bytearray(raw), dtype=torch.float32)
        if geometry is None:
            px = px.reshape(shape)
        px.requires_grad_()
        x = create(tuple(px.shape), raw, 1)
        handles = []
        if geometry is None:
            pv, v = px, x
        else:
            strides, offset = geometry
            pv = torch.as_strided(px, shape, strides, offset)
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            handles.append(v)
            pv.retain_grad()
            assert actual.run([(93, v)])[0]["value"] == 1
        before = prod.meta(wire, actual, x)
        vm = prod.meta(wire, actual, v)
        py = activation(torch, pv, kind)
        y = actual.run([make_command(kind, v)])[0]["value"]
        _, physical, logical = assert_output(y, py, [before, vm], True, name)
        g0 = create((len(seed) // 4,), seed)
        pg0 = torch.frombuffer(bytearray(seed), dtype=torch.float32)
        if seed_geometry is None:
            pg = pg0.reshape(shape)
            if shape == tuple(pg0.shape):
                g = g0
            else:
                g = actual.run([old.view_packet(wire, g0, shape, layout.shape_strides(shape), 0)])[0]["value"]
                handles.append(g)
        else:
            seed_strides, seed_offset = seed_geometry
            pg = torch.as_strided(pg0, shape, seed_strides, seed_offset)
            g = actual.run([old.view_packet(wire, g0, shape, seed_strides, seed_offset)])[0]["value"]
            handles.append(g)
        py.backward(pg)
        assert actual.run([(29, y, g)])[0]["value"] == 1
        retained_frame = assert_retained(v, pv.grad, name) if geometry is not None else None
        got = actual.run([(11, x)])[0]
        wanted = bytes(px.grad.untyped_storage())
        assert got["value"] == size and got["payload"] == wanted, (name, "gradient", got["payload"].hex(), wanted.hex())
        assert prod.meta(wire, actual, x) == before
        assert prod.physical(actual, Memory, x, before)[0] == raw
        release(g0, y, *handles, x)
        rows.append({"name": name, "kind": kind, "family": family, "shape": shape,
                     "geometry": geometry, "seed_geometry": seed_geometry,
                     "requires_grad": True, "view": geometry is not None, "elements": n,
                     "input_sha256": sha(raw), "seed_sha256": sha(seed),
                     "physical": physical, "logical": logical,
                     "gradient": capture(wanted, name + "-gradient"), "retained_gradient": retained_frame, "input_unchanged": True,
                     "output_fresh": True, "terminal_counts": empty_owners()})

    def bound_witness(label, lower, upper, length, family, requires, geometry=None):
        shape = (length,) if geometry is None else geometry["shape"]
        size = length if geometry is None else math.prod(geometry["backing"])
        strides = None if geometry is None else geometry["strides"]
        offset = 0 if geometry is None else geometry["offset"]
        suffix = "direct" if geometry is None else geometry["name"]
        name = f"bounds-{label}-{length}-{family}-{int(requires)}-{suffix}"
        save(args.output / "current-case.json", {"case": name, "shape": shape, "geometry": geometry,
             "lower_binary64": f"{lower:016x}", "upper_binary64": f"{upper:016x}"})
        words = [pattern[i % len(pattern)] if family == "mixed" else
                 (0x7f800001 if i % 2 == 0 else 0xff800042) for i in range(size)]
        raw = struct.pack("<" + "I" * size, *words)
        n = math.prod(shape)
        seed = struct.pack("<" + "I" * n, *(SEEDS[i % len(SEEDS)] for i in range(n)))
        px = (torch.frombuffer(bytearray(raw), dtype=torch.float32) if raw else
              torch.empty((size,), dtype=torch.float32)).requires_grad_(requires)
        if geometry is None:
            pv, x = px, create(shape, raw, int(requires))
            v = x
        else:
            pv = torch.as_strided(px, shape, strides, offset)
            x = create((size,), raw, int(requires))
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
        before, vm = [prod.meta(wire, actual, handle) for handle in (x, v)]
        command = (3, 65540, v, lower, upper)
        physical = logical = gradient_frame = None
        forward_status, backward_status = "PASS", "NOT_REQUESTED"
        oracle_errors = {}
        if label in FORWARD_REFUSALS:
            try:
                torch.nn.functional.hardtanh(pv, min_val=f64(lower), max_val=f64(upper))
            except (RuntimeError, ValueError) as error:
                expected_type, expected_message = (
                    (ValueError, "min_val cannot be greater than max_val")
                    if label in ("reverse", "reverse-infinities", "reverse-overflow", "reversed-rounded-equal")
                    else (RuntimeError, "value cannot be converted to type float without overflow"))
                assert type(error) is expected_type and str(error) == expected_message
                oracle_errors = {"forward_type": type(error).__name__, "forward_message": str(error)}
            else:
                raise AssertionError((name, "oracle unexpectedly accepted invalid bounds"))
            owner = actual.owner()
            actual.error([command], 1)
            assert actual.owner() == owner
            forward_status, backward_status = "REFUSED", "NOT_REACHED"
        else:
            py = torch.nn.functional.hardtanh(pv, min_val=f64(lower), max_val=f64(upper))
            y = actual.run([command])[0]["value"]
            _, physical, logical = assert_output(y, py, [before, vm], requires, name, (lower, upper))
            assert py._version == 0
            if requires:
                pg = (torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape)
                      if seed else torch.empty(shape, dtype=torch.float32))
                g = create(shape, seed)
                if label in BACKWARD_REFUSALS:
                    try:
                        py.backward(pg)
                    except RuntimeError as error:
                        assert str(error) == "value cannot be converted to type float without overflow"
                        oracle_errors = {"backward_type": type(error).__name__, "backward_message": str(error)}
                    else:
                        raise AssertionError((name, "oracle unexpectedly accepted invalid backward bounds"))
                    owner = actual.owner()
                    actual.error([(29, y, g)], 1)
                    assert actual.owner() == owner
                    backward_status = "REFUSED"
                else:
                    py.backward(pg)
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    got = actual.run([(11, x)])[0]
                    wanted = bytes(px.grad.untyped_storage())
                    assert got["value"] == size and got["payload"] == wanted, (
                        name, "bounds-gradient", got["payload"].hex(), wanted.hex())
                    gradient_frame = capture(wanted, name + "-gradient")
                    backward_status = "PASS"
                release(g)
            release(y)
        assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
        assert prod.physical(actual, Memory, x, before)[0] == raw
        if v != x:
            release(v)
        release(x)
        rows.append({"name": name, "family": "bound-direct" if geometry is None else "bound-delayed-view",
                     "input_family": family, "bounds": label, "lower_binary64": f"{lower:016x}",
                     "upper_binary64": f"{upper:016x}", "shape": shape, "geometry": geometry,
                     "requires_grad": requires, "view": geometry is not None, "elements": n,
                     "forward_status": forward_status, "backward_status": backward_status,
                     "oracle_errors": oracle_errors, "input_sha256": sha(raw), "seed_sha256": sha(seed),
                     "physical": physical, "logical": logical, "gradient": gradient_frame,
                     "input_unchanged": True, "terminal_counts": empty_owners()})

    try:
        for kind in KINDS:
            for number, geometry in enumerate(geometries):
                shape, strides, offset = geometry["shape"], geometry["strides"], geometry["offset"]
                size, n = math.prod(geometry["backing"]), math.prod(shape)
                raw = struct.pack("<" + "I" * size, *(pattern[(i + number) % len(pattern)] for i in range(size)))
                for requires in (False, True):
                    case_name = f"kind-{kind:08x}-layout-{number}-grad-{int(requires)}"
                    save(args.output / "current-case.json", {"case": case_name, "geometry": geometry})
                    px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
                    pv = torch.as_strided(px, shape, strides, offset)
                    py = activation(torch, pv, kind)
                    x = create((size,), raw, int(requires))
                    v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
                    if requires:
                        pv.retain_grad()
                        assert actual.run([(93, v)])[0]["value"] == 1
                    before, view_meta = (prod.meta(wire, actual, handle) for handle in (x, v))
                    y = actual.run([make_command(kind, v)])[0]["value"]
                    output_meta, physical, logical = assert_output(y, py, [before, view_meta], requires, case_name)
                    gradient_frame = retained_frame = None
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
                        retained_frame = assert_retained(v, pv.grad, case_name)
                        release(g)
                    else:
                        owner = actual.owner()
                        actual.error([make_command(kind, v), make_command(kind, 0)], 1)
                        assert actual.owner() == owner
                    assert prod.meta(wire, actual, x) == before
                    assert prod.physical(actual, Memory, x, before)[0] == raw
                    release(y, v, x)
                    rows.append({"name": case_name, "kind": kind, "geometry": geometry,
                                 "requires_grad": requires, "view": True, "elements": n, "input_sha256": sha(raw),
                                 "physical": physical, "logical": logical, "gradient": gradient_frame, "retained_gradient": retained_frame,
                                 "input_unchanged": True, "output_fresh": True,
                                 "terminal_counts": empty_owners()})

        # A direct leaf does not run as_strided's scatter/add backward. In
        # particular, it exposes signed zero and signalling-NaN differences
        # that the view gradient path may otherwise transform.
        for kind in KINDS:
            for number, shape in enumerate(DIRECT_SHAPES):
                n = math.prod(shape)
                raw = struct.pack("<" + "I" * n, *(pattern[(i + number) % len(pattern)] for i in range(n)))
                for requires in (False, True):
                    name = f"direct-{kind:08x}-{number}-grad-{int(requires)}"
                    save(args.output / "current-case.json", {"case": name, "shape": shape})
                    px = (torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(shape)
                          if raw else torch.empty(shape)).requires_grad_(requires)
                    py = activation(torch, px, kind)
                    x = create(shape, raw, int(requires))
                    before = prod.meta(wire, actual, x)
                    y = actual.run([make_command(kind, x)])[0]["value"]
                    _, physical, logical = assert_output(y, py, [before], requires, name)
                    gradient_frame = retained_frame = None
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
                    rows.append({"name": name, "kind": kind, "shape": shape,
                                 "requires_grad": requires, "view": False, "elements": n,
                                 "input_sha256": sha(raw), "physical": physical, "logical": logical,
                                 "gradient": gradient_frame, "input_unchanged": True, "output_fresh": True,
                                 "terminal_counts": empty_owners()})

        # Every input word has direct scalar checks with signed-zero, finite
        # and signalling/quiet-NaN seeds. No view scatter can quiet an observed
        # direct leaf gradient in these checks.
        scalar_seeds = (0x80000000, 0x3f800000, 0x7f800001, 0xffc01234)
        for kind in KINDS:
            for number, word in enumerate(pattern):
                for seed_word in scalar_seeds:
                    witness(f"scalar-{kind}-{number}-{seed_word:08x}", (),
                            struct.pack("<I", word), struct.pack("<I", seed_word))
            for n in (8, 15, 16, 17, 31, 32, 33):
                for seed_word in scalar_seeds:
                    raw = struct.pack("<" + "I" * n, *(
                        (0x7f800001, 0xff800001, 0x7fc01234, 0xffc01234)[i % 4] for i in range(n)))
                    seed = struct.pack("<" + "I" * n, *([seed_word] * n))
                    witness(f"nan-lanes-{kind}-{n}-{seed_word:08x}", (n,), raw, seed, family="nan-lanes")
            # Hardtanh's binary iterator orders incoming gradient BEFORE self.
            # Conflicting permutations and zero strides must not inherit
            # LeakyReLU's reversed operand priority.
            for shape in ((2, 8), (2, 17)):
                width = shape[1]
                input_strides = ((width, 1), (1, 2), (2 * width, 1), (0, 1))
                seed_strides = (*input_strides, (0, 0))
                for ni, strides in enumerate(input_strides):
                    size = 4 + sum((d - 1) * st for d, st in zip(shape, strides))
                    raw = struct.pack("<" + "I" * size, *(
                        (0x7f800001, 0xff800001, 0x7fc01234, 0xffc01234)[i % 4] for i in range(size)))
                    for ng, gs in enumerate(seed_strides):
                        gsize = 4 + sum((d - 1) * st for d, st in zip(shape, gs))
                        seed = struct.pack("<" + "I" * gsize, *(SEEDS[i % len(SEEDS)] for i in range(gsize)))
                        witness(f"seed-layout-{kind}-{width}-{ni}-{ng}", shape, raw, seed,
                                (strides, 1), (gs, 1), family="seed-layout")

        # Forty independently probed binary64 pairs cover ordered validation,
        # pre-round finite overflow, RNE ties, subnormals, infinities, all NaN
        # bounds, and delayed backward conversion failure even for empty inputs.
        bound_pairs = probe.bound_cases()
        assert len(bound_pairs) == 40
        assert FORWARD_REFUSALS | BACKWARD_REFUSALS <= {row[0] for row in bound_pairs}
        for label, lower, upper in bound_pairs:
            for length in (0, 1, 8, 15, 16, 17, 31, 32, 33):
                for family, requires in itertools.product(("mixed", "all-snan"), (False, True)):
                    bound_witness(label, lower, upper, length, family, requires)
        delayed_geometries = [
            {"name": "scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
            {"name": "empty-huge", "backing": (54,), "shape": (0, 2, 17),
             "strides": (1 << 61, 32, 1), "offset": 1},
            {"name": "gapped-huge", "backing": (54,), "shape": (1, 2, 17),
             "strides": (1 << 61, 32, 1), "offset": 1},
            {"name": "all-singleton", "backing": (3,), "shape": (1, 1, 1, 1),
             "strides": (0, (1 << 63) - 1, 1 << 61, 0), "offset": 1},
        ]
        for label, lower, upper in bound_pairs:
            if label in BACKWARD_REFUSALS:
                for geometry, requires in itertools.product(delayed_geometries, (False, True)):
                    bound_witness(label, lower, upper, math.prod(geometry["shape"]), "mixed", requires, geometry)

        # The predecessor's parameterized selector must keep its full operation
        # word, finite slope, output and backward semantics.
        for requires in (False, True):
            raw = struct.pack("<37f", *[float(i - 18) * 0.25 for i in range(37)])
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
            py = torch.nn.functional.leaky_relu(px, negative_slope=-0.25)
            x = create((37,), raw, int(requires))
            before = prod.meta(wire, actual, x)
            y = actual.run([(3, (0xbe800000 << 32) | 65537, x)])[0]["value"]
            meta = prod.meta(wire, actual, y)
            physical, node = prod.physical(actual, Memory, y, meta)
            assert physical == bytes(py.untyped_storage()) and get(y, 37) == physical
            assert node[5] == (58 if requires else 0)
            assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
            if requires:
                seed = struct.pack("<37I", *(SEEDS[i % len(SEEDS)] for i in range(37)))
                py.backward(torch.frombuffer(bytearray(seed), dtype=torch.float32))
                g = create((37,), seed)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                wanted = bytes(px.grad.untyped_storage())
                assert actual.run([(11, x)])[0]["payload"] == wanted
                release(g)
            release(y, x)
            controls.append({"name": "preserved-leaky-selector65537", "requires_grad": requires,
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
                assert node[5] != 61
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

        # Both published fixed-selector paths remain usable in the same image.
        for fixed_kind, requires in itertools.product((0, 1), (False, True)):
            raw = struct.pack("<37I", *(pattern[i % len(pattern)] for i in range(37)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
            py = (torch.nn.functional.hardtanh(px) if fixed_kind == 0 else torch.nn.functional.relu6(px))
            x = create((37,), raw, int(requires))
            before = prod.meta(wire, actual, x)
            y = actual.run([(3, 65538 + fixed_kind, x)])[0]["value"]
            meta = prod.meta(wire, actual, y)
            physical, node = prod.physical(actual, Memory, y, meta)
            wanted = bytes(py.untyped_storage())
            assert physical == wanted and get(y, 37) == wanted
            assert node[5] == (59 + fixed_kind if requires else 0)
            assert meta["requires_grad"] == int(requires) and meta["version"] == 0
            assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
            if requires:
                seed = struct.pack("<37I", *(SEEDS[i % len(SEEDS)] for i in range(37)))
                py.backward(torch.frombuffer(bytearray(seed), dtype=torch.float32))
                g = create((37,), seed)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                wanted_gradient = bytes(px.grad.untyped_storage())
                assert actual.run([(11, x)])[0]["payload"] == wanted_gradient
                capture(wanted_gradient, f"fixed-{fixed_kind}-gradient")
                release(g)
            assert prod.meta(wire, actual, x) == before and prod.physical(actual, Memory, x, before)[0] == raw
            release(y, x)
            controls.append({"name": "preserved-fixed-activations", "fixed_kind": fixed_kind,
                             "requires_grad": requires, "output": capture(wanted, f"fixed-{fixed_kind}-{int(requires)}"),
                             "terminal_counts": empty_owners()})

        # A bound with the request-local reference tag is still raw binary64.
        # The input reference in the same record must resolve normally.
        for requires in (False, True):
            pair = (0xfe000001, 0x3ff0000000000000)
            raw = struct.pack("<3f", -1.0, 0.5, 2.0)
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
            py = torch.nn.functional.hardtanh(px, min_val=f64(pair[0]), max_val=f64(pair[1]))
            result = actual.run([wire.tensor((3,), (-1.0, 0.5, 2.0), requires=int(requires)),
                                 (3, 65540, wire.reference(1), *pair)])
            x, y = [row["value"] for row in result]
            before = prod.meta(wire, actual, x)
            assert_output(y, py, [before], requires, f"raw-reference-bounds-{int(requires)}", pair)
            if requires:
                py.backward(torch.ones(3))
                g = create((3,), struct.pack("<3f", 1.0, 1.0, 1.0))
                assert actual.run([(29, y, g)])[0]["value"] == 1
                assert actual.run([(11, x)])[0]["payload"] == bytes(px.grad.untyped_storage())
                release(g)
            assert prod.meta(wire, actual, x) == before and prod.physical(actual, Memory, x, before)[0] == raw
            release(y, x)
            controls.append({"name": "request-local-parameter-words", "requires_grad": requires,
                             "saved_binary64": [f"{word:016x}" for word in pair], "terminal_counts": empty_owners()})

        invalid_pairs = {label: (lower, upper) for label, lower, upper in bound_pairs}
        for label in ("reverse", "lower-large-overflow", "upper-barely-overflow", "reversed-rounded-equal"):
            raw = struct.pack("<3f", -1.0, 0.5, 2.0)
            x = create((3,), raw)
            before = prod.meta(wire, actual, x)
            owner = actual.owner()
            actual.error([(95, x, 0x3f800000), (3, 65540, x, *invalid_pairs[label])], 1)
            assert actual.owner() == owner and prod.meta(wire, actual, x) == before
            assert prod.physical(actual, Memory, x, before)[0] == raw
            release(x)
            controls.append({"name": "forward-error-atomic-rollback", "bounds": label, "status": 1,
                             "mutation_rolled_back": True, "terminal_counts": empty_owners()})

        for label in sorted(BACKWARD_REFUSALS):
            pair = invalid_pairs[label]
            raw = struct.pack("<8f", -2.0, -1.0, -0.0, 0.0, 0.25, 0.75, 1.0, 2.0)
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            bad = torch.nn.functional.hardtanh(px, min_val=f64(pair[0]), max_val=f64(pair[1]))
            try:
                bad.backward(torch.ones(8))
            except RuntimeError as error:
                assert str(error) == "value cannot be converted to type float without overflow"
            else:
                raise AssertionError("expected delayed conversion refusal")
            x = create((8,), raw, 1)
            before = prod.meta(wire, actual, x)
            ybad = actual.run([(3, 65540, x, *pair)])[0]["value"]
            sentinel = create((1,), struct.pack("<f", 7.0))
            sm = prod.meta(wire, actual, sentinel)
            g = create((8,), struct.pack("<8f", *([1.0] * 8)))
            owner = actual.owner()
            actual.error([(95, sentinel, 0x3f800000), (29, ybad, g)], 1)
            assert actual.owner() == owner
            assert prod.meta(wire, actual, sentinel) == sm and get(sentinel, 1) == struct.pack("<f", 7.0)
            release(ybad)
            py = activation(torch, px, 0)
            py.backward(torch.ones(8))
            y = actual.run([make_command(0, x)])[0]["value"]
            assert actual.run([(29, y, g)])[0]["value"] == 1
            wanted = bytes(px.grad.untyped_storage())
            assert actual.run([(11, x)])[0]["payload"] == wanted
            assert prod.meta(wire, actual, x) == before and prod.physical(actual, Memory, x, before)[0] == raw
            release(g, y, x, sentinel)
            controls.append({"name": "backward-error-atomic-recovery", "bounds": label, "status": 1,
                             "mutation_rolled_back": True, "following_backward_succeeded": True,
                             "gradient": capture(wanted, label + "-recovered-gradient"),
                             "terminal_counts": empty_owners()})

        # Hardtanh saves the original input, whose boundary membership cannot
        # be reconstructed from the clamped output.
        for kind in KINDS:
            raw = struct.pack("<8f", *[float(i - 3) for i in range(8)])
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([make_command(kind, v)])[0]["value"]
            g = create((2, 3), struct.pack("<6f", *([1.0] * 6)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = activation(torch, torch.as_strided(px, (2, 3), (1, 2), 1), kind)
            with torch.no_grad():
                px.add_(1.0)
            try:
                py.backward(torch.ones((2, 3)))
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            else:
                raise AssertionError("Torch accepted a mutated saved parameterized Hardtanh input")
            actual.run([(95, x, 0x3f800000)])
            owner = actual.owner()
            actual.error([(29, y, g)], 6)
            assert actual.owner() == owner
            release(g, y, v, x)
            controls.append({"name": "saved-version", "kind": kind,
                             "status": 6, "rollback": True, "terminal_counts": empty_owners()})

        # Seed strides vary independently of the input/output. The view survives
        # its public root release, and repeated backwards accumulate in the leaf.
        for kind in KINDS:
            raw = struct.pack("<8f", *[float(i - 3) * 0.25 for i in range(8)])
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = activation(torch, torch.as_strided(px, (2, 3), (1, 2), 1), kind)
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([make_command(kind, v)])[0]["value"]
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
                               "gradient": capture(wanted, f"retained-{kind:08x}-{len(rounds)}")})
                release(g)
            release(y, x)
            controls.append({"name": "retained-input-and-strided-seeds", "kind": kind,
                             "rounds": rounds, "terminal_counts": empty_owners()})

        # Distinct parameterized nodes share one leaf. Each derivative is a fresh
        # owned contribution, including when the incoming seed is an alias.
        raw = struct.pack("<6f", -2, -0.0, 0.0, 0.25, 1, 2)
        px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
        py = activation(torch, px, 0) + activation(torch, px, 1)
        x = create((6,), raw, 1)
        a, b = [row["value"] for row in actual.run([make_command(0, x), make_command(1, x)])]
        y = actual.run([(2, 1, a, b)])[0]["value"]
        py.backward(torch.ones(6))
        g = create((6,), struct.pack("<6f", *([1.0] * 6)))
        assert actual.run([(29, y, g)])[0]["value"] == 1
        wanted = bytes(px.grad.untyped_storage())
        assert actual.run([(11, x)])[0]["payload"] == wanted
        for saved, group in ((a, 0), (b, 1)):
            saved_meta = prod.meta(wire, actual, saved)
            _, saved_node = prod.physical(actual, Memory, saved, saved_meta)
            assert saved_node[5] == 61 and tuple(saved_node[22:24]) == BOUNDS[group]
        release(g, y, a, b, x)
        controls.append({"name": "fanout-owned-contributions", "gradient": capture(wanted, "fanout-gradient"),
                         "terminal_counts": empty_owners()})

        for first, second in ((0, 1), (1, 0)):
            raw = struct.pack("<37f", *[float(i - 18) * 0.25 for i in range(37)])
            seed = struct.pack("<37I", *(SEEDS[i % len(SEEDS)] for i in range(37)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = activation(torch, activation(torch, px, first), second)
            # The original input is saved. Mutating the final public output
            # must not invalidate backward.
            with torch.no_grad():
                py.add_(1.0)
            py.backward(torch.frombuffer(bytearray(seed), dtype=torch.float32))
            x = create((37,), raw, 1)
            a = actual.run([make_command(first, x)])[0]["value"]
            y = actual.run([make_command(second, a)])[0]["value"]
            actual.run([(95, y, 0x3f800000)])
            g = create((37,), seed)
            assert actual.run([(29, y, g)])[0]["value"] == 1
            wanted = bytes(px.grad.untyped_storage())
            got = actual.run([(11, x)])[0]
            assert got["value"] == 37 and got["payload"] == wanted, ("composed", first, second,
                                                                    got["payload"].hex(), wanted.hex())
            for saved, group in ((a, first), (y, second)):
                saved_meta = prod.meta(wire, actual, saved)
                _, saved_node = prod.physical(actual, Memory, saved, saved_meta)
                assert saved_node[5] == 61 and tuple(saved_node[22:24]) == BOUNDS[group]
            release(g, y, a, x)
            controls.append({"name": "composed-and-mutated-output", "kind": [first, second],
                             "gradient": capture(wanted, f"composed-{first:08x}-{second:08x}"),
                             "output_mutation_allowed": True, "terminal_counts": empty_owners()})

        for dtype, fmt, values in ((1, "B", [0, 1]), (2, "q", [-1, 2]),
                                   (4, "d", [-1.0, 2.0]), (5, "H", [0xbc00, 0x4000]),
                                   (6, "H", [0xbf80, 0x4000])):
            x = create((2,), struct.pack("<2" + fmt, *values), dtype=dtype)
            for kind in KINDS:
                owner = actual.owner()
                actual.error([make_command(kind, x)], 7)
                assert actual.owner() == owner
                controls.append({"name": "unsupported-dtype", "dtype": dtype, "kind": kind, "status": 7})
            release(x)
            empty_owners()
        x = create((2,), struct.pack("<2f", -1, 1))
        for malformed in ((1 << 32) | 65540, (0x7fffffff << 32) | 65540,
                          (0x80000000 << 32) | 65540, (0xffffffff << 32) | 65540):
            owner = actual.owner()
            actual.error([(12, x, 0, 0x3f800000), (3, malformed, x)], 4)
            assert actual.owner() == owner
            controls.append({"name": "noncanonical-operation-word", "operation": malformed, "status": 4,
                             "rollback": True})
        assert get(x, 2) == struct.pack("<2f", -1, 1)
        stale = x
        release(x)
        for kind in KINDS:
            actual.error([make_command(kind, stale)], 1)
            controls.append({"name": "stale-handle", "kind": kind, "status": 1,
                             "terminal_counts": empty_owners()})
        terminal = old.finish(actual, life, Memory)

        # Limit only the native child after its input is resident. Repeated
        # fresh outputs force a real allocator refusal; restore the limit and
        # require that the identical request succeeds without owner changes.
        for kind, requires in itertools.product(KINDS, (False, True)):
            actual = wire.Session(args.build / "heptatorch", directory=args.output / f"resource-{kind}-{int(requires)}")
            sessions.append(actual)
            count.initialize(prod, wire, actual, Memory, life)
            shape, strides, offset, size = (64, 128), (256, 1), 3, 16259
            raw = struct.pack("<" + "f" * size, *[float((i % 31) - 15) * 0.25 for i in range(size)])
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(requires)
            pv = torch.as_strided(px, shape, strides, offset)
            py = activation(torch, pv, kind)
            x = create((size,), raw, int(requires))
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            before, vm = [prod.meta(wire, actual, h) for h in (x, v)]
            command = [make_command(kind, v)]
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
                    raise AssertionError("no actual parameterized Hardtanh allocation refusal")
            finally:
                if actual.poll() is None:
                    resource.prlimit(actual.pid, resource.RLIMIT_AS, original_limit)
            assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
            assert prod.physical(actual, Memory, x, before)[0] == raw
            y = actual.run(command)[0]["value"]
            assert_output(y, py, [before, vm], requires, f"resource-{kind}-{int(requires)}-recovered")
            if requires:
                seed = struct.pack("<" + "f" * math.prod(shape), *([1.0] * math.prod(shape)))
                py.backward(torch.ones(shape))
                g = create(shape, seed)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                got = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert got["value"] == size and got["payload"] == wanted
                capture(wanted, f"resource-{kind}-recovered-gradient")
                release(g)
            release(x, v)
            assert_output(y, py, [before, vm], requires, f"resource-{kind}-{int(requires)}-released-parents")
            release(*allocated, y)
            controls.append({"name": "actual-allocation-refusal", "kind": kind, "requires_grad": requires,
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
                for kind in KINDS:
                    actual.error([make_command(kind, x)], 4)
                    controls.append({"name": "predecessor-refusal", "kind": kind,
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
    for row in rows:
        row.setdefault("forward_status", "PASS")
        row.setdefault("backward_status", "PASS" if row["requires_grad"] else "NOT_REQUESTED")
    assert len(rows) == 3160
    assert sum(row["backward_status"] == "PASS" for row in rows) == 1784
    assert sum(row["backward_status"] in ("PASS", "REFUSED") for row in rows) == 1828
    assert sum(row["forward_status"] == "REFUSED" for row in rows) == 288
    assert sum(row["backward_status"] == "REFUSED" for row in rows) == 44
    assert sum(row.get("retained_gradient") is not None for row in rows) == 564
    final_build, _ = common.admit_build(args.repository, args.build)
    assert built == final_build
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    save(args.output / "expected/index.json", expected_frames)
    report = {"schema": "heptatorch.parameterized-hardtanh-f32-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "oracle_checks": provenance, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(rows), "view_backward_cases": sum(row["backward_status"] == "PASS" and row["view"] for row in rows),
              "retained_view_gradient_cases": sum(row.get("retained_gradient") is not None for row in rows),
              "bound_direct_cases": sum(row.get("family") == "bound-direct" for row in rows),
              "delayed_view_cases": sum(row.get("family") == "bound-delayed-view" for row in rows),
              "bound_pairs": len(probe.bound_cases()),
              "forward_refusals": sum(row["forward_status"] == "REFUSED" for row in rows),
              "backward_refusals": sum(row["backward_status"] == "REFUSED" for row in rows),
              "backward_attempts": sum(row["backward_status"] in ("PASS", "REFUSED") for row in rows),
              "direct_leaf_cases": sum(not row["view"] for row in rows),
              "backward_cases": sum(row["backward_status"] == "PASS" for row in rows),
              "geometry_count": len(geometries), "kinds": list(KINDS),
              "parameter_groups": [[f"{word:016x}" for word in pair] for pair in BOUNDS], "controls": controls,
              "elements": sum(row["elements"] for row in rows), "terminal_counts": terminal,
              "input_pins": {str(path): sha(raw) for path, raw in watched.items()},
              "expected_frames": len(expected_frames), "expected_index_sha256": sha((args.output / "expected/index.json").read_bytes()),
              "resource_controls": sum(row["name"] == "actual-allocation-refusal" for row in controls),
              "predecessor_refusals": sum(row["name"] == "predecessor-refusal" for row in controls),
              "native_executed": True, "pytorch_executed": True, "all_inputs_unchanged": True,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    expected_cases = dict(EXPECTED_CASES)
    expected_controls = dict(EXPECTED_CONTROLS)
    if not predecessor_build:
        expected_cases["predecessor_refusals"] = 0
        del expected_controls["predecessor-refusal"], expected_controls["predecessor-terminal"]
    assert {key: report[key] for key in expected_cases} == expected_cases
    control_counts = {}
    for row in controls:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    assert control_counts == expected_controls
    report["control_counts"] = control_counts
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
    parser.add_argument("--second-build", type=lambda value: Path(value).absolute())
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
