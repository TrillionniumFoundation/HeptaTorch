#!/usr/bin/env python3
"""Check exact square incoming gradients from strided seed tensors."""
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
SESSIONS = []
EXPECTED_STREAMS = []
LAYOUTS = (
    ("transpose", (2, 3), (1, 2), 0),
    ("row-repeat", (2, 3), (0, 1), 1),
    ("gapped", (3,), (2,), 1),
    ("scalar-broadcast", (3,), (0,), 3),
    ("offset-scalar", (), (), 2),
    ("empty", (2, 0, 3), (0, 7, 1), 1),
    ("degenerate", (1, 3), (0, 2), 1),
    ("rank4-repeat", (2, 1, 3, 2), (0, 6, 2, 1), 1),
    ("vector-tail-17", (17,), (1,), 2),
    ("vector-tail-19-gap", (19,), (2,), 1),
    ("vector-tail-19-broadcast", (19,), (0,), 3),
    ("matrix-transpose-tail", (3, 19), (1, 3), 2),
    ("rank3-permute", (2, 3, 4), (4, 8, 1), 1),
    ("rank4-permute", (2, 2, 3, 5), (30, 15, 1, 3), 2),
)
SEEDS = (
    (0x80000000, 0x7f800001, 0xff800001, 0, 0x7f800000, 0xff800000, 0x7fc12345, 0xffc12345),
    (0xffc54321, 0x80000001, 1, 0x80000000, 0xff800000, 0x7f800000, 0xff812345, 0x7f812345),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def words(values):
    return struct.pack("<" + "I" * len(values), *values)


def run(a, source_admission=None):
    project = load(HERE / "project.py", "square_layout_project")
    runtime = a.repository / "tools/current_runtime"
    layout = load(runtime / "opt_in_round_strided/qualify.py", "square_seed_layout_helpers")
    deps = layout.dependencies(a.repository)
    common, prod, life, count, old = (deps[name] for name in ("common", "prod", "life", "count", "round"))
    built, inputs = common.admit_build(a.repository, a.build)
    admit_source = source_admission or project.verify
    source = admit_source(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
    watched = {str(runtime / path): pin for path, pin in layout.PINS.values()}
    for path in (Path(__file__), HERE / "qualify.py", HERE / "project.py", HERE / "source-contract.json",
                 HERE / "opt_in_square_f32.hepta", HERE / "opt_in_square_f32_backward.hepta",
                 HERE / "gradient_word.hepta", a.parent_source, a.install_report):
        watched[str(path)] = sha(path.read_bytes())
    for path in (HERE.parent / "native_gradient_layout").iterdir():
        if path.is_file() and path.suffix in (".py", ".json", ".hepta"):
            watched[str(path)] = sha(path.read_bytes())
    oracle = a.output / "oracle"
    oracle.mkdir()
    _, checks = prod.observe(a.repository, oracle, a.install_report, [])
    assert all(checks.values())
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "square_layout_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    s = w.Session(a.build / "heptatorch", directory=a.output / "native")
    SESSIONS.append(s)
    count.initialize(prod, w, s, Memory, life)
    expected_stream = (a.output / "torch-expected.frames.bin").open("wb")
    EXPECTED_STREAMS.append(expected_stream)

    def capture(raw):
        at = expected_stream.tell()
        expected_stream.write(struct.pack("<Q", len(raw)) + raw)
        expected_stream.flush()
        return {"offset": at, "bytes": len(raw), "sha256": sha(raw)}

    def gradient(token, expected, forbidden):
        assert expected is not None and s.run([(59, token)])[0]["value"] == 1
        public = s.run([(91, token)])[0]["value"]
        meta = prod.meta(w, s, public)
        physical, _ = prod.physical(s, Memory, public, meta)
        result = s.run([(39, public, 0, expected.numel())])[0]
        raw = bytes(expected.untyped_storage())
        assert result["value"] == expected.numel() and result["payload"] == physical == raw, (
            "strided seed gradient differs", result["payload"].hex(), raw.hex())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride())
        assert all(meta["storage_id"] != item["storage_id"] for item in forbidden)
        s.run([(41, public)])
        return capture(raw)

    input_words = (0xff800000, 0x80000000, 0, 0x3f000000, 0x7f800000, 0x7f800001, 0xffc54321, 0xbfc00000)
    rows = []
    for op, name in {16: "square"}.items():
        for label, shape, strides, offset in LAYOUTS:
            for pattern_number, pattern in enumerate(SEEDS):
                n = math.prod(shape)
                raw = words([input_words[i % len(input_words)] for i in range(n)])
                x = prod.create(w, s, 0, shape, raw, 1)
                px = old.tensor(torch, 0, shape, raw).requires_grad_()
                xm = prod.meta(w, s, x)
                y = s.run([(3, op, x)])[0]["value"]
                py = getattr(torch, name)(px)
                ym = prod.meta(w, s, y)
                physical, node = prod.physical(s, Memory, y, ym)
                assert physical == bytes(py.untyped_storage())
                assert node[5] == 51
                assert s.run([(93, y)])[0]["value"] == 1
                py.retain_grad()
                rounds = []
                for iteration in range(3):
                    if iteration == 2:
                        s.run([(92, x, 0), (92, y, 0)])
                        px.grad = py.grad = None
                    backing = max(len(pattern), offset + 1 + sum((d - 1) * st for d, st in zip(shape, strides) if d))
                    seed_raw = words([pattern[i % len(pattern)] for i in range(backing)])
                    base = prod.create(w, s, 0, (backing,), seed_raw)
                    pbase = old.tensor(torch, 0, (backing,), seed_raw)
                    padded_shape = tuple(shape) + (0,) * (4 - len(shape))
                    padded_strides = tuple(strides) + (0,) * (4 - len(strides))
                    config = struct.pack("<10Q", len(shape), *padded_shape, *padded_strides, offset)
                    g = s.run([(111, base, w.Payload(config), 80)])[0]["value"]
                    pg = torch.as_strided(pbase, shape, strides, offset)
                    gm = prod.meta(w, s, g)
                    assert tuple(gm["shape"][:gm["rank"]]) == shape
                    assert tuple(gm["strides"][:gm["rank"]]) == strides
                    assert gm["storage_offset"] == pg.storage_offset() * pg.element_size() == offset * 4
                    logical = s.run([(39, g, 0, n)])[0]
                    packed = bytes(pg.contiguous().clone().untyped_storage())
                    assert logical["value"] == n and logical["payload"] == packed
                    owner = life.save_owner(a.output / "owners", s.owner())
                    s.run([(41, base)])
                    s.error([(13, base)], 1)
                    save(a.output / "current-case.json", {"operation": name, "layout": label, "shape": shape,
                         "strides": strides, "offset": offset, "pattern": pattern_number, "round": iteration})
                    keep = iteration < 2
                    py.backward(pg, retain_graph=keep)
                    assert s.run([(58, y, g, int(keep))])[0]["value"] == 0
                    leaf = gradient(x, px.grad, (xm, ym, gm))
                    retained = gradient(y, py.grad, (xm, ym, gm))
                    assert prod.meta(w, s, x) == xm
                    assert prod.physical(s, Memory, x, xm)[0] == raw
                    s.run([(41, g)])
                    rounds.append({"leaf": leaf, "retained": retained, "retain_graph": keep,
                                   "owner_before_seed_parent_release": owner, "seed_parent_released": True,
                                   "gradients_cleared": iteration == 2, "logical_seed_sha256": sha(packed)})
                s.run([(41, y), (41, x)])
                rows.append({"operation": name, "layout": label, "shape": shape,
                             "strides": strides, "offset": offset, "pattern": pattern_number, "rounds": rounds})
    terminal = old.finish(s, life, Memory)
    expected_stream.close()
    assert len(rows) == len(LAYOUTS) * len(SEEDS)
    assert all(path.read_bytes() == raw for path, raw in inputs.items())
    assert admit_source(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes()) == source
    assert common.admit_build(a.repository, a.build)[0] == built
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    transport_path = a.output / "native/transport.json"
    transport = json.loads(transport_path.read_bytes())
    assert transport["exit_code"] == 0 and transport["executable_sha256"] == built["native_sha256"]
    assert transport["responses_before_stdin_eof"]
    return {"schema": "heptatorch.square-seed-layouts.v1", "status": "SCOPED_PASS",
            "native_executed": True, "pytorch_executed": True, "oracle_checks": checks,
            "source": source, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
            "cases": len(rows), "seeded_backward_rounds": 3 * len(rows), "rows": rows,
            "terminal_counts": terminal, "frames": transport["frames"],
            "transport_sha256": sha(transport_path.read_bytes()), "input_pins": watched,
            "torch_expected_stream_sha256": sha((a.output / "torch-expected.frames.bin").read_bytes()),
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "executed-seed_layouts.py").write_bytes(Path(__file__).read_bytes())
    try:
        report = run(a)
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "seeded_backward_rounds", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        for stream in EXPECTED_STREAMS:
            if not stream.closed:
                stream.close()
        for session in SESSIONS:
            if session.poll() is None:
                session.finish()
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
