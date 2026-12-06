#!/usr/bin/env python3
"""Run F64 square/reciprocal/sign over physical strided tensors and locked Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
OPERATIONS = {16: "square", 17: "reciprocal", 18: "sign"}
STRIDED_PIN = "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196"
UNARY_PIN = "749fc0323405a1207255228a7730de889588ce61a6f508e767bc594fce102d5e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError("native qualification helper changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def fixtures(strided):
    yield from strided.layouts()
    rng = random.Random(6416171820261205)
    for index in range(64):
        rank = index % 5
        shape = tuple(rng.randrange(1, 5) for _ in range(rank))
        strides = tuple(rng.randrange(0, 24) for _ in shape)
        offset = rng.randrange(0, 8)
        span = offset + 1 + sum((n - 1) * stride for n, stride in zip(shape, strides))
        yield {"name": "seeded-arbitrary-geometry", "index": index, "backing": (span + 4,),
               "shape": shape, "strides": strides, "offset": offset}


def input_tensor(torch, unary, layout, index):
    count = math.prod(layout["backing"])
    rng = random.Random(64161718 + index)
    words = [unary.WORDS[i % len(unary.WORDS)] if i % 3 else rng.getrandbits(64) for i in range(count)]
    raw = struct.pack("<" + "Q" * count, *words)
    base = torch.frombuffer(bytearray(raw), dtype=torch.float64).reshape(layout["backing"])
    return torch.as_strided(base, layout["shape"], layout["strides"], layout["offset"]), raw


def layouts(a, strided, unary, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    candidate = w.Session(a.build / "heptatorch", directory=a.output / "strided")
    parent = w.Session(a.parent_build / "heptatorch", directory=a.output / "parent-strided")
    baseline = m["count"].initialize(prod, w, candidate, decoder, life)
    parent_baseline = m["count"].initialize(prod, w, parent, decoder, life)
    (a.output / "oracle-words").mkdir()
    rows = []
    for index, layout in enumerate(fixtures(strided)):
        save(a.output / "current-fixture.json", {"index": index, "layout": layout})
        x, raw = input_tensor(torch, unary, layout, index)
        token, handles = strided.create_input(m, w, candidate, 4, layout, 4, raw, False)
        old, old_handles = strided.create_input(m, w, parent, 4, layout, 4, raw, False)
        metadata = [prod.meta(w, candidate, handle) for handle in handles]
        snapshots = [prod.physical(candidate, decoder, handle, meta) for handle, meta in zip(handles, metadata)]
        assert tuple(metadata[0]["shape"][:metadata[0]["rank"]]) == tuple(x.shape)
        assert tuple(metadata[0]["strides"][:metadata[0]["rank"]]) == tuple(x.stride())
        assert all(snapshot[0] == raw for snapshot in snapshots)
        outputs = []
        for operation, name in OPERATIONS.items():
            expected = getattr(torch.ops.aten, name).default(x)
            before = life.counts(candidate.owner(), decoder)
            output = candidate.run([(3, operation, token)])[0]["value"]
            previous.delta(before, life.counts(candidate.owner(), decoder), 4, 1)
            output_meta, storage, logical = strided.check_output(m, w, decoder, candidate, output, expected, 4,
                                                                metadata + [item[1] for item in outputs])
            outputs.append((output, output_meta, storage, logical, expected.numel()))
            (a.output / "oracle-words" / f"{index:03d}-{name}.physical.bin").write_bytes(storage)
            (a.output / "oracle-words" / f"{index:03d}-{name}.logical.bin").write_bytes(logical)
            old_before = parent.owner()
            status, records = w.parse(parent.exchange(w.packet([(3, operation, old)])))
            admitted = x.is_contiguous() and x.storage_offset() == 0
            if admitted:
                assert status == 0 and len(records) == 1, (layout, operation, status)
                # The predecessor's contiguous output is independently checked.
                strided.check_output(m, w, decoder, parent, records[0]["value"], expected, 4, [prod.meta(w, parent, old)])
                parent.run([(41, records[0]["value"])])
            else:
                assert status == 7 and records == [] and parent.owner() == old_before, (layout, operation, status)
            rows.append({"operation": operation, "name": name, "recipe": layout,
                         "input_sha256": sha(raw), "physical_output_sha256": sha(storage),
                         "logical_output_sha256": sha(logical), "elements": expected.numel(),
                         "output_strides": list(expected.stride()), "parent_status": status,
                         "newly_admitted_layout": not admitted, "input_unchanged": True,
                         "fresh_storage_and_version": True, "output_survives_input_release": True})
        assert bytes(x.untyped_storage()) == raw
        for handle, meta, snapshot in zip(handles, metadata, snapshots):
            assert prod.meta(w, candidate, handle) == meta
            assert prod.physical(candidate, decoder, handle, meta) == snapshot
        candidate.run([(41, handle) for handle in handles])
        for token, meta, storage, logical, count in outputs:
            assert prod.physical(candidate, decoder, token, meta)[0] == storage
            assert candidate.run([(98, token, 0, count)])[0]["payload"] == logical
            candidate.run([(41, token)])
        parent.run([(41, handle) for handle in old_handles])
        previous.delta(baseline, life.counts(candidate.owner(), decoder), 4, 0)
        previous.delta(parent_baseline, life.counts(parent.owner(), decoder), 4, 0)
    return rows, previous.finish(candidate, life, decoder), previous.finish(parent, life, decoder)


def controls(a, strided, unary, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    session = w.Session(a.build / "heptatorch", directory=a.output / "controls")
    baseline = m["count"].initialize(prod, w, session, decoder, life)
    rows = []
    for operation in OPERATIONS:
        for token in (0, 1):
            session.error([(3, operation, token)], 1)
            rows.append({"operation": operation, "name": "invalid-token", "status": 1})
    # Preserve every original constructor recipe, now with numerical successors.
    root_raw = unary.words((0x3FF0000000000000, 0x8000000000000000, 0xBFF8000000000000,
                            0x7FF0000000000123, 0x4004000000000000, 0x7FF0000000000000))
    root = prod.create(w, session, 4, (2, 3), root_raw)
    reference_root = unary.tensor(torch, (2, 3), root_raw)
    for shape, strides, offset in (((3, 2), (1, 3), 0), ((2,), (1,), 1),
                                    ((2, 2), (1, 1), 0), ((2, 3), (0, 1), 0)):
        viewed = torch.as_strided(reference_root, shape, strides, offset)
        source = session.run([previous.view_packet(w, root, shape, strides, offset)])[0]["value"]
        for operation, name in OPERATIONS.items():
            output = session.run([(3, operation, source)])[0]["value"]
            strided.check_output(m, w, decoder, session, output, getattr(torch.ops.aten, name).default(viewed), 4,
                                 [prod.meta(w, session, source)])
            session.error([(3, operation, source), (3, operation, 0)], 1)
            session.run([(41, output)])
            rows.append({"operation": operation, "name": "original-view-numerical-successor-and-prefix-rollback",
                         "shape": shape, "strides": strides, "offset": offset})
        session.run([(41, source)])
    x = reference_root.transpose(0, 1)
    source = session.run([previous.view_packet(w, root, (3, 2), (1, 3), 0)])[0]["value"]
    records = session.run([(3, 16, source), (3, 17, w.reference(1)), (3, 18, w.reference(2))])
    expected = [x.square(), x.square().reciprocal(), x.square().reciprocal().sign()]
    independent = [prod.meta(w, session, source)]
    for record, wanted in zip(records, expected, strict=True):
        meta, _, _ = strided.check_output(m, w, decoder, session, record["value"], wanted, 4, independent)
        independent.append(meta)
    session.run([(41, source), (41, root)])
    for record, wanted in zip(records, expected, strict=True):
        strided.check_output(m, w, decoder, session, record["value"], wanted, 4, [])
        session.run([(41, record["value"])])
    for operation in OPERATIONS:
        session.error([(3, operation, source)], 1)
        rows.append({"operation": operation, "name": "stale-token", "status": 1})
    # Retain the original three F32 predecessor checks on this exact image.
    f32raw = struct.pack("<6I", 0, 0x80000000, 0x40040000, 0xC0400000, 0x7F800123, 0x7F800000)
    f32ref = torch.frombuffer(bytearray(f32raw), dtype=torch.float32).clone()
    f32 = session.run([(1, 1, 0, 6, 0, 0, 0, w.Payload(f32raw, 4))])[0]["value"]
    for operation, name in OPERATIONS.items():
        output = session.run([(3, operation, f32)])[0]["value"]
        wanted = bytes(getattr(torch.ops.aten, name).default(f32ref).untyped_storage())
        assert session.run([(39, output, 0, 6)])[0]["payload"] == wanted
        session.run([(41, output)])
        rows.append({"operation": operation, "name": "unchanged-F32-predecessor", "output_sha256": sha(wanted)})
    session.run([(41, f32)])
    previous.delta(baseline, life.counts(session.owner(), decoder), 4, 0)
    return rows, previous.finish(session, life, decoder)


def exhaustion(a, strided, unary, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    rows = []
    for operation, name in OPERATIONS.items():
        directory = a.output / ("resource-" + name)
        session = w.Session(a.build / "heptatorch", directory=directory)
        baseline = m["count"].initialize(prod, w, session, decoder, life)
        layout = {"name": "strided-oom", "backing": (128 * 129 + 1,),
                  "shape": (128, 128), "strides": (1, 129), "offset": 1}
        x, raw = input_tensor(torch, unary, layout, operation)
        token, handles = strided.create_input(m, w, session, 4, layout, 4, raw, False)
        expected = getattr(torch.ops.aten, name).default(x)
        metadata = [prod.meta(w, session, handle) for handle in handles]
        snapshots = [prod.physical(session, decoder, handle, meta) for handle, meta in zip(handles, metadata)]
        request = w.packet([(3, operation, token)])
        initial = session.owner()
        statm = Path(f"/proc/{session.pid}/statm").read_bytes()
        (directory / "before.statm").write_bytes(statm)
        (directory / "before.limits").write_bytes(Path(f"/proc/{session.pid}/limits").read_bytes())
        prior = resource.prlimit(session.pid, resource.RLIMIT_AS)
        virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
        page = lambda size: (size + 4095) & ~4095
        limit = virtual + page(initial["length"] + 16) + page(5056 + 16) + 65536
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, prior[1]))
        assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, prior[1])
        live, attempts, refused = [], [], None
        try:
            for attempt in range(32):
                before = session.owner()
                status, records = w.parse(session.exchange(request))
                after = session.owner()
                attempts.append({"attempt": attempt + 1, "status": status,
                                 "before": life.save_owner(directory / "owners", before),
                                 "after": life.save_owner(directory / "owners", after)})
                if status:
                    assert status == 3 and records == [] and before == after
                    refused = attempt + 1
                    break
                assert len(records) == 1
                previous.delta(life.counts(before, decoder), life.counts(after, decoder), 4, 1)
                live.append(records[0]["value"])
            assert refused is not None, "real allocation failure was not observed"
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(session.pid, resource.RLIMIT_AS) == prior
        result = session.run([(3, operation, token)])[0]["value"]
        live.append(result)
        for handle, meta, snapshot in zip(handles, metadata, snapshots):
            assert prod.meta(w, session, handle) == meta and prod.physical(session, decoder, handle, meta) == snapshot
        independent = metadata.copy()
        for output in live:
            meta, storage, logical = strided.check_output(m, w, decoder, session, output, expected, 4, independent)
            independent.append(meta)
        session.run([(41, handle) for handle in handles])
        for output in live:
            assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == logical
            assert prod.physical(session, decoder, output, prod.meta(w, session, output))[0] == storage
            session.run([(41, output)])
        previous.delta(baseline, life.counts(session.owner(), decoder), 4, 0)
        rows.append({"operation": operation, "name": name, "layout": layout, "applied_limit": limit,
                     "prior_limit": prior, "restored_limit": prior, "oom_attempt": refused,
                     "attempts": attempts, "request_sha256": sha(request),
                     "full_owner_rollback": True, "identical_request_recovers": True,
                     "terminal_counts": previous.finish(session, life, decoder)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--composed-parent", action="store_true")
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        root = a.repository / "tools/current_runtime"
        strided = load(root / "opt_in_round_strided/qualify.py", "f64_strided_helpers", STRIDED_PIN)
        unary = load(root / "opt_in_f64_unary/qualify.py", "f64_unary_original", UNARY_PIN)
        project = load(HERE / "project.py", "f64_strided_project")
        m = strided.dependencies(a.repository)
        build, bound = m["common"].admit_build(a.repository, a.build)
        parent_build, parent_bound = m["common"].admit_build(a.repository, a.parent_build)
        assert (a.parent_build / "runtime.hepta").read_bytes() == a.parent_source.read_bytes()
        projection = project.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes(), a.composed_parent)
        watched = {str(root / path): digest for path, digest in strided.PINS.values()}
        for path in (Path(__file__), HERE / "project.py", HERE / "unary.hepta", HERE / "source-contract.json",
                     root / "opt_in_round_strided/qualify.py", root / "opt_in_f64_unary/qualify.py",
                     a.parent_source, a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        # The same original eleven installation/provenance expressions execute.
        _, oracle_checks = m["prod"].observe(a.repository, a.output / "oracle", a.install_report, [])
        import torch
        w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "f64_strided_wire", m["prod"].WIRE)
        m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        rows, terminal, parent_terminal = layouts(a, strided, unary, m, w, Memory, torch)
        save(a.output / "strided-cases.json", {"cases": len(rows), "rows": rows,
                                               "terminal_counts": terminal, "parent_terminal_counts": parent_terminal})
        guards, control_terminal = controls(a, strided, unary, m, w, Memory, torch)
        save(a.output / "control-cases.json", {"rows": guards, "terminal_counts": control_terminal})
        resources = exhaustion(a, strided, unary, m, w, Memory, torch)
        save(a.output / "resource-cases.json", {"rows": resources})
        regression = unary.positive(a, m["prod"], w, Memory, torch)
        save(a.output / "canonical-regression.json", {"cases": len(regression), "rows": regression})
        assert m["common"].admit_build(a.repository, a.build)[0] == build
        assert m["common"].admit_build(a.repository, a.parent_build)[0] == parent_build
        assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound}.items())
        assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
        transports = []
        for directory in sorted(a.output.iterdir()):
            receipt = directory / "transport.json"
            if receipt.is_file():
                actual = json.loads(receipt.read_bytes())
                expected = parent_build["native_sha256"] if directory.name == "parent-strided" else build["native_sha256"]
                assert actual["exit_code"] == 0 and actual["responses_before_stdin_eof"] and actual["executable_sha256"] == expected
                transports.append({"name": directory.name, "frames": actual["frames"], "executable_sha256": expected,
                                   "transport_sha256": sha(receipt.read_bytes()),
                                   "requests_sha256": sha((directory / "requests.frames.bin").read_bytes()),
                                   "responses_sha256": sha((directory / "responses.frames.bin").read_bytes())})
        report = {"schema": "heptatorch.f64-unary-strided-qualification.v1", "status": "SCOPED_PASS",
                  "native_executed": True, "pytorch_executed": True, "source": projection,
                  "native_sha256": build["native_sha256"], "parent_native_sha256": parent_build["native_sha256"],
                  "oracle_checks": oracle_checks, "strided_cases": len(rows),
                  "strided_elements": sum(row["elements"] for row in rows),
                  "newly_admitted_layout_cases": sum(row["newly_admitted_layout"] for row in rows),
                  "canonical_regression_cases": len(regression), "actual_resource_controls": len(resources),
                  "controls": guards, "physical_and_logical_words_compared_separately": True,
                  "output_layout_compared_to_torch": True, "input_unchanged": True,
                  "output_survives_all_input_release": True, "canonical_credit": False,
                  "full_unary_declaration_contracts_complete": False,
                  "transports": transports, "input_pins": watched,
                  "frames": sum(row["frames"] for row in transports)}
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "strided_cases", "strided_elements",
              "newly_admitted_layout_cases", "canonical_regression_cases", "actual_resource_controls", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
