"""Replay original fixed native verifiers on complete retained bytes after process stop."""
from collections import OrderedDict
from pathlib import Path
import struct
import gzip
import types
import zlib

WORKER = {
    "path": "continuation/i64_bitwise_shift_v1/native_worker.py",
    "blob_sha": "69b3481c970c638d2cddc217d18d4a7bb521eb36",
    "bytes": 33995,
    "sha256": "2bd5be8b374f6999e3221025e99d90ecf279bad0e8598897909f0762dc0d30a0"
}
CORE_INPUT = {
    "path": "continuation/i64_bitwise_shift_v1/input.json",
    "blob_sha": "2c3b1ea8e52bdae1f07c93031dcf6cb1e2e9396c",
    "bytes": 13468,
    "sha256": "baf1b9edd34799156f6415a25e4851af7d412e21cf037d1b2b2ecb51849fae12"
}


def split_frames(A, raw, magic):
    result, at = [], 0
    while at < len(raw):
        A.need(len(raw) - at >= 16, "entire original frame envelope")
        marker, length = struct.unpack_from("<8sQ", raw, at)
        A.need(marker == magic and 32 <= length <= 1 << 20
               and at + 16 + length <= len(raw), "entire original frame extent")
        result.append(raw[at + 16:at + 16 + length])
        at += 16 + length
    A.need(at == len(raw) and len(result) == 103, "entire fixed103-frame stream")
    return result


def decode_retained_gzip(A, compressed, expected):
    decoder = zlib.decompressobj(31)
    raw = decoder.decompress(compressed, (64 << 20) + 1)
    A.need(decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""
           and len(raw) <= 64 << 20 and A.same(A.identity(raw), expected),
           "whole original single gzip stream with exact CRC and full byte identity")
    return raw


