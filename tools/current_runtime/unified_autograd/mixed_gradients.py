#!/usr/bin/env python3
"""Compare all five unary reverse graphs in one exact composed HIA image."""
import argparse
import hashlib
import importlib.util
from itertools import product
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
OPS = {19: "trunc", 20: "floor", 21: "ceil", 26: "abs", 27: "round"}
GRAPH = {19: 53, 20: 53, 21: 53, 26: 54, 27: 52}
PARENT854 = "87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def words(values):
    return struct.pack("<" + "I" * len(values), *values)


def fixtures():
    special = [0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000,
               0x3f800000, 0xbf800000, 0x7f7fffff, 0xff7fffff,
               0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
               0x7fa12345, 0xffa12345, 0x7fc54321, 0xffc54321]
    pairs = list(product(special, repeat=2))
    scalars = [(0x80000000, 0x3f800000), (0xbf800000, 0x80000000),
               (0x7fc54321, 0x7f800000), (0x7f800000, 0xffc12345),
               (0xff800001, 0x7f812345), (0xc0200000, 0xbf800000),
               (0x3f000000, 0xff800000), (1, 0x80000001)]
    result = [((), words([x]), words([g])) for x, g in scalars]
    result += [((0,), b"", b""), ((2, 0, 3), b"", b"")]
    for shape in ((18, 18), (1, 1, 18, 18)):
        result.append((shape, words([x for x, _ in pairs]), words([g for _, g in pairs])))
    for n in (7, 8, 9, 31, 32, 33):
        selected = [pairs[(i * 127 + n) % len(pairs)] for i in range(n)]
        result.append(((n,), words([x for x, _ in selected]), words([g for _, g in selected])))
    result.append(((2, 3), words([0xbfc00000, 0x80000000, 0, 0x3f000000, 0x3fc00000, 0x7fc54321]),
                   words([0x3f800000, 0xbf800000, 0x80000000, 0x7f800000, 0xff800000, 0xff812345])))
    return result


