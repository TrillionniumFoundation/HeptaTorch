#!/usr/bin/env python3
"""Observe native integral reciprocal against locked Torch and exact rational RNE."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    os.replace(temporary, path)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def view_packet(w, token, geometry):
    shape, strides, offset = (geometry[key] for key in ("shape", "strides", "offset"))
    raw = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                      *strides, *([0] * (4 - len(shape))), offset)
    return (69, token, w.Payload(raw), 80)


def qualify(a, source_admission=None):
    runtime = REPO / "tools/current_runtime"
    common = load(runtime / "unified_cpu/qualify.py", "integral_reciprocal_common")
    prod = load(runtime / "opt_in_integral_prod/qualify.py", "integral_reciprocal_prod")
    life = load(runtime / "opt_in_count_nonzero/lifecycle.py", "integral_reciprocal_life")
    project = load(HERE / "project.py", "integral_reciprocal_project")
    fixtures = load(HERE / "cases.py", "integral_reciprocal_cases")
    built, bound = common.admit_build(REPO, a.build)
    second, bound_second = common.admit_build(REPO, a.second_build)
    old_build, bound_old = common.admit_build(REPO, a.parent_build)
    parent = a.parent_source.read_bytes()
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent
    source = (a.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(parent, source)
    assert (a.second_build / "runtime.hepta").read_bytes() == source
    assert built["native_sha256"] == second["native_sha256"] and built["units"] == second["units"]
    assert len(built["units"]) == 17 and built["functions"] == 901
    watched = {path: path.read_bytes() for path in HERE.iterdir()
               if path.is_file() and path.suffix in (".py", ".hepta", ".json")}
    for path in (a.parent_source, a.install_report, runtime / "unified_cpu/qualify.py",
                 runtime / "opt_in_integral_prod/qualify.py", runtime / "opt_in_count_nonzero/lifecycle.py",
                 REPO / "tests/integer_tensor_review/wire/protocol.py", REPO / "tests/half_logical/native.py"):
        watched[path] = path.read_bytes()
    oracle = a.output / "oracle"
    oracle.mkdir()
    _, provenance = prod.observe(REPO, oracle, a.install_report, [])
    assert len(provenance) == 11 and all(value is True for value in provenance.values())
    import torch
    w = prod.load(REPO / "tests/integer_tensor_review/wire/protocol.py", "integral_reciprocal_wire", prod.WIRE)
    prod.bind(REPO / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPO / "tests"))
    from half_logical.native import Memory
    rows, refusals, controls, mutations, resources, transports = [], [], [], [], [], []
    active = []
    oracle_words = (a.output / "torch-words.bin").open("xb")
    expected_frames = []

    def session(name, directory):
        value = w.Session(directory / "heptatorch", directory=a.output / name)
        warm = prod.create(w, value, 1, (), b"\x00")
        value.run([(41, warm)])
        active.append((name, value, directory))
        return value

    def finish():
        while active:
            name, value, directory = active.pop()
            assert value.run([(53,)])[0]["value"] == 1
            terminal = life.counts(value.owner(), Memory)
            assert terminal["valid_descriptors"] == 0
            assert all(terminal["live_objects"][i] == 0 for i in (0, 2, 3, 6))
            value.finish()
            receipt_path = a.output / name / "transport.json"
            receipt = json.loads(receipt_path.read_bytes())
            assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
            assert receipt["executable_sha256"] == sha((directory / "heptatorch").read_bytes())
            transports.append({"name": name, "frames": receipt["frames"], "terminal": terminal,
                               "receipt_sha256": sha(receipt_path.read_bytes()),
                               "requests_sha256": sha((receipt_path.parent / "requests.frames.bin").read_bytes()),
                               "responses_sha256": sha((receipt_path.parent / "responses.frames.bin").read_bytes())})

    def capture(raw, label):
        row = {"name": label, "offset": oracle_words.tell(), "bytes": len(raw), "sha256": sha(raw)}
        oracle_words.write(struct.pack("<Q", len(raw)) + raw)
        oracle_words.flush()
        expected_frames.append(row)
        return row

    def reference(dtype, geometry, raw):
        ty = torch.bool if dtype == 1 else torch.int64
        root = (torch.frombuffer(bytearray(raw), dtype=ty).reshape(geometry["backing"]) if raw else
                torch.empty(geometry["backing"], dtype=ty))
        x = root if geometry.get("direct") else torch.as_strided(root, geometry["shape"], geometry["strides"], geometry["offset"])
        y = torch.reciprocal(x)
        assert y.dtype == torch.float32 and not y.requires_grad and y._version == 0
        values = [int(value) for value in x.reshape(-1).tolist()]
        logical = bytes(y.contiguous().untyped_storage())
        independent = struct.pack("<" + "I" * len(values), *(fixtures.reciprocal_reference(value) for value in values))
        assert independent == logical, (dtype, geometry, "Torch differs from independent rational reference")
        assert bytes(root.untyped_storage()) == raw
        return root, x, y

    def create(value, dtype, geometry, raw):
        root = prod.create(w, value, dtype, geometry["backing"], raw)
        token = root if geometry.get("direct") else value.run([view_packet(w, root, geometry)])[0]["value"]
        handles = [root] if token == root else [token, root]
        metadata = [prod.meta(w, value, handle) for handle in handles]
        return token, handles, metadata

    def output(value, token, expected, independent=()):
        metadata = prod.meta(w, value, token)
        physical, node = prod.physical(value, Memory, token, metadata)
        logical = value.run([(98, token, 0, expected.numel())])[0]
        want_physical = bytes(expected.untyped_storage())
        want_logical = bytes(expected.contiguous().untyped_storage())
        assert metadata["rank"] == expected.ndim and tuple(metadata["shape"][:expected.ndim]) == tuple(expected.shape)
        assert tuple(metadata["strides"][:expected.ndim]) == tuple(expected.stride()), (metadata, tuple(expected.stride()))
        assert metadata["numel"] == expected.numel() and metadata["storage_bytes"] == len(want_physical)
        assert metadata["requires_grad"] == metadata["storage_offset"] == metadata["version"] == 0
        assert physical == want_physical and logical["payload"] == want_logical and logical["value"] == expected.numel()
        assert node[72] == 0 and all(node[i] == 0 for i in (4, 5, 6, 7, 45, 48, 49, 50, 51, 83))
        info = value.run([(96, token, 0)])[0]
        assert struct.unpack("<4Q", info["payload"])[:2] == (0, 4)
        assert all(metadata["storage_id"] != old["storage_id"] and metadata["version_id"] != old["version_id"]
                   for old in independent)
        return metadata, physical, want_logical

    try:
        for index, (dtype, geometry, raw) in enumerate(fixtures.cases()):
            if index % 16 == 0:
                finish()
                candidate, previous = session(f"candidate-{index:04d}", a.build), session(f"parent-{index:04d}", a.parent_build)
            save(a.output / "current-case.json", {"index": index, "dtype": dtype, "geometry": geometry})
            root, x, wanted = reference(dtype, geometry, raw)
            # The unchanged I64 constructor checks byte offsets before empty
            # view creation. Preserve its actual boundary in both executables.
            if dtype == 2 and geometry["name"] == "empty-high-offset":
                for value in (candidate, previous):
                    base = prod.create(w, value, dtype, geometry["backing"], raw)
                    value.error([view_packet(w, base, geometry)], 3)
                    value.run([(41, base)])
                refusals.append({"dtype": dtype, "geometry": geometry, "parent_status": 3,
                                 "candidate_status": 3, "constructor_not_unary": True})
                continue
            token, handles, metadata = create(candidate, dtype, geometry, raw)
            old, old_handles, _ = create(previous, dtype, geometry, raw)
            input_meta = metadata[0]
            assert tuple(input_meta["shape"][:input_meta["rank"]]) == tuple(x.shape)
            assert tuple(input_meta["strides"][:input_meta["rank"]]) == tuple(x.stride())
            assert input_meta["storage_offset"] == x.storage_offset() * x.element_size()
            assert all(m["storage_id"] == input_meta["storage_id"] and m["version_id"] == input_meta["version_id"]
                       for m in metadata)
            previous.error([(3, 17, old)], 7)
            y = candidate.run([(3, 17, token)])[0]["value"]
            ym, physical, logical = output(candidate, y, wanted, metadata)
            for handle, meta in zip(handles, metadata, strict=True):
                assert prod.meta(w, candidate, handle) == meta
            assert prod.physical(candidate, Memory, token, input_meta)[0] == raw
            assert bytes(root.untyped_storage()) == raw
            candidate.run([(41, handle) for handle in handles])
            previous.run([(41, handle) for handle in old_handles])
            assert output(candidate, y, wanted)[0] == ym
            candidate.run([(41, y)])
            rows.append({"dtype": dtype, "geometry": geometry, "elements": wanted.numel(),
                         "input_sha256": sha(raw), "torch_physical": capture(physical, f"{index}-physical"),
                         "torch_logical": capture(logical, f"{index}-logical"), "output_strides": list(wanted.stride()),
                         "parent_status": 7, "candidate_status": 0, "rational_reference_exact": True,
                         "fresh_storage_version": True, "input_unchanged": True, "output_survives_inputs": True})
        finish()

        s = session("controls", a.build)
        for token in (0, 1):
            s.error([(3, 17, token)], 1)
            controls.append({"name": "invalid-token", "token": token, "status": 1})
        for dtype in (1, 2):
            values = [i % 2 for i in range(8)] if dtype == 1 else list(range(-4, 4))
            raw = fixtures.raw(dtype, values)
            geometry = {"backing": (8,), "shape": (33,), "strides": (0,), "offset": 3}
            root, x, expected = reference(dtype, geometry, raw)
            token, handles, metadata = create(s, dtype, geometry, raw)
            base = handles[-1]
            first = s.run([(3, 17, token)])[0]["value"]
            first_meta, _, _ = output(s, first, expected, metadata)
            replacement = 0 if dtype == 1 else -3
            s.run([(12, base, 3, replacement)])
            root[3] = replacement
            changed_root = prod.meta(w, s, base)
            changed_view = prod.meta(w, s, token)
            assert changed_root["version"] == changed_view["version"] == metadata[0]["version"] + 1 == root._version
            new_expected = torch.reciprocal(x)
            new = s.run([(3, 17, token)])[0]["value"]
            output(s, new, new_expected, [changed_root, first_meta])
            output(s, first, expected, [changed_root])
            s.error([(12, base, 3, values[3]), (3, 17, 0)], 1)
            s.error([(3, 17, token), (3, 17, 0)], 1)
            assert prod.meta(w, s, base) == changed_root and prod.meta(w, s, token) == changed_view
            assert prod.physical(s, Memory, base, changed_root)[0] == bytes(root.untyped_storage())
            chain = s.run([(3, 17, token), (3, 17, w.reference(1))])
            output(s, chain[0]["value"], new_expected, [changed_root])
            output(s, chain[1]["value"], torch.reciprocal(new_expected), [changed_root])
            s.run([(41, handle) for handle in handles])
            output(s, first, expected)
            output(s, new, new_expected)
            s.run([(41, first), (41, new), *((41, row["value"]) for row in chain)])
            s.error([(3, 17, token)], 1)
            mutations.append({"dtype": dtype, "shared_version_increment": True, "new_reads_changed_input": True,
                              "prior_output_unchanged": True, "mutation_prefix_rollback": True,
                              "allocation_prefix_rollback": True, "same_frame_f32_successor": True, "stale_rejected": True})
        # Four previously implemented floating reciprocal routes remain actual
        # numerical predecessors on the same candidate executable.
        for dtype, ty, fmt in ((0, torch.float32, "f"), (4, torch.float64, "d"),
                               (5, torch.float16, "e"), (6, torch.bfloat16, None)):
            expected_input = torch.tensor([0.0, -0.0, 1.0, -2.0, 4.0], dtype=ty)
            raw = bytes(expected_input.untyped_storage())
            x = prod.create(w, s, dtype, (5,), raw)
            expected = torch.reciprocal(expected_input)
            y = s.run([(3, 17, x)])[0]["value"]
            read = s.run([(98, y, 0, 5)])[0]["payload"]
            assert read == bytes(expected.untyped_storage())
            metadata = prod.meta(w, s, y)
            physical, node = prod.physical(s, Memory, y, metadata)
            assert physical == read and node[72] == dtype
            s.run([(41, x), (41, y)])
            controls.append({"name": "retained-floating-reciprocal", "dtype": dtype, "physical_sha256": sha(read)})
        finish()

        # Noncanonical Bool bytes remain rejected by the unchanged constructor.
        raw = bytes(range(256))
        config = struct.pack("<8Q", 1, 0, 256, 0, 0, 0, 160, len(raw))
        for label, build_dir in (("candidate-bool-guard", a.build), ("parent-bool-guard", a.parent_build)):
            s = session(label, build_dir)
            s.error([(97, 1, w.Payload(config + raw))], 7)
        controls.append({"name": "noncanonical-bool-constructor", "parent_status": 7, "candidate_status": 7,
                         "constructor_not_unary": True, "all_256_input_encodings": True})
        finish()

        for dtype in (1, 2):
            s = session("allocation-dtype%d" % dtype, a.build)
            shape = (128, 128)
            geometry = {"name": "strided-allocation", "backing": (16514,), "shape": shape,
                        "strides": (1, 129), "offset": 1}
            values = ([i % 2 for i in range(16514)] if dtype == 1 else
                      [fixtures.VALUES[i % len(fixtures.VALUES)] for i in range(16514)])
            raw = fixtures.raw(dtype, values)
            root, x, expected = reference(dtype, geometry, raw)
            token, handles, metadata = create(s, dtype, geometry, raw)
            request = w.packet([(3, 17, token)])
            owner = s.owner()
            directory = a.output / ("allocation-dtype%d" % dtype)
            statm = Path(f"/proc/{s.pid}/statm").read_bytes()
            limits = Path(f"/proc/{s.pid}/limits").read_bytes()
            (directory / "before.statm").write_bytes(statm)
            (directory / "before.limits").write_bytes(limits)
            previous_limit = resource.prlimit(s.pid, resource.RLIMIT_AS)
            virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
            page = lambda size: (size + 4095) & ~4095
            limit = virtual + page(owner["length"] + 16) + page(5056 + 16) + 65536
            assert previous_limit[1] == resource.RLIM_INFINITY or limit <= previous_limit[1]
            live, refusal = [], None
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, previous_limit[1]))
            try:
                for attempt in range(32):
                    before = s.owner()
                    status, records = w.parse(s.exchange(request))
                    if status:
                        assert status == 3 and records == [] and s.owner() == before
                        refusal = {"attempt": attempt + 1, "status": status, "owner_sha256": sha(before["bytes"])}
                        break
                    live.append(records[0]["value"])
                assert refusal is not None, "allocation refusal must actually execute"
            finally:
                if s.poll() is None:
                    resource.prlimit(s.pid, resource.RLIMIT_AS, previous_limit)
                    assert resource.prlimit(s.pid, resource.RLIMIT_AS) == previous_limit
            status, recovered = w.parse(s.exchange(request))
            assert status == 0 and len(recovered) == 1
            y = recovered[0]["value"]
            live.append(y)
            output(s, y, expected, metadata)
            for handle, meta in zip(handles, metadata, strict=True):
                assert prod.meta(w, s, handle) == meta
            assert prod.physical(s, Memory, token, metadata[0])[0] == raw
            s.run([(41, handle) for handle in handles])
            output(s, y, expected)
            s.run([(41, handle) for handle in live])
            resources.append({"dtype": dtype, "refusal": refusal, "applied_limit": limit,
                              "restored_limit": previous_limit, "same_request_sha256": sha(request),
                              "identical_request_recovered": True, "input_unchanged": True})
            finish()
        oracle_words.close()
        for path, raw in {**bound, **bound_second, **bound_old, **watched}.items():
            assert path.read_bytes() == raw, "input changed: " + str(path)
        assert len(rows) == 256 and len(refusals) == 1 and len(mutations) == len(resources) == 2
        report = {"schema": "heptatorch.integral-reciprocal-qualification.v1", "status": "SCOPED_PASS",
                  "source_sha256": sha(source), "native_sha256": built["native_sha256"], "parent_sha256": sha(parent),
                  "source_admission": admission, "two_cold_builds_identical": True, "functions": built["functions"],
                  "objects": len(built["units"]), "build_sha256": sha((a.build / "build.json").read_bytes()),
                  "second_build_sha256": sha((a.second_build / "build.json").read_bytes()),
                  "oracle_checks": provenance, "cases": rows, "case_count": len(rows),
                  "elements": sum(row["elements"] for row in rows), "parent_refusals": len(rows),
                  "constructor_refusals": refusals, "controls": controls, "mutation_controls": mutations,
                  "resource_controls": resources, "transports": transports,
                  "protocol_frames": sum(row["frames"] for row in transports),
                  "torch_words_sha256": sha((a.output / "torch-words.bin").read_bytes()), "torch_frames": expected_frames,
                  "mathematical_reference_exact": True, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
        save(a.output / "result.json", report)
        return report
    finally:
        oracle_words.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "parent-build", "build", "second-build", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("unoptimized Python required")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        result = qualify(a)
        print(json.dumps({key: result[key] for key in ("status", "case_count", "elements", "native_sha256", "protocol_frames")}))
    except BaseException:
        save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