def read_complete_native(A, custody, I, repository, binary, expected_binary_pin,
                         reference_path, reference_pin, output):
    """Starts no process, interprets no HIA, and never requests logs or archives."""
    repository, binary, reference_path, output = (
        Path(value).absolute() for value in (repository, binary, reference_path, output))
    own = Path(__file__).absolute()
    A.need(own == A.relative(repository, "continuation/i64_bitwise_shift_v1/read_complete_native.py")
           and str(own) in custody.files, "parent bound the complete stopped-process reader")
    custody.read(own, custody.files[str(own)]["identity"], 1 << 20)
    original_input = A.decode(custody.read(A.relative(repository, CORE_INPUT["path"]), CORE_INPUT, 1 << 20))
    A.need(A.same(I, original_input), "entire unchanged original shift input contract")
    worker_path = A.relative(repository, WORKER["path"])
    worker = A.load_module(custody.read(worker_path, WORKER, 1 << 20), worker_path,
                           "fixed_shift_original_native_verifiers")
    image = custody.read(binary, expected_binary_pin, 1 << 24)
    A.need(len(image) >= 64 and image[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", image, 16)[0] == 2
           and struct.unpack_from("<H", image, 18)[0] == 62, "whole fixed actual executable identity")
    case_pin = I["programs"]["cases"]
    case_path = A.relative(repository, case_pin["path"])
    cases = A.load_module(custody.read(case_path, case_pin, 1 << 20), case_path, "fixed_shift_readback_cases")
    reference_raw = custody.read(reference_path, reference_pin, 32 << 20)
    reference = worker.bind_reference(A, I, cases, reference_raw)
    helper_paths = {}
    for role in ("owner_client", "wire", "observer"):
        pin = I["native_helpers"][role]
        path = A.relative(repository, pin["path"])
        helper_paths[role] = (path, custody.read(path, pin, 1 << 20))
    A.need(helper_paths["wire"][0].with_name("owner_client.py") == helper_paths["owner_client"][0],
           "entire fixed relative wire dependency")
    wire = A.load_module(helper_paths["wire"][1], helper_paths["wire"][0], "fixed_shift_readback_wire")
    observe = A.load_module(helper_paths["observer"][1], helper_paths["observer"][0], "fixed_shift_readback_owner")
    report_raw = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == "heptatorch.i64-shift.actual-native.v1"
           and report["status"] == "PASS_CURRENT_I64_SHIFT_ACTUAL_NATIVE_TORCH_FINITE"
           and report["actual_HIA_application_executed"] is True
           and report["actual_Torch_executed_in_this_process"] is False
           and report["source_semantics_commit"] == worker.UPSTREAM
           and report["actual_oracle_build_commit"] == worker.OBSERVED_ORACLE_BUILD
           and report["source_target_matches_wheel_commit"] is False
           and report["full_pytorch_rewrite_complete"] is False, "complete original native qualification report")
    A.need(A.same(report["executed_binary"], dict(path=str(binary), **A.identity(image)))
           and A.same(report["complete_actual_reference"], dict(path=str(reference_path), **A.identity(reference_raw)))
           and A.same(report["cases_source"], case_pin) and A.same(report["native_helpers"], I["native_helpers"])
           and A.same(report["worker_source"], dict(path=str(worker_path),
               **{key: WORKER[key] for key in ("blob_sha", "bytes", "sha256")})),
           "entire actual binary/reference/program identity chain")
    A.need(type(report["native_pid"]) is int and report["native_pid"] > 0
           and report["native_started"] is True and report["native_processes"] == 1,
           "recorded original single process identity")

    snapshots = report["all_owner_snapshots"]
    A.need(type(snapshots) is list and len(snapshots) == 144, "all144 originally retained Owner observations")
    plain_names = ["REPORT.json", "frame-observations.json", "native-start.json", "cases.jsonl",
                   "native.stdin.raw", "native.stdout.raw", "native.stderr", "native.stdout-tail",
                   "transport/requests.frames.bin", "transport/responses.frames.bin", "transport/transport.json"]
    owner_pins = {}
    for item in snapshots:
        A.need(type(item["pointer"]) is int and 0 < item["pointer"] < 1 << 64
               and type(item["length"]) is int and 0 < item["length"] == item["uncompressed"]["bytes"] <= 64 << 20
               and type(item["frame"]) is int and 0 <= item["frame"] <= 103,
               "complete original bounded Owner identity")
        path = Path(item["gzip"]["path"]).absolute()
        expected_path = output / "owners" / (item["uncompressed"]["sha256"] + ".bin.gz")
        A.need(path == expected_path, "exact original Owner carrier path")
        name = path.relative_to(output).as_posix()
        if name in owner_pins:
            A.need(A.same(owner_pins[name], item["gzip"]), "entire repeated Owner carrier identity")
        owner_pins[name] = item["gzip"]
    A.need(A.inventory(output) == sorted(plain_names + list(owner_pins)), "entire exact original native output inventory")
    originals = {name: custody.read(A.relative(output, name), limit=32 << 20) for name in plain_names}
    A.need(originals["REPORT.json"] == report_raw, "entire unchanged original report")
    for name, pin in owner_pins.items():
        custody.read(A.relative(output, name), pin, 64 << 20)
    requests = split_frames(A, originals["transport/requests.frames.bin"], b"HTOWNR01")
    responses = split_frames(A, originals["transport/responses.frames.bin"], b"HTOWNS01")
    A.need(originals["native.stdin.raw"] == originals["transport/requests.frames.bin"]
           and originals["native.stdout.raw"] == originals["transport/responses.frames.bin"],
           "every actual input/output pipe byte equals entire framed stream")
    frames = A.decode(originals["frame-observations.json"])
    A.need(type(frames) is list and len(frames) == 103, "all original complete frame observations")
    A.need(originals["cases.jsonl"].endswith(b"\n"), "complete newline-terminated native case journal")
    case_rows = [A.decode(line) for line in originals["cases.jsonl"].splitlines()]
    A.need(len(case_rows) == 27, "all27 original native case rows")
    start = A.decode(originals["native-start.json"])
    A.need(A.same(start, dict(pid=report["native_pid"], binary=report["executed_binary"],
                             complete_reference=report["complete_actual_reference"])),
           "complete original actual-start receipt")
    cache = OrderedDict()
    def owner_bytes(item):
        path = Path(item["gzip"]["path"]).absolute()
        key = str(path)
        if key not in cache:
            compressed = custody.read(path, item["gzip"], 64 << 20)
            raw = decode_retained_gzip(A, compressed, item["uncompressed"])
            observe.Memory(raw)
            cache[key] = raw
            if len(cache) > 2:
                cache.popitem(last=False)
        else:
            cache.move_to_end(key)
        return cache[key]
    class Replay(worker.Run):
        def __init__(self):
            self.A, self.custody, self.wire, self.observe, self.cases = A, custody, wire, observe, cases
            self.output = output
            self.frames, self.snapshots = [], []
            self.frame_cursor = self.owner_cursor = self.rollback_bytes = 0
            # This is only the immutable original receipt's identity/count, not a live session.
            self.session = types.SimpleNamespace(pid=report["native_pid"], frames=0)
        def owner(self, label, retain=False):
            A.need(retain is True and self.owner_cursor < len(snapshots),
                   "readback can only consume a complete originally retained Owner")
            item = snapshots[self.owner_cursor]
            A.need(item["label"] == label and item["frame"] == self.session.frames,
                   "every original Owner observation consumed at its exact original frame")
            raw = owner_bytes(item)
            self.owner_cursor += 1
            self.snapshots.append(item)
            return dict(pointer=item["pointer"], length=item["length"], bytes=raw, live=1)
        def call(self, commands, label, expected_status=0):
            A.need(self.frame_cursor < len(frames), "no additional or synthetic native frames")
            before = self.owner(label + "-before", True) if expected_status else None
            request = wire.packet(commands)
            index = self.frame_cursor
            A.need(request == requests[index], "entire exact original request reconstructed from fixed input/verifier")
            response = responses[index]
            status, result = wire.parse(response)
            self.session.frames += 1
            fact = dict(frame=self.session.frames, label=label, commands=len(commands),
                        expected_status=expected_status, observed_status=status,
                        operation158_count=sum(command[0] == 158 for command in commands),
                        request=A.identity(request), response=A.identity(response))
            A.need(A.same(fact, frames[index]), "entire original ordered frame observation")
            self.frames.append(fact)
            self.frame_cursor += 1
            A.need(type(status) is int and status == expected_status, "exact original native frame status")
            if expected_status:
                after = self.owner(label + "-after", True)
                A.need(before == after and result == [], "entire original Owner pointer/length/bytes rollback")
                self.rollback_bytes += before["length"]
            else:
                A.need(len(result) == len(commands)
                       and [row["opcode"] for row in result] == [command[0] for command in commands],
                       "complete original successful response population")
            return result
        def close(self, *args, **kwargs):
            raise ValueError("stopped-process reader cannot close or control any process")
    replay = Replay()
    actual_cases = [worker.execute_case(replay, row) for row in reference["cases"]]
    A.need(A.same(actual_cases, case_rows), "all27 original case verifiers reproduce the complete recorded results")
    protocol = worker.protocol_controls(replay, reference)
    same_frame = worker.same_frame_controls(replay, reference)
    A.need(A.same(protocol, report["protocol"]) and A.same(same_frame, report["same_frame"]),
           "all original refusal, recovery and same-frame verifiers replay exactly")
    A.need(replay.frame_cursor == replay.session.frames == len(replay.frames) == 103
           and replay.owner_cursor == len(replay.snapshots) == 144,
           "all103 original frames and144 Owner observations consumed once in order")
    transport = replay.replay_transport()
    A.need(A.same(transport, report["complete_transport"]), "entire original stream/actual-pipe replay")

    close = A.decode(originals["transport/transport.json"])
    A.need(A.same(close, report["native_close"]) and close["pid"] == report["native_pid"]
           and close["frames"] == 103 and close["executable_sha256"] == A.identity(image)["sha256"]
           and type(close["exit_code"]) is int and close["exit_code"] == 0
           and close["forced_cleanup"] is False and close["responses_before_stdin_eof"] is True,
           "entire original stopped process exit and transport receipt")
    A.need(len(close["rows"]) == 103, "all original process receive observations")
    for number, (row, body) in enumerate(zip(close["rows"], responses), 1):
        A.need(A.same(row, dict(frame=number, pid=report["native_pid"],
                               response_bytes=len(body), stdin_open=True)),
               "every original response observed before original stdin EOF")
    for role, name in (("stderr", "native.stderr"), ("output", "native.stdout-tail")):
        stream = close["streams"][role]
        A.need(originals[name] == b"" and stream["EOF"] is True
               and stream["prefix_only"] is False and stream["cap_hit"] is False
               and stream["retention_cap_bytes"] == 65536
               and A.same(stream["file"], dict(path=str(output / name), **A.identity(originals[name]))),
               "complete original empty terminal stream and EOF")
    counts = {str(code): sum(row["observed_status"] == code for row in frames) for code in (1, 2, 7)}
    A.need(A.same(counts, {"1": 3, "2": 5, "7": 9}) and A.same(report["refusal_counts"], counts)
           and sum(row["operation158_count"] for row in frames) == report["native_operation_records"] == 151
           and sum(bool(row["observed_status"]) for row in frames) == 17,
           "exact original151 operation records and17 native errors")
    A.need(report["cases"] == 27 and report["native_frames"] == 103
           and report["reference_operation_attempts"] == 135
           and report["reference_successes"] == 130 and report["reference_broadcast_refusals"] == 5
           and sum(len(row["results"]) for row in actual_cases) == 135
           and sum(result["native_status"] == 0 for row in actual_cases for result in row["results"]) == 130,
           "all original27/135/130/5 reference population")
    A.need(report["rollback_bytes"] == replay.rollback_bytes
           and report["all_reference_shapes_strides_logical_and_physical_bytes_equal"] is True
           and report["all_complete_input_owned_regions_unchanged"] is True
           and report["all17_error_frames_whole_owner_rollback"] is True
           and report["all_original_request_response_frames_replayed"] is True
           and report["source_only_results_not_transferred"] is True
           and report["all_bound_input_bytes_unchanged"] is True
           and report["finite_CPU_I64_tensor_tensor_no_gradient_only"] is True,
           "every claimed original finite condition reran on the complete captured bytes")

    selected_paths = [own, worker_path, A.relative(repository, CORE_INPUT["path"]),
                      binary, reference_path, case_path] + [pair[0] for pair in helper_paths.values()]
    selected_inputs = {str(path): custody.files[str(path)] for path in sorted(set(selected_paths))}
    artifact_facts = [
        dict(path=str(A.relative(output, name)), **A.identity(originals[name])) for name in sorted(plain_names)]
    artifact_facts += [owner_pins[name] for name in sorted(owner_pins)]
    custody.stable()
    return dict(schema="heptatorch.i64-shift.complete-native-readback.v1",
                status="PASS_COMPLETE_I64_SHIFT_STOPPED_PROCESS_READBACK",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(report_raw)),
                original_report_value=report, selected_original_inputs=selected_inputs,
                complete_artifact_facts=artifact_facts, all27_case_results=actual_cases,
                original_frame_observations=frames, original_owner_observations=replay.snapshots,
                original_native_close=close, original_complete_transport=transport,
                protocol_verifier_result=protocol, same_frame_verifier_result=same_frame,
                original_reference_file=dict(path=str(reference_path), **A.identity(reference_raw)),
                native_frames=103, native_operations=151, native_errors=17,
                original_owner_observations_read=144, all_complete_original_bytes_replayed=True,
                owner_live_field_reconstructed_from_original_successful_assert=True,
                owner_live_field_independently_retained_in_snapshot=False,
                owner_live_evidence="Fixed original OwnerSession.owner asserted live == 1 during the successful native run; snapshots did not separately retain the control word.",
                original_verifiers_reexecuted_on_recorded_bytes=True,
                new_HIA_execution=False, Torch_executed=False, no_recorded_PID_alive_requirement=True,
                HIA_interpretation_performed=False, full_PyTorch_qualification=False)



