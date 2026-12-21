#!/usr/bin/env python3
"""Compare native strided Half sigmoid with Torch, exact finite values, and actual old refusals."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

ADAPTER_HERE = Path(__file__).resolve().parent
HERE = ADAPTER_HERE.parent / "half_sigmoid"
RUNTIME = HERE.parent
REPOSITORY = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def differences(actual, expected):
    if actual == expected:
        return None
    if len(actual) != len(expected):
        return {"actual_bytes": len(actual), "expected_bytes": len(expected)}
    words = [(i // 2, struct.unpack_from("<H", actual, i)[0], struct.unpack_from("<H", expected, i)[0])
             for i in range(0, len(actual), 2) if actual[i:i+2] != expected[i:i+2]]
    return {"different_words": len(words),
            "first_words": [{"position": i, "native": f"0x{x:04x}", "torch": f"0x{y:04x}"}
                            for i, x, y in words[:16]]}


def run(a, source_admission, current_build_admission):
    if not callable(source_admission) or not callable(current_build_admission) or a.minimal:
        raise ValueError("complete current3908 admission and full exhaustive mode required")
    if sys.flags.optimize or not sys.flags.isolated or os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":
        raise ValueError("isolated, unoptimized Python and AVX2 are required")
    project = load(HERE / "project.py", "half_sigmoid_projection")
    fixtures = load(HERE / "cases.py", "half_sigmoid_fixtures")
    common = load(RUNTIME / "unified_cpu/qualify.py", "half_sigmoid_build")
    prod = load(RUNTIME / "opt_in_integral_prod/qualify.py", "half_sigmoid_prod")
    count = load(RUNTIME / "opt_in_count_nonzero/qualify.py", "half_sigmoid_count")
    life = load(RUNTIME / "opt_in_count_nonzero/lifecycle.py", "half_sigmoid_lifecycle")
    previous = load(RUNTIME / "opt_in_round_rne/qualify.py", "half_sigmoid_finish")
    view = load(RUNTIME / "opt_in_half_strided_view/qualify.py", "half_sigmoid_view")
    source = (a.build / "runtime.hepta").read_bytes()
    admission = (source_admission(a.parent_source.read_bytes(), source) if source_admission else
                 project.verify(a.parent_source.read_bytes(), source))
    built, _ = current_build_admission(a.build)
    assert built["source_sha256"] == sha(source)
    image_hash = sha((a.build / "heptatorch").read_bytes())
    assert built["native_sha256"] == image_hash
    objects = {p.name: sha(p.read_bytes()) for p in a.build.glob("*.o")}
    assert len(objects) == 64
    if a.second_build:
        second, _ = current_build_admission(a.second_build)
        assert second["source_sha256"] == sha(source) and second["native_sha256"] == image_hash
        assert (a.second_build / "runtime.hepta").read_bytes() == source
        assert (a.second_build / "heptatorch").read_bytes() == (a.build / "heptatorch").read_bytes()
        assert objects == {p.name: sha(p.read_bytes()) for p in a.second_build.glob("*.o")}
    mathematical = load(HERE / "reference.py", "half_sigmoid_decimal_reference")
    mathematical_checks = mathematical.self_check()
    operations = tuple(fixtures.OPERATIONS)
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py", "half_sigmoid_wire", prod.WIRE)
    prod.bind(REPOSITORY / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPOSITORY / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "oracle").mkdir()
    _, provenance = prod.observe(REPOSITORY, a.output / "oracle", a.install_report, [])
    assert len(provenance) == 11 and all(provenance.values())
    import torch
    torch.set_num_threads(1)
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    watched = {p: sha(p.read_bytes()) for p in HERE.iterdir() if p.is_file()}
    sessions, transports, rows, inputs = [], [], [], []
    mutation_rows, resource_rows, fallback_rows = [], [], []
    legacy_rows, budget_rows = [], []
    encoding_visits = {(code, path): bytearray(65536) for code in (5, 6)
                       for path in ("all-encodings-vector", "all-encodings-scalar",
                                    "all-encodings-31-element-tails")}
    streams = {name: (a.output / (name + ".frames.bin")).open("xb")
               for name in ("oracle-inputs", "oracle-outputs", "native-physical", "native-logical")}

    def capture(name, raw):
        stream = streams[name]
        row = {"offset": stream.tell(), "bytes": len(raw), "sha256": sha(raw)}
        stream.write(struct.pack("<Q", len(raw)) + raw)
        stream.flush()
        return row

    def gathered(s, token, n):
        chunks = []
        for start in range(0, max(1, n), 1024):
            size = min(1024, n - start)
            row = s.run([(98, token, start, size)])[0]
            assert row["value"] == size and len(row["payload"]) == 2 * size
            chunks.append(row["payload"])
        return b"".join(chunks)

    def inspect_view(s, token, expected, root_meta, raw, code):
        meta = prod.meta(wire, s, token)
        physical, node = prod.physical(s, Memory, token, meta)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
        assert meta["numel"] == expected.numel() and meta["requires_grad"] == 0
        assert meta["storage_id"] == root_meta["storage_id"] and meta["version_id"] == root_meta["version_id"]
        assert meta["version"] == root_meta["version"] and node[72] == code
        assert meta["version"] == expected._version
        offset = expected.storage_offset()
        stored = (1 << 63) | offset if not expected.numel() and offset > ((1 << 62) - 1) else offset * 2
        assert meta["storage_offset"] == stored and physical == raw
        logical = bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        assert gathered(s, token, expected.numel()) == logical
        return meta

    def inspect_control_output(s, token, expected, code, parents, width=2):
        meta = prod.meta(wire, s, token)
        physical, node = prod.physical(s, Memory, token, meta)
        wanted = bytes(expected.untyped_storage())
        logical = []
        for start in range(0, max(1, expected.numel()), 1024):
            size = min(1024, expected.numel() - start)
            record = s.run([(98, token, start, size)])[0]
            assert record["value"] == size and len(record["payload"]) == width * size
            logical.append(record["payload"])
        assert tuple(meta["shape"][:meta["rank"]]) == expected.shape
        assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
        assert meta["storage_bytes"] == len(wanted) and meta["numel"] == expected.numel()
        assert meta["storage_offset"] == meta["requires_grad"] == meta["version"] == expected._version == 0
        assert node[72] == code and node[51] == node[5] == 0
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        assert physical == wanted
        assert b"".join(logical) == bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        return meta

    def finish(s, name, expected_image=image_hash):
        terminal = previous.finish(s, life, Memory)
        receipt_path = a.output / name / "transport.json"
        receipt = json.loads(receipt_path.read_bytes())
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        assert receipt["executable_sha256"] == expected_image
        transports.append({"name": name, "frames": receipt["frames"], "terminal": terminal,
                           "receipt_sha256": sha(receipt_path.read_bytes())})

    try:
        old_source = (a.predecessor_build / "runtime.hepta").read_bytes()
        project.verify(a.parent_source.read_bytes(), old_source, old=True)
        old_receipt, _ = common.admit_build(REPOSITORY, a.predecessor_build)
        old_image = sha((a.predecessor_build / "heptatorch").read_bytes())
        assert old_receipt["source_sha256"] == sha(old_source) and old_receipt["native_sha256"] == old_image
        for code, dtype in ((5, torch.float16), (6, torch.bfloat16)):
            name = "legacy-" + str(code)
            s = wire.Session(a.predecessor_build / "heptatorch", directory=a.output / name)
            sessions.append(s)
            count.initialize(prod, wire, s, Memory, life)
            for geometry in fixtures.legacy_geometries(code):
                words = fixtures.input_words(geometry, code)
                raw = struct.pack("<" + "H" * len(words), *words)
                base = torch.frombuffer(bytearray(raw), dtype=dtype)
                viewed = torch.as_strided(base, geometry["shape"], geometry["strides"], geometry["offset"])
                expected = torch.sigmoid(viewed)
                x = prod.create(wire, s, code, (len(words),), raw)
                xm = prod.meta(wire, s, x)
                v = s.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], geometry["offset"])])[0]["value"]
                vm = inspect_view(s, v, viewed, xm, raw, code)
                accepted = fixtures.original_supported(geometry)
                owner = s.owner()
                request = wire.packet([(3, 14, v)])
                status, records = wire.parse(s.exchange(request))
                if accepted:
                    assert status == 0 and len(records) == 1
                    y = records[0]["value"]
                    inspect_control_output(s, y, expected, code, [xm, vm])
                    s.run([(41, x), (41, v)])
                    inspect_control_output(s, y, expected, code, [xm, vm])
                    s.run([(41, y)])
                else:
                    assert status == 7 and records == [] and s.owner() == owner
                    s.error([(12, x, 0, 0), (3, 14, v)], 7)
                    assert prod.meta(wire, s, x) == xm and prod.meta(wire, s, v) == vm
                    assert prod.physical(s, Memory, x, xm)[0] == raw
                    s.run([(41, x), (41, v)])
                legacy_rows.append({"dtype": code, "geometry": geometry, "accepted": accepted,
                                    "native_status": status, "request_sha256": sha(request),
                                    "input": capture("oracle-inputs", raw),
                                    "expected_output": capture("oracle-outputs", bytes(expected.untyped_storage()))})
            finish(s, name, old_image)
        assert len(legacy_rows) == 72 and sum(r["accepted"] for r in legacy_rows) == 0
        for code, dtype in ((5, torch.float16), (6, torch.bfloat16)):
            name = "native-" + str(code)
            s = wire.Session(a.build / "heptatorch", directory=a.output / name)
            sessions.append(s)
            count.initialize(prod, wire, s, Memory, life)
            for index, geometry in enumerate(fixtures.geometries(code, a.minimal)):
                save(a.output / "current-case.json", {"dtype": code, "index": index, "geometry": geometry})
                words = fixtures.input_words(geometry, code)
                raw = struct.pack("<" + "H" * len(words), *words)
                base = torch.frombuffer(bytearray(raw), dtype=dtype)
                expected_input = torch.as_strided(base, geometry["shape"], geometry["strides"], geometry["offset"])
                expected = [getattr(torch, fixtures.OPERATIONS[operation])(expected_input) for operation in operations]
                input_frame = capture("oracle-inputs", raw)
                inputs.append({"dtype": code, "geometry": geometry, "frame": input_frame})
                x = prod.create(wire, s, code, (len(words),), raw)
                root_meta = prod.meta(wire, s, x)
                v = s.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], geometry["offset"])])[0]["value"]
                view_meta = inspect_view(s, v, expected_input, root_meta, raw, code)
                answers = [row["value"] for row in s.run([(3, operation, v) for operation in operations])]
                s.error([(3, operations[0], v), (3, operations[0], 0)], 1)
                assert prod.meta(wire, s, x) == root_meta and prod.meta(wire, s, v) == view_meta
                assert prod.physical(s, Memory, x, root_meta)[0] == raw
                s.run([(41, x)])
                assert inspect_view(s, v, expected_input, root_meta, raw, code) == view_meta
                s.run([(41, v)])
                parents = [root_meta, view_meta]
                for operation, y, wanted in zip(operations, answers, expected):
                    meta = prod.meta(wire, s, y)
                    physical, node = prod.physical(s, Memory, y, meta)
                    logical = gathered(s, y, wanted.numel())
                    oracle_physical = bytes(wanted.untyped_storage())
                    oracle_logical = bytes(wanted.clone(memory_format=torch.contiguous_format).untyped_storage())
                    input_logical = bytes(expected_input.clone(memory_format=torch.contiguous_format).untyped_storage())
                    key = (code, geometry["name"])
                    if key in encoding_visits:
                        census_input = input_logical[:131072] if geometry.get("all_words_tail_rows") else input_logical
                        for word in struct.unpack("<" + "H" * (len(census_input) // 2), census_input):
                            encoding_visits[key][word] += 1
                    exact_finite, mathematical_differences = mathematical.check_output(input_logical, oracle_logical, code)
                    assert tuple(meta["shape"][:meta["rank"]]) == tuple(wanted.shape)
                    assert tuple(meta["strides"][:meta["rank"]]) == wanted.stride()
                    assert meta["numel"] == wanted.numel() and meta["storage_bytes"] == len(oracle_physical)
                    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
                    assert wanted._version == 0
                    assert node[72] == code and node[51] == node[5] == 0
                    assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
                    parents.append(meta)
                    mismatch = {kind: value for kind, value in (
                        ("physical", differences(physical, oracle_physical)),
                        ("logical", differences(logical, oracle_logical))) if value is not None}
                    row = {"dtype": code, "operation": operation, "name": fixtures.OPERATIONS[operation],
                           "geometry": geometry, "elements": wanted.numel(), "input_frame": input_frame,
                           "output_strides": list(wanted.stride()), "torch_physical": capture("oracle-outputs", oracle_physical),
                           "native_physical": capture("native-physical", physical),
                           "native_logical": capture("native-logical", logical),
                           "fresh_output": True, "input_survives_root_release": True,
                           "output_survives_all_inputs": True, "transaction_rollback": True, "mathematical_reference_checked": exact_finite,
                           "torch_mathematical_differences": mathematical_differences,
                           "status": "DIFFERENCE" if mismatch else "PASS", "differences": mismatch}
                    rows.append(row)
                    if mismatch:
                        save(a.output / "differences.json", [r for r in rows if r["differences"]])
                        print(json.dumps({"dtype": code, "operation": operation, "case": index,
                                          "geometry": geometry, "differences": mismatch}), flush=True)
                s.error([(3, operations[0], v)], 1)
                s.run([(41, token) for token in answers])
            if not a.minimal:
                for operation in (14,):
                    original = 0x4100 if code == 5 else 0x4020
                    replacement = 0xbd00 if code == 5 else 0xbfa0
                    raw = struct.pack("<16H", *([original] * 16))
                    base = torch.frombuffer(bytearray(raw), dtype=dtype)
                    expected_input = torch.as_strided(base, (33,), (0,), 7)
                    old_expected = getattr(torch, fixtures.OPERATIONS[operation])(expected_input)
                    x = prod.create(wire, s, code, (16,), raw)
                    root_meta = prod.meta(wire, s, x)
                    v = s.run([view.view_packet(wire, x, (33,), (0,), 7)])[0]["value"]
                    inspect_view(s, v, expected_input, root_meta, raw, code)
                    y = s.run([(3, operation, v)])[0]["value"]
                    ym = inspect_control_output(s, y, old_expected, code, [root_meta])
                    s.run([(12, x, 7, replacement)])
                    base.view(torch.uint16)[7] = replacement
                    mutated_raw = bytes(base.untyped_storage())
                    mutated_root = prod.meta(wire, s, x)
                    assert mutated_root["version"] == root_meta["version"] + 1 == base._version
                    mutated_view = inspect_view(s, v, expected_input, mutated_root, mutated_raw, code)
                    new_expected = getattr(torch, fixtures.OPERATIONS[operation])(expected_input)
                    z = s.run([(3, operation, v)])[0]["value"]
                    inspect_control_output(s, z, new_expected, code, [mutated_root, ym])
                    inspect_control_output(s, y, old_expected, code, [mutated_root])
                    s.error([(12, x, 7, original), (3, operation, 0)], 1)
                    assert prod.meta(wire, s, x) == mutated_root and prod.meta(wire, s, v) == mutated_view
                    assert prod.physical(s, Memory, x, mutated_root)[0] == mutated_raw
                    s.run([(41, x), (41, v)])
                    inspect_control_output(s, y, old_expected, code, [mutated_root])
                    inspect_control_output(s, z, new_expected, code, [mutated_root, ym])
                    s.run([(41, y), (41, z)])
                    mutation_rows.append({"dtype": code, "operation": operation, "geometry": {"shape": [33], "strides": [0], "offset": 7},
                                          "input": capture("oracle-inputs", raw), "mutated_input": capture("oracle-inputs", mutated_raw),
                                          "old_output": capture("oracle-outputs", bytes(old_expected.untyped_storage())),
                                          "new_output": capture("oracle-outputs", bytes(new_expected.untyped_storage())),
                                          "shared_version_incremented": True, "new_output_reads_changed_view": True,
                                          "old_output_unchanged": True, "mutation_prefix_rollback": True})
            if not a.minimal:
                raw = struct.pack("<8H", *([0] * 8))
                x = prod.create(wire, s, code, (8,), raw)
                xm = prod.meta(wire, s, x)
                request = view.view_packet(wire, x, (262145,), (0,), 3)
                owner = s.owner()
                # The shared constructor already enforces the same dimension
                # limit as the output allocator. Retain its exact rejection.
                s.error([request],3)
                assert s.owner() == owner
                s.error([(12,x,3,1),request],3)
                assert prod.meta(wire,s,x) == xm
                assert prod.physical(s,Memory,x,xm)[0] == raw
                s.run([(41,x)])
                budget_rows.append({"dtype":code,"elements":262145,"status":3,
                    "request_operation":111,"shared_dimension_limit":262144,
                    "owner_unchanged":True,"mutation_prefix_rollback":True})
            finish(s, name)
            if not a.minimal:
                for operation in (14,):
                    name = "resource-" + str(code) + "-" + str(operation)
                    s = wire.Session(a.build / "heptatorch", directory=a.output / name)
                    sessions.append(s)
                    count.initialize(prod, wire, s, Memory, life)
                    geometry = fixtures.geometry("gapped-allocation", (64, 128), (256, 1), 3)
                    words = fixtures.input_words(geometry, code)
                    raw = struct.pack("<" + "H" * len(words), *words)
                    base = torch.frombuffer(bytearray(raw), dtype=dtype)
                    expected_input = torch.as_strided(base, geometry["shape"], geometry["strides"], 3)
                    expected = getattr(torch, fixtures.OPERATIONS[operation])(expected_input)
                    x = prod.create(wire, s, code, (len(words),), raw)
                    root_meta = prod.meta(wire, s, x)
                    v = s.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], 3)])[0]["value"]
                    view_meta = inspect_view(s, v, expected_input, root_meta, raw, code)
                    packet = wire.packet([(3, operation, v)])
                    original_limit = resource.prlimit(s.pid, resource.RLIMIT_AS)
                    vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines()
                                  if line.startswith("VmSize:"))) * 1024
                    allocated = []
                    try:
                        resource.prlimit(s.pid, resource.RLIMIT_AS, (vm + 65536, original_limit[1]))
                        for attempt in range(128):
                            owner = s.owner()
                            status, records = wire.parse(s.exchange(packet))
                            if status:
                                assert status == 3 and records == [] and s.owner() == owner
                                break
                            allocated.append(records[0]["value"])
                        else:
                            raise AssertionError("no actual allocation refusal")
                    finally:
                        if s.poll() is None:
                            resource.prlimit(s.pid, resource.RLIMIT_AS, original_limit)
                    assert prod.meta(wire, s, x) == root_meta and prod.meta(wire, s, v) == view_meta
                    assert prod.physical(s, Memory, x, root_meta)[0] == raw
                    y = s.run([(3, operation, v)])[0]["value"]
                    inspect_control_output(s, y, expected, code, [root_meta, view_meta])
                    s.run([(41, x), (41, v)])
                    inspect_control_output(s, y, expected, code, [root_meta, view_meta])
                    s.run([(41, token) for token in allocated + [y]])
                    finish(s, name)
                    resource_rows.append({"dtype": code, "operation": operation, "geometry": geometry,
                                          "input": capture("oracle-inputs", raw), "output": capture("oracle-outputs", bytes(expected.untyped_storage())),
                                          "limit_bytes": vm + 65536, "failed_attempt": attempt, "native_status": 3,
                                          "owner_unchanged": True, "identical_request_recovered": True,
                                          "request_sha256": sha(packet)})
        if not a.minimal:
            name = "non-half-fallbacks"
            s = wire.Session(a.build / "heptatorch", directory=a.output / name)
            sessions.append(s)
            count.initialize(prod, wire, s, Memory, life)
            raw = struct.pack("<4I", 0xff800000, 0x80000000, 0, 0x7f800000)
            base = torch.frombuffer(bytearray(raw), dtype=torch.float32)
            x = prod.create(wire, s, 0, (4,), raw)
            xm = prod.meta(wire, s, x)
            y = s.run([(3,14,x)])[0]["value"]
            expected = torch.sigmoid(base)
            s.run([(41,x)])
            inspect_control_output(s,y,expected,0,[xm],width=4)
            s.run([(41,y)])
            fallback_rows.append({"dtype":0,"operation":14,"retained_success":True,
                "input":capture("oracle-inputs",raw),"output":capture("oracle-outputs",bytes(expected.untyped_storage()))})
            finish(s,name)
            name = "legacy-f64-fallback"
            s = wire.Session(a.predecessor_build / "heptatorch", directory=a.output / name)
            sessions.append(s)
            count.initialize(prod, wire, s, Memory, life)
            raw = struct.pack("<4d", -1., 0., 1., 2.)
            x = prod.create(wire,s,4,(4,),raw)
            xm = prod.meta(wire,s,x)
            owner = s.owner()
            s.error([(3,14,x)],7)
            assert s.owner() == owner and prod.meta(wire,s,x) == xm
            assert prod.physical(s,Memory,x,xm)[0] == raw
            s.run([(41,x)])
            fallback_rows.append({"dtype":4,"operation":14,"retained_refusal_status":7,"owner_unchanged":True,
                                  "image_role":"historical_predecessor","image_sha256":old_image})
            finish(s,name,old_image)
        for p, digest in watched.items():
            assert sha(p.read_bytes()) == digest, ("executed observer changed", str(p))
        assert sha((a.build / "runtime.hepta").read_bytes()) == sha(source)
        assert sha((a.build / "heptatorch").read_bytes()) == image_hash
        assert sha((a.predecessor_build / "runtime.hepta").read_bytes()) == sha(old_source)
        assert sha((a.predecessor_build / "heptatorch").read_bytes()) == old_image
        if not a.minimal:
            assert len(rows) == fixtures.case_count()
        mismatches = [row for row in rows if row["differences"]]
        census = []
        for (code, path), visits in encoding_visits.items():
            if a.minimal and path == "all-encodings-31-element-tails":
                continue
            assert visits == bytes([1]) * 65536
            census.append({"dtype": code, "path": path, "unique_encodings": 65536,
                           "each_encoding_once": True, "actual_input_census_sha256": sha(visits)})
        return {"schema": "heptatorch.half-sigmoid-observation.v1",
                "status": "OBSERVED_DIFFERENCES" if mismatches else ("DIAGNOSTIC_PASS" if a.minimal else "SCOPED_PASS"),
                "source_sha256": sha(source), "native_sha256": image_hash, "source_admission": admission,
                "build_receipt_sha256": sha((a.build / "build.json").read_bytes()),
                "two_cold_builds_identical": bool(a.second_build), "objects": objects,
                "current_image_objects":64,
                "original72_refusal_image_role":"historical_predecessor",
                "original_f64_refusal_image_role":"historical_predecessor",
                "current_f32_fallback_image_role":"current3908",
                "current_f64_positive_qualification_in_this_report":False,
                "historical_predecessor_source_sha256":sha(old_source),
                "historical_predecessor_native_sha256":old_image,
                "oracle_checks": provenance, "mathematical_self_checks": mathematical_checks,
                "mathematical_reference_checked": sum(r["mathematical_reference_checked"] for r in rows),
                "torch_mathematical_difference_count": sum(len(r["torch_mathematical_differences"]) for r in rows),
                "inputs": inputs, "cases": rows,
                "case_count": len(rows), "different_cases": len(mismatches),
                "elements": sum(row["elements"] for row in rows),
                "operations": list(operations), "minimal": a.minimal,
                "complete_encodings_per_dtype_per_path": 65536,
                "exhaustive_paths": ["contiguous-vector", "gapped-scalar"] + ([] if a.minimal else ["31-element-row-tails"]),
                "actual_input_encoding_census": census,
                "mutation_controls": mutation_rows, "resource_controls": resource_rows, "non_half_fallbacks": fallback_rows,
                "legacy_cases": legacy_rows, "legacy_case_count": len(legacy_rows),
                "legacy_accepted": sum(r["accepted"] for r in legacy_rows),
                "legacy_refused": sum(not r["accepted"] for r in legacy_rows), "budget_controls": budget_rows,
                "transports": transports, "protocol_frames": sum(row["frames"] for row in transports),
                "streams": {name: sha((a.output / (name + ".frames.bin")).read_bytes()) for name in streams},
                "executed_observer_sha256": {str(path.relative_to(REPOSITORY)): digest for path, digest in watched.items()},
                "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    finally:
        for stream in streams.values():
            stream.close()
        for s in sessions:
            if s.poll() is None:
                s.close_input()
                s.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--second-build", type=Path)
    p.add_argument("--minimal", action="store_true")
    p.add_argument("--predecessor-build", type=Path, required=True)
    a = p.parse_args()
    try:
        report = run(a)
        save(a.output / "result.json", report)
        print(json.dumps({key: report[key] for key in ("status", "case_count", "different_cases", "elements", "protocol_frames")}))
        if report["different_cases"]:
            raise SystemExit(2)
    except Exception:
        if a.output.is_dir():
            save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
