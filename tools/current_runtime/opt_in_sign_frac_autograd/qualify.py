#!/usr/bin/env python3
"""Execute native F32 sign and frac differentiation against locked Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import resource
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
OPS = {18: "sign", 22: "frac"}
GRAPH_OPS = {18: 56, 22: 55}
PINS = {
    "unified_cpu/qualify.py": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b",
    "opt_in_integral_prod/qualify.py": "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5",
    "opt_in_count_nonzero/lifecycle.py": "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8",
    "opt_in_count_nonzero/qualify.py": "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2",
    "opt_in_round_rne/qualify.py": "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24",
    "opt_in_round_autograd/qualify.py": "a26d27137f8ae16bb323c6efc72c403547157dded9a8153ece0a49d87de59f8c",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError("verification dependency changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def memory_snapshot(output, stage, session=None, decoder=None, life=None):
    """Flush actual process and owner measurements without changing requests."""
    names = {"VmPeak", "VmSize", "VmHWM", "VmRSS", "RssAnon", "RssFile", "RssShmem"}

    def status(path):
        return {key: value.strip() for key, value in
                (line.split(":", 1) for line in path.read_text().splitlines() if ":" in line)
                if key in names}

    row = {"stage": stage, "monotonic_ns": time.monotonic_ns(),
           "python": status(Path("/proc/self/status")),
           "python_maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           "host": {key: value.strip() for key, value in
                    (line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
                    if key in ("MemTotal", "MemAvailable", "Shmem")}}
    if session is not None:
        owner = session.owner()
        memory = decoder(owner["bytes"])
        row["native"] = status(Path(f"/proc/{session.pid}/status"))
        row["native_frames"] = session.frames
        row["owner"] = {"bytes": owner["length"], "slots": memory.slots,
                        "pool_bytes": memory.pool, "descriptor_highwater": memory.q(8),
                        **life.counts(owner, decoder)}
    with (output / "memory-observations.jsonl").open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
        stream.flush()
    return row


def cases(round_ad):
    yield from round_ad.cases()
    # Fresh scalar leaves expose the first identity contribution, including
    # signaling-NaN bits that multiplication by one would quiet.
    inputs = [0, 0x80000000, 1, 0x80000001, 0x3f000000, 0xbf000000,
              0x3fc00000, 0xbfc00000, 0x7f800000, 0xff800000,
              0x7f800001, 0xff800001, 0x7fc54321, 0xffc54321]
    seeds = [0, 0x80000000, 1, 0x80000001, 0x3f800000, 0xbf800000,
             0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
             0x7f800001, 0xff800001, 0x7fc12345, 0xffc12345]
    for x in inputs:
        for g in seeds:
            yield (), struct.pack("<I", x), [struct.pack("<I", g)] * 3


def i64_unary_output(prod, w, decoder, session, token, expected, parents):
    meta = prod.meta(w, session, token)
    physical, node = prod.physical(session, decoder, token, meta)
    logical = session.run([(98, token, 0, expected.numel())])[0]
    assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
    assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride())
    assert meta["numel"] == logical["value"] == expected.numel()
    assert meta["storage_bytes"] == len(physical) == 8 * expected.numel()
    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
    assert node[72] == 2 and node[51] == node[5] == 0
    assert all(meta["storage_id"] != item["storage_id"] and meta["version_id"] != item["version_id"]
               for item in parents)
    assert physical == bytes(expected.untyped_storage())
    assert logical["payload"] == bytes(expected.contiguous().untyped_storage())
    return physical, logical["payload"]


def qualify(a, common, prod, life, count, old, round_ad, project):
    memory_snapshot(a.output, "before-build-admission")
    native_build, native_inputs = common.admit_build(a.repository, a.build)
    parent_build, parent_inputs = common.admit_build(a.repository, a.parent_build)
    parent_source = a.parent_source.read_bytes()
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent_source
    source_report = project.verify(parent_source, (a.build / "runtime.hepta").read_bytes())
    oracle_dir = a.output / "oracle"
    oracle_dir.mkdir()
    memory_snapshot(a.output, "before-oracle")
    _, oracle_checks = prod.observe(a.repository, oracle_dir, a.install_report, [])
    memory_snapshot(a.output, "after-oracle")
    import torch
    memory_snapshot(a.output, "after-torch-import")
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "rounding_ad_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory

    def eager(raw, shape, grad=False):
        return old.tensor(torch, 0, shape, raw).requires_grad_(grad)

    def create(s, raw, shape, grad=False):
        return prod.create(w, s, 0, shape, raw, int(grad))

    def session(name, build=None):
        s = w.Session((build or a.build) / "heptatorch", directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        return s

    def read(s, token, n):
        row = s.run([(39, token, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def gradient(s, token, expected):
        assert s.run([(59, token)])[0]["value"] == 1
        row = s.run([(11, token)])[0]
        assert expected is not None
        raw = bytes(expected.untyped_storage())
        assert row["value"] == expected.numel() and row["payload"] == raw, (
            "gradient differs", row["payload"][:64].hex(), raw[:64].hex())
        return sha(raw)

    def forward(s, x, raw, shape, px, op, grad):
        before = prod.meta(w, s, x)
        y = s.run([(3, op, x)])[0]["value"]
        py = getattr(torch, OPS[op])(px)
        meta = prod.meta(w, s, y)
        physical, node = prod.physical(s, Memory, y, meta)
        parent_ordinal = Memory(s.owner()["bytes"]).row(1, x)[6]
        assert meta["requires_grad"] == int(grad)
        assert node[5] == (GRAPH_OPS[op] if grad else 0)
        if grad:
            assert node[6] == parent_ordinal
        assert node[35] == node[36] == node[37] == 0, "sign/frac must not save numerical values"
        assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
        assert physical == bytes(py.untyped_storage()) == read(s, y, py.numel())
        assert prod.meta(w, s, x) == before
        assert prod.physical(s, Memory, x, before)[0] == raw
        return y, py

    rows, no_grad_rows, terminals = [], [], {}
    for op, name in OPS.items():
        # All 259 cases stay in one native process so its full arena is measured.
        s = session(name + "-autograd")
        memory_snapshot(a.output, name + "-session-start", s, Memory, life)
        for number, (shape, raw, seeds) in enumerate(cases(round_ad)):
            x = create(s, raw, shape, True)
            px = eager(raw, shape, True)
            before = prod.meta(w, s, x)
            assert s.run([(59, x)])[0]["value"] == 0
            rounds = []
            for seed in seeds:
                y, py = forward(s, x, raw, shape, px, op, True)
                g = create(s, seed, shape)
                py.backward(eager(seed, shape))
                if number == 0 and not rounds:
                    memory_snapshot(a.output, name + "-first-torch-backward", s, Memory, life)
                assert s.run([(29, y, g)])[0]["value"] == 1
                got = gradient(s, x, px.grad)
                assert prod.meta(w, s, x) == before
                s.run([(41, g), (41, y)])
                rounds.append({"seed_sha256": sha(seed), "gradient_sha256": got})
            s.run([(70, x)])
            px.grad = None
            assert s.run([(59, x)])[0]["value"] == 0
            y, py = forward(s, x, raw, shape, px, op, True)
            g = create(s, seeds[0], shape)
            py.backward(eager(seeds[0], shape))
            assert s.run([(29, y, g)])[0]["value"] == 1
            rematerialized = gradient(s, x, px.grad)
            s.run([(41, g), (41, y), (41, x)])
            # The same operation also retains its original no-grad metadata,
            # values, independent output ownership and source-release behavior.
            if number < 63 or (number - 63) % 14 == 0:
                nx = create(s, raw, shape)
                ny, npy = forward(s, nx, raw, shape, eager(raw, shape), op, False)
                s.run([(41, nx)])
                assert read(s, ny, npy.numel()) == bytes(npy.untyped_storage())
                s.run([(41, ny)])
                no_grad_rows.append({"operation": name, "shape": shape, "input_sha256": sha(raw)})
            rows.append({"case": number, "operation": name, "shape": shape,
                         "elements": math.prod(shape), "input_sha256": sha(raw),
                         "rounds": rounds, "rematerialized_gradient_sha256": rematerialized})
            if number % 8 == 7 or number == 0:
                memory_snapshot(a.output, name + "-case-" + str(number), s, Memory, life)
        memory_snapshot(a.output, name + "-session-final", s, Memory, life)
        terminals[name] = old.finish(s, life, Memory)
    save(a.output / "autograd-cases.json", {"rows": rows, "terminal_counts": terminals})

    graph_rows = []
    s = session("graph-composition")
    finite = [-3.5, -2.5, -1.5, -.5, 0., .5, 1.5, 2.5, 3.5, 4.25, -0.]
    for op, name in OPS.items():
        f = getattr(torch, name)
        for shape in ((), (11,), (2, 3), (2, 1, 3, 2), (0,)):
            n = math.prod(shape)
            raw = struct.pack("<" + "f" * n, *[finite[i % len(finite)] for i in range(n)])
            seed = struct.pack("<" + "f" * n, *[(-1. if i % 2 else 1.) for i in range(n)])
            for mode in ("rounding_square", "square_rounding", "rounding_round", "fanout_left", "fanout_right"):
                x = create(s, raw, shape, True)
                px = eager(raw, shape, True)
                if mode == "rounding_square":
                    first = s.run([(3, op, x)])[0]["value"]
                    y = s.run([(3, 16, first)])[0]["value"]
                    py, held = torch.square(f(px)), [first]
                elif mode == "square_rounding":
                    first = s.run([(3, 16, x)])[0]["value"]
                    y = s.run([(3, op, first)])[0]["value"]
                    py, held = f(torch.square(px)), [first]
                elif mode == "rounding_round":
                    first = s.run([(3, 27, x)])[0]["value"]
                    y = s.run([(3, op, first)])[0]["value"]
                    py, held = f(torch.round(px)), [first]
                else:
                    r = s.run([(3, op, x)])[0]["value"]
                    q = s.run([(3, 16, x)])[0]["value"]
                    left, right = (r, q) if mode == "fanout_left" else (q, r)
                    y = s.run([(2, 1, left, right)])[0]["value"]
                    py = f(px) + torch.square(px) if mode == "fanout_left" else torch.square(px) + f(px)
                    held = [r, q]
                assert read(s, y, n) == bytes(py.untyped_storage())
                s.run([(41, token) for token in held])
                g = create(s, seed, shape)
                py.backward(eager(seed, shape))
                assert s.run([(29, y, g)])[0]["value"] == 1
                got = gradient(s, x, px.grad)
                s.run([(41, g), (41, y), (41, x)])
                graph_rows.append({"operation": name, "mode": mode, "shape": shape,
                                   "gradient_sha256": got, "intermediates_released_before_backward": True})
    graph_terminal = old.finish(s, life, Memory)

    s = session("mutation-and-controls")
    parent = session("parent-controls", a.parent_build)
    controls = []
    for op, name in OPS.items():
        for target in ("input", "output", "both"):
            raw = struct.pack("<4f", .5, -1.5, 2.5, 3.5)
            seed = round_ad.raw_words([0x7fc00001, 0x7f800000, 0xff800000, 0x80000000])
            x = create(s, raw, (4,), True)
            px = eager(raw, (4,), True)
            y, py = forward(s, x, raw, (4,), px, op, True)
            with torch.no_grad():
                if target in ("input", "both"):
                    s.run([(95, x, w.bits(1.))]); px.add_(1.)
                if target in ("output", "both"):
                    s.run([(95, y, w.bits(1.))]); py.add_(1.)
            g = create(s, seed, (4,))
            py.backward(eager(seed, (4,)))
            assert s.run([(29, y, g)])[0]["value"] == 1
            got = gradient(s, x, px.grad)
            s.run([(41, g), (41, y), (41, x)])
            controls.append({"operation": name, "mutation": target, "gradient_sha256": got})
        x = create(s, struct.pack("<2f", .5, -1.5), (2,), True)
        xp = create(parent, struct.pack("<2f", .5, -1.5), (2,), True)
        parent.error([(3, op, xp)], 5)
        s.error([(3, op, x), (3, op, 0)], 1)
        s.error([(3, 17, x)], 5)  # Reciprocal keeps its independent AD boundary.
        s.run([(41, x)])
        parent.run([(41, xp)])
        s.error([(3, op, x)], 1)
        boolean_rows = []
        boolean_input = torch.tensor([False, True], dtype=torch.bool)
        if op == 18:
            for px in (torch.tensor(False), torch.tensor(True), boolean_input,
                       torch.tensor([[True, False, True], [False, True, False]])):
                shape = tuple(px.shape)
                raw_bool = bytes(px.untyped_storage())
                expected_bool = torch.sign(px)
                assert expected_bool.dtype == torch.bool
                baseline = prod.create(w, parent, 1, shape, raw_bool)
                parent.error([(3, op, baseline)], 7)   # Frozen exact common858 lacks Bool sign.
                parent.run([(41, baseline)])
                boolean = prod.create(w, s, 1, shape, raw_bool)
                before_bool = prod.meta(w, s, boolean)
                bool_output = s.run([(3, op, boolean)])[0]["value"]
                _, bool_raw = old.output(prod, w, Memory, s, bool_output, expected_bool, 1, [before_bool])
                assert prod.meta(w, s, boolean) == before_bool
                assert prod.physical(s, Memory, boolean, before_bool)[0] == raw_bool
                s.run([(41, boolean)])
                old.output(prod, w, Memory, s, bool_output, expected_bool, 1, [before_bool])
                s.run([(41, bool_output)])
                boolean_rows.append({"shape": shape, "candidate_status": 0, "parent_status": 7,
                                     "parent_full_owner_rollback": True, "output_sha256": sha(bool_raw),
                                     "independent_output_after_source_release": True})
            raw = bytes(int((i*i+3*i+4) % 11 < 5) for i in range(80))
            offset_cases = [((n,), (1,), offset) for n, offset in (
                (1, 1), (2, 3), (3, 4), (7, 6), (8, 11), (9, 19), (16, 15),
                (31, 33), (32, 25), (33, 22), (64, 7))]
            offset_cases += [((2, 3), (3, 1), 4), ((3, 4), (4, 1), 7),
                      ((2, 3, 4), (12, 4, 1), 11), ((1, 1, 2, 3), (6, 6, 3, 1), 20),
                      ((0,), (1,), 3), ((2, 0, 3), (3, 3, 1), 4), ((), (), 6)]
            # Contiguous inputs can carry arbitrary strides on singleton or empty axes.
            # torch.sign returns a freshly allocated tensor with canonical output strides.
            offset_cases += [((1, 4), (73, 1), 3), ((4, 1), (1, 73), 3),
                             ((1, 4, 1), (0, 1, 77), 3), ((1, 1, 1), (8, 5, 0), 3),
                             ((1,), (99,), 3), ((0, 4), (55, 3), 3), ((4, 0), (5, 6), 3),
                             ((1, 0, 4), (33, 13, 7), 3), ((0,), (19,), 3)]
            offset_rows = []
            for shape, strides, offset in offset_cases:
                root = prod.create(w, s, 1, (len(raw),), raw)
                source = prod.view_token(w, s, root, (shape, strides, offset))
                before = prod.meta(w, s, source)
                assert before["storage_offset"] == offset
                expected_input = torch.frombuffer(bytearray(raw), dtype=torch.bool).as_strided(shape, strides, offset)
                assert expected_input.is_contiguous() and expected_input.storage_offset() == offset
                expected = torch.sign(expected_input)
                output = s.run([(3, op, source)])[0]["value"]
                _, result = old.output(prod, w, Memory, s, output, expected, 1, [before])
                assert prod.meta(w, s, source) == before
                assert prod.physical(s, Memory, root, prod.meta(w, s, root))[0] == raw
                s.run([(41, source), (41, root)])
                old.output(prod, w, Memory, s, output, expected, 1, [before])
                s.run([(41, output)])
                base_root = prod.create(w, parent, 1, (len(raw),), raw)
                base_view = prod.view_token(w, parent, base_root, (shape, strides, offset))
                parent.error([(3, op, base_view)], 7)
                parent.run([(41, base_view), (41, base_root)])
                offset_rows.append({"shape": shape, "input_strides": strides, "input_storage_offset": offset,
                                    "words": expected.numel(), "output_sha256": sha(result),
                                    "parent_full_owner_rollback": True,
                                    "independent_output_after_base_and_view_release": True})
            vector_rows = []
            vector_raw = bytes(int((i * i + 7 * i + 3) % 23 < 11) for i in range(223))
            # Non-contiguous vectors: interleaved storage and broadcast stride zero.
            for n, step, offset in ((2, 2, 0), (3, 2, 1), (7, 2, 3), (8, 3, 2),
                                    (9, 5, 4), (15, 2, 8), (16, 4, 7), (17, 3, 8),
                                    (31, 2, 3), (32, 3, 0), (33, 3, 5), (63, 2, 1),
                                    (64, 2, 0), (65, 2, 3), (2, 0, 0), (7, 0, 1),
                                    (32, 0, 2), (65, 0, 15)):
                oracle_input = torch.frombuffer(bytearray(vector_raw), dtype=torch.bool).as_strided((n,), (step,), offset)
                assert not oracle_input.is_contiguous() and oracle_input.stride() == (step,)
                expected = torch.sign(oracle_input)
                assert expected.stride() == (1,) and expected.storage_offset() == 0
                root = prod.create(w, s, 1, (len(vector_raw),), vector_raw)
                root_meta = prod.meta(w, s, root)
                view = prod.view_token(w, s, root, ((n,), (step,), offset))
                view_meta = prod.meta(w, s, view)
                assert view_meta["storage_offset"] == offset and view_meta["strides"][0] == step
                output = s.run([(3, op, view)])[0]["value"]
                _, result = old.output(prod, w, Memory, s, output, expected, 1, [root_meta, view_meta])
                assert prod.meta(w, s, view) == view_meta and prod.meta(w, s, root) == root_meta
                assert prod.physical(s, Memory, root, root_meta)[0] == vector_raw
                s.run([(41, root), (41, view)])
                old.output(prod, w, Memory, s, output, expected, 1, [root_meta, view_meta])
                s.run([(41, output)])
                prior_root = prod.create(w, parent, 1, (len(vector_raw),), vector_raw)
                prior_view = prod.view_token(w, parent, prior_root, ((n,), (step,), offset))
                parent.error([(3, op, prior_view)], 7)
                parent.run([(41, prior_view), (41, prior_root)])
                vector_rows.append({"shape": [n], "input_stride": step, "input_storage_offset": offset,
                                    "output_stride": 1, "words": n, "output_sha256": sha(result),
                                    "parent_full_owner_rollback": True,
                                    "independent_output_after_base_and_view_release": True})
            dense_rows = []
            dense_raw = bytes(int((i * i + 5 * i + 2) % 19 < 9) for i in range(397))
            for shape, strides, offset in (
                ((2, 3), (1, 2), 3), ((2, 1, 3), (1, 77, 2), 3),
                ((2, 3, 4), (12, 1, 3), 2), ((2, 3, 4), (1, 2, 6), 5),
                ((1, 2, 3, 4), (24, 1, 8, 2), 0), ((2, 3, 4, 5), (60, 1, 15, 3), 3),
                ((3, 5), (1, 3), 4), ((3, 4, 6), (1, 18, 3), 5),
                ((2, 2, 5, 7), (1, 2, 28, 4), 3), ((4, 1, 3, 2), (1, 999, 8, 4), 8),
            ):
                torch_input = torch.frombuffer(bytearray(dense_raw), dtype=torch.bool).as_strided(shape, strides, offset)
                expected = torch.sign(torch_input)
                assert not torch_input.is_contiguous() and tuple(expected.stride()) == strides
                root = prod.create(w, s, 1, (len(dense_raw),), dense_raw)
                root_meta = prod.meta(w, s, root)
                source = prod.view_token(w, s, root, (shape, strides, offset))
                source_meta = prod.meta(w, s, source)
                assert source_meta["storage_offset"] == offset and tuple(source_meta["strides"][:len(shape)]) == strides
                token = s.run([(3, op, source)])[0]["value"]
                assert prod.meta(w, s, root) == root_meta and prod.meta(w, s, source) == source_meta
                assert prod.physical(s, Memory, root, root_meta)[0] == dense_raw
                s.run([(41, root), (41, source)])
                meta = prod.meta(w, s, token)
                got, node = prod.physical(s, Memory, token, meta)
                public = s.run([(98, token, 0, expected.numel())])[0]
                assert public["value"] == expected.numel() and public["payload"] == bytes(expected.contiguous().untyped_storage())
                assert got == bytes(expected.untyped_storage()) and len(got) == expected.numel()
                assert tuple(meta["shape"][:meta["rank"]]) == shape and tuple(meta["strides"][:meta["rank"]]) == strides
                assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(got)
                assert meta["storage_offset"] == meta["requires_grad"] == meta["version"] == 0
                assert node[72] == 1 and node[51] == node[5] == 0
                assert all(meta["storage_id"] != x["storage_id"] and meta["version_id"] != x["version_id"]
                           for x in (root_meta, source_meta))
                s.run([(41, token)])
                prior = prod.create(w, parent, 1, (len(dense_raw),), dense_raw)
                prior_view = prod.view_token(w, parent, prior, (shape, strides, offset))
                parent.error([(3, op, prior_view)], 7)
                parent.run([(41, prior_view), (41, prior)])
                dense_rows.append({"shape":shape, "strides":strides, "offset":offset, "words":len(got),
                                   "physical_sha256":sha(got), "logical_sha256":sha(public["payload"]),
                                   "retained_after_both_source_handles_released":True})
            gapped_rows = []
            # The output is dense, but TensorIterator may reorder it even for a
            # gapped input. Compare public logical order and owner storage separately.
            for shape, strides, offset in (
                ((2, 4), (13, 2), 3), ((2, 3), (0, 1), 3), ((2, 3), (1, 0), 3),
                ((3, 4), (2, 1), 3), ((2, 3), (1, 4), 6), ((3, 4), (2, 2), 5),
                ((3, 4, 2), (0, 5, 2), 7), ((3, 4, 2), (1, 0, 1), 0),
                ((2, 3, 4, 5), (1, 34, 0, 2), 8), ((1, 3, 2, 4), (99, 0, 2, 4), 3),
                ((2, 3, 3), (0, 0, 0), 3), ((2, 3, 3), (2, 2, 2), 2),
            ):
                e = torch.frombuffer(bytearray(dense_raw), dtype=torch.bool).as_strided(shape, strides, offset)
                y = torch.sign(e)
                assert not e.is_contiguous()
                assert y.numel() == e.numel()
                root = prod.create(w, s, 1, (len(dense_raw),), dense_raw)
                root_meta = prod.meta(w, s, root)
                view = prod.view_token(w, s, root, (shape, strides, offset))
                view_meta = prod.meta(w, s, view)
                token = s.run([(3, op, view)])[0]["value"]
                assert prod.meta(w, s, root) == root_meta and prod.meta(w, s, view) == view_meta
                assert prod.physical(s, Memory, root, root_meta)[0] == dense_raw
                s.run([(41, view), (41, root)])
                m = prod.meta(w, s, token)
                physical, node = prod.physical(s, Memory, token, m)
                logical = s.run([(98, token, 0, y.numel())])[0]
                assert logical["value"] == y.numel() and logical["payload"] == bytes(y.contiguous().untyped_storage())
                assert physical == bytes(y.untyped_storage()) and len(physical) == y.numel()
                assert tuple(m["shape"][:m["rank"]]) == shape
                assert tuple(m["strides"][:m["rank"]]) == tuple(y.stride())
                assert m["numel"] == y.numel() and m["storage_bytes"] == len(physical)
                assert m["storage_offset"] == m["requires_grad"] == m["version"] == 0
                assert node[72] == 1 and node[51] == node[5] == 0
                assert all(m["storage_id"] != x["storage_id"] and m["version_id"] != x["version_id"]
                           for x in (root_meta, view_meta))
                s.run([(41, token)])
                other = prod.create(w, parent, 1, (len(dense_raw),), dense_raw)
                other_view = prod.view_token(w, parent, other, (shape, strides, offset))
                parent.error([(3, op, other_view)], 7)
                parent.run([(41, other_view), (41, other)])
                gapped_rows.append({"shape":shape, "strides":strides, "offset":offset, "words":len(physical),
                                    "output_strides":y.stride(), "physical_sha256":sha(physical),
                                    "logical_sha256":sha(logical["payload"])})
            i64_rows = []
            i64_words = (-2**63, -2**63 + 1, -2**53 - 1, -2**32, -2, -1, 0, 1, 2, 2**32, 2**53 + 1, 2**63 - 1)
            i64_raw = struct.pack("<144q", *(i64_words * 12))
            i64_cases = [
                ((), (), 0), ((), (), 6), ((), (), 11), ((0,), (11,), 3),
                ((1,), (71,), 11), ((12,), (1,), 0), ((12,), (2,), 3), ((12,), (0,), 3),
                ((2, 3), (1, 2), 3), ((2, 3), (1, 5), 3), ((2, 3), (0, 1), 3),
                ((2, 3, 4), (12, 1, 3), 3), ((2, 3, 4), (1, 0, 2), 3),
                ((2, 2, 2, 2), (4, 1, 8, 2), 3), ((4, 1, 3, 2), (1, 99, 4, 12), 3),
            ]
            for shape, strides, offset in i64_cases:
                x = torch.frombuffer(bytearray(i64_raw), dtype=torch.int64).as_strided(shape, strides, offset)
                expected = torch.sign(x)
                assert expected.dtype == torch.int64
                root = prod.create(w, s, 2, (144,), i64_raw)
                view = prod.view_token(w, s, root, (shape, strides, offset))
                root_meta, view_meta = prod.meta(w, s, root), prod.meta(w, s, view)
                y = s.run([(3, op, view)])[0]["value"]
                assert prod.meta(w, s, root) == root_meta and prod.meta(w, s, view) == view_meta
                assert prod.physical(s, Memory, root, root_meta)[0] == i64_raw
                s.run([(41, root), (41, view)])
                m = prod.meta(w, s, y)
                physical, node = prod.physical(s, Memory, y, m)
                logical = s.run([(98, y, 0, expected.numel())])[0]
                assert logical["value"] == expected.numel() and logical["payload"] == bytes(expected.contiguous().untyped_storage())
                assert physical == bytes(expected.untyped_storage()) and len(physical) == expected.numel() * 8
                assert tuple(m["shape"][:m["rank"]]) == shape and tuple(m["strides"][:m["rank"]]) == tuple(expected.stride())
                assert m["numel"] == expected.numel() and m["storage_bytes"] == len(physical)
                assert m["storage_offset"] == m["requires_grad"] == m["version"] == 0
                assert node[72] == 2 and node[51] == node[5] == 0
                assert all(m["storage_id"] != item["storage_id"] and m["version_id"] != item["version_id"]
                           for item in (root_meta, view_meta))
                s.run([(41, y)])
                parent_root = prod.create(w, parent, 2, (144,), i64_raw)
                pview = prod.view_token(w, parent, parent_root, (shape, strides, offset))
                parent.error([(3, op, pview)], 7)
                parent.run([(41, pview), (41, parent_root)])
                i64_rows.append({"shape":shape, "input_strides":strides, "input_offset":offset,
                                 "output_strides":expected.stride(), "words":expected.numel(),
                                 "physical_sha256":sha(physical), "logical_sha256":sha(logical["payload"])})
            for peer in (s, parent):
                words = struct.pack("<3q", 2, -3, 4)
                data = prod.create(w, peer, 2, (3,), words)
                m = prod.meta(w, peer, data)
                y = peer.run([(3, 22, data)])[0]["value"]
                expected = torch.prod(torch.tensor([2, -3, 4], dtype=torch.int64))
                old.output(prod, w, Memory, peer, y, expected, 2, [m])
                peer.run([(41, data), (41, y)])
            controls.append({"operation":"i64_sign","rows":i64_rows,"inherited_i64_product":True})
            rng = random.Random(640120604)
            absolute_cases = list(i64_cases)
            for i in range(64):
                rank = i % 4 + 1
                layout = tuple(rng.randrange(1, 5) for _ in range(rank))
                steps = tuple(rng.randrange(0, 16) for _ in range(rank))
                absolute_cases.append((layout, steps, rng.randrange(0, 8)))
            square_samples = (*i64_words, -3037000500, -3037000499, 3037000499, 3037000500,
                              2**32 - 1, 2**32 + 1, -(2**32 + 1), 0x5555555555555555)
            square_cases = absolute_cases + [
                ((len(square_samples),), (1,), 0),
                ((3, 0, 2), (0, 24, 8), 4), ((2, 4, 3), (12, 1, 4), 2),
                ((1, 2, 3, 4), (24, 1, 8, 2), 3),
                ((7, 3), (1, 1), 2), ((3, 3), (0, 0), 4),
            ]
            bool_square_cases = square_cases + [
                ((4, 1, 4, 1), (9, 14, 5, 11), 4),
                ((1, 3, 1, 3), (2, 7, 13, 0), 1),
                ((2, 4), (3, 10), 2),
                ((4, 4, 2, 1), (7, 1, 4, 7), 6),
                ((3, 2, 1, 3), (6, 4, 7, 4), 6),
                ((1, 4, 3, 1), (1, 1, 6, 7), 2),
                ((1, 3, 1, 4), (6, 2, 1, 8), 1),
                ((3, 4, 1, 4), (5, 1, 4, 4), 1),
                ((1, 2, 4, 3), (3, 3, 8, 3), 4),
            ]
            for operation, opcode, function, layouts, samples, dtype_id in (
                    ("i64_abs", 26, torch.abs, absolute_cases, i64_words, 2),
                    ("i64_square", 16, torch.square, square_cases, square_samples, 2),
                    ("bool_square", 16, torch.square, bool_square_cases, (0, 1, 1, 0, 1, 0, 0), 1),
                    ("i64_trunc", 19, torch.trunc, bool_square_cases, i64_words, 2),
                    ("i64_floor", 20, torch.floor, bool_square_cases, i64_words, 2),
                    ("i64_ceil", 21, torch.ceil, bool_square_cases, i64_words, 2)):
                integer_rows = []
                for shape, strides, offset in layouts:
                    span = offset + 1 + sum(max(0, extent - 1) * step for extent, step in zip(shape, strides))
                    raw_words = (samples * (span // len(samples) + 1))[:span]
                    if dtype_id == 1:
                        blob = bytes(raw_words)
                        input_dtype = torch.bool
                    else:
                        blob = struct.pack("<" + "q" * span, *raw_words)
                        input_dtype = torch.int64
                    x = torch.frombuffer(bytearray(blob), dtype=input_dtype).as_strided(shape, strides, offset)
                    expected = function(x)
                    assert expected.dtype == torch.int64
                    if dtype_id == 1:
                        promoted = torch.square(x.to(torch.int64))
                        assert expected.stride() == promoted.stride()
                        assert bytes(expected.untyped_storage()) == bytes(promoted.untyped_storage())
                    if operation in ("i64_trunc", "i64_floor", "i64_ceil"):
                        assert torch.equal(expected, x)
                    if operation.endswith("square"):
                        exact = [(word * word) & ((1 << 64) - 1) for word in x.flatten().tolist()]
                        assert bytes(expected.contiguous().untyped_storage()) == struct.pack(
                            "<" + "Q" * len(exact), *exact)
                    root = prod.create(w, s, dtype_id, (span,), blob)
                    view = prod.view_token(w, s, root, (shape, strides, offset))
                    inputs = [prod.meta(w, s, token) for token in (root, view)]
                    y = s.run([(3, opcode, view)])[0]["value"]
                    assert inputs == [prod.meta(w, s, token) for token in (root, view)]
                    assert prod.physical(s, Memory, root, inputs[0])[0] == blob
                    s.run([(41, root), (41, view)])
                    storage, logical = i64_unary_output(prod, w, Memory, s, y, expected, inputs)
                    s.run([(41, y)])
                    old_root = prod.create(w, parent, dtype_id, (span,), blob)
                    old_view = prod.view_token(w, parent, old_root, (shape, strides, offset))
                    before = parent.owner()
                    parent.error([(3, opcode, old_view)], 7)
                    assert before == parent.owner()
                    parent.run([(41, old_view), (41, old_root)])
                    integer_rows.append({"shape": shape, "input_strides": strides, "input_offset": offset,
                                         "output_strides": expected.stride(), "words": expected.numel(),
                                         "physical_sha256": sha(storage), "logical_sha256": sha(logical)})
                controls.append({"operation": operation, "rows": integer_rows, "parent_refusals": len(integer_rows),
                                 "minimum_signed_wrap": operation in ("i64_abs", "i64_square"),
                                 "integer_identity": operation in ("i64_trunc", "i64_floor", "i64_ceil"),
                                 "independent_integer_modulo_crosscheck": operation.endswith("square"),
                                 "bool_promoted_to_int64": dtype_id == 1})
            assert torch.abs(torch.tensor(-2**63, dtype=torch.int64)).item() == -2**63
            assert torch.square(torch.tensor(-2**63, dtype=torch.int64)).item() == 0
            boolean_control = {"torch_success": True, "rows": boolean_rows,
                               "offset_rows": offset_rows, "vector_rows": vector_rows, "dense_rows": dense_rows, "gapped_rows": gapped_rows,
                               "full_owner_rollback": True}
        else:
            try:
                torch.frac(boolean_input)
            except RuntimeError as error:
                boolean_control = {"torch_success": False, "torch_exception": str(error)}
            else:
                raise AssertionError("expected Torch Bool frac refusal")
            # 3/22 is dtype-multiplexed. On Bool it means integral whole
            # product, not frac. Require the inherited route on both peers.
            expected_product = torch.prod(boolean_input)
            assert expected_product.dtype == torch.int64
            for label, peer in (("candidate", s), ("parent", parent)):
                boolean = prod.create(w, peer, 1, (2,), b"\0\1")
                before_bool = prod.meta(w, peer, boolean)
                result = peer.run([(3, op, boolean)])[0]["value"]
                _, product_raw = old.output(prod, w, Memory, peer, result, expected_product, 2, [before_bool])
                assert prod.meta(w, peer, boolean) == before_bool
                assert prod.physical(peer, Memory, boolean, before_bool)[0] == b"\0\1"
                peer.run([(41, boolean)])
                old.output(prod, w, Memory, peer, result, expected_product, 2, [before_bool])
                peer.run([(41, result)])
                boolean_rows.append({"runtime": label, "wire_operation": "integral_whole_product",
                                     "status": 0, "output_sha256": sha(product_raw)})
            boolean_control["rows"] = boolean_rows
        controls.append({"operation": name, "parent_grad_refusal": 5, "reciprocal_grad_refusal": 5,
                         "invalid_prefix_full_owner_rollback": True, "stale_refusal": 1,
                         "Bool_control": boolean_control})
    control_terminal = old.finish(s, life, Memory)
    parent_terminal = old.finish(parent, life, Memory)

    resources = []
    for op, name in OPS.items():
        s = session(name + "-resource")
        n = 8192
        raw = struct.pack("<f", 1.5) * n
        x = create(s, raw, (n,), True)
        request = w.packet([(3, op, x)])
        prior = resource.prlimit(s.pid, resource.RLIMIT_AS)
        vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines()
                      if line.startswith("VmSize:"))) * 1024
        limit = vm + 1024 * 1024
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        live, refusal = [], None
        try:
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, prior[1]))
            for attempt in range(128):
                before = s.owner()
                status, result = w.parse(s.exchange(request))
                if status:
                    assert status == 3 and before == s.owner(), ("allocation refusal", status)
                    refusal = attempt
                    break
                live.append(result[0]["value"])
            assert refusal is not None, "the resource test did not reach a real shortage"
        finally:
            if s.poll() is None:
                resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
        status, result = w.parse(s.exchange(request))
        assert status == 0 and len(result) == 1
        live.append(result[0]["value"])
        g = create(s, struct.pack("<f", float("nan")) * n, (n,))
        px = eager(raw, (n,), True)
        py = getattr(torch, name)(px)
        py.backward(torch.full((n,), float("nan")))
        assert s.run([(29, live[-1], g)])[0]["value"] == 1
        got = gradient(s, x, px.grad)
        for y in live:
            assert read(s, y, n) == bytes(py.untyped_storage())
        s.run([(41, g)] + [(41, y) for y in live] + [(41, x)])
        resources.append({"operation": name, "attempt": refusal, "outputs": len(live),
                          "applied_limit": limit, "original_limit": prior,
                          "same_request_recovered": True, "full_owner_rollback": True,
                          "backward_gradient_sha256": got, "terminal_counts": old.finish(s, life, Memory)})

    s = session("bool-sign-vector-resource")
    n = 8192
    raw = bytes(int((i * i + 3 * i + 6) % 17 < 8) for i in range(2 * n + 11))
    root = prod.create(w, s, 1, (len(raw),), raw)
    view = prod.view_token(w, s, root, ((n,), (2,), 3))
    root_meta, view_meta = prod.meta(w, s, root), prod.meta(w, s, view)
    expected = torch.sign(torch.frombuffer(bytearray(raw), dtype=torch.bool).as_strided((n,), (2,), 3))
    request = w.packet([(3, 18, view)])
    prior = resource.prlimit(s.pid, resource.RLIMIT_AS)
    vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines()
                  if line.startswith("VmSize:"))) * 1024
    limit = vm + 1024 * 1024
    assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
    live, refusal = [], None
    try:
        resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, prior[1]))
        for attempt in range(192):
            before = s.owner()
            status, records = w.parse(s.exchange(request))
            if status:
                assert status == 3 and not records and before == s.owner()
                refusal = attempt
                break
            assert len(records) == 1
            live.append(records[0]["value"])
        assert refusal is not None, "no actual Bool sign allocation refusal"
    finally:
        if s.poll() is None:
            resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
            assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
    status, records = w.parse(s.exchange(request))
    assert status == 0 and len(records) == 1
    y = records[0]["value"]
    assert prod.physical(s, Memory, root, root_meta)[0] == raw and prod.meta(w, s, view) == view_meta
    s.run([(41, root), (41, view)])
    _, result = old.output(prod, w, Memory, s, y, expected, 1, [root_meta, view_meta])
    s.run([(41, token) for token in live + [y]])
    resources.append({"operation": "bool_sign_rank_one", "attempt": refusal,
                      "applied_limit": limit, "same_request_recovered": True,
                      "full_owner_rollback": True, "result_bytes": len(result),
                      "output_sha256": sha(result), "terminal_counts": old.finish(s, life, Memory)})

    for operation, opcode, function, dtype_id in (("i64_abs", 26, torch.abs, 2),
                                                   ("i64_square", 16, torch.square, 2),
                                                   ("bool_square", 16, torch.square, 1),
                                                   ("i64_trunc", 19, torch.trunc, 2),
                                                   ("i64_floor", 20, torch.floor, 2),
                                                   ("i64_ceil", 21, torch.ceil, 2)):
        s = session(operation.replace("_", "-") + "-resource")
        span = 260
        words = (-2**63, -2**63 + 1, -2**53 - 1, -1, 0, 1, 2**53 + 1, 2**63 - 1) * 33
        if dtype_id == 1:
            raw = bytes((w & 1) ^ (j // 3 & 1) for j, w in enumerate(words[:span]))
            input_dtype = torch.bool
        else:
            raw = struct.pack("<260q", *words[:span])
            input_dtype = torch.int64
        shape, strides, offset = (64, 128), (0, 2), 3
        x = torch.frombuffer(bytearray(raw), dtype=input_dtype).as_strided(shape, strides, offset)
        expected = function(x)
        root = prod.create(w, s, dtype_id, (span,), raw)
        view = prod.view_token(w, s, root, (shape, strides, offset))
        inputs = [prod.meta(w, s, token) for token in (root, view)]
        request = w.packet([(3, opcode, view)])
        prior = resource.prlimit(s.pid, resource.RLIMIT_AS)
        vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines()
                      if line.startswith("VmSize:"))) * 1024
        limit = vm + 1024 * 1024
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        live, refusal = [], None
        try:
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, prior[1]))
            for attempt in range(128):
                before = s.owner()
                status, records = w.parse(s.exchange(request))
                if status:
                    assert status == 3 and not records and before == s.owner()
                    refusal = attempt
                    break
                assert len(records) == 1
                live.append(records[0]["value"])
            assert refusal is not None, "no real allocation refusal for " + operation
        finally:
            if s.poll() is None:
                resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
        status, records = w.parse(s.exchange(request))
        assert status == 0 and len(records) == 1
        out = records[0]["value"]
        assert inputs == [prod.meta(w, s, token) for token in (root, view)]
        assert prod.physical(s, Memory, root, inputs[0])[0] == raw
        s.run([(41, root), (41, view)])
        result, _ = i64_unary_output(prod, w, Memory, s, out, expected, inputs)
        assert len(result) == 65536
        s.run([(41, token) for token in live + [out]])
        resources.append({"operation": operation, "attempt": refusal, "applied_limit": limit,
                          "same_request_recovered": True, "full_owner_rollback": True,
                          "result_bytes": len(result), "output_sha256": sha(result),
                          "terminal_counts": old.finish(s, life, Memory)})

    assert common.admit_build(a.repository, a.build)[0] == native_build
    assert common.admit_build(a.repository, a.parent_build)[0] == parent_build
    assert all(path.read_bytes() == raw for path, raw in {**native_inputs, **parent_inputs}.items())
    assert project.verify(parent_source, (a.build / "runtime.hepta").read_bytes()) == source_report
    transports = []
    for directory in a.output.iterdir():
        path = directory / "transport.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_bytes())
        expected = parent_build["native_sha256"] if directory.name == "parent-controls" else native_build["native_sha256"]
        assert data["exit_code"] == 0 and data["executable_sha256"] == expected and data["responses_before_stdin_eof"]
        transports.append({"name": directory.name, "frames": data["frames"],
                           "executable_sha256": expected, "receipt_sha256": sha(path.read_bytes())})
    return {"schema": "heptatorch.sign-frac-autograd-qualification.v1", "status": "SCOPED_PASS",
            "native_executed": True, "pytorch_executed": True, "oracle_checks": oracle_checks,
            "native_sha256": native_build["native_sha256"], "source_sha256": native_build["source_sha256"],
            "parent_native_sha256": parent_build["native_sha256"], "source_admission": source_report,
            "operations": OPS, "autograd_cases": len(rows), "no_grad_cases": len(no_grad_rows), "no_grad_rows": no_grad_rows,
            "seeded_backward_rounds": 4 * len(rows), "autograd_rows": rows,
            "graph_compositions": graph_rows, "controls": controls, "actual_resource_controls": resources,
            "autograd_terminal_counts": terminals, "graph_terminal_counts": graph_terminal,
            "control_terminal_counts": control_terminal, "parent_terminal_counts": parent_terminal,
            "autograd_native_sessions": 2, "maximum_autograd_cases_per_session": 259,
            "memory_observations_sha256": sha((a.output / "memory-observations.jsonl").read_bytes()),
            "transports": transports, "frames": sum(row["frames"] for row in transports),
            "canonical_credit": False, "full_sign_frac_derivative_contract_complete": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        paths = a.repository / "tools/current_runtime"
        watched = {str(paths / name): pin for name, pin in PINS.items()}
        for path in (Path(__file__), HERE / "project.py", HERE / "sign_backward.hepta", HERE / "frac_backward.hepta", HERE / "source-contract.json", a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        modules = [load(paths / name, "rounding_ad_dep" + str(i), watched[str(paths / name)])
                   for i, name in enumerate(PINS)]
        project = load(HERE / "project.py", "rounding_ad_projection")
        report = qualify(a, *modules, project)
        assert all(sha(Path(path).read_bytes()) == pin for path, pin in watched.items())
        report["input_pins"] = watched
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "autograd_cases", "no_grad_cases",
              "seeded_backward_rounds", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
