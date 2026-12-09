#!/usr/bin/env python3
"""Qualify exact default AMD EXHA Torch behavior and record its RNE deviations."""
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


def exact_word(source, reference):
    magnitude = source & reference.MASK
    if magnitude > reference.INF:
        return source | (1 << 51)
    if source & reference.SIGN and magnitude:
        return reference.QNAN
    return reference.sqrt_rne_bits(source)


def run(a, source_admission=None):
    if sys.flags.optimize or not sys.flags.isolated or os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":
        raise ValueError("unoptimized isolated Python and AVX2 reference required")
    project = load(HERE / "project.py", "f64_sqrt_project")
    matrix = load(RUNTIME / "f64_sqrt_exha_amd/cases.py", "f64_sqrt_cases")
    reference = load(REPOSITORY / "tests/f64_sqrt_integer.py", "f64_sqrt_integer")
    admission_helper = load(HERE / "admission.py", "exha_amd_admission")
    admission, source_hash, image_hash, objects, receipts = admission_helper.admit(a, project, source_admission)
    prod = load(RUNTIME / "opt_in_integral_prod/qualify.py", "f64_sqrt_prod")
    count = load(RUNTIME / "opt_in_count_nonzero/qualify.py", "f64_sqrt_count")
    life = load(RUNTIME / "opt_in_count_nonzero/lifecycle.py", "f64_sqrt_life")
    previous = load(RUNTIME / "opt_in_round_rne/qualify.py", "f64_sqrt_previous")
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py", "f64_sqrt_wire", prod.WIRE)
    prod.bind(REPOSITORY / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPOSITORY / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "oracle").mkdir()
    observation = load(HERE / "observation.py", "current_f64_complete_observation")
    observation_state = observation.begin(REPOSITORY, a.output, a.install_report, __file__)
    resource = observation_state.resource
    _, provenance = prod.observe(REPOSITORY, a.output / "oracle", a.install_report, [])
    assert len(provenance) == 11 and all(provenance.values())
    observation_state.check_provenance(provenance)
    import torch
    torch = observation_state.wrap_torch(torch)
    torch.set_num_threads(1)
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    profile = load(RUNTIME / "f64_packet_exha_amd/profile_guard.py", "exha_amd_profile_guard").observe(a.output / "profile")
    save(a.output / "backend.json", {"version": torch.__version__, "git_version": torch.version.git_version,
                                  "capability": torch.backends.cpu.get_cpu_capability(),
                                  "threads": torch.get_num_threads(), "config": torch.__config__.show()})
    rows, mutation_rows, resources, transports, sessions, regressions = [], [], [], [], [], []
    inputs = (a.output / "oracle-inputs.bin").open("xb")
    outputs = (a.output / "torch-outputs.bin").open("xb")
    native_outputs = (a.output / "native-outputs.bin").open("xb")
    mismatch_stream = (a.output / "strict-torch-mismatches.jsonl").open("x")
    rne_stream = (a.output / "rne-deviations.jsonl").open("x")
    mismatch_count = finite_mismatch_count = reference_rne_failures = 0
    rne_deviation_count = 0
    exact_finite_count = native_elements = 0

    def session(name, image):
        result = observation_state.session(wire, image, directory=a.output / name)
        count.initialize(prod, wire, result, Memory, life)
        sessions.append(result)
        return result

    def finish(s, name):
        terminal = previous.finish(s, life, Memory)
        path = a.output / name / "raw/transport.json"
        receipt = json.loads(path.read_bytes())
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        transports.append({"name": name, "frames": receipt["frames"], "terminal": terminal,
                           "receipt_sha256": sha(path.read_bytes())})

    def gathered(s, token, n):
        chunks = []
        for start in range(0, max(1, n), 1024):
            size = min(1024, n - start)
            row = s.run([(98, token, start, size)])[0]
            assert row["value"] == size and len(row["payload"]) == 8 * size
            chunks.append(row["payload"])
        return b"".join(chunks)

    def expectations(tensor):
        oracle = torch.sqrt(tensor)
        raw_input = bytes(tensor.clone(memory_format=torch.contiguous_format).untyped_storage())
        words = [value for (value,) in struct.iter_unpack("<Q", raw_input)]
        logical = bytes(oracle.clone(memory_format=torch.contiguous_format).untyped_storage())
        physical = bytes(oracle.untyped_storage())
        return oracle, words, logical, physical

    def inspect_result(s, token, expected, parents):
        oracle, _, logical, physical = expected
        meta = prod.meta(wire, s, token)
        actual, node = prod.physical(s, Memory, token, meta)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(oracle.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == oracle.stride()
        assert meta["numel"] == oracle.numel() and meta["storage_bytes"] == len(physical)
        assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
        assert node[72] == 4 and node[51] == node[5] == 0
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        assert actual == physical, ("strict default Torch physical result", actual[:96].hex(), physical[:96].hex())
        observed = gathered(s, token, oracle.numel())
        assert observed == logical, "strict default Torch logical result differs"
        return meta, observed

    def inspect_view(s, token, expected, root_meta, raw):
        meta = prod.meta(wire, s, token)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
        assert meta["numel"] == expected.numel() and meta["requires_grad"] == 0
        assert meta["storage_id"] == root_meta["storage_id"] and meta["version_id"] == root_meta["version_id"]
        assert meta["version"] == root_meta["version"] == expected._version
        offset = expected.storage_offset()
        encoded = ((1 << 63) | offset) if expected.numel() == 0 and offset > (1 << 60) - 1 else offset * 8
        assert meta["storage_offset"] == encoded
        assert meta["storage_bytes"] == root_meta["storage_bytes"] == len(raw)
        physical, node = prod.physical(s, Memory, token, meta)
        assert physical == raw == bytes(expected.untyped_storage()) and node[72] == 4
        assert gathered(s, token, expected.numel()) == bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        return meta

    def remember(label, raw, tensor, expected, observed):
        nonlocal mismatch_count, finite_mismatch_count, reference_rne_failures, exact_finite_count, native_elements, rne_deviation_count
        oracle, source_words, _, _ = expected
        torch_logical = bytes(oracle.clone(memory_format=torch.contiguous_format).untyped_storage())
        mismatch_start, finite_start = mismatch_count, exact_finite_count
        for index, (source, (native,), (torch_word,)) in enumerate(zip(
                source_words, struct.iter_unpack("<Q", observed), struct.iter_unpack("<Q", torch_logical), strict=True)):
            finite = 0 < source < reference.INF
            if finite:
                rne = reference.sqrt_rne_bits(source)
                assert reference.in_rne_cell(source, rne)
                assert not reference.in_rne_cell(source, rne - 1)
                assert not reference.in_rne_cell(source, rne + 1)
                exact_finite_count += 1
                if native != rne:
                    rne_deviation_count += 1
                    reference_rne_failures += 1
                    rne_stream.write(json.dumps({"case": label, "index": index,
                        "input": format(source, "016x"), "native": format(native, "016x"),
                        "torch": format(torch_word, "016x"), "rne": format(rne, "016x"),
                        "native_equals_torch": native == torch_word,
                        "within_one_ulp": reference.within_one_ulp(source, native)}, sort_keys=True) + "\n")
            else:
                assert native == exact_word(source, reference)
            if native != torch_word:
                mismatch_count += 1
                finite_mismatch_count += bool(finite)
                row = {"case": label, "index": index, "input": format(source, "016x"),
                       "native": format(native, "016x"), "torch": format(torch_word, "016x"),
                       "positive_finite": finite, "native_is_rne": reference.in_rne_cell(source, native),
                       "torch_is_rne": reference.in_rne_cell(source, torch_word),
                       "torch_within_one_ulp": reference.within_one_ulp(source, torch_word)}
                mismatch_stream.write(json.dumps(row, sort_keys=True) + "\n")
        native_elements += len(source_words)
        mismatch_stream.flush()
        row = {"case": label, "shape": list(tensor.shape), "input_strides": list(tensor.stride()),
               "offset": tensor.storage_offset(), "output_strides": list(oracle.stride()),
               "elements": tensor.numel(), "exact_positive_finite_words": exact_finite_count - finite_start,
               "strict_torch_differences": mismatch_count - mismatch_start,
               "input_at": inputs.tell(), "torch_at": outputs.tell(), "native_at": native_outputs.tell(),
               "input_sha256": sha(raw), "torch_sha256": sha(torch_logical), "native_sha256": sha(observed)}
        for stream, data in ((inputs, raw), (outputs, torch_logical), (native_outputs, observed)):
            stream.write(struct.pack("<Q", len(data)) + data); stream.flush()
        return row

    try:
        s = session("native", a.build / "heptatorch")
        p = session("parent", a.parent)
        for index, fixture in enumerate(matrix.cases()):
            save(a.output / "current-case.json", {k: v for k, v in fixture.items() if k != "words"})
            raw = struct.pack("<" + "Q" * len(fixture["words"]), *fixture["words"])
            base = torch.frombuffer(bytearray(raw), dtype=torch.float64)
            tensor = torch.as_strided(base, fixture["shape"], fixture["strides"], fixture["offset"])
            expected = expectations(tensor)
            x = prod.create(wire, s, 4, (len(fixture["words"]),), raw)
            px = prod.create(wire, p, 4, (len(fixture["words"]),), raw)
            root_meta = prod.meta(wire, s, x)
            token = s.run([previous.view_packet(wire, x, fixture["shape"], fixture["strides"], fixture["offset"])])[0]["value"]
            ptoken = p.run([previous.view_packet(wire, px, fixture["shape"], fixture["strides"], fixture["offset"])])[0]["value"]
            input_meta = inspect_view(s, token, tensor, root_meta, raw)
            p.error([(3, 11, ptoken)], 7)
            p.run([(41, px), (41, ptoken)])
            answer = s.run([(3, 11, token)])[0]["value"]
            _, observed = inspect_result(s, answer, expected, [root_meta, input_meta])
            row = remember(fixture["name"], raw, tensor, expected, observed)
            row["origin"] = fixture["origin"]
            s.error([(3, 11, token), (3, 11, 0)], 1)
            assert prod.meta(wire, s, x) == root_meta and prod.meta(wire, s, token) == input_meta
            assert prod.physical(s, Memory, x, root_meta)[0] == raw
            s.run([(41, x)])
            inspect_view(s, token, tensor, root_meta, raw)
            s.run([(41, token)])
            inspect_result(s, answer, expected, [root_meta, input_meta])
            s.run([(41, answer)])
            s.error([(3, 11, token)], 1)
            row.update(fresh_output=True, shared_input_storage_version=True, input_survives_base_release=True,
                       output_survives_all_inputs=True, original_parent_refused=True, transaction_rollback=True)
            rows.append(row)

        # Exercise inherited F64 routes through the new dispatch wrapper.
        raw = struct.pack("<3Q", 0x4010000000000000, 0x4030000000000000, 0x4070000000000000)
        base = torch.frombuffer(bytearray(raw), dtype=torch.float64)
        x, px = [prod.create(wire, session, 4, (3,), raw) for session in (s, p)]
        for operation, name in ((16, "square"), (17, "reciprocal"), (18, "sign")):
            wanted = bytes(getattr(torch, name)(base).untyped_storage())
            outputs_for_operation = []
            for endpoint, token in ((s, x), (p, px)):
                answer = endpoint.run([(3, operation, token)])[0]["value"]
                observed = gathered(endpoint, answer, 3)
                assert observed == wanted
                outputs_for_operation.append(observed)
                endpoint.run([(41, answer)])
            assert outputs_for_operation[0] == outputs_for_operation[1]
            regressions.append({"dtype": 4, "operation": operation, "unchanged_parent": True,
                                "torch_words_sha256": sha(wanted)})
        # Consecutive result references exercise public sqrt in one transaction.
        chain = s.run([(3, 11, x), (3, 11, wire.reference(1))])
        first_expected = expectations(base)
        next_input = torch.frombuffer(bytearray(first_expected[2]), dtype=torch.float64)
        second_expected = expectations(next_input)
        first_meta, _ = inspect_result(s, chain[0]["value"], first_expected, [prod.meta(wire, s, x)])
        inspect_result(s, chain[1]["value"], second_expected, [prod.meta(wire, s, x), first_meta])
        s.run([(41, x)]); p.run([(41, px)])
        for row, expected in zip(chain, (first_expected, second_expected), strict=True):
            inspect_result(s, row["value"], expected, [])
            s.run([(41, row["value"])])
        f32raw = struct.pack("<6I", 0, 0x80000000, 0x3f800000, 0x40800000, 0x41100000, 0x41800000)
        expected_f32 = bytes(torch.sqrt(torch.frombuffer(bytearray(f32raw), dtype=torch.float32)).untyped_storage())
        for endpoint in (s, p):
            token = endpoint.run([(1, 1, 0, 6, 0, 0, 0, wire.Payload(f32raw, 4))])[0]["value"]
            answer = endpoint.run([(3, 11, token)])[0]["value"]
            assert endpoint.run([(39, answer, 0, 6)])[0]["payload"] == expected_f32
            endpoint.run([(41, token), (41, answer)])
        regressions.append({"dtype": 0, "operation": 11, "unchanged_parent": True,
                            "torch_words_sha256": sha(expected_f32)})

        raw = struct.pack("<16Q", *([0x4010000000000000] * 16))
        base = torch.frombuffer(bytearray(raw), dtype=torch.float64)
        tensor = torch.as_strided(base, (3,), (2,), 1)
        old_expected = expectations(tensor)
        x = prod.create(wire, s, 4, (16,), raw)
        token = s.run([previous.view_packet(wire, x, (3,), (2,), 1)])[0]["value"]
        old_root = prod.meta(wire, s, x)
        old_view = inspect_view(s, token, tensor, old_root, raw)
        y = s.run([(3, 11, token)])[0]["value"]
        ymeta, _ = inspect_result(s, y, old_expected, [old_root])
        replacement = 0x4022000000000000  # 9, whose exact sqrt is 3.
        s.run([(12, x, 1, replacement)])
        base.view(torch.uint64)[1] = replacement
        mutated_raw = bytes(base.untyped_storage())
        mutated_root = prod.meta(wire, s, x)
        assert mutated_root["version"] == old_root["version"] + 1
        new_view = inspect_view(s, token, tensor, mutated_root, mutated_raw)
        new_expected = expectations(tensor)
        z = s.run([(3, 11, token)])[0]["value"]
        inspect_result(s, z, new_expected, [mutated_root, ymeta])
        inspect_result(s, y, old_expected, [mutated_root])
        s.error([(12, x, 1, 0), (3, 11, 0)], 1)
        assert prod.meta(wire, s, x) == mutated_root and prod.meta(wire, s, token) == new_view
        assert prod.physical(s, Memory, x, mutated_root)[0] == mutated_raw
        s.run([(41, x), (41, token)])
        inspect_result(s, y, old_expected, [mutated_root]); inspect_result(s, z, new_expected, [mutated_root, ymeta])
        s.run([(41, y), (41, z)])
        mutation_rows.append({"shared_version_incremented": True, "new_output_reads_changed_view": True,
                              "old_output_unchanged": True, "mutation_prefix_rollback": True})
        finish(s, "native"); finish(p, "parent")

        r = session("resource", a.build / "heptatorch")
        raw = struct.pack("<16260Q", *([0x4010000000000000] * 16260))
        base = torch.frombuffer(bytearray(raw), dtype=torch.float64)
        tensor = torch.as_strided(base, (64, 128), (256, 1), 3)
        expected = expectations(tensor)
        x = prod.create(wire, r, 4, (16260,), raw)
        v = r.run([previous.view_packet(wire, x, (64, 128), (256, 1), 3)])[0]["value"]
        root_meta = prod.meta(wire, r, x)
        packet = wire.packet([(3, 11, v)])
        original = resource.prlimit(r.pid, resource.RLIMIT_AS)
        vm = int(next(line.split()[1] for line in observation_state.status(r.pid).splitlines()
                      if line.startswith("VmSize:"))) * 1024
        allocated = []
        try:
            resource.prlimit(r.pid, resource.RLIMIT_AS, (vm + 262144, original[1]))
            for attempt in range(128):
                owner = r.owner()
                status, records = wire.parse(r.exchange(packet))
                if status:
                    assert status == 3 and not records and r.owner() == owner
                    break
                allocated.append(records[0]["value"])
            else:
                raise AssertionError("no actual allocation refusal")
        finally:
            if r.poll() is None:
                resource.prlimit(r.pid, resource.RLIMIT_AS, original)
        y = r.run([(3, 11, v)])[0]["value"]
        inspect_result(r, y, expected, [root_meta])
        assert prod.physical(r, Memory, x, root_meta)[0] == raw
        r.run([(41, x), (41, v)])
        inspect_result(r, y, expected, [root_meta])
        r.run([(41, t) for t in allocated + [y]])
        finish(r, "resource")
        resources.append({"failed_attempt": attempt, "limit_bytes": vm + 262144, "status": 3,
                          "owner_unchanged": True, "identical_request_recovered": True, "request_sha256": sha(packet)})
        assert len(rows) == 279 and len(mutation_rows) == 1 and len(resources) == 1 and len(transports) == 3
        assert len(regressions) == 4
        original_rows = [row for row in rows if row["origin"] == "original-rne-matrix"]
        extension_rows = [row for row in rows if row["origin"] == "exha-profile-extension"]
        assert len(original_rows) == 271 and sum(row["elements"] for row in original_rows) == 570348
        assert len(extension_rows) == 8 and sum(row["elements"] for row in extension_rows) == 50176
        assert sha((a.build / "runtime.hepta").read_bytes()) == source_hash
        assert sha((a.build / "heptatorch").read_bytes()) == image_hash
        for stream in (inputs, outputs, native_outputs, mismatch_stream, rne_stream):
            stream.close()
        observation_state.finish()
        strict = {"status": "PASS" if mismatch_count == 0 else "FAIL", "comparison": "exact-word-equality",
                  "mismatched_elements": mismatch_count, "positive_finite_differences": finite_mismatch_count,
                  "torch_positive_finite_rne_failures": reference_rne_failures,
                  "mismatch_file_sha256": sha((a.output / "strict-torch-mismatches.jsonl").read_bytes()),
                  "native_result_used_as_torch_expectation": False, "tolerance_replacement": False}
        save(a.output / "strict-torch.json", strict)
        return {"schema": "heptatorch.f64-sqrt-exha-amd-qualification.v1",
                "status": "SCOPED_PASS" if mismatch_count == 0 else "PARTIAL",
                "native_exact_torch_qualification": "PASS" if mismatch_count == 0 else "FAIL",
                "native_rne_qualification": "PASS" if rne_deviation_count == 0 else "FAIL",
                "rne_deviations": rne_deviation_count,
                "rne_deviations_sha256": sha((a.output / "rne-deviations.jsonl").read_bytes()),
                "strict_torch_comparison": strict,
                "profile": profile,
                "original_case_count": len(original_rows), "original_elements": 570348,
                "profile_extension_case_count": len(extension_rows), "profile_extension_elements": 50176,
                "strict_pytorch_bitwise_gate_closed": mismatch_count == 0,
                "source_sha256": source_hash, "native_sha256": image_hash,
                "source_admission": admission, "cold_build_receipt_sha256": receipts, "objects": objects,
                "oracle_checks": provenance, "case_count": len(rows), "cases": rows,
                "elements": native_elements, "exact_positive_finite_words": exact_finite_count,
                "wrong_neighbor_rne_rejections": 2 * exact_finite_count,
                "independent_reference_controls": reference.self_check(),
                "mutation_controls": mutation_rows, "resource_controls": resources,
                "retained_routes": regressions, "same_frame_sqrt_chain": True,
                "transports": transports, "protocol_frames": sum(row["frames"] for row in transports),
                "oracle_inputs_sha256": sha((a.output / "oracle-inputs.bin").read_bytes()),
                "torch_outputs_sha256": sha((a.output / "torch-outputs.bin").read_bytes()),
                "native_outputs_sha256": sha((a.output / "native-outputs.bin").read_bytes()),
                "backend_profile_sha256": sha((a.output / "backend.json").read_bytes()),
                "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    finally:
        for stream in (inputs, outputs, native_outputs, mismatch_stream, rne_stream):
            stream.close()
        for s in sessions:
            if s.poll() is None:
                s.close_input()
                s.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-source", "build", "second-build", "install-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args)
        save(args.output / "result.json", report)
        print(json.dumps({key: report[key] for key in ("status", "native_exact_torch_qualification", "case_count", "elements",
                                                       "protocol_frames", "native_sha256")}))
        # A complete execution still fails the strict backend gate when words differ.
        if not report["strict_pytorch_bitwise_gate_closed"]:
            raise SystemExit(2)
    except Exception:
        if args.output.is_dir():
            save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
