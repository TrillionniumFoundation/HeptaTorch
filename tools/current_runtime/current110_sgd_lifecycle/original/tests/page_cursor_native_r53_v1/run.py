#!/usr/bin/env python3
"""Finite native page-boundary and owned graph regression with exact replay."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import struct
import sys
import time
import weakref

BOUNDARIES = (254, 255, 256, 257, 510, 511, 512, 513, 1023, 1024, 1025)
CASES = tuple((source, target, rank)
              for source, target in (("float32", None), ("float64", None),
                                     ("float16", "float32"), ("bfloat16", "float32"),
                                     ("complex64", "complex128"), ("complex128", "complex64"))
              for rank in (1, 5))
NATIVE_SHA256 = (
    "3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72",
    "7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505",
)


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def nested(values, rank):
    result = values
    for _ in range(rank - 1):
        result = [result]
    return result


def flatten(value):
    if isinstance(value, list):
        return [x for item in value for x in flatten(item)]
    return [value]


def stats(session):
    row = session.native.command(54)
    need(row.opcode == 54 and len(row.payload) == 96, "complete native object statistics")
    return struct.unpack("<12Q", row.payload)


def pad_history(session, target, reference):
    before = stats(session)
    need(before[11] <= target, "case exceeded declared descriptor boundary")
    count = before[11]
    while count < target:
        batch = min(256, target - count)
        commands = []
        for i in range(batch):
            commands.extend(((38, 0, 0, 0, 0, 0, 0, 0), (41, reference(2 * i + 1))))
        rows = session.native.request(commands)
        need(len(rows) == 2 * batch, "all construction and release results")
        for created, released in zip(rows[::2], rows[1::2]):
            need(created.opcode == 38 and not created.payload and created.value >> 32
                 and (created.value >> 24) & 255 == 1, "valid filler native handle")
            need(released.opcode == 41 and released.value == 1 and not released.payload,
                 "filler release result")
        count += batch
        need(stats(session)[11] == count, "precise native descriptor count after filler batch")
    result = stats(session)
    need(result[11] == target, "exact observed native page boundary")
    return result


def frames(directory, native):
    terminal = json.loads((directory / "transport.json").read_bytes())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and terminal["error"] is None and not terminal["cleanup_errors"]
         and terminal["automatic_request_retry"] is False, "clean stopped native transport")
    need(terminal["binary_before"] == terminal["binary_after"] == native,
         "native executable unchanged across transport")
    need(terminal["attempted_frames"] == terminal["completed_frames"],
         "every attempted frame completed")
    for name, key in (("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")):
        raw = (directory / name).read_bytes()
        need(raw == b"" and pin(raw) == terminal[key], "empty original native " + name)
    events_raw = (directory / "frames.jsonl").read_bytes()
    need(pin(events_raw) == terminal["frames.jsonl"], "complete event log pin")
    events = [json.loads(line) for line in events_raw.splitlines()]
    need(len(events) == terminal["completed_frames"], "all native event rows")
    result = {"frame_count": len(events)}
    for label, magic in (("request", b"HTOWNR01"), ("response", b"HTOWNS01")):
        name = label + "s.frames.bin"
        raw = (directory / name).read_bytes()
        need(pin(raw) == terminal[name], "complete original " + label + " stream pin")
        offset, bodies = 0, []
        for ordinal, event in enumerate(events, 1):
            need(event["frame"] == ordinal and offset + 16 <= len(raw), "frame ordering and envelope")
            envelope, size = struct.unpack_from("<8sQ", raw, offset)
            need(envelope == magic and 32 <= size <= 1 << 20, "native envelope and body extent")
            end = offset + 16 + size
            need(end <= len(raw), "complete original frame body")
            need(pin(raw[offset:end]) == event[label], "frame byte custody")
            body = raw[offset + 16:end]
            if label == "response":
                status, = struct.unpack_from("<Q", body, 24)
                need(event["status"] == status, "native refusal status custody")
            bodies.append(body)
            offset = end
        need(offset == len(raw), "no uncaptured trailing frames or bytes")
        result[label] = {"bodies": bodies, "pin": pin(raw)}
    return result

def late_page_owners(ht, session, source, target, rank, values, seed_values):
    """A new graph after page four requires scanning owners beyond the first page."""
    before = stats(session)
    need(before[11] >= 1025, "late graph starts after the declared page boundaries")
    x = session.tensor(nested(values, rank), dtype=source, requires_grad=True)
    y = x * x if target is None else x.to(dtype=target)
    seed = session.tensor(nested(seed_values, rank), dtype=source if target is None else target)
    node = y.grad_fn
    need(node is not None and node._lease is not None, "late owned native graph Node")
    edges = node.next_functions
    leaf = edges[0][0]
    need(len(edges) == (2 if target is None else 1) and leaf is not None
         and leaf._lease is not None and all(parent is leaf and index == 0 for parent, index in edges),
         "late native accumulator edges")
    del edges
    node_weak, leaf_weak = weakref.ref(node), weakref.ref(leaf)
    need(session.native._graph_probe(node._lease, 2)
         and session.native._graph_probe(leaf._lease, 2), "live graph owners on the later descriptor page")
    need(y.grad_fn is node, "late held Node identity")
    after_creation = stats(session)
    need(after_creation[11] > before[11], "late graph has newly allocated native descriptors")
    y.backward(seed, retain_graph=True)
    gradient = x.grad
    need(gradient is not None, "late native backward gradient")
    actual = flatten(gradient.tolist())
    expected = [4.0, -12.0] if target is None else seed_values
    need(actual == expected, "late native backward values")
    result = {"historical_descriptors_before_creation": before[11],
              "new_descriptors_begin_on_page_index_at_least": (before[11] + 1) // 256,
              "statistics_after_creation": list(after_creation),
              "node_type": type(node).__name__, "leaf_type": type(leaf).__name__,
              "node_external_owner_before_release": True, "leaf_external_owner_before_release": True,
              "node_identity_preserved": True, "gradient_bytes": gradient.to_bytes().hex(),
              "gradient_values": [[v.real, v.imag] if isinstance(v, complex) else v for v in actual]}
    gradient.release()
    seed.release()
    y.release()
    need(not session.native._graph_probe(node._lease, 2), "late graph output owner released")
    x.release()
    del gradient, seed, y, x, node
    gc.collect()
    need(node_weak() is None, "late output Node collected")
    need(not session.native._graph_probe(leaf._lease, 2), "late graph leaf owner released")
    del leaf
    gc.collect()
    need(leaf_weak() is None, "late leaf Node collected")
    result.update(node_external_owner_after_release=False, leaf_external_owner_after_release=False,
                  output_node_collected=True, leaf_node_collected=True, native_audit=session.audit())
    return result


def capture_case(ht, binary, expected_sha, directory, source_name, target_name, rank):
    source, target = getattr(ht, source_name), None if target_name is None else getattr(ht, target_name)
    complex_input = source_name.startswith("complex")
    values = [2 + 1j, -3 + 2j] if complex_input else [2.0, -3.0]
    seed_values = [1 + 2j, 2 - 1j] if complex_input else [1.0, 2.0]
    observed = {"source_dtype": source_name, "target_dtype": target_name, "rank": rank,
                "boundaries": [], "retained_backward": []}
    with ht.TensorSession(binary, expected_sha256=expected_sha, trace_directory=directory) as session:
        x = session.tensor(nested(values, rank), dtype=source, requires_grad=True)
        y = x * x if target is None else x.to(dtype=target)
        seed = session.tensor(nested(seed_values, rank), dtype=source if target is None else target)
        node = y.grad_fn
        need(node is not None and node._lease is not None, "owned native output graph Node")
        edges = node.next_functions
        need(len(edges) == (2 if target is None else 1), "native graph edge arity")
        leaf = edges[0][0]
        need(leaf is not None and leaf._lease is not None
             and all(parent is leaf and index == 0 for parent, index in edges),
             "held native accumulator identity")
        del edges
        node_weak, leaf_weak = weakref.ref(node), weakref.ref(leaf)
        observed["node_type"] = type(node).__name__
        observed["leaf_type"] = type(leaf).__name__
        for boundary in BOUNDARIES:
            at_boundary = pad_history(session, boundary, ht.reference)
            node_owner = session.native._graph_probe(node._lease, 2)
            leaf_owner = session.native._graph_probe(leaf._lease, 2)
            node_live = session.native._graph_probe(node._lease, 3)
            leaf_live = session.native._graph_probe(leaf._lease, 3)
            need(node_owner and leaf_owner and node_live and leaf_live,
                 "native graph ownership and liveness at descriptor boundary")
            need(y.grad_fn is node, "held output Node identity across descriptor page boundary")
            after_query = stats(session)
            need(after_query[11] == boundary + 1, "exact descriptor allocated by public Node getter")
            observed["boundaries"].append({
                "historical_descriptors": boundary, "stats_before_getter": list(at_boundary),
                "stats_after_getter": list(after_query),
                "historical_descriptor_pages_before": boundary // 256 + 1,
                "historical_descriptor_pages_after": after_query[11] // 256 + 1,
                "node_external_owner": node_owner, "leaf_external_owner": leaf_owner,
                "node_live": node_live, "leaf_live": leaf_live, "node_identity_preserved": True})
        observed["late_page_owner"] = late_page_owners(
            ht, session, source, target, rank, values, seed_values)
        for step in (1, 2, 3):
            y.backward(seed, retain_graph=True)
            grad = x.grad
            need(grad is not None, "native leaf gradient after retained backward")
            actual = flatten(grad.tolist())
            expected = ([4.0 * step, -12.0 * step] if target is None
                        else [value * step for value in seed_values])
            need(actual == expected, "native repeated retained gradient values")
            observed["retained_backward"].append({
                "step": step, "gradient_bytes": grad.to_bytes().hex(),
                "values": [[v.real, v.imag] if isinstance(v, complex) else v for v in actual],
                "native_audit": session.audit()})
            grad.release()
            del grad
        seed.release()
        y.release()
        need(not session.native._graph_probe(node._lease, 2), "output external owner removed")
        x.release()
        del y, x, seed, node
        gc.collect()
        need(node_weak() is None, "unowned output Node wrapper collected")
        need(not session.native._graph_probe(leaf._lease, 2), "leaf external owner removed")
        del leaf
        gc.collect()
        need(leaf_weak() is None, "unowned leaf Node wrapper collected")
        final = stats(session)
        pages = final[11] // 256 + 1
        need(all(final[index] == 0 for index in (5, 7, 8, 9)),
             "all native Tensor, Saved, Node and gradient obligations released")
        need(final[6] == pages and final[10] == pages, "only persistent descriptor-page storage remains")
        need(session.audit(), "final complete native owner audit")
        observed.update(final_statistics=list(final), descriptor_pages=pages,
                        output_node_collected=True, leaf_node_collected=True, final_native_audit=True)
    return observed


def case_id(case):
    source, target, rank = case
    return source + ("-square" if target is None else "-to-" + target) + "-rank" + str(rank)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True, help="Exact client14 or canonical-client14 directory")
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--expected-native-sha256", choices=NATIVE_SHA256, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    client, binary, output = args.client.resolve(strict=True), args.native.resolve(strict=True), args.output.resolve()
    need(not output.exists(), "fresh output directory required")
    native_raw, runner_raw = binary.read_bytes(), Path(__file__).read_bytes()
    native = pin(native_raw)
    need(native["sha256"] == args.expected_native_sha256, "exact native image pin")
    client_raw = {str(p.relative_to(client)): p.read_bytes() for p in sorted((client / "heptatorch").rglob("*.py"))}
    need(len(client_raw) == 14, "complete unchanged client14 required")
    client_files = {name: pin(raw) for name, raw in client_raw.items()}
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(client))
    import heptatorch as ht
    from heptatorch._native import NativeSession as BaseNativeSession
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "exact client import")
    output.mkdir(parents=True)
    write(output / "CONTROLLER.json", {"runner": pin(runner_raw), "client_files": client_files, "native": native})
    (output / "CONTROLLER.py").write_bytes(runner_raw)
    plan = {"schema": "heptatorch.page_cursor_native_r53_v1.plan.3",
            "cases": [case_id(case) for case in CASES], "boundaries": list(BOUNDARIES),
            "retained_backward_steps": [1, 2, 3], "late_page_owner_created_after": 1025,
            "capture_then_full_original_frame_replay": True}
    write(output / "plan.json", plan)
    report = {"schema": "heptatorch.page_cursor_native_r53_v1.report.3", "status": "RUNNING",
              "native": native, "runner": pin(runner_raw), "client_files": client_files,
              "cases": [], "boundaries": list(BOUNDARIES),
              "scope": {"raw_page_addresses_observed": False, "complete_owner_tables_observed": False,
                        "native_public_descriptor_counts_observed": True,
                        "full_SOURCE_admission": False, "full_3043_qualification": False,
                        "full_pytorch_rewrite_complete": False}}
    write(output / "REPORT.json", report)
    observations = []
    for case in CASES:
        name, started = case_id(case), time.monotonic()
        record = {"case": name, "status": "RUNNING"}
        case_directory = output / name
        case_directory.mkdir()
        try:
            observed = capture_case(ht, binary, native["sha256"], case_directory / "capture", *case)
            streams = frames(case_directory / "capture", native)
            with BaseNativeSession(binary, expected_sha256=native["sha256"],
                                   trace_directory=case_directory / "replay") as repeated:
                for body, expected_response in zip(streams["request"]["bodies"], streams["response"]["bodies"]):
                    expected_status, = struct.unpack_from("<Q", expected_response, 24)
                    try:
                        repeated.exchange(body)
                    except ht.NativeError as error:
                        need(expected_status != 0 and error.status == expected_status,
                             "replay must retain exactly the captured native refusal status")
                    else:
                        need(expected_status == 0, "replay unexpectedly accepted a captured native refusal")
            replay = frames(case_directory / "replay", native)
            need(streams["frame_count"] == replay["frame_count"], "all frames independently replayed")
            for direction in ("request", "response"):
                need(streams[direction]["bodies"] == replay[direction]["bodies"]
                     and streams[direction]["pin"] == replay[direction]["pin"],
                     "every original " + direction + " byte matches independent replay")
            observations.append({"case": name, **observed})
            write(case_directory / "observations.json", observed)
            record.update(status="PASS", frame_count=streams["frame_count"],
                          request=streams["request"]["pin"], response=streams["response"]["pin"],
                          all_original_request_response_frames_equal=True,
                          observations=pin((case_directory / "observations.json").read_bytes()))
        except Exception as error:
            record.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
        record["elapsed_seconds"] = time.monotonic() - started
        write(case_directory / "REPORT.json", record)
        report["cases"].append(record)
        write(output / "REPORT.json", report)
        print(json.dumps(record, sort_keys=True), flush=True)
    unchanged = (binary.read_bytes() == native_raw and Path(__file__).read_bytes() == runner_raw
                 and all((client / name).read_bytes() == raw for name, raw in client_raw.items()))
    write(output / "observations.json", observations)
    passed = sum(case["status"] == "PASS" for case in report["cases"])
    report.update(status="PASS" if passed == len(CASES) and unchanged else "FAIL",
                  passed=passed, total=len(CASES), inputs_unchanged=unchanged,
                  observations=pin((output / "observations.json").read_bytes()),
                  plan=pin((output / "plan.json").read_bytes()))
    write(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(CASES),
                      "report": str(output / "REPORT.json")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
