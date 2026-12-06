#!/usr/bin/env python3
"""Execute every supported axis/keepdim combination against locked PyTorch."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import struct
import sys


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cases():
    rng = random.Random(13020261204)
    shapes = [(), (0,), (1,), (7,), (2, 3), (0, 3), (3, 0), (2, 0, 3),
              (2, 3, 0), (0, 2, 3), (2, 3, 4), (2, 3, 4, 5), (2, 0, 3, 4),
              (2, 3, 0, 4), (2, 3, 4, 0), (0, 2, 3, 4), (1, 2, 1, 3),
              (2, 1, 3, 1), (4, 3, 2, 1), (3, 257)]
    integer_words = [-(1 << 63), (1 << 63) - 1, -1, 0, 1, 2, -3,
                     1 << 32, -(1 << 32), 2147483647, -2147483648]
    for dtype, shape in itertools.product((1, 2), shapes):
        count = math.prod(shape)
        if dtype == 1:
            values = tuple(int(i % 11 != 3) for i in range(count))
        else:
            values = tuple(integer_words[i] if i < len(integer_words)
                           else rng.getrandbits(64) - (1 << 63) for i in range(count))
        yield dtype, "dense", shape, values, None
    for dtype in (1, 2):
        yield dtype, "empty-axis-identity", (3, 0, 5), (), None
        # With width two, these distinguish multiplication from accidental sum
        # and force exact modular arithmetic beyond both signed limits.
        values = (1, 1, 0, 1) if dtype == 1 else (-(1 << 63), -1, (1 << 63) - 1, 3)
        yield dtype, "overflow-and-identity", (2, 2), values, None
        views = [
            ("transpose", (3, 4), (4, 3), (1, 4), 0),
            ("positive-offset", (3, 4), (3, 2), (4, 1), 1),
            ("overlap", (8,), (3, 3), (1, 1), 2),
            ("zero-stride", (2,), (3, 2, 4), (0, 1, 0), 0),
            ("offset-scalar", (5,), (), (), 4),
            ("empty-strided", (10,), (0, 3), (20, 2), 3),
            ("permuted-rank4", (2, 3, 4, 5), (5, 3, 2, 4), (1, 20, 60, 5), 0),
            ("singleton-permutation", (2, 3, 4), (1, 4, 2, 3), (97, 1, 12, 4), 0),
        ]
        for label, backing, shape, stride, offset in views:
            count = math.prod(backing)
            values = tuple(int(i % 5 != 2) for i in range(count)) if dtype == 1 else tuple(2 * i - 9 for i in range(count))
            yield dtype, label, backing, values, (shape, stride, offset)


def check_output(w, prod, decoder, session, token, expected, independent):
    shape, stride = tuple(expected.shape), tuple(expected.stride())
    wanted = bytes(expected.untyped_storage())
    meta = prod.meta(w, session, token)
    assert meta["rank"] == len(shape) and tuple(meta["shape"][:len(shape)]) == shape
    assert tuple(meta["strides"][:len(shape)]) == stride
    assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted)
    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
    assert meta["storage_id"] not in {m["storage_id"] for m in independent}
    assert meta["version_id"] not in {m["version_id"] for m in independent}
    words = session.run([(98, token, 0, expected.numel())])[0]
    physical, node = prod.physical(session, decoder, token, meta)
    assert words["value"] == expected.numel() and words["payload"] == physical == wanted
    assert node[72] == 2 and node[51] == node[5] == 0
    info = session.run([(96, token, 0)])[0]
    assert struct.unpack("<4Q", info["payload"])[:2] == (2, 8)
    return meta, wanted


def run_cases(a, prod, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "candidate")
    rows = []
    for dtype, label, root_shape, values, view in cases():
        root = torch.tensor(values, dtype={1: torch.bool, 2: torch.int64}[dtype]).reshape(root_shape).clone()
        x = torch.as_strided(root, *view) if view else root
        shape = tuple(x.shape)
        dimensions = list(range(-max(1, x.dim()), max(1, x.dim())))
        for dim, keep in itertools.product(dimensions, (False, True)):
            expected = torch.ops.aten.prod.dim_int(x, dim, keep)
            payload = prod.words(dtype, values)
            base = prod.create(w, session, dtype, root_shape, payload)
            token = prod.view_token(w, session, base, view)
            before = prod.meta(w, session, token)
            assert prod.physical(session, decoder, token, before)[0] == payload
            output = session.run([(130, token, dim, int(keep))])[0]["value"]
            assert output not in (base, token)
            result_meta, raw = check_output(w, prod, decoder, session, output, expected, [before])
            assert prod.meta(w, session, token) == before
            assert prod.physical(session, decoder, token, before)[0] == payload
            assert bytes(root.untyped_storage()) == payload
            if view:
                session.run([(41, token)])
            session.run([(41, base)])
            assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == raw
            assert prod.physical(session, decoder, output, result_meta)[0] == raw
            session.run([(41, output)])
            rows.append({"dtype": dtype, "case": label, "shape": shape,
                         "strides": tuple(x.stride()), "offset": x.storage_offset(),
                         "dim": dim, "keepdim": keep, "output_shape": tuple(expected.shape),
                         "output_stride": tuple(expected.stride()), "output_count": expected.numel(),
                         "input_sha256": hashlib.sha256(payload).hexdigest(),
                         "output_sha256": hashlib.sha256(raw).hexdigest()})
    session.finish()
    return rows


def controls(a, prod, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "controls")
    source = prod.create(w, session, 2, (2, 3), prod.words(2, (2, 3, 5, 7, 11, 13)))
    refused = 0
    for dim in (2, -3, -(1 << 63), (1 << 63) - 1):
        session.error([(130, source, dim, 0)], 7)
        refused += 1
    for keep in (2, (1 << 64) - 1):
        session.error([(130, source, -1, keep)], 7)
        refused += 1
    for offset in range(4, 8):
        packet = [130, source, 0, 0, 0, 0, 0, 0]
        packet[offset] = 1
        session.error([tuple(packet)], 7)
        refused += 1
    scalar = prod.create(w, session, 2, (), prod.words(2, (-7,)))
    for dim in (1, -2):
        session.error([(130, scalar, dim, 0)], 7)
        refused += 1
    session.run([(41, scalar)])
    for invalid in (0, 1, scalar):
        session.error([(130, invalid, 0, 0)], 1)
        refused += 1
    for requires in (0, 1):
        floating = session.run([w.tensor((2,), (1.25, 2.5), requires)])[0]["value"]
        session.error([(130, floating, 0, 0)], 7)
        refused += 1
        session.run([(41, floating)])
    for dtype, width in ((4, 8), (5, 2), (6, 2)):
        bits = bytes(width * 2)
        floating = prod.create(w, session, dtype, (2,), bits)
        session.error([(130, floating, 0, 0)], 7)
        refused += 1
        session.run([(41, floating)])
    # A valid allocation followed by an invalid suffix must restore the entire
    # physical owner, including allocator and descriptor state.
    session.error([(130, source, 0, 1), (130, source, 2, 0)], 7)
    refused += 1
    root = torch.tensor([[2, 3, 5], [7, 11, 13]], dtype=torch.int64)
    first = torch.prod(root, 0, True)
    second = torch.prod(first, -1, False)
    mixed = session.run([(130, source, 0, 1), (130, w.reference(1), -1, 0),
                         (98, w.reference(2), 0, second.numel())])
    assert mixed[2]["payload"] == bytes(second.untyped_storage())
    input_meta = prod.meta(w, session, source)
    first_meta, first_raw = check_output(w, prod, decoder, session, mixed[0]["value"], first, [input_meta])
    second_meta, second_raw = check_output(w, prod, decoder, session, mixed[1]["value"], second, [input_meta, first_meta])
    session.run([(41, source), (41, mixed[0]["value"])])
    assert prod.physical(session, decoder, mixed[1]["value"], second_meta)[0] == second_raw
    session.run([(41, mixed[1]["value"])])
    session.finish()
    return {"state_preserving_refusals": refused, "same_frame_native_result_references": 2,
            "successful_prefix_invalid_suffix_rollback": True, "post_rollback_recovery": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    initial_sha = sha(a.candidate)
    a.output.mkdir(parents=True, exist_ok=False)
    path = a.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    prod = load(path, "axis_product_test_helpers")
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "axis_product_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    # The original locked provenance gate runs unchanged; no alternate wheel or
    # locally implemented numeric oracle can make this qualifier pass.
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, w, Memory, torch)
    guards = controls(a, prod, w, Memory, torch)
    assert sha(a.candidate) == initial_sha
    transport = json.loads((a.output / "candidate/transport.json").read_text())
    control_transport = json.loads((a.output / "controls/transport.json").read_text())
    for receipt in (transport, control_transport):
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        assert receipt["executable_sha256"] == initial_sha
    report = {"status": "SCOPED_PASS", "candidate_sha256": initial_sha,
              "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance,
              "canonical_credit": False, "cases": len(rows), "controls": guards,
              "source_case_families": len(list(cases())),
              "view_cases": sum(row["case"] not in ("dense", "empty-axis-identity", "overflow-and-identity") for row in rows),
              "empty_outputs": sum(row["output_count"] == 0 for row in rows),
              "physical_storage_compared": True, "fresh_storage_and_version": True,
              "input_unchanged": True, "outputs_survive_input_release": True,
              "frames": transport["frames"] + control_transport["frames"],
              "requests_sha256": sha(a.output / "candidate/requests.frames.bin"),
              "responses_sha256": sha(a.output / "candidate/responses.frames.bin"),
              "control_requests_sha256": sha(a.output / "controls/requests.frames.bin"),
              "control_responses_sha256": sha(a.output / "controls/responses.frames.bin"),
              "qualifier_sha256": sha(__file__), "helper_sha256": sha(path), "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
