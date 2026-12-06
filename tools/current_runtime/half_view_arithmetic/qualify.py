#!/usr/bin/env python3
"""Execute square and reciprocal on actual native Half strided aliases."""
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
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def run(a, source_admission=None):
    if sys.flags.optimize or not sys.flags.isolated or os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":
        raise ValueError("isolated, unoptimized Python and AVX2 reference required")
    project = load(HERE / "project.py", "half_view_arithmetic_project")
    fixtures = load(HERE / "cases.py", "half_view_arithmetic_cases")
    reciprocal = load(RUNTIME / "opt_in_half_reciprocal/qualify.py", "half_view_arithmetic_reciprocal")
    square = load(RUNTIME / "opt_in_half_square/qualify.py", "half_view_arithmetic_square")
    view = load(RUNTIME / "opt_in_half_strided_view/qualify.py", "half_view_arithmetic_view")
    admission, source_hash, image_hash, objects, receipts = reciprocal.admit(a, project, source_admission)
    prod = load(RUNTIME / "opt_in_integral_prod/qualify.py", "half_view_arithmetic_prod")
    count = load(RUNTIME / "opt_in_count_nonzero/qualify.py", "half_view_arithmetic_count")
    life = load(RUNTIME / "opt_in_count_nonzero/lifecycle.py", "half_view_arithmetic_life")
    previous = load(RUNTIME / "opt_in_round_rne/qualify.py", "half_view_arithmetic_previous")
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py", "half_view_arithmetic_wire", prod.WIRE)
    prod.bind(REPOSITORY / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPOSITORY / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "oracle").mkdir()
    _, provenance = prod.observe(REPOSITORY, a.output / "oracle", a.install_report, [])
    assert len(provenance) == 11 and all(provenance.values())
    import torch
    torch.set_num_threads(1)
    assert torch.backends.cpu.get_cpu_capability() == "AVX2"
    rows, mutation_rows, resources, transports, sessions = [], [], [], [], []
    inputs = (a.output / "oracle-inputs.bin").open("xb")
    outputs = (a.output / "oracle-outputs.bin").open("xb")

    def session(name, image):
        result = wire.Session(image, directory=a.output / name)
        count.initialize(prod, wire, result, Memory, life)
        sessions.append(result)
        return result

    def finish(s, name):
        terminal = previous.finish(s, life, Memory)
        path = a.output / name / "transport.json"
        receipt = json.loads(path.read_bytes())
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        transports.append({"name": name, "frames": receipt["frames"], "terminal": terminal,
                           "receipt_sha256": sha(path.read_bytes())})

    def gathered(s, token, n):
        chunks = []
        for start in range(0, max(1, n), 1024):
            size = min(1024, n - start)
            row = s.run([(98, token, start, size)])[0]
            assert row["value"] == size and len(row["payload"]) == 2 * size
            chunks.append(row["payload"])
        return b"".join(chunks)

    def inspect_result(s, token, expected, code, parents):
        meta = prod.meta(wire, s, token)
        actual, node = prod.physical(s, Memory, token, meta)
        wanted = bytes(expected.untyped_storage())
        logical = bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted)
        assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
        assert node[72] == code and node[51] == node[5] == 0
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        assert actual == wanted, ("physical result", code, actual[:96].hex(), wanted[:96].hex())
        assert gathered(s, token, expected.numel()) == logical
        return meta

    def inspect_view(s, token, expected, root_meta, raw):
        meta = prod.meta(wire, s, token)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
        assert meta["numel"] == expected.numel() and meta["requires_grad"] == 0
        assert meta["storage_id"] == root_meta["storage_id"] and meta["version_id"] == root_meta["version_id"]
        assert meta["version"] == root_meta["version"] == expected._version
        element_offset = expected.storage_offset()
        tagged = expected.numel() == 0 and element_offset > (1 << 62) - 1
        encoded_offset = ((1 << 63) | element_offset) if tagged else element_offset * expected.element_size()
        assert meta["storage_offset"] == encoded_offset
        assert meta["storage_bytes"] == root_meta["storage_bytes"] == len(raw)
        physical, node = prod.physical(s, Memory, token, meta)
        assert physical == raw == bytes(expected.untyped_storage())
        assert node[72] == {torch.float16: 5, torch.bfloat16: 6}[expected.dtype]
        logical = bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        assert gathered(s, token, expected.numel()) == logical
        return meta, logical

    def remember(code, operation, geometry, raw, expected_input, expected):
        source_logical = bytes(expected_input.clone(memory_format=torch.contiguous_format).untyped_storage())
        expected_logical = bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage())
        checked = (square.check_exact_squares(source_logical, expected_logical, code) if operation == 16 else
                   reciprocal.check_exact_reciprocals(source_logical, expected_logical, code))
        wanted = bytes(expected.untyped_storage())
        row = {"dtype": code, "operation": operation, "geometry": geometry,
               "input_sha256": sha(raw), "output_sha256": sha(wanted),
               "input_at": inputs.tell(), "output_at": outputs.tell(),
               "input_bytes": len(raw), "output_bytes": len(wanted),
               "elements": expected.numel(), "exact_non_nan_words": checked,
               "output_strides": list(expected.stride())}
        inputs.write(struct.pack("<Q", len(raw)) + raw); inputs.flush()
        outputs.write(struct.pack("<Q", len(wanted)) + wanted); outputs.flush()
        return row

    try:
        for code, dtype in ((5, torch.float16), (6, torch.bfloat16)):
            for operation, name in ((16, "square"), (17, "reciprocal")):
                label = str(code) + "-" + name
                s = session("native-" + label, a.build / "heptatorch")
                p = session("parent-" + label, a.parent)
                for index, geometry in enumerate(fixtures.geometries(code)):
                    save(a.output / "current-case.json", {"dtype": code, "operation": name, "index": index, "geometry": geometry})
                    words = fixtures.input_words(geometry, code)
                    raw = struct.pack("<" + "H" * len(words), *words)
                    base = torch.frombuffer(bytearray(raw), dtype=dtype)
                    expected_input = torch.as_strided(base, geometry["shape"], geometry["strides"], geometry["offset"])
                    expected = getattr(torch, name)(expected_input)
                    row = remember(code, operation, geometry, raw, expected_input, expected)
                    x = prod.create(wire, s, code, (len(words),), raw)
                    px = prod.create(wire, p, code, (len(words),), raw)
                    root_meta = prod.meta(wire, s, x)
                    token = s.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], geometry["offset"])])[0]["value"]
                    input_meta, _ = inspect_view(s, token, expected_input, root_meta, raw)
                    p.error([view.view_packet(wire, px, geometry["shape"], geometry["strides"], geometry["offset"])], 7)
                    p.run([(41, px)])
                    answer = s.run([(3, operation, token)])[0]["value"]
                    inspect_result(s, answer, expected, code, [root_meta, input_meta])
                    s.error([(3, operation, token), (3, operation, 0)], 1)
                    assert prod.meta(wire, s, x) == root_meta and prod.meta(wire, s, token) == input_meta
                    assert prod.physical(s, Memory, x, root_meta)[0] == raw
                    s.run([(41, x)])
                    inspect_view(s, token, expected_input, root_meta, raw)
                    s.run([(41, token)])
                    inspect_result(s, answer, expected, code, [root_meta, input_meta])
                    s.run([(41, answer)])
                    s.error([(3, operation, token)], 1)
                    row.update(fresh_output=True, shared_input_storage_version=True,
                               input_survives_base_release=True, output_survives_all_inputs=True,
                               original_parent_refused=True, transaction_rollback=True)
                    rows.append(row)

                # An output stays independent when the shared backing store is mutated.
                words = [0x4000] * 16
                raw = struct.pack("<16H", *words)
                base = torch.frombuffer(bytearray(raw), dtype=dtype)
                expected_input = torch.as_strided(base, (3,), (2,), 1)
                old_expected = getattr(torch, name)(expected_input)
                x = prod.create(wire, s, code, (16,), raw)
                token = s.run([view.view_packet(wire, x, (3,), (2,), 1)])[0]["value"]
                old_root = prod.meta(wire, s, x)
                old_view, _ = inspect_view(s, token, expected_input, old_root, raw)
                y = s.run([(3, operation, token)])[0]["value"]
                ymeta = inspect_result(s, y, old_expected, code, [old_root])
                replacement = 0x4200 if code == 5 else 0x4040
                s.run([(12, x, 1, replacement)])
                base.view(torch.uint16)[1] = replacement
                mutated_raw = bytes(base.untyped_storage())
                mutated_root = prod.meta(wire, s, x)
                assert mutated_root["version"] == old_root["version"] + 1
                new_view, _ = inspect_view(s, token, expected_input, mutated_root, mutated_raw)
                new_expected = getattr(torch, name)(expected_input)
                z = s.run([(3, operation, token)])[0]["value"]
                inspect_result(s, z, new_expected, code, [mutated_root, ymeta])
                inspect_result(s, y, old_expected, code, [mutated_root])
                s.error([(12, x, 1, 0), (3, operation, 0)], 1)
                assert prod.meta(wire, s, x) == mutated_root and prod.meta(wire, s, token) == new_view
                assert prod.physical(s, Memory, x, mutated_root)[0] == mutated_raw
                s.run([(41, x), (41, token)])
                inspect_result(s, y, old_expected, code, [mutated_root])
                inspect_result(s, z, new_expected, code, [mutated_root, ymeta])
                s.run([(41, y), (41, z)])
                mutation_rows.append({"dtype": code, "operation": operation, "shared_version_incremented": True,
                                      "new_output_reads_changed_view": True, "old_output_unchanged": True,
                                      "mutation_prefix_rollback": True})
                finish(s, "native-" + label); finish(p, "parent-" + label)

                # Real allocation failure and recovery while the input is a gapped alias.
                r = session("resource-" + label, a.build / "heptatorch")
                geometry = {"shape": (64, 128), "strides": (256, 1), "offset": 3,
                            "backing": 16260, "nan_words": False}
                words = fixtures.input_words(geometry, code)
                raw = struct.pack("<" + "H" * len(words), *words)
                base = torch.frombuffer(bytearray(raw), dtype=dtype)
                expected_input = torch.as_strided(base, geometry["shape"], geometry["strides"], 3)
                x = prod.create(wire, r, code, (len(words),), raw)
                v = r.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], 3)])[0]["value"]
                root_meta = prod.meta(wire, r, x)
                packet = wire.packet([(3, operation, v)])
                original = resource.prlimit(r.pid, resource.RLIMIT_AS)
                vm = int(next(line.split()[1] for line in Path(f"/proc/{r.pid}/status").read_text().splitlines()
                              if line.startswith("VmSize:"))) * 1024
                allocated = []
                try:
                    resource.prlimit(r.pid, resource.RLIMIT_AS, (vm + 65536, original[1]))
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
                y = r.run([(3, operation, v)])[0]["value"]
                expected = getattr(torch, name)(expected_input)
                inspect_result(r, y, expected, code, [root_meta])
                assert prod.physical(r, Memory, x, root_meta)[0] == raw
                r.run([(41, x), (41, v)])
                inspect_result(r, y, expected, code, [root_meta])
                r.run([(41, t) for t in allocated + [y]])
                finish(r, "resource-" + label)
                resources.append({"dtype": code, "operation": operation, "failed_attempt": attempt,
                                  "limit_bytes": vm + 65536, "status": 3, "owner_unchanged": True,
                                  "identical_request_recovered": True, "request_sha256": sha(packet)})
        inputs.close(); outputs.close()
        assert len(rows) == 844 and len(mutation_rows) == 4 and len(resources) == 4 and len(transports) == 12
        assert sha((a.build / "runtime.hepta").read_bytes()) == source_hash
        assert sha((a.build / "heptatorch").read_bytes()) == image_hash
        return {"schema": "heptatorch.half-view-arithmetic-qualification.v1", "status": "SCOPED_PASS",
                "source_sha256": source_hash, "native_sha256": image_hash,
                "source_admission": admission, "cold_build_receipt_sha256": receipts, "objects": objects,
                "oracle_checks": provenance, "case_count": len(rows), "cases": rows,
                "elements": sum(row["elements"] for row in rows),
                "exact_non_nan_words": sum(row["exact_non_nan_words"] for row in rows),
                "mutation_controls": mutation_rows, "resource_controls": resources,
                "transports": transports, "protocol_frames": sum(row["frames"] for row in transports),
                "oracle_inputs_sha256": sha((a.output / "oracle-inputs.bin").read_bytes()),
                "oracle_outputs_sha256": sha((a.output / "oracle-outputs.bin").read_bytes()),
                "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    finally:
        inputs.close(); outputs.close()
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
        print(json.dumps({key: report[key] for key in ("status", "case_count", "elements", "protocol_frames", "native_sha256")}))
    except BaseException:
        if args.output.is_dir():
            save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
