#!/usr/bin/env python3
"""Execute native Hardsigmoid/Hardswish, layouts, gradients and lifetimes against locked Torch."""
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
KINDS = (0, 1)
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


def operation(kind):
    assert kind in KINDS
    return 65543 + kind


def activation(torch, value, kind):
    return torch.nn.functional.hardsigmoid(value) if kind == 0 else torch.nn.functional.hardswish(value)


def qualify(args, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("qualification requires assertions")
    if not getattr(args, "second_build", None) or not getattr(args, "predecessor_build", None):
        raise ValueError("both independent1007 builds and actual972 predecessor are required")
    runtime = args.repository / "tools/current_runtime"
    project = load(HERE / "project.py", "hard_sigmoid_swish_project")
    executed_inputs = project.verify_inputs(args.repository)
    layout = load(runtime / "opt_in_round_strided/qualify.py", "hard_sigmoid_swish_layout")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[name] for name in ("common", "prod", "count", "life", "round"))
    built, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify_hard_gate)(args.parent_source.read_bytes(), source)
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
    capture_module = load(runtime / "hard_sigmoid_swish_layout_f32/capture.py", "hard_activation_actual_capture")
    observation_state = capture_module.begin(args, __file__)
    resource = observation_state.resource
    _, provenance = prod.observe(args.repository, oracle_dir, args.install_report, [])
    assert set(provenance) == ORACLE_CHECKS and all(value is True for value in provenance.values())
    observation_state.check_provenance(provenance)
    import torch
    torch = observation_state.wrap_torch(torch)
    assert torch.get_num_threads() == 1
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "hard_sigmoid_swish_wire", prod.WIRE)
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
    actual = observation_state.session(wire, args.build / "heptatorch", directory=args.output / "native")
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
        assert meta["requires_grad"] == int(grad) and node[5] == (64 + kind if grad else 0)
        dtype, width, incarnation, leaf = struct.unpack("<4Q", actual.run([(96, y, 0)])[0]["payload"])
        assert dtype == node[72] == 0 and width == 4 and incarnation == node[40] and leaf in (0, 1)
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted_physical)
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        return meta, capture(wanted_physical, name + "-physical"), capture(wanted_logical, name + "-logical")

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
        before = prod.meta(wire, actual, x)
        vm = prod.meta(wire, actual, v)
        py = activation(torch, pv, kind)
        y = actual.run([(3, operation(kind), v)])[0]["value"]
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
        observation_state.backward(py, pg, observed_leaf=px)
        assert actual.run([(29, y, g)])[0]["value"] == 1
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
                     "gradient": capture(wanted, name + "-gradient"), "input_unchanged": True,
                     "output_fresh": True, "terminal_counts": empty_owners()})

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
                    before, view_meta = (prod.meta(wire, actual, handle) for handle in (x, v))
                    y = actual.run([(3, operation(kind), v)])[0]["value"]
                    output_meta, physical, logical = assert_output(y, py, [before, view_meta], requires, case_name)
                    gradient_frame = None
                    if requires:
                        seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                        pg = torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed else torch.empty(shape)
                        observation_state.backward(py, pg, observed_leaf=px)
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
                        actual.error([(3, operation(kind), v), (3, operation(kind), 0)], 1)
                        assert actual.owner() == owner
                    assert prod.meta(wire, actual, x) == before
                    assert prod.physical(actual, Memory, x, before)[0] == raw
                    release(y, v, x)
                    rows.append({"name": case_name, "kind": kind, "geometry": geometry,
                                 "requires_grad": requires, "view": True, "elements": n, "input_sha256": sha(raw),
                                 "physical": physical, "logical": logical, "gradient": gradient_frame,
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
                    y = actual.run([(3, operation(kind), x)])[0]["value"]
                    _, physical, logical = assert_output(y, py, [before], requires, name)
                    gradient_frame = None
                    if requires:
                        seed = struct.pack("<" + "I" * n, *(SEEDS[(i + number) % len(SEEDS)] for i in range(n)))
                        pg = (torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape)
                              if seed else torch.empty(shape))
                        observation_state.backward(py, pg, observed_leaf=px)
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
            # The binary iterator orders incoming gradient BEFORE self.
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

        # Additional hard-activation boundaries, kept separate from the
        # unmodified original 32-word pattern and every original case.
        # Each triple is the preceding F32 value, exact value, and following
        # F32 value in numeric order, including the sign-reversed encoding.
        hard_boundary_words = (
            0xc0400001, 0xc0400000, 0xc03fffff,  # -3
            0x403fffff, 0x40400000, 0x40400001,  # +3
            0xbfc00001, 0xbfc00000, 0xbfbfffff)  # -1.5
        for kind in KINDS:
            for number, word in enumerate(hard_boundary_words):
                for seed_word in SEEDS:
                    witness(f"hard-boundary-scalar-{kind}-{number}-{seed_word:08x}", (),
                            struct.pack("<I", word), struct.pack("<I", seed_word),
                            family="hard-boundary-scalar")
            for n in (16, 17, 31, 32, 33, 257):
                raw = struct.pack("<" + "I" * n,
                                  *(hard_boundary_words[i % len(hard_boundary_words)] for i in range(n)))
                seed = struct.pack("<" + "I" * n, *(SEEDS[i % len(SEEDS)] for i in range(n)))
                witness(f"hard-boundary-batch-{kind}-{n}", (n,), raw, seed,
                        family="hard-boundary-batch")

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
                observation_state.backward(py, torch.frombuffer(bytearray(seed), dtype=torch.float32), observed_leaf=px)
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
                assert node[5] not in (59, 60)
                assert node[5] not in (64, 65)
                if requires:
                    observation_state.backward(py, torch.ones(37), observed_leaf=px)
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

        # Both hard activations save the original input; their derivative
        # requires the original input values and version.
        for kind in KINDS:
            raw = struct.pack("<8f", *[float(i - 3) for i in range(8)])
            x = create((8,), raw, 1)
            v = actual.run([old.view_packet(wire, x, (2, 3), (1, 2), 1)])[0]["value"]
            y = actual.run([(3, operation(kind), v)])[0]["value"]
            g = create((2, 3), struct.pack("<6f", *([1.0] * 6)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
            py = activation(torch, torch.as_strided(px, (2, 3), (1, 2), 1), kind)
            with torch.no_grad():
                observation_state.add_(px, 1.0)
            try:
                observation_state.backward(py, torch.ones((2, 3)), observed_leaf=px)
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            else:
                raise AssertionError("Torch accepted a mutated saved Hardsigmoid/Hardswish input")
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
            y = actual.run([(3, operation(kind), v)])[0]["value"]
            release(v)
            rounds = []
            for seed_strides, seed_offset, seed_size in (((3, 1), 0, 6), ((1, 2), 1, 8), ((0, 0), 2, 4), ((6, 2), 1, 12)):
                seed_raw = struct.pack("<" + "f" * seed_size, *[float(i - 2) * 0.5 for i in range(seed_size)])
                pg0 = torch.frombuffer(bytearray(seed_raw), dtype=torch.float32)
                pg = torch.as_strided(pg0, (2, 3), seed_strides, seed_offset)
                observation_state.backward(py, pg, observed_leaf=px, retain_graph=True)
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

        # Distinct Hardsigmoid and Hardswish nodes share one leaf. Each derivative is a fresh
        # owned contribution, including when the incoming seed is an alias.
        raw = struct.pack("<6f", -2, -0.0, 0.0, 0.25, 1, 2)
        px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
        py = observation_state.add(activation(torch, px, 0), activation(torch, px, 1))
        x = create((6,), raw, 1)
        a, b = [row["value"] for row in actual.run([(3, operation(0), x), (3, operation(1), x)])]
        y = actual.run([(2, 1, a, b)])[0]["value"]
        observation_state.backward(py, torch.ones(6), observed_leaf=px)
        g = create((6,), struct.pack("<6f", *([1.0] * 6)))
        assert actual.run([(29, y, g)])[0]["value"] == 1
        wanted = bytes(px.grad.untyped_storage())
        assert actual.run([(11, x)])[0]["payload"] == wanted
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
                observation_state.add_(py, 1.0)
            observation_state.backward(py, torch.frombuffer(bytearray(seed), dtype=torch.float32), observed_leaf=px)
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
            controls.append({"name": "composed-and-mutated-output", "kind": [first, second],
                             "gradient": capture(wanted, f"composed-{first:08x}-{second:08x}"),
                             "output_mutation_allowed": True, "terminal_counts": empty_owners()})

        for dtype, fmt, values in ((1, "B", [0, 1]), (2, "q", [-1, 2]),
                                   (4, "d", [-1.0, 2.0]), (5, "H", [0xbc00, 0x4000]),
                                   (6, "H", [0xbf80, 0x4000])):
            x = create((2,), struct.pack("<2" + fmt, *values), dtype=dtype)
            for kind in KINDS:
                owner = actual.owner()
                actual.error([(3, operation(kind), x)], 7)
                assert actual.owner() == owner
                controls.append({"name": "unsupported-dtype", "dtype": dtype, "kind": kind, "status": 7})
            release(x)
            empty_owners()
        x = create((2,), struct.pack("<2f", -1, 1))
        for malformed in ((1 << 32) | 65543, (1 << 32) | 65544,
                          (0xffffffff << 32) | 65543, (0xffffffff << 32) | 65544):
            owner = actual.owner()
            actual.error([(12, x, 0, 0x3f800000), (3, malformed, x)], 4)
            assert actual.owner() == owner
            controls.append({"name": "noncanonical-operation-word", "operation": malformed, "status": 4,
                             "rollback": True})
        assert get(x, 2) == struct.pack("<2f", -1, 1)
        stale = x
        release(x)
        for kind in KINDS:
            actual.error([(3, operation(kind), stale)], 1)
            controls.append({"name": "stale-handle", "kind": kind, "status": 1,
                             "terminal_counts": empty_owners()})
        terminal = old.finish(actual, life, Memory)

        # Limit only the native child after its input is resident. Repeated
        # fresh outputs force a real allocator refusal; restore the limit and
        # require that the identical request succeeds without owner changes.
        for kind, requires in itertools.product(KINDS, (False, True)):
            actual = observation_state.session(wire, args.build / "heptatorch", directory=args.output / f"resource-{kind}-{int(requires)}")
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
            command = [(3, operation(kind), v)]
            packet = wire.packet(command)
            original_limit = resource.prlimit(actual.pid, resource.RLIMIT_AS)
            vm_bytes = int(next(line.split()[1] for line in observation_state.status(actual.pid).splitlines()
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
                    raise AssertionError("no actual Hardsigmoid/Hardswish allocation refusal")
            finally:
                if actual.poll() is None:
                    resource.prlimit(actual.pid, resource.RLIMIT_AS, original_limit)
            assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
            assert prod.physical(actual, Memory, x, before)[0] == raw
            y = actual.run(command)[0]["value"]
            assert_output(y, py, [before, vm], requires, f"resource-{kind}-{int(requires)}-recovered")
            if requires:
                seed = struct.pack("<" + "f" * math.prod(shape), *([1.0] * math.prod(shape)))
                observation_state.backward(py, torch.ones(shape), observed_leaf=px)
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
            actual = observation_state.session(wire, predecessor_build / "heptatorch", directory=args.output / "predecessor-refusal")
            sessions.append(actual)
            count.initialize(prod, wire, actual, Memory, life)
            for requires in (False, True):
                raw = struct.pack("<37f", *[float(i - 18) for i in range(37)])
                x = create((37,), raw, int(requires))
                for kind in KINDS:
                    actual.error([(3, operation(kind), x)], 4)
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
    observation_state.finish()
    assert len(rows) == 1044
    final_build, _ = common.admit_build(args.repository, args.build)
    assert built == final_build
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    save(args.output / "expected/index.json", expected_frames)
    report = {"schema": "heptatorch.hard-sigmoid-swish-f32-qualification.v1", "status": "PASS",
              "source": admission, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "oracle_checks": provenance, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "cases": len(rows), "view_backward_cases": sum(row["requires_grad"] and row["view"] for row in rows),
              "direct_leaf_cases": sum(not row["view"] for row in rows),
              "backward_cases": sum(row["requires_grad"] for row in rows),
              "geometry_count": len(geometries), "kinds": list(KINDS), "controls": controls,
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
    parser.add_argument("--second-build", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(args)
        print(json.dumps({key: report[key] for key in ("status", "cases", "view_backward_cases", "native_sha256")}))
    except BaseException as error:
        original_traceback = traceback.format_exc()
        save(args.output / "failure.json", {"status": "FAIL", "traceback": original_traceback,
                                           "runtime_qualified": False})
        state = getattr(args, "_hard_actual_capture_state", None)
        if state is not None:
            try:
                state.finish_failure(error, original_traceback)
            except BaseException:
                try:
                    save(args.output / "failure-finalizer-error.json", {"status": "FAILED_CAPTURE_FINALIZER",
                         "traceback": traceback.format_exc(), "original_failure_preserved": True})
                except BaseException:
                    pass
        raise


if __name__ == "__main__":
    main()
