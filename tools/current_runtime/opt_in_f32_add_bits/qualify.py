#!/usr/bin/env python3
"""Execute native F32 add across exceptional operands, layouts, and broadcasts."""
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
SPECIAL = (0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000,
           0x3f800000, 0xbf800000, 0x3fc00000, 0xc0200000, 0x7f7fffff, 0xff7fffff,
           0x7f800000, 0xff800000, 0x7f812345, 0xff823456, 0x7fc54321, 0xffc65432)
STRIDED_PIN = "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196"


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


def dense(shape, name="dense"):
    step, strides = 1, []
    for extent in reversed(shape):
        strides.append(step)
        step *= max(1, extent)
    return {"name": name, "shape": shape, "strides": tuple(reversed(strides)),
            "offset": 0, "backing": (max(1, math.prod(shape)),)}


def repeating(layout, shift=0, constant=None):
    n = math.prod(layout["backing"])
    return words([constant if constant is not None else SPECIAL[(i + shift) % len(SPECIAL)] for i in range(n)])


def cases(strided):
    for left, right in product(SPECIAL, repeat=2):
        yield "scalar-cross", dense(()), words([left]), dense(()), words([right])
    pairs = list(product(SPECIAL, repeat=2))
    for shape in ((18, 18), (1, 1, 18, 18)):
        yield "batched-cross", dense(shape), words([x for x, _ in pairs]), dense(shape), words([y for _, y in pairs])
    for n in (0, 1, 2, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 257, 8192):
        for shift in (0, 7):
            layout = dense((n,))
            yield "vector-tail", layout, repeating(layout, shift), layout, repeating(layout, shift + 11)
    for layout in strided.layouts():
        if layout["name"] == "empty-high-offset":
            # The public111 F32 constructor rejects this before add is reached.
            continue
        contiguous = dense(layout["shape"])
        for strategy, left, right in (("view-left", layout, contiguous),
                                      ("view-right", contiguous, layout),
                                      ("both-view", layout, layout)):
            yield strategy, left, repeating(left, 1), right, repeating(right, 13)
    for left_shape, right_shape in (
        ((18, 18), (18,)), ((18, 1), (1, 18)), ((), (33,)),
        ((2, 1, 3), (1, 4, 1)), ((2, 3, 1, 5), (1, 1, 4, 1)),
        ((2, 0, 3), (1, 1, 3)), ((1, 0, 3), (2, 1, 3)),
    ):
        for swap in (False, True):
            left, right = dense(left_shape), dense(right_shape)
            if swap:
                left, right = right, left
            yield "broadcast", left, repeating(left, 3), right, repeating(right, 12)
    for lword, rword in product((0x7fc12345, 0xff812345, 0x3f800000),
                               (0xffc54321, 0x7f854321, 0xbf800000)):
        for left_shape, right_shape in (((), (33,)), ((33,), ()), ((18, 1), (1, 18))):
            left, right = dense(left_shape), dense(right_shape)
            yield "nan-broadcast-priority", left, repeating(left, constant=lword), right, repeating(right, constant=rword)


