#!/usr/bin/env python3
"""Bitwise F32 zero-stride as_strided backward regression on the fixed AVX2 oracle."""
import argparse
import fcntl
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
LENGTHS = (7, 8, 9, 15, 16, 17, 31, 32, 33)
PATTERNS = ("ones", "finite-cancellation", "finite-rounding", "signed-zero",
            "opposite-infinity", "qnan-split", "qnan-reverse", "qnan-alternating", "snan-alternating")
EXTRA_PATTERNS = ("finite-cancellation", "finite-rounding", "qnan-split", "qnan-reverse")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module

def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def words(name, n):
    if name == "ones":
        cycle = (0x3f800000,)
    elif name == "finite-cancellation":
        cycle = (0x4b800000, 0x3f800000, 0xcb800000, 0x3f800000, 0xbf800000, 0x3e800000, 0xbe800000)
    elif name == "finite-rounding":
        cycle = (0x3f800001, 0x33800000, 0xbf800000, 0x33000000, 0x3eaaaaab, 0xbeaaaaaa, 0x00800000, 0x80000001, 0x00000001)
    elif name == "signed-zero":
        cycle = (0x80000000, 0, 0x80000000)
    elif name == "opposite-infinity":
        cycle = (0x7f800000, 0x3f800000, 0xff800000, 0xbf800000)
    elif name in ("qnan-split", "qnan-reverse"):
        a, b = (0x7fc6f56d, 0xffc000ef)
        if name == "qnan-reverse":
            a, b = b, a
        return [a if i < min(8, n // 2) else b for i in range(n)]
    elif name == "qnan-alternating":
        cycle = (0x7fc6f56d, 0xffc000ef, 0x3f800000, 0xbf800000)
    elif name == "snan-alternating":
        cycle = (0x7f800042, 0xff8000ef, 0x7fc6f56d, 0xffc000ef)
    elif name.startswith("foldslot:"):
        _, route, level, selected, aword, bword = name.split(":")
        level, selected = int(level), int(selected)
        a, b = int(aword, 16), int(bword, 16)
        boundary = 16 ** level
        result = []
        for index in range(n):
            if route == "inner":
                slot, step = (index // 8) % 4, index // 32
            elif route == "outer-full32":
                slot, step = (index % 32) // 8, index // 32
            elif route == "outer-tail8":
                row = index // 8
                slot, step = row % 4, row // 4
            else:
                assert route == "scalar"
                if index % 2:
                    result.append(0)
                    continue
                logical = index // 2
                slot, step = logical % 4, logical // 4
            result.append((a if step < boundary else b) if slot == selected else 0)
        return result
    else:
        raise ValueError(name)
    return [cycle[i % len(cycle)] for i in range(n)]

def contiguous(shape):
    stride, answer = 1, []
    for size in reversed(shape):
        answer.append(stride)
        stride *= size
    return tuple(reversed(answer))

def matrix():
    out = []
    def add(label, shape, strides, selected=PATTERNS, seed="contiguous", base_shape=None):
        count = 1 + sum((n - 1) * s for n, s in zip(shape, strides))
        for pattern in selected:
            out.append({"name": label + "-" + pattern, "shape": tuple(shape),
                        "strides": tuple(strides), "base_shape": tuple(base_shape or (count,)),
                        "seed_layout": seed, "pattern": pattern})
    for n in LENGTHS:
        add("vector" + str(n), (n,), (0,))
    for shape in ((7, 9), (8, 9), (9, 8), (17, 33), (33, 17), (32, 33), (33, 32), (1, 17), (17, 1)):
        add("two-zero-" + "x".join(map(str, shape)), shape, (0, 0))
    for k in LENGTHS:
        add("outer17x" + str(k), (17, k), (0, 1), EXTRA_PATTERNS)
    for n in LENGTHS:
        add("inner3x" + str(n), (3, n), (1, 0), EXTRA_PATTERNS)
    for n in (7, 8, 9, 17, 33):
        add("seed-gap-vector" + str(n), (n,), (0,), EXTRA_PATTERNS, seed="gap")
        add("seed-zero-vector" + str(n), (n,), (0,), EXTRA_PATTERNS, seed="zero")
    for shape in ((7, 9), (17, 3), (3, 17)):
        add("seed-transpose-" + "x".join(map(str, shape)), shape, (0, 0), EXTRA_PATTERNS, seed="transpose")
    for shape, strides in (((2, 3, 17), (0, 0, 0)), ((2, 17, 3), (3, 0, 1)),
                           ((2, 3, 4, 9), (0, 0, 0, 0)), ((2, 1, 3, 17), (3, 0, 1, 0)),
                           ((2, 9, 3, 7), (3, 0, 1, 0)), ((1, 2, 1, 17), (0, 1, 0, 0))):
        add("rank" + str(len(shape)) + "-" + "x".join(map(str, shape)), shape, strides, EXTRA_PATTERNS)
    for shape, strides in (((17,), (1,)), ((3, 7), (7, 1)), ((7, 3), (1, 7)), ((3, 3), (1, 1))):
        add("nonzero-control-" + "x".join(map(str, shape)), shape, strides, EXTRA_PATTERNS)
    for n in (63, 64, 65, 67, 68, 69, 127, 128, 129, 511, 512, 513, 543, 544, 545):
        add("cascade-inner" + str(n), (n,), (0,), EXTRA_PATTERNS)
    for n in (63, 64, 65, 67, 68, 69, 127, 128, 129):
        add("cascade-scalar" + str(n), (n,), (0,), EXTRA_PATTERNS, seed="gap")
    for n in (15, 16, 17, 31, 32, 33, 63, 64, 65, 255, 256, 257):
        add("cascade-outer" + str(n) + "x32", (n, 32), (0, 1), EXTRA_PATTERNS)
    for k in (8, 9, 31, 33):
        add("cascade-outer68x" + str(k), (68, k), (0, 1), EXTRA_PATTERNS)
    for route in ("inner", "outer-full32", "outer-tail8", "scalar"):
        for level in (1, 2, 3):
            steps = 16 ** level + 1
            for slot in range(4):
                for reverse in (False, True):
                    a, b = ("7fc6f56d", "ffc000ef") if not reverse else ("ffc000ef", "7fc6f56d")
                    pattern = f"foldslot:{route}:{level}:{slot}:{a}:{b}"
                    label = f"isolated-fold-{route}-level{level}-slot{slot}-reverse{int(reverse)}"
                    if route == "inner":
                        add(label, (32 * steps,), (0,), (pattern,))
                    elif route == "outer-full32":
                        add(label, (steps, 32), (0, 1), (pattern,))
                    elif route == "outer-tail8":
                        add(label, (4 * steps, 8), (0, 1), (pattern,))
                    else:
                        add(label, (4 * steps,), (0,), (pattern,), seed="gap")
    assert len(out) == 582 and len({c["name"] for c in out}) == len(out)
    return out

def qualify(args, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    runtime = args.repository / "tools/current_runtime"
    project = load(HERE / "project.py", "strided_view_gradient_project")
    watched = project.verify_inputs(args.repository)
    layout = load(runtime / "opt_in_round_strided/qualify.py", "strided_view_gradient_layout")
    mods = layout.dependencies(args.repository)
    common, prod, count, life, old = (mods[k] for k in ("common", "prod", "count", "life", "round"))
    build, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert sha(source) == build["source_sha256"]
    if getattr(args, "second_build", None):
        second, _ = common.admit_build(args.repository, args.second_build)
        assert second["source_sha256"] == build["source_sha256"] and second["native_sha256"] == build["native_sha256"]
        assert [(r["name"], r["object_sha256"]) for r in second["units"]] == [(r["name"], r["object_sha256"]) for r in build["units"]]
    for path in (Path(__file__), args.parent_source, args.install_report, runtime / "build.py",
                 runtime / "partition.py", runtime / "opt_in_round_strided/qualify.py",
                 args.repository / "tests/integer_tensor_review/wire/protocol.py",
                 args.repository / "tests/half_logical/native.py", args.repository / "tests/pytorch_oracle.py"):
        watched[path] = path.read_bytes()
    for relative, _ in layout.PINS.values():
        path = runtime / relative
        watched[path] = path.read_bytes()
    oracle = args.output / "oracle"
    oracle.mkdir()
    _, checks = prod.observe(args.repository, oracle, args.install_report, [])
    assert len(checks) == 11 and all(value is True for value in checks.values())
    import torch
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == "AVX2"
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "strided_view_gradient_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory
    session = wire.Session(args.build / "heptatorch", directory=args.output / "native")
    count.initialize(prod, wire, session, Memory, life)
    cases, rows, frames = matrix(), [], []
    expected_dir = args.output / "frames"
    expected_dir.mkdir()
    save(args.output / "matrix.json", cases)
    def capture(name, raw):
        path = expected_dir / (name + ".bin")
        path.write_bytes(raw)
        row = {"path": str(path.relative_to(args.output)), "bytes": len(raw), "sha256": sha(raw)}
        frames.append(row)
        return row
    def read(handle, n):
        row = session.run([(39, handle, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]
    try:
        for number, case in enumerate(cases):
            name = case["name"]
            shape, strides = case["shape"], case["strides"]
            total = math.prod(shape)
            base_shape = case["base_shape"]
            xcount = math.prod(base_shape)
            raw = struct.pack("<" + "I" * xcount, *([0x3f800000] * xcount))
            if case["seed_layout"] == "gap":
                seed_strides = tuple(2 * s for s in contiguous(shape))
                gcount = 2 * total
            elif case["seed_layout"] == "zero":
                seed_strides = (0,) * len(shape)
                gcount = 1
            elif case["seed_layout"] == "transpose":
                assert len(shape) == 2
                seed_strides = (1, shape[0])
                gcount = total
            else:
                seed_strides = contiguous(shape)
                gcount = total
            seed = struct.pack("<" + "I" * gcount, *words(case["pattern"], gcount))
            save(args.output / "current-case.json", {**case, "index": number, "seed_strides": seed_strides})
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(base_shape).requires_grad_()
            pv = torch.as_strided(px, shape, strides)
            pv.retain_grad()
            pg0 = torch.frombuffer(bytearray(seed), dtype=torch.float32)
            pg = torch.as_strided(pg0, shape, seed_strides)
            pv.backward(pg)
            x = prod.create(wire, session, 0, base_shape, raw, 1)
            v = session.run([old.view_packet(wire, x, shape, strides, 0)])[0]["value"]
            assert v and session.run([(93, v)])[0]["value"] == 1
            xm, vm = [prod.meta(wire, session, h) for h in (x, v)]
            g0 = prod.create(wire, session, 0, (gcount,), seed, 0)
            g = session.run([old.view_packet(wire, g0, shape, seed_strides, 0)])[0]["value"]
            assert g
            gm = prod.meta(wire, session, g)
            session.run([(41, g0)])
            assert session.run([(29, v, g)])[0]["value"] == 1
            retained = session.run([(91, v)])[0]["value"]
            assert retained and pv.grad is not None
            rm = prod.meta(wire, session, retained)
            rraw, _ = prod.physical(session, Memory, retained, rm)
            rlogical = read(retained, total)
            eraw = bytes(pv.grad.untyped_storage())
            elogical = bytes(pv.grad.contiguous().untyped_storage())
            captured = {suffix: capture(name + "-" + suffix, data) for suffix, data in (
                ("seed-storage", seed), ("native-retained-storage", rraw),
                ("torch-retained-storage", eraw), ("native-retained-logical", rlogical),
                ("torch-retained-logical", elogical))}
            assert tuple(rm["shape"][:rm["rank"]]) == tuple(pv.grad.shape)
            assert tuple(rm["strides"][:rm["rank"]]) == tuple(pv.grad.stride()), (name, "retained-strides", rm, pv.grad.stride())
            assert rraw == eraw and rlogical == elogical, (name, "retained-bits", rraw.hex(), eraw.hex())
            root = session.run([(11, x)])[0]
            expected = bytes(px.grad.untyped_storage())
            captured["native-root"] = capture(name + "-native-root", root["payload"])
            captured["torch-root"] = capture(name + "-torch-root", expected)
            assert root["value"] == xcount and root["payload"] == expected, (name, "root-gradient", root["payload"].hex(), expected.hex())
            assert prod.meta(wire, session, x) == xm and prod.meta(wire, session, v) == vm
            assert prod.physical(session, Memory, x, xm)[0] == raw
            assert prod.meta(wire, session, g) == gm
            assert read(g, total) == bytes(pg.contiguous().untyped_storage())
            session.run([(41, h) for h in (retained, g, v, x)])
            terminal = life.counts(session.owner(), Memory)
            assert terminal["valid_descriptors"] == 0 and all(terminal["live_objects"][i] == 0 for i in (0, 2, 3, 6))
            rows.append({**case, "seed_strides": seed_strides, "frames": captured,
                         "input_and_seed_unchanged": True, "retained_gradient_bitwise_equal": True,
                         "root_gradient_bitwise_equal": True, "terminal_counts": terminal})
            if (number + 1) % 9 == 0 or number == 0:
                print(json.dumps({"status": "RUNNING", "completed": number + 1, "total": len(cases), "last": name}), flush=True)
        terminal = old.finish(session, life, Memory)
    except BaseException:
        save(args.output / "partial-cases.json", rows)
        save(args.output / "partial-frame-index.json", frames)
        if session.poll() is None:
            session.finish()
        raise
    assert common.admit_build(args.repository, args.build)[0] == build
    assert all(p.read_bytes() == data for p, data in watched.items())
    save(args.output / "frames/index.json", frames)
    save(args.output / "cases.json", rows)
    report = {"schema": "heptatorch.strided-view-gradient-qualification.v1", "status": "PASS",
              "cases": len(rows), "backward_cases": len(rows), "retained_gradient_cases": len(rows),
              "expected_frames": len(frames), "matrix_sha256": sha((args.output / "matrix.json").read_bytes()),
              "cases_sha256": sha((args.output / "cases.json").read_bytes()),
              "frames_index_sha256": sha((args.output / "frames/index.json").read_bytes()),
              "source": admission, "source_sha256": build["source_sha256"], "native_sha256": build["native_sha256"],
              "oracle_checks": checks, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": "AVX2", "threads": 1}, "source_inputs": {str(p): sha(data) for p, data in watched.items()},
              "terminal_counts": terminal, "native_executed": True, "pytorch_executed": True,
              "all_inputs_unchanged": True, "new_leaky_relu_operator_used": False,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    return report

def run(args, source_admission=None):
    return qualify(args, source_admission)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repository", "parent-source", "build", "install-report", "output", "oracle-lock"):
        parser.add_argument("--" + key, type=lambda x: Path(x).absolute(), required=True)
    parser.add_argument("--second-build", type=lambda x: Path(x).absolute())
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        with args.oracle_lock.open("a+b") as held:
            print(json.dumps({"stage": "waiting_for_oracle_lock"}), flush=True)
            fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            result = qualify(args)
        print(json.dumps({k: result[k] for k in ("status", "cases", "native_sha256")}), flush=True)
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False})
        raise

if __name__ == "__main__":
    main()
