#!/usr/bin/env python3
"""Compare native F64 unary words, ownership, rollback and OOM with locked Torch."""

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import random
import resource
import struct
import sys

HERE = Path(__file__).resolve().parent
OPERATIONS = {16: "square", 17: "reciprocal", 18: "sign"}
WORDS = (0, 1 << 63, 1, (1 << 63) | 1, (1 << 52) - 1,
         (1 << 52), (1 << 52) + 1, 0x0004000000000000,
         0x3FDFFFFFFFFFFFFF, 0x3FE0000000000000, 0x3FE0000000000001,
         0x3FEFFFFFFFFFFFFF, 0x3FF0000000000000, 0x3FF0000000000001,
         0x3FF8000000000000, 0x4004000000000000,
         0xBFF8000000000000, 0xC004000000000000,
         0x7FEFFFFFFFFFFFFF, 0xFFEFFFFFFFFFFFFF,
         0x7FF0000000000000, 0xFFF0000000000000,
         0x7FF0000000000123, 0xFFF0000000000123,
         0x7FF8000000001234, 0xFFF8000000005678, 0xFFFFFFFFFFFFFFFF)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def words(values):
    return struct.pack("<" + "Q" * len(values), *values)


def cases():
    for word in WORDS:
        yield "scalar-word", (), words((word,))
    shapes = [(0,), (0, 3), (2, 0, 3), (2, 0, 3, 4),
              *((n,) for n in (1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 257, 4096)),
              (2, 3), (2, 1, 17), (2, 3, 2, 7), (1, 1, 1, 4096)]
    rng = random.Random(6416171820261204)
    for shape in shapes:
        values = list(itertools.islice(itertools.cycle(WORDS), math.prod(shape)))
        for i in range(len(WORDS), len(values), 2):
            values[i] = rng.getrandbits(64)
        yield "dense-shape-and-tail", shape, words(values)
    # Every exponent class, both signs, and four mantissa boundaries are real
    # input words observed by Torch, including signaling and quiet NaNs.
    all_exponents = tuple(sign | (exponent << 52) | fraction
                          for exponent in range(2048)
                          for sign in (0, 1 << 63)
                          for fraction in (0, 1, (1 << 51) - 1, (1 << 52) - 1))
    yield "all-exponent-classes", (len(all_exponents),), words(all_exponents)
    # Concentrate around square underflow/overflow and reciprocal boundaries.
    for exponent in (1, 2, 510, 511, 512, 513, 1022, 1023, 1024, 1534, 1535, 1536, 2046):
        pivot = exponent << 52
        values = tuple(sign | (pivot + delta)
                       for sign in (0, 1 << 63) for delta in (-2, -1, 0, 1, 2, (1 << 51)))
        yield "boundary-neighbors", (2, 6), words(values)
    for count in (1023, 1024, 1025, 8192):
        yield "uniform-random-words", (count,), words(tuple(rng.getrandbits(64) for _ in range(count)))


def tensor(torch, shape, raw):
    result = (torch.frombuffer(bytearray(raw), dtype=torch.float64)
              if raw else torch.empty(0, dtype=torch.float64)).reshape(shape).clone()
    assert bytes(result.untyped_storage()) == raw
    return result


def check_output(prod, w, decoder, session, token, reference, independent=()):
    expected = bytes(reference.untyped_storage())
    meta = prod.meta(w, session, token)
    shape, strides = tuple(reference.shape), tuple(reference.stride())
    assert (meta["rank"], meta["numel"], meta["storage_bytes"]) == (len(shape), reference.numel(), len(expected))
    assert tuple(meta["shape"][:len(shape)]) == shape
    assert tuple(meta["strides"][:len(shape)]) == strides
    assert meta["storage_offset"] == reference.storage_offset() == 0
    assert meta["version"] == reference._version == meta["requires_grad"] == 0
    for old in independent:
        assert meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"]
    payload = session.run([(98, token, 0, reference.numel())])[0]
    physical, node = prod.physical(session, decoder, token, meta)
    assert payload["value"] == reference.numel() and payload["payload"] == physical == expected, (
        shape, payload["payload"][:128].hex(), expected[:128].hex())
    assert node[72] == 4 and all(node[i] == 0 for i in (4, 5, 6, 7, 45, 48, 49, 50, 51, 83))
    info = session.run([(96, token, 0)])[0]
    assert struct.unpack("<4Q", info["payload"])[:2] == (4, 8)
    return meta, expected