def qualify(a):
    runtime = a.repository / "tools/current_runtime"
    original_path = runtime / "opt_in_round_autograd/qualify.py"
    original = load(original_path, "add_original")
    watched = {str(runtime / name): digest for name, digest in original.PINS.items()}
    for name, digest in watched.items():
        assert sha(Path(name).read_bytes()) == digest
    common, prod, life, count, old, _ = [load(runtime / name, "add_dependency_" + str(i))
                                       for i, name in enumerate(original.PINS)]
    strided_path = runtime / "opt_in_round_strided/qualify.py"
    assert sha(strided_path.read_bytes()) == STRIDED_PIN
    strided = load(strided_path, "add_layout_recipes")
    for path in (Path(__file__), HERE / "project.py", original_path, strided_path,
                 a.install_report, a.parent_source):
        watched[str(path)] = sha(path.read_bytes())
    add = load(HERE / "project.py", "add_source")
    incoming = None
    if a.incoming_projector:
        incoming = load(a.incoming_projector, "add_incoming_source")
        watched[str(a.incoming_projector)] = sha(a.incoming_projector.read_bytes())
    parent = a.parent_source.read_bytes()
    native_build, native_inputs = common.admit_build(a.repository, a.build)
    parent_build, parent_inputs = common.admit_build(a.repository, a.parent_build)
    assert parent == (a.parent_build / "runtime.hepta").read_bytes()
    assert parent_build["source_sha256"] == add.PARENT

    def admit_source():
        candidate = (a.build / "runtime.hepta").read_bytes()
        if incoming is None:
            return add.verify(parent, candidate)
        intermediate = add.project(parent)
        return {"add": add.verify(parent, intermediate), "incoming": incoming.verify(intermediate, candidate)}

    source = admit_source()
    oracle = a.output / "oracle"
    oracle.mkdir()
    _, checks = prod.observe(a.repository, oracle, a.install_report, [])
    assert all(checks.values())
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "add_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    stream = (a.output / "torch-expected.frames.bin").open("wb")
    inputs = (a.output / "fixture-inputs.frames.bin").open("wb")

    def capture(file, raw):
        offset = file.tell()
        file.write(struct.pack("<Q", len(raw)) + raw)
        return {"offset": offset, "bytes": len(raw), "sha256": sha(raw)}

    def tensor(raw, layout):
        backing = torch.frombuffer(bytearray(raw), dtype=torch.float32)
        return torch.as_strided(backing, layout["shape"], layout["strides"], layout["offset"])

    def create(s, raw, layout):
        base = prod.create(w, s, 0, layout["backing"], raw)
        view = s.run([old.view_packet(w, base, layout["shape"], layout["strides"], layout["offset"])])[0]["value"]
        meta, root_meta = prod.meta(w, s, view), prod.meta(w, s, base)
        assert meta["storage_id"] == root_meta["storage_id"] and meta["version_id"] == root_meta["version_id"]
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(layout["shape"])
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(layout["strides"])
        assert meta["storage_offset"] == layout["offset"] * 4
        assert prod.physical(s, Memory, view, meta)[0] == raw
        return view, base, meta

    def compare(s, y, expected, before):
        meta = prod.meta(w, s, y)
        physical, node = prod.physical(s, Memory, y, meta)
        read = s.run([(39, y, 0, expected.numel())])[0]
        logical = bytes(expected.contiguous().untyped_storage())
        storage = bytes(expected.untyped_storage())
        assert read["value"] == expected.numel()
        assert read["payload"] == logical, ("logical words", read["payload"][:128].hex(), logical[:128].hex())
        assert physical == storage, ("physical words", physical[:128].hex(), storage[:128].hex())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), ("output stride", meta, tuple(expected.stride()))
        assert meta["storage_bytes"] == expected.numel() * 4
        assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
        assert all(meta["storage_id"] != item["storage_id"] and meta["version_id"] != item["version_id"] for item in before)
        assert node[72] == 0 and [node[index // 8] for index in count.NO_EDGES] == [0] * len(count.NO_EDGES)
        return {"logical": capture(stream, logical), "physical": capture(stream, storage),
                "shape": list(expected.shape), "strides": list(expected.stride()), "metadata": meta}

    candidate = w.Session(a.build / "heptatorch", directory=a.output / "native")
    count.initialize(prod, w, candidate, Memory, life)
    rows = []
    for index, (kind, left_layout, left_raw, right_layout, right_raw) in enumerate(cases(strided)):
        context = {"case": index, "kind": kind, "left_layout": left_layout, "right_layout": right_layout,
                   "left": capture(inputs, left_raw), "right": capture(inputs, right_raw)}
        save(a.output / "current-case.json", context)
        left, left_base, lm = create(candidate, left_raw, left_layout)
        right, right_base, rm = create(candidate, right_raw, right_layout)
        expected = torch.add(tensor(left_raw, left_layout), tensor(right_raw, right_layout))
        y = candidate.run([(2, 1, left, right)])[0]["value"]
        try:
            observed = compare(candidate, y, expected, (lm, rm))
        except AssertionError:
            save(a.output / "failure-context.json", {**context,
                 "actual_read": candidate.run([(39, y, 0, expected.numel())])[0]["payload"].hex(),
                 "torch_logical": bytes(expected.contiguous().untyped_storage()).hex(),
                 "torch_physical": bytes(expected.untyped_storage()).hex()})
            raise
        for handle, meta, raw in ((left, lm, left_raw), (right, rm, right_raw)):
            assert prod.meta(w, candidate, handle) == meta
            assert prod.physical(candidate, Memory, handle, meta)[0] == raw
        candidate.run([(41, left), (41, left_base), (41, right), (41, right_base)])
        assert candidate.run([(39, y, 0, expected.numel())])[0]["payload"] == bytes(expected.contiguous().untyped_storage())
        candidate.run([(41, y)])
        rows.append({**context, **observed, "elements": expected.numel(), "inputs_unchanged": True,
                     "output_read_after_inputs_released": True})
    terminal = old.finish(candidate, life, Memory)
    save(a.output / "cases.json", {"rows": rows, "terminal": terminal})

    controls = {}
    for label, build in (("parent", a.parent_build), ("candidate", a.build)):
        s = w.Session(build / "heptatorch", directory=a.output / (label + "-counterexample"))
        count.initialize(prod, w, s, Memory, life)
        layout, raw = dense(()), words([0x7fc54321])
        left, lb, lm = create(s, raw, layout)
        right, rb, rm = create(s, raw, layout)
        y = s.run([(2, 1, left, right)])[0]["value"]
        actual = s.run([(39, y, 0, 1)])[0]["payload"]
        expected = bytes(torch.add(tensor(raw, layout), tensor(raw, layout)).untyped_storage())
        assert actual == words([0x7fc00000 if label == "parent" else 0x7fc54321])
        controls[label] = {"native_word": actual.hex(), "torch_word": expected.hex(),
                           "matches_torch": actual == expected,
                           "owner": life.save_owner(a.output / "owners", s.owner())}
        s.run([(41, y), (41, left), (41, lb), (41, right), (41, rb)])
        controls[label]["terminal"] = old.finish(s, life, Memory)
    save(a.output / "counterexample.json", controls)
    stream.close()
    inputs.close()
    assert admit_source() == source
    assert common.admit_build(a.repository, a.build)[0] == native_build
    assert common.admit_build(a.repository, a.parent_build)[0] == parent_build
    assert all(path.read_bytes() == raw for path, raw in {**native_inputs, **parent_inputs}.items())
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    receipts = []
    for name, expected_native in (("native", native_build["native_sha256"]),
                                  ("parent-counterexample", parent_build["native_sha256"]),
                                  ("candidate-counterexample", native_build["native_sha256"])):
        path = a.output / name / "transport.json"
        receipt = json.loads(path.read_bytes())
        assert receipt["exit_code"] == 0 and receipt["executable_sha256"] == expected_native
        assert receipt["responses_before_stdin_eof"]
        receipts.append({"name": name, "frames": receipt["frames"], "sha256": sha(path.read_bytes())})
    return {"schema": "heptatorch.f32-add-bits-qualification.v1", "status": "SCOPED_PASS",
            "source": source, "source_sha256": native_build["source_sha256"],
            "native_sha256": native_build["native_sha256"], "native_executed": True,
            "pytorch_executed": True, "oracle_checks": checks, "cases": len(rows),
            "elements": sum(row["elements"] for row in rows),
            "case_kinds": {kind: sum(row["kind"] == kind for row in rows) for kind in sorted({row["kind"] for row in rows})},
            "actual_parent_counterexample_preserved": True, "terminal": terminal,
            "transports": receipts, "frames": sum(item["frames"] for item in receipts),
            "expected_stream_sha256": sha((a.output / "torch-expected.frames.bin").read_bytes()),
            "input_stream_sha256": sha((a.output / "fixture-inputs.frames.bin").read_bytes()),
            "input_pins": watched, "canonical_credit": False, "full_add_declaration_complete": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    p.add_argument("--incoming-projector", type=lambda value: Path(value).absolute())
    a = p.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "executed-qualify.py").write_bytes(Path(__file__).read_bytes())
    try:
        report = qualify(a)
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "elements", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
