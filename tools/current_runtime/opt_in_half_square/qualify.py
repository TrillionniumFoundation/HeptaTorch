#!/usr/bin/env python3
"""Execute Half square against pinned Torch, exact integer squares, and its native parent."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
PARENT_IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def pack(values):
    return struct.pack("<" + "H" * len(values), *values)


def exact_square(word, dtype):
    """Square an exact integer significand and round once to the target format."""
    fraction_bits, exponent_bits, bias = (10, 5, 15) if dtype == 5 else (7, 8, 127)
    magnitude = word & 0x7fff
    infinity = ((1 << exponent_bits) - 1) << fraction_bits
    if magnitude > infinity:
        return None  # NaN payloads and vector/tail rules come from independent Torch.
    if magnitude in (0, infinity):
        return magnitude
    exponent, fraction = divmod(magnitude, 1 << fraction_bits)
    significand = fraction + ((1 << fraction_bits) if exponent else 0)
    power = 2 * ((exponent if exponent else 1) - bias - fraction_bits)
    numerator = significand * significand
    highest = numerator.bit_length() - 1 + power
    quantum = max(highest, 1 - bias) - fraction_bits
    shift = quantum - power
    if shift > 0:
        rounded, remainder = divmod(numerator, 1 << shift)
        halfway = 1 << (shift - 1)
        rounded += remainder > halfway or (remainder == halfway and rounded & 1)
    else:
        rounded = numerator << -shift
    exponent = quantum + fraction_bits
    if rounded >= 1 << (fraction_bits + 1):
        rounded >>= 1
        exponent += 1
    if exponent > bias:
        return infinity
    if rounded < 1 << fraction_bits:
        return rounded
    return ((exponent + bias) << fraction_bits) | (rounded - (1 << fraction_bits))


def check_exact_squares(raw, expected, dtype):
    count = 0
    for (word,), (answer,) in zip(struct.iter_unpack("<H", raw), struct.iter_unpack("<H", expected)):
        wanted = exact_square(word, dtype)
        if wanted is not None:
            assert answer == wanted, (dtype, hex(word), hex(answer), hex(wanted))
            count += 1
    return count


def geometries():
    yield {"name": "scalar", "backing": 3, "shape": (), "strides": (), "offset": 1}
    yield {"name": "vector-gap", "backing": 40, "shape": (13,), "strides": (3,), "offset": 1}
    yield {"name": "offset-matrix", "backing": 50, "shape": (3, 7), "strides": (9, 1), "offset": 2}
    yield {"name": "overlap", "backing": 14, "shape": (3, 5), "strides": (2, 1), "offset": 1}
    yield {"name": "broadcast", "backing": 6, "shape": (3, 4), "strides": (1, 0), "offset": 1}
    yield {"name": "singleton-transpose", "backing": 16, "shape": (2, 1, 5), "strides": (1, 19, 2), "offset": 1}
    yield {"name": "channels-last-singleton", "backing": 25, "shape": (1, 3, 1, 7), "strides": (21, 1, 21, 3), "offset": 1}
    for shape in ((2, 3), (2, 33), (2, 3, 5), (2, 3, 17), (2, 3, 5, 7), (2, 3, 4, 5)):
        rank = len(shape)
        for permutation in itertools.permutations(range(rank)):
            strides = [0] * rank
            step = 1
            for axis in reversed(permutation):
                strides[axis] = step
                step *= shape[axis]
            yield {"name": "dense-permutation", "backing": step,
                   "shape": shape, "strides": tuple(strides), "offset": 0}
    for shape, stride in (((0,), (3,)), ((2, 0), (5, 1)), ((0, 3, 2), (7, 2, 1)),
                          ((2, 0, 3, 4), (40, 12, 4, 1)), ((1, 1, 0, 3), (9, 9, 3, 1))):
        yield {"name": "empty-preserve-cast", "backing": 8, "shape": shape,
               "strides": stride, "offset": 1}


def admit(a, projection, source_admission=None):
    parent = a.parent_source.read_bytes()
    candidate = (a.build / "runtime.hepta").read_bytes()
    report = (source_admission(parent, candidate) if source_admission else
              projection.verify(parent, candidate))
    if source_admission is None:
        assert sha(parent) == projection.PARENT
    assert candidate == (a.second_build / "runtime.hepta").read_bytes()
    assert sha(a.parent.read_bytes()) == PARENT_IMAGE
    image = (a.build / "heptatorch").read_bytes()
    assert image == (a.second_build / "heptatorch").read_bytes()
    objects = [{p.name: sha(p.read_bytes()) for p in build.glob("*.o")}
               for build in (a.build, a.second_build)]
    assert len(objects[0]) == 16 and objects[0] == objects[1]
    receipts = []
    for path in (a.build, a.second_build):
        receipt = json.loads((path / "build.json").read_bytes())
        assert receipt["status"] == "PASS_NATIVE_BUILD_ONLY"
        assert receipt["source_sha256"] == sha(candidate)
        assert receipt["native_sha256"] == sha(image)
        assert receipt["compiler_sha256"] == COMPILER and receipt["linker_sha256"] == LINKER
        assert receipt["objects_reused"] is False and receipt["all_inputs_unchanged"] is True
        assert receipt["link_exit"] == 0 and len(receipt["units"]) == 16
        for process in receipt["processes"]:
            assert process["exit_code"] == 0
            assert process["stdout_EOF"] and process["stderr_EOF"]
        receipts.append(sha((path / "build.json").read_bytes()))
    return report, sha(candidate), sha(image), objects[0], receipts


def run(a, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    assert sys.flags.isolated and os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    projection = load(HERE / "project.py", "half_square_project")
    source_report, source_digest, image_digest, objects, receipts = admit(a, projection, source_admission)
    rt = HERE.parent
    prod = load(rt / "opt_in_integral_prod/qualify.py", "half_square_product")
    life = load(rt / "opt_in_count_nonzero/lifecycle.py", "half_square_lifecycle")
    count = load(rt / "opt_in_count_nonzero/qualify.py", "half_square_count")
    previous = load(rt / "opt_in_round_rne/qualify.py", "half_square_round")
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py", "half_square_wire", prod.WIRE)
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
    # These streams contain the actual oracle inputs/outputs, not native-derived expectations.
    oracle_inputs = (a.output / "oracle-inputs.bin").open("xb")
    oracle_outputs = (a.output / "oracle-outputs.bin").open("xb")
    sessions, rows, controls, resources, frames, regressions = [], [], [], [], {}, []
    scalar_tail_rows = []

    def session(path, name):
        s = wire.Session(path, directory=a.output / name)
        count.initialize(prod, wire, s, Memory, life)
        sessions.append(s)
        return s

    def logical(s, token, n, width):
        chunks = []
        for start in range(0, max(1, n), 1024):
            size = min(1024, n - start)
            record = s.run([(98, token, start, size)])[0]
            assert record["value"] == size and len(record["payload"]) == size * width
            chunks.append(record["payload"])
        return b"".join(chunks)

    def result(s, token, expected, code, parents):
        meta = prod.meta(wire, s, token)
        actual, node = prod.physical(s, Memory, token, meta)
        want = bytes(expected.untyped_storage())
        want_logical = bytes(expected.contiguous().untyped_storage())
        assert meta["rank"] == expected.ndim and meta["numel"] == expected.numel()
        assert tuple(meta["shape"][:expected.ndim]) == tuple(expected.shape)
        assert tuple(meta["strides"][:expected.ndim]) == expected.stride(), (code, meta, expected.stride())
        assert meta["storage_bytes"] == len(want) and actual == want, (code, tuple(expected.shape), actual[:80].hex(), want[:80].hex())
        assert node[72] == code and node[51] == node[5] == 0
        assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        gathered = logical(s, token, expected.numel(), expected.element_size())
        assert gathered == want_logical
        return meta, actual, gathered

    def reference_row(code, label, tensor, expected):
        raw = bytes(tensor.untyped_storage())
        want = bytes(expected.untyped_storage())
        logical_input = bytes(tensor.contiguous().untyped_storage())
        logical_expected = bytes(expected.contiguous().untyped_storage())
        finite_count = check_exact_squares(logical_input, logical_expected, code)
        input_at, output_at = oracle_inputs.tell(), oracle_outputs.tell()
        oracle_inputs.write(struct.pack("<Q", len(raw)) + raw)
        oracle_outputs.write(struct.pack("<Q", len(want)) + want)
        oracle_inputs.flush(); oracle_outputs.flush()
        return {"dtype": code, "case": label, "shape": list(tensor.shape),
                "input_strides": list(tensor.stride()), "output_strides": list(expected.stride()),
                "elements": tensor.numel(), "input_offset": input_at, "output_offset": output_at,
                "input_bytes": len(raw), "output_bytes": len(want),
                "input_sha256": sha(raw), "output_sha256": sha(want),
                "exact_integer_square_elements": finite_count}

    def check_case(s, p, code, label, expected_input, input_handles, parent_handles):
        expected = torch.square(expected_input)
        row = reference_row(code, label, expected_input, expected)
        x, px = input_handles[0], parent_handles[0]
        metadata = [prod.meta(wire, s, h) for h in input_handles]
        snapshots = [prod.physical(s, Memory, h, m) for h, m in zip(input_handles, metadata)]
        assert tuple(metadata[0]["shape"][:expected_input.ndim]) == tuple(expected_input.shape)
        assert tuple(metadata[0]["strides"][:expected_input.ndim]) == expected_input.stride()
        assert snapshots[0][0] == bytes(expected_input.untyped_storage())
        p.error([(3, 16, px)], 7)
        p.run([(41, h) for h in parent_handles])
        y = s.run([(3, 16, x)])[0]["value"]
        result(s, y, expected, code, metadata)
        assert all(prod.meta(wire, s, h) == m and prod.physical(s, Memory, h, m) == snap
                   for h, m, snap in zip(input_handles, metadata, snapshots))
        # Success followed by a stale handle must undo all allocations/owner changes.
        s.error([(3, 16, x), (3, 16, 0)], 1)
        s.run([(41, h) for h in input_handles])
        result(s, y, expected, code, metadata)
        s.run([(41, y)])
        row.update(parent_status=7, fresh_storage_version=True, input_unchanged=True,
                   output_survives_input_release=True, transaction_rollback=True)
        rows.append(row)

    try:
        for code, dtype, infinity in ((5, torch.float16, 0x7c00), (6, torch.bfloat16, 0x7f80)):
            s = session(a.build / "heptatorch", "native-" + str(code))
            p = session(a.parent, "parent-" + str(code))
            special = [0, 0x8000, 1, 0x8001, infinity - 1, infinity, infinity | 0x8000,
                       infinity + 1, (infinity + 1) | 0x8000, infinity + 3,
                       (infinity + 3) | 0x8000, infinity + 49, 0xffff]
            special += ([0x4000, 0xc200, 0x3800, 0xb800] if code == 5 else
                        [0x4000, 0xc040, 0x3f00, 0xbf00])

            def direct(label, shape, values):
                raw = pack(values)
                tensor = (torch.frombuffer(bytearray(raw), dtype=dtype).reshape(shape) if raw else
                          torch.empty(shape, dtype=dtype))
                x = prod.create(wire, s, code, shape, raw)
                px = prod.create(wire, p, code, shape, raw)
                check_case(s, p, code, label, tensor, [x], [px])

            for start in range(0, 65536, 1024):
                direct("exhaustive-bit-patterns", (1024,), list(range(start, start + 1024)))
            # Every encoding also enters the actual scalar loop: no full 32-lane block.
            # Group reads/releases in one frame; the full owner controls below remain separate.
            for start in range(0, 65536, 31):
                words = list(range(start, min(start + 31, 65536)))
                raw = pack(words)
                tensor = torch.frombuffer(bytearray(raw), dtype=dtype)
                expected = torch.square(tensor)
                row = reference_row(code, "exhaustive-scalar-tail", tensor, expected)
                x = prod.create(wire, s, code, (len(words),), raw)
                records = s.run([(13, x), (3, 16, x), (98, wire.reference(2), 0, len(words)),
                                 (13, wire.reference(2)), (98, x, 0, len(words)),
                                 (41, x), (41, wire.reference(2))])
                before, after = wire.meta(records[0]), wire.meta(records[3])
                assert records[2]["payload"] == bytes(expected.untyped_storage())
                assert records[2]["value"] == records[4]["value"] == len(words)
                assert records[4]["payload"] == raw
                assert after["rank"] == 1 and after["numel"] == len(words)
                assert after["shape"][0] == len(words) and after["strides"][0] == 1
                assert after["storage_bytes"] == 2 * len(words)
                assert after["requires_grad"] == after["storage_offset"] == after["version"] == 0
                assert after["storage_id"] != before["storage_id"]
                assert after["version_id"] != before["version_id"]
                row.update(fresh_storage_version=True, input_unchanged=True)
                scalar_tail_rows.append(row)
            for n in (0, 1, 2, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129):
                direct("vector-tail", (n,), [special[i % len(special)] for i in range(n)])
            for word in special:
                direct("scalar-special", (), [word])
            for shape in ((2, 3), (1, 7), (7, 1), (2, 3, 5), (2, 3, 5, 7), (1, 3, 1, 7),
                          (0, 3), (3, 0), (2, 0, 5), (2, 0, 3, 4), (1, 1, 1, 1)):
                direct("rank-and-empty", shape, [special[i % len(special)] for i in range(math.prod(shape))])

            for index, geometry in enumerate(geometries()):
                save(a.output / "current-fixture.json", {"dtype": code, "geometry": geometry})
                shape, strides, offset = geometry["shape"], geometry["strides"], geometry["offset"]
                f32 = torch.zeros(geometry["backing"], dtype=torch.float32)
                view = torch.as_strided(f32, shape, strides, offset)
                tensor = view.to(dtype=dtype, memory_format=torch.preserve_format)
                values = [special[(i + index) % len(special)] for i in range(tensor.numel())]
                if values:
                    tensor.view(torch.uint16).copy_(torch.tensor(values, dtype=torch.uint16).reshape(shape))
                rank = len(shape)
                cfg = struct.pack("<10Q", rank, *shape, *([0] * (4 - rank)),
                                  *strides, *([0] * (4 - rank)), offset)
                handles = []
                for sess in (s, p):
                    base = sess.run([wire.tensor((geometry["backing"],), [0.0] * geometry["backing"])])[0]["value"]
                    v = sess.run([(111, base, wire.Payload(cfg), 80)])[0]["value"]
                    h = sess.run([(108, v, code, 0, 0)])[0]["value"]
                    for start in range(0, len(values), 128):
                        sess.run([(12, h, i, values[i]) for i in range(start, min(len(values), start + 128))])
                    handles.append([h, v, base])
                check_case(s, p, code, "preserve-cast-" + geometry["name"], tensor, *handles)

            # A full bounded tensor independently tests the global constructor capacity.
            n = 262144
            direct("constructor-capacity", (64, 64, 64), [special[i % len(special)] for i in range(n)])
            raw = pack(special)
            x = prod.create(wire, s, code, (len(special),), raw)
            meta = prod.meta(wire, s, x)
            records = s.run([(3, 16, x), (3, 16, wire.reference(1))])
            first, second = [r["value"] for r in records]
            expected = torch.square(torch.frombuffer(bytearray(raw), dtype=dtype))
            second_expected = torch.square(expected)
            assert bytes(second_expected.untyped_storage()) != bytes(expected.untyped_storage())
            first_meta, _, _ = result(s, first, expected, code, [meta])
            result(s, second, second_expected, code, [meta, first_meta])
            s.run([(41, x), (41, first)])
            result(s, second, second_expected, code, [meta, first_meta])
            s.run([(41, second)])
            s.error([(3, 16, second)], 1)
            controls.append({"dtype": code, "same_frame_chain": True, "chain_changes_finite_values": True, "stale_token": True})
            # Existing Half operators continue through the byte-identical fallback.
            retained_values = [-2.5, -1.0, -0.0, 0.0, 1.5, float("inf"), -float("inf")]
            retained_input = torch.tensor(retained_values, dtype=dtype)
            retained_raw = bytes(retained_input.untyped_storage())
            for operation, name in ((5, "relu"), (6, "neg"), (27, "round")):
                expected = getattr(torch, name)(retained_input)
                digests = []
                for sess in (s, p):
                    retained = prod.create(wire, sess, code, (len(retained_values),), retained_raw)
                    retained_meta = prod.meta(wire, sess, retained)
                    answer = sess.run([(3, operation, retained)])[0]["value"]
                    _, raw_answer, _ = result(sess, answer, expected, code, [retained_meta])
                    digests.append(sha(raw_answer))
                    sess.run([(41, retained), (41, answer)])
                assert digests[0] == digests[1]
                regressions.append({"dtype": code, "operation": name, "output_sha256": digests[0]})
            if code == 5:
                for retained_code, retained_dtype in ((0, torch.float32), (4, torch.float64)):
                    retained_input = torch.tensor(retained_values, dtype=retained_dtype)
                    retained_raw = bytes(retained_input.untyped_storage())
                    expected = torch.square(retained_input)
                    digests = []
                    for sess in (s, p):
                        retained = prod.create(wire, sess, retained_code, (len(retained_values),), retained_raw)
                        retained_meta = prod.meta(wire, sess, retained)
                        answer = sess.run([(3, 16, retained)])[0]["value"]
                        _, raw_answer, _ = result(sess, answer, expected, retained_code, [retained_meta])
                        digests.append(sha(raw_answer))
                        sess.run([(41, retained), (41, answer)])
                    assert digests[0] == digests[1]
                    regressions.append({"dtype": retained_code, "operation": "square", "output_sha256": digests[0]})
            frames[str(code)] = {"native": s.frames, "parent": p.frames}
            previous.finish(s, life, Memory); previous.finish(p, life, Memory)

            # Real OS allocation refusal; the exact request succeeds after restoring RLIMIT_AS.
            r = session(a.build / "heptatorch", "resource-" + str(code))
            n = 32768
            raw = pack([special[i % len(special)] for i in range(n)])
            x = prod.create(wire, r, code, (128, 256), raw)
            meta = prod.meta(wire, r, x)
            packet = wire.packet([(3, 16, x)])
            original_limit = resource.prlimit(r.pid, resource.RLIMIT_AS)
            vm = int(next(line.split()[1] for line in Path(f"/proc/{r.pid}/status").read_text().splitlines()
                          if line.startswith("VmSize:"))) * 1024
            limited = vm + 1024 * 1024
            allocated = []
            try:
                resource.prlimit(r.pid, resource.RLIMIT_AS, (limited, original_limit[1]))
                for attempt in range(128):
                    before = r.owner()
                    status, records = wire.parse(r.exchange(packet))
                    if status:
                        assert status == 3 and records == [] and r.owner() == before
                        break
                    assert len(records) == 1
                    allocated.append(records[0]["value"])
                else:
                    raise AssertionError("no physical allocation refusal")
            finally:
                if r.poll() is None:
                    resource.prlimit(r.pid, resource.RLIMIT_AS, original_limit)
            y = r.run([(3, 16, x)])[0]["value"]
            expected = torch.square(torch.frombuffer(bytearray(raw), dtype=dtype).reshape(128, 256))
            result(r, y, expected, code, [meta])
            assert prod.meta(wire, r, x) == meta and prod.physical(r, Memory, x, meta)[0] == raw
            r.run([(41, x)])
            result(r, y, expected, code, [meta])
            r.run([(41, token) for token in allocated + [y]])
            cleanup = previous.finish(r, life, Memory)
            resources.append({"dtype": code, "failed_attempt": attempt, "limit_bytes": limited,
                              "status": 3, "owner_unchanged": True, "identical_request_recovered": True,
                              "request_sha256": sha(packet), "frames": r.frames, "cleanup": cleanup})

        oracle_inputs.close(); oracle_outputs.close()
        exhaustive = [row for row in rows if row["case"] == "exhaustive-bit-patterns"]
        assert sum(r["elements"] for r in exhaustive) == 2 * 65536
        assert all(sum(r["elements"] for r in exhaustive if r["dtype"] == dtype) == 65536 for dtype in (5, 6))
        assert all(sum(r["elements"] for r in scalar_tail_rows if r["dtype"] == dtype) == 65536 for dtype in (5, 6))
        report = {"schema": "heptatorch.half-square-qualification.v1", "status": "SCOPED_PASS",
                  "source_sha256": source_digest, "native_sha256": image_digest,
                  "source_admission": source_report, "cold_build_receipt_sha256": receipts,
                  "object_sha256": objects, "profile": "AVX2; Torch threads=1",
                  "oracle_checks": provenance, "case_count": len(rows) + len(scalar_tail_rows),
                  "owner_case_count": len(rows), "scalar_tail_case_count": len(scalar_tail_rows),
                  "elements": sum(r["elements"] for r in rows + scalar_tail_rows),
                  "complete_bit_patterns_per_dtype": 65536, "cases": rows,
                  "complete_scalar_tail_bit_patterns_per_dtype": 65536,
                  "scalar_tail_cases": scalar_tail_rows,
                  "exact_integer_square_elements": sum(r["exact_integer_square_elements"] for r in rows + scalar_tail_rows),
                  "controls": controls, "resource_controls": resources, "frames": frames,
                  "retained_regressions": regressions,
                  "oracle_inputs_sha256": sha((a.output / "oracle-inputs.bin").read_bytes()),
                  "oracle_outputs_sha256": sha((a.output / "oracle-outputs.bin").read_bytes()),
                  "canonical_credit": False, "full_pytorch_rewrite_complete": False}
        # Recheck immutable source/image after all actual native execution.
        assert sha((a.build / "runtime.hepta").read_bytes()) == source_digest
        assert sha((a.build / "heptatorch").read_bytes()) == image_digest
        return report
    finally:
        oracle_inputs.close(); oracle_outputs.close()
        for s in sessions:
            if s.poll() is None:
                s.close_input()
                s.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-source", "build", "second-build", "install-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    try:
        report = run(a)
        save(a.output / "result.json", report)
        print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256", "case_count", "elements")}, sort_keys=True))
    except BaseException:
        if a.output.is_dir():
            save(a.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