def run(a):
    runtime = a.repository / "tools/current_runtime"
    original = load(runtime / "opt_in_round_autograd/qualify.py", "mixed_original_dependencies")
    watched = {str(runtime / name): digest for name, digest in original.PINS.items()}
    for name, digest in watched.items():
        if sha(Path(name).read_bytes()) != digest:
            raise ValueError("verification dependency changed: " + name)
    common, prod, life, count, old, _ = [load(runtime / name, "mixed_dep_" + str(i))
                                       for i, name in enumerate(original.PINS)]
    expanded_path = runtime / "unified_autograd/expanded.py"
    expanded_digest = sha(expanded_path.read_bytes())
    expanded = load(expanded_path, "mixed_expanded_source")
    watched[str(expanded_path)] = expanded_digest
    for name, digest in expanded.PINS.items():
        assert sha((runtime / name).read_bytes()) == digest
        watched[str(runtime / name)] = digest
    for path in (Path(__file__), runtime / "opt_in_round_autograd/qualify.py", a.parent_source, a.install_report):
        watched[str(path)] = sha(path.read_bytes())
    parent = a.parent_source.read_bytes()
    assert sha(parent) == PARENT854
    built, bound = common.admit_build(a.repository, a.build)
    add_projector = None
    if a.f32_add_projector:
        watched[str(a.f32_add_projector)] = sha(a.f32_add_projector.read_bytes())
        add_projector = load(a.f32_add_projector, "mixed_add_bits_source")
    incoming_projector = None
    if a.f32_incoming_projector:
        assert add_projector is not None
        watched[str(a.f32_incoming_projector)] = sha(a.f32_incoming_projector.read_bytes())
        incoming_projector = load(a.f32_incoming_projector, "mixed_incoming_bits_source")

    def admit_source():
        candidate = (a.build / "runtime.hepta").read_bytes()
        if add_projector is None:
            return expanded.verify(parent, candidate)
        expanded_source, _, _ = expanded.expand(parent)
        if incoming_projector is None:
            return {"expanded": expanded.verify(parent, expanded_source),
                    "f32_add_bits": add_projector.verify(expanded_source, candidate)}
        added = add_projector.project(expanded_source)
        return {"expanded": expanded.verify(parent, expanded_source),
                "f32_add_bits": add_projector.verify(expanded_source, added),
                "f32_incoming_bits": incoming_projector.verify(added, candidate)}

    source = admit_source()
    oracle = a.output / "oracle"
    oracle.mkdir()
    _, checks = prod.observe(a.repository, oracle, a.install_report, [])
    assert all(checks.values())
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "mixed_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    outputs = (a.output / "torch-expected.frames.bin").open("wb")
    current = {}

    def capture(raw):
        offset = outputs.tell()
        outputs.write(struct.pack("<Q", len(raw)) + raw)
        return {"offset": offset, "bytes": len(raw), "sha256": sha(raw)}

    def create(s, raw, shape, grad=False):
        return prod.create(w, s, 0, shape, raw, int(grad))

    def eager(raw, shape, grad=False):
        return old.tensor(torch, 0, shape, raw).requires_grad_(grad)

    def unary(s, op, x, px):
        before = prod.meta(w, s, x)
        y = s.run([(3, op, x)])[0]["value"]
        py = getattr(torch, OPS[op])(px)
        meta = prod.meta(w, s, y)
        raw, node = prod.physical(s, Memory, y, meta)
        assert raw == bytes(py.untyped_storage())
        assert meta["requires_grad"] == 1 and node[5] == GRAPH[op]
        assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
        if op == 26:
            assert any(node[i] for i in (35, 36, 37))
        else:
            assert all(node[i] == 0 for i in (35, 36, 37))
        return y, py

    def compare_gradient(s, x, expected, forbidden=()):
        assert expected is not None and s.run([(59, x)])[0]["value"] == 1
        public = s.run([(91, x)])[0]["value"]
        assert public
        meta = prod.meta(w, s, public)
        physical, _ = prod.physical(s, Memory, public, meta)
        actual = s.run([(39, public, 0, expected.numel())])[0]
        raw = bytes(expected.untyped_storage())
        if actual["value"] != expected.numel() or actual["payload"] != physical or physical != raw:
            save(a.output / "failure-context.json", {**current, "stage": "gradient",
                 "native_sha256": built["native_sha256"], "actual_hex": actual["payload"].hex(),
                 "physical_hex": physical.hex(), "expected_hex": raw.hex(),
                 "gradient_metadata": meta, "gradient_token": public})
            raise AssertionError(("mixed gradient mismatch", actual["payload"][:128].hex(), raw[:128].hex()))
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride())
        assert all(meta["storage_id"] != old_meta["storage_id"] for old_meta in forbidden)
        s.run([(41, public)])
        return capture(raw)

    s = w.Session(a.build / "heptatorch", directory=a.output / "mixed-native")
    count.initialize(prod, w, s, Memory, life)
    rows = []
    corpus = fixtures()
    (a.output / "fixture-inputs").mkdir()
    for index, (shape, raw, seed) in enumerate(corpus):
        (a.output / "fixture-inputs" / f"{index:02d}.input.bin").write_bytes(raw)
        (a.output / "fixture-inputs" / f"{index:02d}.seed.bin").write_bytes(seed)
    for left, right in product(OPS, repeat=2):
        for mode in ("chain", "fanout"):
            for index, (shape, raw, seed) in enumerate(corpus):
                current = {"left": OPS[left], "right": OPS[right], "mode": mode,
                           "fixture": index, "shape": shape, "input_hex": raw.hex(), "seed_hex": seed.hex()}
                save(a.output / "current-case.json", current)
                x = create(s, raw, shape, True)
                px = eager(raw, shape, True)
                before = prod.meta(w, s, x)
                first, pfirst = unary(s, left, x, px)
                if mode == "chain":
                    y, py = unary(s, right, first, pfirst)
                    held = [first]
                else:
                    second, psecond = unary(s, right, x, px)
                    y = s.run([(2, 1, first, second)])[0]["value"]
                    py = pfirst + psecond
                    held = [first, second]
                target = s.run([(39, y, 0, py.numel())])[0]
                forward_raw = bytes(py.untyped_storage())
                forward_record = capture(forward_raw)
                if target["value"] != py.numel() or target["payload"] != forward_raw:
                    save(a.output / "failure-context.json", {**current,
                        "actual_hex": target["payload"].hex(), "expected_hex": forward_raw.hex(),
                        "stage": "forward", "native_sha256": built["native_sha256"]})
                    raise AssertionError(("mixed forward mismatch", OPS[left], OPS[right], mode, index))
                saved_owner = life.save_owner(a.output / "owners", s.owner())
                s.run([(41, h) for h in held])
                g = create(s, seed, shape)
                seed_meta = prod.meta(w, s, g)
                py.backward(eager(seed, shape))
                assert s.run([(29, y, g)])[0]["value"] == 1
                gradient = compare_gradient(s, x, px.grad, (before, seed_meta))
                assert prod.meta(w, s, x) == before
                assert prod.physical(s, Memory, x, before)[0] == raw
                s.run([(41, g), (41, y), (41, x)])
                rows.append({"left": OPS[left], "right": OPS[right], "mode": mode,
                             "fixture": index, "shape": shape, "elements": math.prod(shape),
                             "forward": forward_record, "gradient": gradient,
                             "owner_before_intermediate_release": saved_owner,
                             "intermediates_released_before_backward": True})
    terminal = old.finish(s, life, Memory)
    save(a.output / "mixed-cases.json", {"rows": rows, "terminal_counts": terminal})

    s = w.Session(a.build / "heptatorch", directory=a.output / "retained-native")
    count.initialize(prod, w, s, Memory, life)
    retained = []
    for left, right in product(OPS, repeat=2):
        for shape in ((6,), (0,)):
            n = math.prod(shape)
            raw = words([0xc0200000, 0x80000000, 0, 0x3f000000, 0x7fc54321, 0xff800000]) if n else b""
            seed = words([0xbf800000, 0x80000000, 0x7f800000, 0xff800000, 0xff812345, 0x3f800000]) if n else b""
            x = create(s, raw, shape, True)
            px = eager(raw, shape, True)
            first, pfirst = unary(s, left, x, px)
            y, py = unary(s, right, first, pfirst)
            assert s.run([(93, first)])[0]["value"] == 1
            pfirst.retain_grad()
            rounds = []
            for iteration in range(3):
                current = {"left": OPS[left], "right": OPS[right], "mode": "retained-chain",
                           "shape": shape, "round": iteration, "input_hex": raw.hex(), "seed_hex": seed.hex()}
                save(a.output / "current-case.json", current)
                if iteration == 2:
                    s.run([(92, first, 0), (92, x, 0)])
                    pfirst.grad = px.grad = None
                g = create(s, seed, shape)
                keep = iteration < 2
                py.backward(eager(seed, shape), retain_graph=keep)
                assert s.run([(58, y, g, int(keep))])[0]["value"] == 0
                got_leaf = compare_gradient(s, x, px.grad)
                got_intermediate = compare_gradient(s, first, pfirst.grad)
                s.run([(41, g)])
                rounds.append({"retained_graph": keep, "leaf_gradient": got_leaf,
                               "retained_intermediate_gradient": got_intermediate,
                               "gradients_cleared_before_backward": iteration == 2})
            s.run([(41, y), (41, first), (41, x)])
            retained.append({"left": OPS[left], "right": OPS[right], "shape": shape, "rounds": rounds})
    retained_terminal = old.finish(s, life, Memory)
    outputs.close()
    save(a.output / "retained-cases.json", {"rows": retained, "terminal_counts": retained_terminal})
    assert admit_source() == source
    assert common.admit_build(a.repository, a.build)[0] == built
    assert all(path.read_bytes() == raw for path, raw in bound.items())
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    transports = []
    for name in ("mixed-native", "retained-native"):
        path = a.output / name / "transport.json"
        report = json.loads(path.read_bytes())
        assert report["exit_code"] == 0 and report["executable_sha256"] == built["native_sha256"]
        assert report["responses_before_stdin_eof"]
        transports.append({"name": name, "frames": report["frames"], "receipt_sha256": sha(path.read_bytes())})
    return {"schema": "heptatorch.unified-unary-mixed-gradients.v1", "status": "SCOPED_PASS",
            "source": source, "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
            "native_executed": True, "pytorch_executed": True, "oracle_checks": checks,
            "ordered_operation_pairs": len(OPS) ** 2, "fixtures_per_pair_and_mode": len(corpus),
            "mixed_cases": len(rows), "chain_cases": sum(row["mode"] == "chain" for row in rows),
            "fanout_cases": sum(row["mode"] == "fanout" for row in rows),
            "retained_cases": len(retained), "retained_backward_rounds": 3 * len(retained),
            "mixed_elements": sum(row["elements"] for row in rows),
            "torch_expected_stream_sha256": sha((a.output / "torch-expected.frames.bin").read_bytes()),
            "torch_expected_stream_bytes": (a.output / "torch-expected.frames.bin").stat().st_size,
            "terminal_counts": {"mixed": terminal, "retained": retained_terminal},
            "transports": transports, "frames": sum(row["frames"] for row in transports),
            "input_pins": watched, "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    p.add_argument("--f32-add-projector", type=lambda value: Path(value).absolute())
    p.add_argument("--f32-incoming-projector", type=lambda value: Path(value).absolute())
    a = p.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "executed-mixed_gradients.py").write_bytes(Path(__file__).read_bytes())
    try:
        report = run(a)
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "mixed_cases", "retained_cases",
                         "retained_backward_rounds", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