def positive(a, prod, w, decoder, torch):
    session = w.Session(a.build / "heptatorch", directory=a.output / "positive")
    rows = []
    for label, shape, raw in cases():
        reference = tensor(torch, shape, raw)
        x = prod.create(w, session, 4, shape, raw)
        old, _ = check_output(prod, w, decoder, session, x, reference)
        outputs = []
        for operation, name in OPERATIONS.items():
            expected = getattr(torch.ops.aten, name).default(reference)
            y = session.run([(3, operation, x)])[0]["value"]
            assert y != x
            observed, expected_raw = check_output(prod, w, decoder, session, y, expected,
                                                  [old] + [row[2] for row in outputs])
            outputs.append((y, expected, observed))
            rows.append({"label": label, "operation": operation, "name": name,
                         "shape": shape, "strides": tuple(expected.stride()),
                         "elements": reference.numel(), "input_sha256": sha(raw),
                         "output_sha256": sha(expected_raw)})
        assert prod.meta(w, session, x) == old
        assert prod.physical(session, decoder, x, old)[0] == raw
        session.run([(41, x)])
        for y, expected, observed in outputs:
            assert check_output(prod, w, decoder, session, y, expected)[0] == observed
            session.run([(41, y)])
    session.finish()
    return rows


def controls(a, prod, w, decoder, torch):
    session = w.Session(a.build / "heptatorch", directory=a.output / "controls")
    source = prod.create(w, session, 4, (2, 3), words((0x3FF0000000000000,) * 6))
    refusals = 0
    view_construction_refusals = 0
    unary_layout_refusals = 0
    for operation in OPERATIONS:
        for token in (0, 1):
            session.error([(3, operation, token)], 1)
            refusals += 1
    for shape, stride, offset in (((3, 2), (1, 3), 0), ((2,), (1,), 1),
                                  ((2, 2), (1, 1), 0), ((2, 3), (0, 1), 0)):
        config = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                             *stride, *([0] * (4 - len(shape))), offset)
        before = session.owner()
        status, records = w.parse(session.exchange(w.packet([(111, source, w.Payload(config), 80)])))
        if status:
            # The composed 813 parent keeps the canonical775 F64 constructor
            # boundary. Preserve that actual refusal; do not claim that its
            # unreachable view exercised a new unary-kernel layout guard.
            assert status == 7 and records == [] and session.owner() == before
            view_construction_refusals += 1
            refusals += 1
            continue
        assert len(records) == 1
        view = records[0]["value"]
        for operation in OPERATIONS:
            session.error([(3, operation, view)], 7)
            refusals += 1
            unary_layout_refusals += 1
        session.run([(41, view)])
    for operation in OPERATIONS:
        # The successful allocation in the first record must disappear when
        # the second record contains an invalid handle.
        session.error([(3, operation, source), (3, operation, 0)], 1)
        refusals += 1
    reference = tensor(torch, (2, 3), words((0x4004000000000000,) * 6))
    base = prod.create(w, session, 4, tuple(reference.shape), bytes(reference.untyped_storage()))
    chain = [reference.square(), reference.square().reciprocal(), reference.square().reciprocal().sign()]
    records = session.run([(3, 16, base), (3, 17, w.reference(1)), (3, 18, w.reference(2))])
    previous = [prod.meta(w, session, base)]
    for record, expected in zip(records, chain, strict=True):
        meta, _ = check_output(prod, w, decoder, session, record["value"], expected, previous)
        previous.append(meta)
    session.run([(41, base), (41, source)])
    for record, expected in zip(records, chain, strict=True):
        check_output(prod, w, decoder, session, record["value"], expected)
        session.run([(41, record["value"])])
    stale = records[-1]["value"]
    for operation in OPERATIONS:
        session.error([(3, operation, stale)], 1)
        refusals += 1
    # Existing F32 dispatch remains numerically unchanged in the same image.
    f32raw = struct.pack("<6I", 0, 0x80000000, 0x40040000, 0xC0400000, 0x7F800123, 0x7F800000)
    f32ref = torch.frombuffer(bytearray(f32raw), dtype=torch.float32).clone()
    f32 = session.run([(1, 1, 0, 6, 0, 0, 0, w.Payload(f32raw, 4))])[0]["value"]
    for operation, name in OPERATIONS.items():
        output = session.run([(3, operation, f32)])[0]["value"]
        expected = bytes(getattr(torch.ops.aten, name).default(f32ref).untyped_storage())
        assert session.run([(39, output, 0, 6)])[0]["payload"] == expected
        session.run([(41, output)])
    session.run([(41, f32)])
    session.finish()
    return {"state_preserving_refusals": refusals, "same_frame_native_result_references": 2,
            "successful_prefix_rollback_controls": 3, "same_image_F32_predecessor_cases": 3,
            "inherited_F64_view_constructor_refusals": view_construction_refusals,
            "unary_layout_guards_executed": unary_layout_refusals}


