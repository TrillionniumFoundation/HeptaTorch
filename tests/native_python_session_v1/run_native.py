"""Exercise the public Python session against an actual admitted3838 image."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
from heptatorch import NativeError, NativeSession, Payload, encode_packet, reference

NATIVE = {"bytes": 13365248, "sha256": "616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff"}
SOURCE = {"bytes": 12576479, "sha256": "59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build_raw = args.build_report.read_bytes()
    build = json.loads(build_raw)
    need(build["status"] == "PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION"
         and build["native"] == NATIVE and build["source"] == SOURCE
         and build["functions"] == 3838 and build["all_inputs_unchanged"], "complete actual3838 build")
    admission_path = Path(build["admission_report"])
    admission_raw = admission_path.read_bytes()
    need(pin(admission_raw) == build["current_admission_report"], "whole original physical admission")
    admission = json.loads(admission_raw)
    need(admission["native"] == NATIVE and admission["source"] == SOURCE,
         "same source and native image in current admission")
    binary = Path(build["binary"])
    need(pin(binary.read_bytes()) == NATIVE, "whole native executable")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    options = {"expected_sha256": NATIVE["sha256"], "timeout": 120}
    observations = []
    with NativeSession(binary, trace_directory=out / "graph", **options) as session:
        rows = session.request([
            (1, 1, 1, 2, 0, 0, 0, Payload(struct.pack("<2f", 2, 3), 4)),
            (2, 3, reference(1), reference(1)),
            (4, 7, reference(2)),
            (7, reference(3)),
            (11, reference(1)),
            (10, reference(3)),
            (53,),
        ])
        need(rows[4].payload == struct.pack("<2f", 4, 6), "actual native gradient")
        need(rows[5].payload == struct.pack("<f", 13), "actual native scalar result")
        need(rows[6].value == 1, "actual native object audit")
        session.command(33, 0)
        need(session.command(53).value == 1, "audit after graph reset")
        observations.append({"case": "F32_square_sum_backward", "gradient_hex": rows[4].payload.hex(),
                             "result_hex": rows[5].payload.hex(), "frames": 3})
    with NativeSession(binary, trace_directory=out / "rollback", **options) as session:
        token = session.command(1, 1, 0, 2, 0, 0, 0, Payload(struct.pack("<2f", 5, 6), 4)).value
        before = session.request([(10, token), (13, token)])
        try:
            session.request([(12, token, 0, bits(9)), (41, 0)])
        except NativeError as error:
            need(error.status == 1 and not session.closed, "whole trial frame rejected")
        else:
            raise ValueError("invalid handle accepted")
        need(session.request([(10, token), (13, token)]) == before,
             "mutation and every metadata byte rolled back")
        try:
            session.exchange(b"bad")
        except NativeError as error:
            need(error.status == 100 and not session.closed, "malformed body remains recoverable")
        else:
            raise ValueError("malformed native body accepted")
        need(session.request([(10, token), (13, token)]) == before, "state survived malformed frame")
        session.command(41, token)
        need(session.command(53).value == 1, "audit after public release")
        observations.append({"case": "atomic_rollback_and_session_recovery", "frames": 8,
                             "complete_values_and_metadata_unchanged": True})
    pattern = struct.pack("<8I", 0, 0x80000000, 0x3f800000, 0xbf800000,
                          1, 0x007fffff, 0x7f7fffff, 0x7fc12345)
    raw = pattern * 32765
    count = len(raw) // 4
    commands = [(1, 1, 0, count, 0, 0, 0, Payload(raw, 4))]
    need(len(encode_packet(commands)) == 1 << 20, "exact one MiB input boundary")
    with NativeSession(binary, trace_directory=out / "maximum-frame", **options) as session:
        token = session.request(commands)[0].value
        row = session.command(10, token)
        need(row.value == count and row.payload == raw, "every native logical byte at frame boundary")
        session.command(41, token)
        need(session.command(53).value == 1, "audit after maximum-frame release")
        observations.append({"case": "one_MiB_request", "frames": 4, "elements": count,
                             "whole_logical_bytes": pin(row.payload)})
    with NativeSession(binary, trace_directory=out / "concurrent-callers", **options) as session:
        def operation(index):
            row = session.command(14, 0, bits(index), bits(1))
            need(row.value == bits(index + 1) and row.payload == b"",
                 "response belongs to the serialized caller")
            return {"index": index, "result_bits": row.value}
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(operation, range(32)))
        need(session.command(53).value == 1, "audit after concurrent callers")
        observations.append({"case": "four_serialized_callers", "frames": 33,
                             "responses": results})
    need(args.build_report.read_bytes() == build_raw
         and admission_path.read_bytes() == admission_raw
         and pin(binary.read_bytes()) == NATIVE, "all execution inputs unchanged")
    transports = []
    for path in sorted(out.glob("*/transport.json")):
        original = path.read_bytes()
        data = json.loads(original)
        need(data["clean_eof"] and data["process_stopped"] and data["exit_code"] == 0
             and data["binary_before"] == data["binary_after"] == NATIVE
             and data["attempted_frames"] == data["completed_frames"]
             and not data["cleanup_errors"] and data["stderr"]["bytes"] == 0
             and data["stdout_after_responses"]["bytes"] == 0, "complete actual session terminal")
        transports.append({"path": str(path.relative_to(out)), **pin(original),
                           "frames": data["completed_frames"]})
    need(len(transports) == 4 and sum(t["frames"] for t in transports) == 48,
         "all four sessions and 48 original frames")
    report = {
        "status": "PASS_NATIVE_PUBLIC_SESSION_TRANSPORT_EXERCISE",
        "source": SOURCE, "native": NATIVE, "build_report": pin(build_raw),
        "physical_admission": pin(admission_raw), "sessions": 4, "frames": 48,
        "cases": observations, "transport_reports": transports,
        "Torch_executed": False, "all_inputs_unchanged": True,
        "original84_qualified": False, "original35_qualified": False,
        "full_PyTorch_frontend_qualified": False,
    }
    (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("cases", "transport_reports")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
