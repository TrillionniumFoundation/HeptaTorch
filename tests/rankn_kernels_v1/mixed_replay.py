#!/usr/bin/env python3
"""Read every mixed-chain frame and Owner without importing its live producer.

Only pinned historical frame/Owner decoders and the pure cold-build binder are
imported. Expectations are independently enumerated signed64 mathematics.
"""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

REPO = Path(__file__).resolve().parents[2]
MASK = (1 << 64) - 1
RANKS = (0, 1, 4, 5, 63, 64)
PINS = {
    "tests/rankn_i64_reduce/replay.py": "5de3a9369b4b5abe2d0c4b9e6eb29724be95adfa7247eb09a4b11bd65363fee4",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_kernels_v1/build_binding.py": "3dccd96f0720982fb433fec265fac1348fe4ba879376706d04cb96c3f9a19f3d",
}
CLIENT_PIN = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative, name):
    path = REPO / relative
    need(sha(path.read_bytes()) == PINS[relative], "pinned independent reader " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def packet(commands):
    """Canonical encoder independent of the live wire implementation."""
    table, payload = bytearray(), bytearray()
    floor = 32 + 64 * len(commands)
    for record in commands:
        words = []
        for item in record:
            if isinstance(item, bytes):
                payload.extend(bytes((-(floor + len(payload))) % 8))
                words.append(floor + len(payload))
                payload.extend(item)
            else:
                words.append(item & MASK)
        table.extend(struct.pack("<8Q", *(words + [0] * (8 - len(words)))))
    return struct.pack("<8s3Q", b"HTORCH03", len(commands), floor + len(payload), 0) + table + payload


def ref(index):
    return 0xFE000000 | index


def i64_bytes(values):
    return b"".join((v & MASK).to_bytes(8, "little") for v in values)


def descriptor(shape, physical, *, dtype=2, offset=0, steps=None):
    return dict(dtype=dtype, shape=list(shape), offset=offset,
                strides=list(steps) if steps is not None else [math.prod(shape[i + 1:]) for i in range(len(shape))],
                storage_elements=len(physical) // (1 if dtype == 1 else 8), physical=physical)


def case_data(wire, rank, unary, bitwise):
    shape = [] if rank == 0 else [3] if rank == 1 else [2, 3] + [1] * (rank - 2)
    n = math.prod(shape)
    a_values = [-(1 << 63), -3, -1, 0, 2, (1 << 63) - 1][:n]
    b_values = [7, -8, 9, -10, 11, -12][:n]
    b_physical = [7, -10, -8, 11, 9, -12] if rank >= 2 else b_values
    b_steps = [1, 2] + [1] * (rank - 2) if rank >= 2 else [1] * rank
    target = [3] if rank == 0 else [shape[0] * 3] + shape[1:]
    guarded = lambda values: i64_bytes([101] + values + [-102])
    inputs = [descriptor(shape, guarded(a_values), offset=1),
              descriptor(shape, guarded(b_physical), offset=1, steps=b_steps),
              descriptor([], guarded([-(1 << 63) + 243]), offset=1),
              descriptor([2], guarded([target[0] - 1, 0]), offset=1),
              descriptor([], guarded([0]), offset=1)]
    signed_values = lambda desc: list(struct.unpack("<" + "q" * math.prod(desc["shape"]), wire.logical(desc)))
    need(signed_values(inputs[0]) == a_values and signed_values(inputs[1]) == b_values,
         "literal row-major inputs independently recovered through guarded addresses")
    wrap = lambda value: ((value + (1 << 63)) & MASK) - (1 << 63)
    joined = signed_values(inputs[0]) + signed_values(inputs[1]) + signed_values(inputs[0])
    unary_fn = {1: lambda v: -v, 2: abs, 3: lambda v: (v > 0) - (v < 0), 4: lambda v: ~v}[unary]
    transformed = [wrap(unary_fn(value)) for value in joined]
    mask = signed_values(inputs[2])[0]
    bit_fn = {1: lambda v: v & mask, 2: lambda v: v | mask, 3: lambda v: v ^ mask}[bitwise]
    bits = [wrap(bit_fn(value)) for value in transformed]
    width = math.prod(target[1:])
    selected = []
    for index in signed_values(inputs[3]):
        selected.extend(bits[index * width:(index + 1) * width])
    outputs = [descriptor(target, i64_bytes(joined)), descriptor(target, i64_bytes(transformed)),
               descriptor(target, i64_bytes(bits)), descriptor(target, bytes(int(v > 0) for v in bits), dtype=1),
               descriptor([2] + target[1:], i64_bytes(selected)), descriptor([], i64_bytes([wrap(sum(selected))]))]
    commands = []
    for desc in inputs:
        fields = [2, len(desc["shape"]), 1, desc["storage_elements"], *desc["shape"], *desc["strides"]]
        geometry = struct.pack("<" + "Q" * len(fields), *fields)
        commands.append((147, 1, 1, geometry, len(geometry), desc["physical"], len(desc["physical"]), 0))
    commands += [(156, 1, 2 if rank == 0 else 1, 3, struct.pack("<3Q", ref(1), ref(2), ref(1)), 0, 0, 0),
                 (157, 1, unary, ref(6)), (158, 1, bitwise, ref(7), ref(3)),
                 (153, 1, 5, ref(8), ref(5)), (154, 1, 1, ref(8), ref(4), 0), (148, 1, 1, ref(10))]
    for ordinal in range(6, 12):
        commands.extend([(147, 1, 2, ref(ordinal)), (147, 1, 3, ref(ordinal))])
    return inputs, outputs, commands


def physical(wire, memory, handle, desc, query=None, read=None):
    actual = memory.tensor(handle)
    for key in ("dtype", "shape", "strides", "offset"):
        need(actual[key] == desc[key], ("independent physical metadata", handle, key))
    need(bytes.fromhex(actual["physical_hex"]) == desc["physical"]
         and bytes.fromhex(actual["logical_hex"]) == wire.logical(desc)
         and actual["storage_bytes"] == len(desc["physical"])
         and actual["numel"] == math.prod(desc["shape"])
         and actual["version"] == 0 and actual["storage_references"] == 1,
         "whole physical Storage, guards, read-only input Version and logical addresses")
    if query is not None:
        words = [1, desc["dtype"], len(desc["shape"]), math.prod(desc["shape"]), desc["offset"],
                 desc["storage_elements"], actual["storage"], actual["version_handle"], 0, 0, 0, 0,
                 actual["geometry_hold"], actual["geometry_bytes"], *desc["shape"], *desc["strides"]]
        need(query == (147, handle, struct.pack("<" + "Q" * len(words), *words))
             and read == (147, handle, wire.logical(desc)),
             "literal query bytes bind physical Storage/Version/geometry; literal read bytes")
    return actual


def replay(native_path, build_report, binary):
    wire = load("tests/rankn_i64_reduce/replay.py", "mixed_archive_frames")
    observer = load("tests/rankn_tensor/observer.py", "mixed_archive_physical")
    binding = load("tests/rankn_kernels_v1/build_binding.py", "mixed_archive_build")
    bound = binding.bind_build(build_report, binary)
    native = json.loads((native_path / "report.json").read_text())
    need(native["status"] == "PASS_MIXED_KERNELS_NATIVE" and native["full_matrix"] is True
         and native["native_executed"] is True and native["actual_torch_reference"] is False
         and native["full_pytorch_rewrite_complete"] is False, "explicit complete native mathematical scope")
    for key, value in bound.items():
        if key != "report_path":
            need(native["identity"]["build"][key] == value, "exact complete build binding: " + key)
    need(json.loads((native_path / "inputs.json").read_text()) == native["identity"], "original native input identity")
    expected_sources = set(PINS) | {"tests/rankn_i64_reduce/qualify.py", "tests/rankn_i64_reduce/cases.py",
        "tests/differentiable_view_native_review/protocol.py", "tests/differentiable_view_native_review/owner_client.py",
        "tests/rankn_kernels_v1/mixed.py", "tests/rankn_kernels_v1/mixed_replay.py"}
    need(set(native["identity"]["sources"]) == expected_sources, "all retained producer and decoder sources")
    for relative, digest in native["identity"]["sources"].items():
        need(sha((native_path / "producer" / relative).read_bytes()) == digest,
             "exact original source bytes: " + relative)
        if relative in PINS:
            need(digest == PINS[relative], "fixed archived independent dependency")
    need(native["identity"]["sources"]["tests/differentiable_view_native_review/owner_client.py"] == CLIENT_PIN,
         "pinned actual EOF/transport observer")
    rows = [json.loads(line) for line in (native_path / "results.jsonl").read_text().splitlines()]
    order = [(r, u, b) for r in RANKS for u in range(1, 5) for b in range(1, 4)]
    need([row["id"] for row in rows] == [f"r{r:02d}-u{u}-b{b}" for r, u, b in order],
         "all 72 ordered cases without subset flags")
    need([run["name"] for run in native["runs"]] == [f"rank-{r:02d}" for r in RANKS], "six complete rank sessions")
    totals = dict(cases=0, frames=0, owner_observations=0, owner_bytes=0, rollback_bytes=0,
                  rejected_transactions=0, derived_results=0, logical_output_reads=0,
                  fresh_tensor_storage_versions=0, native_processes=0)
    pids = set()
    for rank, run in zip(RANKS, native["runs"]):
        directory = native_path / run["name"]
        requests = wire.split((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = wire.split((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        transport_raw = (directory / "transport/transport.json").read_bytes()
        transport = json.loads(transport_raw)
        observation = json.loads((directory / "observations.json").read_text())
        termination = json.loads((directory / "termination.json").read_text())
        need(len(requests) == len(responses) == len(observation["frames"]) == len(transport["rows"])
             == transport["frames"] == run["frames"] == 61, "all raw frames and transport rows")
        need(transport["pid"] == run["pid"] == termination["pid"] and type(run["pid"]) is int
             and run["pid"] > 0 and run["pid"] not in pids, "actual single PID per distinct rank process")
        pids.add(run["pid"])
        need(transport["exit_code"] == run["exit_code"] == termination["exit_code"] == 0
             and transport["executable_sha256"] == bound["native_sha256"]
             and transport["responses_before_stdin_eof"] is True
             and termination["stdout_EOF"] is termination["stderr_EOF"] is True
             and termination["pinned_owner_session_finish_returned"] is True
             and termination["owner_client_sha256"] == CLIENT_PIN
             and termination["transport_sha256"] == sha(transport_raw), "actual image, exit and recorded EOF predicates")
        for index, (request, response, record, row) in enumerate(zip(requests, responses, observation["frames"], transport["rows"])):
            need(record["frame"] == row["frame"] == index + 1 and row["pid"] == run["pid"]
                 and row["stdin_open"] is True and row["response_bytes"] == len(response)
                 and record["request_sha256"] == sha(request) and record["response_sha256"] == sha(response)
                 and record["commands"] == len(wire.request(request)), "every original frame/PID/byte count/stdin predicate")
        owners = observation["owners"]
        labels = {o["label"]: o for o in owners}
        need(len(labels) == len(owners) == run["owner_records"] == 84, "all 84 unique Owner observations")
        need({p.name for p in (directory / "owners").iterdir()} == {o["sha256"] + ".bin.gz" for o in owners},
             "every retained whole Owner file is accounted for")
        expected_labels, seen_handles, previous_end = set(), set(), None
        local_rollback = 0

        def frame(index, commands, status, label):
            need(requests[index] == packet(commands), (label, "every raw request byte including padding/reserved fields"))
            actual_status, records = wire.response(responses[index])
            record = observation["frames"][index]
            need(actual_status == record["observed_status"] == record["expected_status"] == status
                 and record["label"] == label, (label, "independent first-error status"))
            if not status:
                need(len(records) == len(commands) and [r[0] for r in records] == [c[0] for c in commands],
                     "complete ordered response records")
            return records

        need(frame(0, [], 0, "initialize") == [], "exact initialization request/response")
        for item, (unary, bitwise) in enumerate(itertools.product(range(1, 5), range(1, 4))):
            label = f"r{rank:02d}-u{unary}-b{bitwise}"
            inputs, expected, commands = case_data(wire, rank, unary, bitwise)
            base = 1 + 5 * item
            frame(base, commands + [(157, 1, 0, ref(6))], 7, label + "-invalid-unary")
            frame(base + 1, commands + [(155,)], 4, label + "-reserved-opcode")
            cache = {}

            def owner(suffix, expected_frame):
                name = label + suffix
                expected_labels.add(name)
                record = labels[name]
                need(record["frame"] == expected_frame and type(record["pointer"]) is int and record["pointer"] > 0
                     and record["file"] == "owners/" + record["sha256"] + ".bin.gz", "exact Owner boundary and identity")
                if record["sha256"] not in cache:
                    raw = gzip.decompress((directory / record["file"]).read_bytes())
                    need(sha(raw) == record["sha256"], "every complete immutable Owner digest")
                    cache[record["sha256"]] = raw
                raw = cache[record["sha256"]]
                need(len(raw) == record["length"], "complete Owner length")
                totals["owner_observations"] += 1
                totals["owner_bytes"] += len(raw)
                return record, raw, observer.Memory(raw)

            first_before = None
            for offset, suffix in enumerate(("-invalid-unary", "-reserved-opcode")):
                before, br, bm = owner(suffix + "-before", base + offset)
                after, ar, am = owner(suffix + "-after", base + offset + 1)
                recorded = observation["frames"][base + offset]
                need(br == ar and before["pointer"] == after["pointer"]
                     and before["length"] == after["length"] == recorded["owner_length"]
                     and recorded["owner_before_sha256"] == before["sha256"]
                     and recorded["owner_after_sha256"] == after["sha256"]
                     and recorded["rollback"] is True and recorded["readonly"] is False
                     and bm.live_tensor_count() == am.live_tensor_count() == 0
                     and not bm.geometry_holds() and not am.geometry_holds(), "exact entire committed Owner rollback")
                if first_before is None:
                    first_before = (before["pointer"], br)
                need(first_before == (before["pointer"], br), "both refusals preserve the same committed state")
                if previous_end is not None:
                    need(previous_end == (before["pointer"], br), "next case begins at previous fully released state")
                local_rollback += len(br)
                totals["rejected_transactions"] += 1
            records = frame(base + 2, commands, 0, label + "-chain")
            handles = [r[1] for r in records[:11]]
            need(len(set(handles)) == 11 and not (set(handles) & seen_handles)
                 and all(not r[2] and r[1] >> 24 & 255 == 1 for r in records[:11]),
                 "eleven fresh returned tensors with no published payload")
            seen_handles.update(handles)
            _, _, memory = owner("-success", base + 3)
            need(memory.live_tensor_count() == 11 and len(memory.geometry_holds()) == (7 if rank > 4 else 0),
                 "exact physical live population and private geometry count")
            tensors = [physical(wire, memory, h, d) for h, d in zip(handles[:5], inputs)]
            for index, (handle, desc) in enumerate(zip(handles[5:], expected)):
                tensors.append(physical(wire, memory, handle, desc, records[11 + 2 * index], records[12 + 2 * index]))
            for field in ("node", "storage", "version_handle"):
                need(len({t[field] for t in tensors}) == 11, "eleven distinct actual " + field)
            witness = [wire.owned_regions(memory, h) for h in handles[5:]]
            release_inputs = [(147, 1, 5, h) for h in handles[:5]]
            for handle in handles[5:]:
                release_inputs += [(147, 1, 2, handle), (147, 1, 3, handle)]
            survivors = frame(base + 3, release_inputs, 0, label + "-release-inputs")
            need(survivors[:5] == [(147, 1, b"")] * 5, "exact five successful input releases")
            _, _, surviving = owner("-inputs-released", base + 4)
            need(surviving.live_tensor_count() == 6
                 and len(surviving.geometry_holds()) == (5 if rank > 4 else 0), "six independently owned surviving outputs")
            for index, (handle, desc) in enumerate(zip(handles[5:], expected)):
                physical(wire, surviving, handle, desc, survivors[5 + 2 * index], survivors[6 + 2 * index])
            need(witness == [wire.owned_regions(surviving, h) for h in handles[5:]],
                 "all output-owned bytes unchanged when every input dies")
            released = frame(base + 4, [(147, 1, 5, h) for h in handles[5:]], 0, label + "-release-outputs")
            need(released == [(147, 1, b"")] * 6, "exact six successful output releases")
            final_record, final_raw, final = owner("-released", base + 5)
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no public or private geometry leak")
            previous_end = (final_record["pointer"], final_raw)
            result = rows[totals["cases"]]
            need(result["status"] == "PASS" and result["input_handles"] == handles[:5]
                 and result["output_handles"] == handles[5:]
                 and (result["rank"], result["unary"], result["bitwise"]) == (rank, unary, bitwise)
                 and result["expected_output_logical_hex"] == [wire.logical(d).hex() for d in expected]
                 and result["guarded_input_storage_equals_creation_payload"] is True
                 and result["input_versions_zero"] is True
                 and result["fresh_tensor_storage_version_count"] == 11
                 and result["full_owner_snapshots"] == 7, "reported case agrees with independent complete replay")
            totals["cases"] += 1
            totals["derived_results"] += 6
            totals["logical_output_reads"] += 12
            totals["fresh_tensor_storage_versions"] += 11
        need(expected_labels == set(labels) and observation["readonly_bytes"] == 0
             and observation["rollback_bytes"] == run["rollback_bytes"] == local_rollback,
             "all Owner records and all rollback bytes independently accounted for")
        totals["rollback_bytes"] += local_rollback
        totals["frames"] += len(requests)
        totals["native_processes"] += 1
    expected_counts = dict(cases=72, frames=366, owner_observations=504, rejected_transactions=144,
                           derived_results=432, logical_output_reads=864, fresh_tensor_storage_versions=792,
                           native_processes=6)
    for key, value in expected_counts.items():
        need(totals[key] == native[key] == value, "fixed complete population " + key)
    need(totals["rollback_bytes"] == native["rollback_bytes"], "all raw rollback lengths")
    return dict(schema="heptatorch.kernels1466-mixed-replay.v1", status="PASS_MIXED_KERNELS_COMPLETE_REPLAY",
                **totals, source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                reader_sha256=sha(Path(__file__).read_bytes()), native_report_sha256=sha((native_path / "report.json").read_bytes()),
                every_raw_request_byte_checked=True, all_transport_rows_checked=True,
                all_complete_owner_observations_checked=True, runtime_executed=False,
                live_producer_imported=False, actual_torch_reference=False,
                expectation="independent elementary signed64 math and explicit address enumeration",
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run without optimization")
    result = replay(args.native, args.build_report, args.binary)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