def exhaustion(a, prod, w, decoder, torch):
    rows = []
    for operation, name in OPERATIONS.items():
        directory = a.output / ("resource-" + name)
        session = w.Session(a.build / "heptatorch", directory=directory)
        raw = words((0x4004000000000000,) * 16384)
        reference = tensor(torch, (16384,), raw)
        expected = getattr(torch.ops.aten, name).default(reference)
        source = prod.create(w, session, 4, (16384,), raw)
        old = prod.meta(w, session, source)
        command = w.packet([(3, operation, source)])
        initial = session.owner()
        statm = Path(f"/proc/{session.pid}/statm").read_bytes()
        original_limits = Path(f"/proc/{session.pid}/limits").read_bytes()
        virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
        previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
        page = lambda size: (size + 4095) & ~4095
        limit = virtual + page(initial["length"] + 16) + page(5056 + 16) + 65536
        assert previous[1] == resource.RLIM_INFINITY or limit <= previous[1]
        (directory / "before.statm").write_bytes(statm)
        (directory / "before.limits").write_bytes(original_limits)
        live, refused = [], None
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, previous[1]))
        assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, previous[1])
        try:
            for attempt in range(32):
                before = session.owner()
                status, records = w.parse(session.exchange(command))
                if status:
                    assert status == 3 and records == []
                    assert session.owner() == before
                    refused = {"attempt": attempt + 1, "status": status,
                               "owner_sha256": sha(before["bytes"]), "full_owner_rollback": True}
                    break
                live.append(records[0]["value"])
            assert refused is not None, "actual native allocation must fail under the applied limit"
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid, resource.RLIMIT_AS, previous)
                assert resource.prlimit(session.pid, resource.RLIMIT_AS) == previous
        status, records = w.parse(session.exchange(command))
        assert status == 0 and len(records) == 1
        result = records[0]["value"]
        live.append(result)
        _, expected_raw = check_output(prod, w, decoder, session, result, expected, [old])
        assert prod.meta(w, session, source) == old
        assert prod.physical(session, decoder, source, old)[0] == raw
        for token in live:
            session.run([(41, token)])
        session.run([(41, source)])
        session.finish()
        rows.append({"operation": operation, "name": name, "refusal": refused,
                     "applied_soft_limit": limit, "old_limit": previous, "restored_limit": previous,
                     "request_sha256": sha(command), "original_statm_sha256": sha(statm),
                     "original_limits_sha256": sha(original_limits), "output_sha256": sha(expected_raw),
                     "identical_request_recovers_after_limit_restore": True, "input_unchanged": True})
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    a = p.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    image = a.build / "heptatorch"
    original_image = sha(image.read_bytes())
    projector = load(HERE / "project.py", "f64_unary_source_projector")
    source = (a.build / "runtime.hepta").read_bytes()
    assert source == projector.project(a.parent_source.read_bytes())
    build = json.loads((a.build / "build.json").read_text())
    assert build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["native_sha256"] == original_image
    assert build["source_sha256"] == sha(source) and build["all_inputs_unchanged"]
    assert not build["objects_reused"]
    assert len(build["processes"]) == len(build["units"]) + 1
    for process in build["processes"]:
        assert process["started"] and process["exit_code"] == 0
        assert process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"] == 0
    for unit in build["units"]:
        assert sha((a.build / (unit["name"] + ".o")).read_bytes()) == unit["object_sha256"]
        assert sha((a.build / (unit["name"] + ".hepta")).read_bytes()) == unit["source_sha256"]
    helper = a.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    prod = load(helper, "f64_unary_existing_helpers")
    wire = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "f64_unary_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = positive(a, prod, wire, Memory, torch)
    guards = controls(a, prod, wire, Memory, torch)
    resources = exhaustion(a, prod, wire, Memory, torch)
    assert sha(image.read_bytes()) == original_image
    assert (a.build / "runtime.hepta").read_bytes() == source
    transports = []
    for directory in ("positive", "controls", *("resource-" + name for name in OPERATIONS.values())):
        path = a.output / directory
        receipt = json.loads((path / "transport.json").read_text())
        assert receipt["executable_sha256"] == original_image
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        transports.append({"session": directory, "frames": receipt["frames"],
                           "receipt_sha256": sha((path / "transport.json").read_bytes()),
                           "requests_sha256": sha((path / "requests.frames.bin").read_bytes()),
                           "responses_sha256": sha((path / "responses.frames.bin").read_bytes())})
    report = {"schema": "heptatorch.f64-unary-qualification.v1", "status": "SCOPED_PASS",
              "source_sha256": sha(source), "native_sha256": original_image,
              "parent_source_sha256": sha(a.parent_source.read_bytes()),
              "build_receipt_sha256": sha((a.build / "build.json").read_bytes()),
              "kernel_sha256": sha((HERE / "unary.hepta").read_bytes()),
              "qualifier_sha256": sha(Path(__file__).read_bytes()), "helper_sha256": sha(helper.read_bytes()),
              "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance,
              "cpu_capability": torch.backends.cpu.get_cpu_capability(), "torch_threads": torch.get_num_threads(),
              "cases": len(rows), "per_operation_cases": {name: sum(row["name"] == name for row in rows) for name in OPERATIONS.values()},
              "physical_storage_compared": True, "fresh_storage_and_version": True,
              "input_unchanged": True, "outputs_survive_input_release": True,
              "controls": guards, "actual_resource_controls": resources,
              "canonical_credit": False, "full_dtype_or_autograd_contract_closed": False,
              "frames": sum(t["frames"] for t in transports), "transports": transports, "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
