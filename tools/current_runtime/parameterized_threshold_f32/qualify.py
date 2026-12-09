#!/usr/bin/env python3
"""Execute native binary64-parameterized F32 threshold against locked CPU Torch.

The7776 original parameter declarations are observed anew;1616 shared-layout
cases and288 no-grad parameter cases extend them. No recorded Torch answer is
used as a substitute for this run. The known inherited empty-high-offset view
constructor refusal is reported separately, with no threshold coverage credit.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import resource
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PAIRS = (
    (0, 0x8000000000000000),
    (0x8000000000000000, 0),
    (0x3ff0000000000000, 0x7ff8000000000042),
    (0xbff0000000000000, 0x7ff0000000000042),
    (0x7ff8000000000042, 0xfff0000000000042),
    (0x7ff0000000000042, 0x3ff0000000000000),
    (0x7ff0000000000000, 0xfff0000000000000),
    (0xfff0000000000000, 0x7ff0000000000000),
)
KINDS = tuple(range(8))
SEEDS = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000,
         0xff800000, 0x7f800001, 0xffc01234, 1, 0x80000001)
MIXED_SEEDS = (0x7f800042, 0xff8000ef, 0, 0x80000000, 0x3f800000, 0xbf800000,
               0x7fc6f56d, 0xffc000ef, 0x7f800000, 0xff800000, 1, 0x80000001)
EXPECTED_CASES = {
    "cases": 9680, "backward_cases": 6952, "backward_attempts": 6952,
    "backward_refusals": 0, "forward_refusals": 1668,
    "view_backward_cases": 1660, "retained_view_gradient_cases": 1660,
    "direct_leaf_cases": 7200, "probe_cases": 7776, "shared_layout_cases": 1616,
    "no_grad_parameter_cases": 288, "parameter_words": 48, "parameter_pairs": 2304,
    "geometry_count": 101, "resource_controls": 8, "predecessor_refusals": 16,
}
EXPECTED_CONTROLS = {
    "preserved-round-opcode27": 4, "preserved-activation-selectors": 10,
    "request-local-parameter-words": 6, "forward-error-atomic-rollback": 36,
    "saved-version": 8, "retained-input-and-strided-seeds": 8,
    "released-root-retained-view": 4, "fanout-owned-contributions": 1,
    "composed-and-mutated-output": 2, "unsupported-dtype": 40,
    "noncanonical-operation-word": 4, "stale-handle": 8,
    "inherited-empty-high-offset-boundary": 2,
    "actual-allocation-refusal": 8, "predecessor-refusal": 16, "predecessor-terminal": 1,
}
ORACLE_CHECKS = {"python_matches", "platform_matches", "version_backend_matches",
    "git_matches_oracle_build_pin", "distribution_version_matches", "direct_url_matches",
    "direct_url_archive_sha256_matches", "pip_report_url_matches",
    "pip_report_archive_sha256_matches", "pip_report_version_matches", "pip_report_requested"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def f64(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]


def overflow(word):
    return 0x47efffffe0000000 < (word & 0x7fffffffffffffff) < 0x7ff0000000000000


def make_command(kind, handle):
    threshold, value = PAIRS[kind]
    return (3, 65542, handle, threshold, value)


def activation(torch, value, kind):
    threshold, replacement = PAIRS[kind]
    return torch.nn.functional.threshold(value, f64(threshold), f64(replacement))


def packed(pattern, count):
    return struct.pack("<" + "I" * count, *(pattern[i % len(pattern)] for i in range(count)))


def gather(raw, shape, strides, offset):
    words = struct.unpack("<" + "I" * (len(raw) // 4), raw)
    output = []
    for coordinates in itertools.product(*(range(extent) for extent in shape)):
        output.append(words[offset + sum(i * s for i, s in zip(coordinates, strides))])
    return struct.pack("<" + "I" * len(output), *output)


def geometries(layout):
    result = [row for row in layout.layouts() if row["name"] != "empty-high-offset"]
    result += [
        {"name": "canonical-scalar", "backing": (1,), "shape": (), "strides": (), "offset": 0},
        {"name": "canonical-vector", "backing": (37,), "shape": (37,), "strides": (1,), "offset": 0},
        {"name": "huge-singleton-gapped", "backing": (54,), "shape": (1, 2, 17),
         "strides": (1 << 61, 32, 1), "offset": 1},
        {"name": "huge-singleton-dense", "backing": (40,), "shape": (1, 2, 17),
         "strides": (1 << 61, 17, 1), "offset": 1},
        {"name": "max-singleton-gapped", "backing": (54,), "shape": (2, 1, 17),
         "strides": (32, (1 << 63) - 1, 1), "offset": 1},
        {"name": "empty-huge-singleton", "backing": (54,), "shape": (0, 2, 17),
         "strides": (1 << 61, 32, 1), "offset": 1},
    ]
    assert len(result) == 101
    return result


def matrix(probe, parameters, shared):
    rows = []
    for index, declared in enumerate(probe.cases(parameters)):
        layout = declared["layout"]
        shape, strides, offset = tuple(layout["shape"]), tuple(layout["strides"]), layout["offset"]
        direct = declared["family"] == "parameter-grid"
        n = math.prod(shape)
        size = offset + 1 + sum((s - 1) * t for s, t in zip(shape, strides)) if n else offset + 1
        row = dict(declared)
        row.update(name=f"probe-{index:04d}", family="probe", probe_family=declared["family"],
                   shape=shape, strides=strides, offset=offset, size=size,
                   direct=direct, requires_grad=True, geometry=layout["name"])
        rows.append(row)
    assert len(rows) == 7776
    for kind, (threshold, value) in enumerate(PAIRS):
        for geometry_index, geometry in enumerate(shared):
            for requires in (False, True):
                rows.append(dict(name=f"shared-{kind}-{geometry_index:03d}-{int(requires)}",
                    family="shared-layout", kind=kind, threshold=threshold, value=value,
                    shape=tuple(geometry["shape"]), strides=tuple(geometry["strides"]),
                    offset=geometry["offset"], size=math.prod(geometry["backing"]),
                    direct=False, requires_grad=requires, geometry=geometry["name"],
                    pattern="mixed", seed_layout="same" if (kind + geometry_index) % 2 else "contiguous"))
    for parameter, (label, word), shape in itertools.product(("threshold", "value"),
            parameters.slope_cases(), ((), (0,), (37,))):
        rows.append(dict(name=f"no-grad-{parameter}-{label}-{shape}", family="no-grad-parameter",
            threshold=word if parameter == "threshold" else 0,
            value=word if parameter == "value" else 0,
            shape=shape, strides=tuple(probe.dense_strides(shape)), offset=0,
            size=math.prod(shape), direct=True, requires_grad=False, geometry="direct",
            pattern="mixed", seed_layout="contiguous"))
    assert len(rows) == 9680 and len({row["name"] for row in rows}) == 9680
    assert sum(row["direct"] for row in rows) == 7200
    assert sum(overflow(row["threshold"]) or overflow(row["value"]) for row in rows) == 1668
    success = [row for row in rows if not overflow(row["threshold"]) and not overflow(row["value"])]
    assert sum(row["requires_grad"] for row in success) == 6952
    assert sum(row["requires_grad"] and not row["direct"] for row in success) == 1660
    return rows


def qualify(args, source_admission=None):
    assert not sys.flags.optimize
    started = time.monotonic()
    runtime = args.repository / "tools/current_runtime"
    project = load(HERE / "project.py", "parameterized_threshold_project")
    executed_inputs = project.verify_inputs(args.repository)
    probe = load(HERE / "probe_parameters.py", "parameterized_threshold_probe_declarations")
    parameters = load(runtime / "parameterized_leaky_relu_f32/probe_slope.py", "threshold_parameter_encodings")
    layout = load(runtime / "opt_in_round_strided/qualify.py", "threshold_common_layouts")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[name] for name in ("common", "prod", "count", "life", "round"))
    built, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert built["source_sha256"] == sha(source)
    second_build = getattr(args, "second_build", None)
    if second_build:
        second, _ = common.admit_build(args.repository, second_build)
        assert second["source_sha256"] == built["source_sha256"] and second["native_sha256"] == built["native_sha256"]
        assert [(u["name"], u["object_sha256"]) for u in second["units"]] == [
            (u["name"], u["object_sha256"]) for u in built["units"]]
    assert getattr(args, "predecessor_build", None) is not None, "actual repaired933 predecessor build is mandatory"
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
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "threshold_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    shared = geometries(layout)
    declared = matrix(probe, parameters, shared)
    save(args.output / "matrix.json", declared)
    patterns = parameters.patterns()
    pattern = (0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
        0xbf800001, 0xbf800000, 0xbf7fffff, 0x3f7fffff, 0x3f800000, 0x3f800001,
        0x40bfffff, 0x40c00000, 0x40c00001, 0x3f000000, 0xbf000000, 0x40000000,
        0xc0000000, 0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
        0x7f800001, 0xff800001, 0x7fc00000, 0xffc00000, 0x7fc01234, 0xffc01234,
        0x00800000, 0x80800000, 0x40400000)
    rows, controls, sessions = [], [], []
    expected_dir = args.output / "expected"
    expected_dir.mkdir()
    expected_frames = []
    actual = wire.Session(args.build / "heptatorch", directory=args.output / "native")
    sessions.append(actual)
    count.initialize(prod, wire, actual, Memory, life)

    def capture(raw, name):
        path = expected_dir / (name + ".bin")
        with path.open("xb") as target:
            target.write(raw)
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

    def torch_root(raw, shape, requires=False):
        return (torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(shape) if raw else
                torch.empty(shape, dtype=torch.float32)).requires_grad_(requires)

    def assert_output(y, expected, parents, grad, name, threshold=None, replacement=None):
        if threshold is None:
            threshold, replacement = PAIRS[kind]
        meta = prod.meta(wire, actual, y)
        physical, node = prod.physical(actual, Memory, y, meta)
        logical = get(y, expected.numel())
        wanted_physical = bytes(expected.untyped_storage())
        wanted_logical = bytes(expected.contiguous().untyped_storage())
        assert physical == wanted_physical, (name, "physical", physical.hex(), wanted_physical.hex())
        assert logical == wanted_logical, (name, "logical", logical.hex(), wanted_logical.hex())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (name, "strides", meta, expected.stride())
        assert meta["storage_offset"] == meta["version"] == expected._version == 0
        assert meta["requires_grad"] == int(grad) and node[5] == (63 if grad else 0)
        if grad:
            assert node[22:24] == (threshold, replacement), (name, "saved-binary64-parameters", node[22:24])
        dtype, width, incarnation, leaf = struct.unpack("<4Q", actual.run([(96, y, 0)])[0]["payload"])
        assert dtype == node[72] == 0 and width == 4 and incarnation == node[40] and leaf in (0, 1)
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted_physical)
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        return meta, capture(wanted_physical, name + "-physical"), capture(wanted_logical, name + "-logical")

    def assert_retained(handle, expected, name):
        answer = actual.run([(91, handle), (59, handle)])
        gh = answer[0]["value"]
        assert gh and answer[1]["value"] == 1 and expected is not None
        meta = prod.meta(wire, actual, gh)
        physical, _ = prod.physical(actual, Memory, gh, meta)
        logical = get(gh, expected.numel())
        want_physical, want_logical = bytes(expected.untyped_storage()), bytes(expected.contiguous().untyped_storage())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (name, "retained-strides", meta, expected.stride())
        assert physical == want_physical and logical == want_logical, (
            name, "retained-gradient", physical.hex(), want_physical.hex(), logical.hex(), want_logical.hex())
        release(gh)
        return {"physical": capture(want_physical, name + "-retained-physical"),
                "logical": capture(want_logical, name + "-retained-logical"),
                "shape": list(expected.shape), "strides": list(expected.stride())}

    def witness(case):
        name, shape = case["name"], tuple(case["shape"])
        threshold, replacement = case["threshold"], case["value"]
        requires, direct = case["requires_grad"], case["direct"]
        size, strides, offset = case["size"], tuple(case["strides"]), case["offset"]
        n = math.prod(shape)
        raw = packed(patterns[case["pattern"]], size)
        if direct:
            raw = gather(raw, shape, strides, offset) if case["family"] == "probe" else raw
            root_shape = shape
            size = n
        else:
            root_shape = (size,)
        px = torch_root(raw, root_shape, requires)
        x = create(root_shape, raw, int(requires))
        if direct:
            pv, v = px, x
        else:
            pv = torch.as_strided(px, shape, strides, offset)
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            if requires:
                pv.retain_grad()
                assert actual.run([(93, v)])[0]["value"] == 1
        before, vm = [prod.meta(wire, actual, h) for h in (x, v)]
        save(args.output / "current-case.json", dict(index=len(rows), case=case, elapsed_seconds=time.monotonic() - started))
        physical = logical = gradient_frame = retained_frame = None
        forward_status, backward_status, oracle_error = "PASS", "NOT_REQUESTED", None
        command = (3, 65542, v, threshold, replacement)
        if overflow(threshold) or overflow(replacement):
            try:
                torch.nn.functional.threshold(pv, f64(threshold), f64(replacement))
            except RuntimeError as error:
                assert type(error) is RuntimeError and str(error) == "value cannot be converted to type float without overflow"
                oracle_error = dict(type=type(error).__name__, message=str(error))
            else:
                raise AssertionError((name, "Torch accepted finite parameter overflow"))
            owner = actual.owner()
            actual.error([command], 1)
            assert actual.owner() == owner
            forward_status, backward_status = "REFUSED", "NOT_REACHED"
            seed_raw = b""
        else:
            py = torch.nn.functional.threshold(pv, f64(threshold), f64(replacement))
            y = actual.run([command])[0]["value"]
            _, physical, logical = assert_output(y, py, [before, vm], requires, name, threshold, replacement)
            seed_raw = b""
            if requires:
                seed_strides = strides if case["seed_layout"] == "same" else tuple(probe.dense_strides(shape))
                seed_offset = offset if case["seed_layout"] == "same" else 0
                seed_size = seed_offset + 1 + sum((s - 1) * t for s, t in zip(shape, seed_strides)) if n else seed_offset + 1
                seed_raw = packed(MIXED_SEEDS, seed_size)
                pg0 = torch_root(seed_raw, (seed_size,))
                pg = torch.as_strided(pg0, shape, seed_strides, seed_offset)
                g0 = create((seed_size,), seed_raw)
                g = actual.run([old.view_packet(wire, g0, shape, seed_strides, seed_offset)])[0]["value"]
                gm = prod.meta(wire, actual, g)
                release(g0)
                py.backward(pg)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                got = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert got["value"] == size and got["payload"] == wanted, (
                    name, "root-gradient", got["payload"].hex(), wanted.hex())
                gradient_frame = capture(wanted, name + "-gradient")
                if not direct:
                    retained_frame = assert_retained(v, pv.grad, name)
                assert prod.meta(wire, actual, g) == gm
                assert prod.physical(actual, Memory, g, gm)[0] == seed_raw
                assert bytes(pg0.untyped_storage()) == seed_raw and pg0._version == 0
                release(g)
                backward_status = "PASS"
            release(y)
        assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
        assert prod.physical(actual, Memory, x, before)[0] == raw
        assert bytes(px.untyped_storage()) == raw and px._version == pv._version == 0
        if not direct:
            release(v)
        release(x)
        rows.append(dict(name=name, family=case["family"], probe_family=case.get("probe_family"),
            shape=shape, geometry=case["geometry"], strides=strides, offset=offset,
            threshold_binary64=f"{threshold:016x}", value_binary64=f"{replacement:016x}",
            requires_grad=requires, view=not direct, elements=n, input_sha256=sha(raw), seed_sha256=sha(seed_raw),
            forward_status=forward_status, backward_status=backward_status, oracle_error=oracle_error,
            physical=physical, logical=logical, gradient=gradient_frame, retained_gradient=retained_frame,
            input_unchanged=True, output_fresh=forward_status == "PASS", terminal_counts=empty_owners()))
        if len(rows) % 256 == 0:
            progress = dict(completed=len(rows), declared=9680, elapsed_seconds=time.monotonic() - started)
            save(args.output / "progress.json", progress)
            print(json.dumps(progress, sort_keys=True), flush=True)

    try:
        for case in declared:
            witness(case)

        # Preserve every existing public activation selector in the same native image.
        activation_controls = (
            (65537, 58, lambda px: torch.nn.functional.leaky_relu(px, negative_slope=-0.25),
             lambda x: (3, (0xbe800000 << 32) | 65537, x)),
            (65538, 59, lambda px: torch.nn.functional.hardtanh(px), lambda x: (3, 65538, x)),
            (65539, 60, lambda px: torch.nn.functional.relu6(px), lambda x: (3, 65539, x)),
            (65540, 61, lambda px: torch.nn.functional.hardtanh(px, min_val=-0.375, max_val=2.25),
             lambda x: (3, 65540, x, 0xbfd8000000000000, 0x4002000000000000)),
            (65541, 62, lambda px: torch.nn.functional.leaky_relu(px, negative_slope=-0.375),
             lambda x: (3, 65541, x, 0xbfd8000000000000)),
        )
        for selector, graph, observe, command in activation_controls:
            for requires in (False, True):
                name = f"preserved-{selector}-{int(requires)}"
                raw = packed(pattern, 37)
                px = torch_root(raw, (37,), requires)
                py = observe(px)
                x = create((37,), raw, int(requires))
                before = prod.meta(wire, actual, x)
                y = actual.run([command(x)])[0]["value"]
                meta = prod.meta(wire, actual, y)
                physical, node = prod.physical(actual, Memory, y, meta)
                wanted = bytes(py.untyped_storage())
                assert physical == wanted and get(y, 37) == bytes(py.contiguous().untyped_storage())
                assert node[5] == (graph if requires else 0) and meta["requires_grad"] == int(requires)
                assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
                assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
                assert meta["version"] == py._version == 0
                assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
                gradient = None
                if requires:
                    seed = packed(SEEDS, 37)
                    py.backward(torch_root(seed, (37,)))
                    g = create((37,), seed)
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    got = actual.run([(11, x)])[0]
                    wanted_gradient = bytes(px.grad.untyped_storage())
                    assert got["value"] == 37 and got["payload"] == wanted_gradient
                    gradient = capture(wanted_gradient, name + "-gradient")
                    release(g)
                assert prod.meta(wire, actual, x) == before and prod.physical(actual, Memory, x, before)[0] == raw
                release(y, x)
                controls.append(dict(name="preserved-activation-selectors", selector=selector, requires_grad=requires,
                    output=capture(wanted, name + "-output"), gradient=gradient, terminal_counts=empty_owners()))

        # Opcode27 keeps its round behavior in all three floating encodings.
        for dtype, torch_dtype, width in ((0, torch.float32, 4), (5, torch.float16, 2),
                                          (6, torch.bfloat16, 2)):
            words = (pattern if dtype == 0 else
                     ((0, 0x8000, 0x3800, 0xb800, 0x3e00, 0xbe00, 0x7c00, 0xfc00, 0x7c01, 0xfe35, 1, 0x8001)
                      if dtype == 5 else
                      (0, 0x8000, 0x3f00, 0xbf00, 0x3fc0, 0xbfc0, 0x7f80, 0xff80, 0x7f81, 0xffe5, 1, 0x8001)))
            raw = struct.pack("<" + ("I" if width == 4 else "H") * 37,
                              *(words[i % len(words)] for i in range(37)))
            for requires in ((False, True) if dtype == 0 else (False,)):
                name = f"round27-{dtype}-{int(requires)}"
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
                assert node[5] != 63
                gradient = None
                if requires:
                    py.backward(torch.ones(37))
                    g = create((37,), struct.pack("<37f", *([1.0] * 37)))
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    got = actual.run([(11, x)])[0]
                    wanted_gradient = bytes(px.grad.untyped_storage())
                    assert got["value"] == 37 and got["payload"] == wanted_gradient
                    gradient = capture(wanted_gradient, name + "-gradient")
                    release(g)
                assert prod.physical(actual, Memory, x, before)[0] == raw
                release(y, x)
                controls.append(dict(name="preserved-round-opcode27", dtype=dtype, requires_grad=requires,
                    output=capture(wanted, name + "-output"), gradient=gradient, terminal_counts=empty_owners()))

        # Only the input argument resolves a request-local handle. Both parameter
        # positions remain their original complete binary64 words.
        for pair_index, (threshold, replacement) in enumerate(((0xfe000001, 0), (0, 0xfe000001), (0xfe000001, 0xfe000002))):
            for requires in (False, True):
                name = f"request-local-{pair_index}-{int(requires)}"
                raw = struct.pack("<3f", -1.0, 0.5, 2.0)
                px = torch_root(raw, (3,), requires)
                py = torch.nn.functional.threshold(px, f64(threshold), f64(replacement))
                result = actual.run([wire.tensor((3,), (-1.0, 0.5, 2.0), requires=int(requires)),
                                     (3, 65542, wire.reference(1), threshold, replacement)])
                x, y = [row["value"] for row in result]
                before = prod.meta(wire, actual, x)
                _, physical, logical = assert_output(y, py, [before], requires, name, threshold, replacement)
                gradient = None
                if requires:
                    py.backward(torch.ones(3))
                    g = create((3,), struct.pack("<3f", 1.0, 1.0, 1.0))
                    assert actual.run([(29, y, g)])[0]["value"] == 1
                    wanted = bytes(px.grad.untyped_storage())
                    assert actual.run([(11, x)])[0]["payload"] == wanted
                    gradient = capture(wanted, name + "-gradient")
                    release(g)
                assert prod.meta(wire, actual, x) == before and prod.physical(actual, Memory, x, before)[0] == raw
                release(y, x)
                controls.append(dict(name="request-local-parameter-words", requires_grad=requires,
                    threshold_binary64=f"{threshold:016x}", value_binary64=f"{replacement:016x}",
                    physical=physical, logical=logical, gradient=gradient, terminal_counts=empty_owners()))

        overflowing = [(label, word) for label, word in parameters.slope_cases() if overflow(word)]
        assert len(overflowing) == 6
        for label, word in overflowing:
            for parameter, threshold, replacement in (("threshold", word, 0), ("value", 0, word),
                                                       ("nan-threshold-overflow-value", 0x7ff8000000000042, word)):
                for shape in ((0,), (3,)):
                    n = math.prod(shape)
                    raw = struct.pack("<" + "f" * n, *([-1.0, 0.5, 2.0][:n]))
                    px = torch_root(raw, shape, True)
                    try:
                        torch.nn.functional.threshold(px, f64(threshold), f64(replacement))
                    except RuntimeError as error:
                        assert str(error) == "value cannot be converted to type float without overflow"
                    else:
                        raise AssertionError("Torch accepted overflowing threshold/value")
                    x = create(shape, raw, 1)
                    before = prod.meta(wire, actual, x)
                    owner = actual.owner()
                    actual.error([(95, x, 0x3f800000), (3, 65542, x, threshold, replacement)], 1)
                    assert actual.owner() == owner and prod.meta(wire, actual, x) == before
                    assert prod.physical(actual, Memory, x, before)[0] == raw
                    release(x)
                    controls.append(dict(name="forward-error-atomic-rollback", word=label, parameter=parameter,
                        shape=shape, requires_grad=True, status=1, mutation_rolled_back=True, terminal_counts=empty_owners()))

        # Even an empty differentiable input retains the saved version.
        for kind in KINDS:
            shape = (0,) if kind % 2 == 0 else (2, 3)
            raw = struct.pack("<8f", *[float(i - 3) for i in range(8)])
            px = torch_root(raw, (8,), True)
            pv = torch.as_strided(px, shape, (1,) if len(shape) == 1 else (1, 2), 1)
            py = activation(torch, pv, kind)
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, shape, tuple(pv.stride()), 1)])[0]["value"]
            y = actual.run([make_command(kind, v)])[0]["value"]
            n = math.prod(shape)
            g = create(shape, struct.pack("<" + "f" * n, *([1.0] * n)))
            with torch.no_grad():
                px.add_(1.0)
            try:
                py.backward(torch.ones(shape))
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            else:
                raise AssertionError("Torch accepted a mutated saved threshold input")
            actual.run([(95, x, 0x3f800000)])
            owner = actual.owner()
            actual.error([(29, y, g)], 6)
            assert actual.owner() == owner
            release(g, y, v, x)
            controls.append(dict(name="saved-version", kind=kind, shape=shape, status=6,
                rollback=True, terminal_counts=empty_owners()))

        # Four independent seed layouts; the publicly released input view stays
        # owned by its output graph and the seed view keeps its released root.
        for kind in KINDS:
            raw = struct.pack("<8f", *[float(i - 3) * 0.25 for i in range(8)])
            px = torch_root(raw, (8,), True)
            py = activation(torch, torch.as_strided(px, (2, 3), (1, 2), 1), kind)
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([make_command(kind, v)])[0]["value"]
            release(v)
            rounds = []
            for seed_strides, seed_offset, seed_size in (((3, 1), 0, 6), ((1, 2), 1, 8), ((0, 0), 2, 4), ((6, 2), 1, 12)):
                seed_raw = struct.pack("<" + "f" * seed_size, *[float(i - 2) * 0.5 for i in range(seed_size)])
                pg0 = torch_root(seed_raw, (seed_size,))
                pg = torch.as_strided(pg0, (2, 3), seed_strides, seed_offset)
                py.backward(pg, retain_graph=True)
                g0 = create((seed_size,), seed_raw)
                g = actual.run([old.view_packet(wire, g0, (2, 3), seed_strides, seed_offset)])[0]["value"]
                release(g0)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                result = actual.run([(11, x)])[0]
                wanted = bytes(px.grad.untyped_storage())
                assert result["value"] == 8 and result["payload"] == wanted
                rounds.append(dict(seed_strides=seed_strides, seed_offset=seed_offset,
                    gradient=capture(wanted, f"retained-{kind}-{len(rounds)}")))
                release(g)
            release(y, x)
            controls.append(dict(name="retained-input-and-strided-seeds", kind=kind,
                rounds=rounds, terminal_counts=empty_owners()))

        for kind in (0, 2, 4, 6):
            raw = packed(pattern, 37)
            px = torch_root(raw, (37,), True)
            pv = torch.as_strided(px, (2, 17), (0, 1), 1)
            pv.retain_grad()
            py = activation(torch, pv, kind)
            x = create((37,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 17), (0, 1), 1)])[0]["value"]
            assert actual.run([(93, v)])[0]["value"] == 1
            y = actual.run([make_command(kind, v)])[0]["value"]
            release(x)
            # Force allocator reuse while only the view/graph own their root.
            for index in range(8):
                temporary = create((3,), struct.pack("<3f", 1, 2, 3))
                release(temporary)
            rounds = []
            for iteration, seed_strides in enumerate(((17, 1), (1, 2))):
                seed = packed(MIXED_SEEDS, 34)
                pg0 = torch_root(seed, (34,))
                pg = torch.as_strided(pg0, (2, 17), seed_strides, 0)
                with torch.no_grad():
                    if iteration == 0:
                        py.add_(1.0)
                py.backward(pg, retain_graph=True)
                if iteration == 0:
                    actual.run([(95, y, 0x3f800000)])
                g0 = create((34,), seed)
                g = actual.run([old.view_packet(wire, g0, (2, 17), seed_strides, 0)])[0]["value"]
                release(g0)
                assert actual.run([(29, y, g)])[0]["value"] == 1
                rounds.append(assert_retained(v, pv.grad, f"released-root-{kind}-{iteration}"))
                release(g)
            meta = prod.meta(wire, actual, y)
            _, node = prod.physical(actual, Memory, y, meta)
            assert node[5] == 63 and node[22:24] == PAIRS[kind]
            release(y, v)
            controls.append(dict(name="released-root-retained-view", kind=kind, retained_rounds=rounds,
                input_root_publicly_released=True, output_mutation_allowed=True, terminal_counts=empty_owners()))
        # Distinct parameterized nodes share one leaf. Each derivative is a fresh
        # owned contribution, including when the incoming seed is an alias.
        raw = struct.pack("<6f", -2, -0.0, 0.0, 0.25, 1, 2)
        px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
        py = activation(torch, px, 0) + activation(torch, px, 2)
        x = create((6,), raw, 1)
        a, b = [row["value"] for row in actual.run([make_command(0, x), make_command(2, x)])]
        y = actual.run([(2, 1, a, b)])[0]["value"]
        py.backward(torch.ones(6))
        g = create((6,), struct.pack("<6f", *([1.0] * 6)))
        assert actual.run([(29, y, g)])[0]["value"] == 1
        wanted = bytes(px.grad.untyped_storage())
        assert actual.run([(11, x)])[0]["payload"] == wanted
        for saved, group in ((a, 0), (b, 2)):
            saved_meta = prod.meta(wire, actual, saved)
            _, saved_node = prod.physical(actual, Memory, saved, saved_meta)
            assert saved_node[5] == 63 and saved_node[22:24] == PAIRS[group]
        release(g, y, a, b, x)
        controls.append({"name": "fanout-owned-contributions", "gradient": capture(wanted, "fanout-gradient"),
                         "terminal_counts": empty_owners()})

        for first, second in ((0, 2), (2, 0)):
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
                assert saved_node[5] == 63 and saved_node[22:24] == PAIRS[group]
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
        for malformed in ((1 << 32) | 65542, (0x7fffffff << 32) | 65542,
                          (0x80000000 << 32) | 65542, (0xffffffff << 32) | 65542):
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

        # Preserve the documented inherited constructor boundary explicitly.
        # This is not a successful empty-high-offset threshold observation.
        for requires in (False, True):
            raw = struct.pack("<4f", 1, 2, 3, 4)
            px = torch_root(raw, (4,), requires)
            pv = torch.as_strided(px, (0, 3), (20, 2), 1 << 30)
            assert tuple(pv.shape) == (0, 3) and pv.storage_offset() == 1 << 30
            x = create((4,), raw, int(requires))
            before = prod.meta(wire, actual, x)
            owner = actual.owner()
            actual.error([old.view_packet(wire, x, (0, 3), (20, 2), 1 << 30)], 3)
            assert actual.owner() == owner and prod.meta(wire, actual, x) == before
            assert prod.physical(actual, Memory, x, before)[0] == raw
            release(x)
            controls.append(dict(name="inherited-empty-high-offset-boundary", requires_grad=requires,
                native_constructor_status=3, Torch_constructor_accepted=True, threshold_executed=False,
                boundary_closed_by_this_extension=False, terminal_counts=empty_owners()))
        terminal = old.finish(actual, life, Memory)

        # Limit only the native child after its input is resident. Repeated
        # fresh outputs force a real allocator refusal; restore the limit and
        # require that the identical request succeeds without owner changes.
        for kind, requires in itertools.product((0, 2, 4, 6), (False, True)):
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
                    raise AssertionError("no actual parameterized threshold allocation refusal")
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
        assert predecessor_build is not None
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
                    owner = actual.owner()
                    actual.error([make_command(kind, x)], 4)
                    assert actual.owner() == owner
                    controls.append({"name": "predecessor-refusal", "kind": kind,
                                     "requires_grad": requires, "status": 4, "rollback": True})
                release(x)
            controls.append({"name": "predecessor-terminal", "native_sha256": old_build["native_sha256"],
                             "terminal_counts": old.finish(actual, life, Memory)})
    except BaseException:
        save(args.output / "partial-cases.json", rows)
        save(args.output / "partial-controls.json", controls)
        save(args.output / "expected/index.json", expected_frames)
        for session in sessions:
            if session.poll() is None:
                session.finish()
        raise
    final_build, _ = common.admit_build(args.repository, args.build)
    assert built == final_build
    if second_build:
        assert common.admit_build(args.repository, second_build)[0] == second
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    save(args.output / "expected/index.json", expected_frames)
    report = dict(schema="heptatorch.parameterized-threshold-f32-qualification.v1", status="PASS",
        source=admission, source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
        oracle_checks=provenance, oracle=dict(version=torch.__version__, git=torch.version.git_version,
            cpu=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads()),
        cases=len(rows), view_backward_cases=sum(r["backward_status"] == "PASS" and r["view"] for r in rows),
        retained_view_gradient_cases=sum(r["retained_gradient"] is not None for r in rows),
        probe_cases=sum(r["family"] == "probe" for r in rows),
        shared_layout_cases=sum(r["family"] == "shared-layout" for r in rows),
        no_grad_parameter_cases=sum(r["family"] == "no-grad-parameter" for r in rows),
        parameter_words=len(parameters.slope_cases()), parameter_pairs=len(parameters.slope_cases()) ** 2,
        forward_refusals=sum(r["forward_status"] == "REFUSED" for r in rows),
        backward_refusals=sum(r["backward_status"] == "REFUSED" for r in rows),
        backward_attempts=sum(r["backward_status"] in ("PASS", "REFUSED") for r in rows),
        direct_leaf_cases=sum(not r["view"] for r in rows),
        backward_cases=sum(r["backward_status"] == "PASS" for r in rows),
        geometry_count=len(shared), kinds=list(KINDS),
        parameter_groups=[[f"{word:016x}" for word in pair] for pair in PAIRS], controls=controls,
        elements=sum(r["elements"] for r in rows), terminal_counts=terminal,
        input_pins={str(path): sha(raw) for path, raw in watched.items()},
        expected_frames=len(expected_frames), expected_index_sha256=sha((args.output / "expected/index.json").read_bytes()),
        matrix_sha256=sha((args.output / "matrix.json").read_bytes()),
        resource_controls=sum(r["name"] == "actual-allocation-refusal" for r in controls),
        predecessor_refusals=sum(r["name"] == "predecessor-refusal" for r in controls),
        native_executed=True, pytorch_executed=True, all_inputs_unchanged=True,
        two_cold_builds_verified=bool(second_build), elapsed_seconds=time.monotonic() - started,
        inherited32_reexecuted=False, inherited_empty_high_offset_boundary_closed=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    assert {key: report[key] for key in EXPECTED_CASES} == EXPECTED_CASES
    control_counts = {}
    for row in controls:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    assert control_counts == EXPECTED_CONTROLS and sum(control_counts.values()) == 158
    report["control_counts"] = control_counts
    save(args.output / "cases.json", rows)
    save(args.output / "report.json", report)
    return report


def run(args, source_admission=None):
    return qualify(args, source_admission=source_admission)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output", "predecessor-build"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--second-build", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    assert not sys.flags.optimize
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(args)
        print(json.dumps({key: report[key] for key in (
            "status", "cases", "backward_cases", "forward_refusals", "native_sha256")}, sort_keys=True))
    except BaseException:
        save(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(), runtime_qualified=False))
        raise


if __name__ == "__main__":
    main()