def source_controls(A, reader):
    """Pure synthetic envelope/gzip controls; never a native or reference qualification."""
    A.need(reader.split_frames is split_frames and reader.decode_retained_gzip is decode_retained_gzip,
           "the fixed imported reader's actual format boundary functions")
    body = b"HTORSP03" + struct.pack("<3Q", 3, 0, 7)
    request_frame = b"HTOWNR01" + struct.pack("<Q", len(body)) + body
    response_frame = b"HTOWNS01" + struct.pack("<Q", len(body)) + body
    request, response = request_frame * 103, response_frame * 103
    A.need(split_frames(A, request, b"HTOWNR01") == [body] * 103,
           "synthetic request envelope SOURCE positive")
    A.need(split_frames(A, response, b"HTOWNS01") == [body] * 103,
           "synthetic response envelope SOURCE positive")
    original = b"synthetic SOURCE-only compressed payload; never an Owner or native observation\n" * 3
    compressed = gzip.compress(original, compresslevel=6, mtime=0)
    pin = A.identity(original)
    A.need(decode_retained_gzip(A, compressed, pin) == original, "complete synthetic gzip SOURCE positive")
    tests = [
        ("empty", lambda: split_frames(A, b"", b"HTOWNR01")),
        ("missing-frame", lambda: split_frames(A, request_frame * 102, b"HTOWNR01")),
        ("extra-frame", lambda: split_frames(A, request_frame * 104, b"HTOWNR01")),
        ("truncated-envelope", lambda: split_frames(A, request_frame * 102 + request_frame[:15], b"HTOWNR01")),
        ("truncated-body", lambda: split_frames(A, request[:-1], b"HTOWNR01")),
        ("trailing-byte", lambda: split_frames(A, request + b"x", b"HTOWNR01")),
        ("wrong-magic", lambda: split_frames(A, response, b"HTOWNR01")),
        ("oversize-declaration", lambda: split_frames(
            A, b"HTOWNR01" + struct.pack("<Q", (1 << 20) + 1) + body, b"HTOWNR01")),
        ("truncated-gzip", lambda: decode_retained_gzip(A, compressed[:-1], pin)),
        ("gzip-crc-corrupt", lambda: decode_retained_gzip(
            A, compressed[:-8] + bytes([compressed[-8] ^ 1]) + compressed[-7:], pin)),
        ("concatenated-gzip", lambda: decode_retained_gzip(A, compressed + compressed, pin)),
        ("gzip-trailing-byte", lambda: decode_retained_gzip(A, compressed + b"x", pin)),
        ("wrong-byte-count", lambda: decode_retained_gzip(A, compressed, dict(pin, bytes=pin["bytes"] + 1))),
        ("wrong-sha256", lambda: decode_retained_gzip(A, compressed, dict(pin, sha256="0" * 64))),
        ("wrong-git-identity", lambda: decode_retained_gzip(A, compressed, dict(pin, blob_sha="0" * 40))),
    ]
    rejected = []
    for label, operation in tests:
        try:
            operation()
        except (ValueError, zlib.error) as error:
            A.need(str(error), "actual SOURCE rejection explanation")
            rejected.append(dict(control=label, error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("reader SOURCE mutant escaped: " + label)
    A.need(len(rejected) == 15 and len({row["control"] for row in rejected}) == 15,
           "exact finite reader SOURCE refusals")
    controls = [dict(control="complete103-request-envelopes", kind="positive", expected_rejection=False),
                dict(control="complete103-response-envelopes", kind="positive", expected_rejection=False),
                dict(control="complete-single-gzip", kind="positive", expected_rejection=False)]
    controls += [dict(kind="negative", expected_rejection=True, **row) for row in rejected]
    return dict(schema="heptatorch.i64-shift.complete-reader.source-controls.v1",
                status="PASS_SHIFT_COMPLETE_READER_SOURCE_CONTROLS",
                controls=controls, total=18, positive=3, negative=15,
                fixed_imported_reader_boundaries_executed=True,
                synthetic_SOURCE_only=True, no_original_native_outputs_consumed=True,
                actual_native_executed=False, actual_Torch_executed=False,
                actual_Owner_observed=False, native_output_replayed=False,
                qualification=False, full_PyTorch_qualification=False)


if __name__ == "__main__":
    raise SystemExit("Import read_complete_native from the fixed joint stopped-process admission reader.")
