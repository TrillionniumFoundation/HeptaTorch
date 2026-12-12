#!/usr/bin/env python3
"""Decode all actual frames and retained Owner observations without native execution."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def split(raw, magic):
    rows = []
    at = 0
    while at < len(raw):
        need(len(raw) - at >= 16, "complete native frame header")
        found, size = struct.unpack_from("<8sQ", raw, at)
        at += 16
        need(found == magic and 32 <= size <= 1048576 and size <= len(raw) - at,
             "complete bounded native frame")
        rows.append(raw[at:at + size])
        at += size
    return rows


def records(body):
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    need(magic == b"HTORSP03" and version == 3, "original response format")
    if status:
        need(count == 0 and len(body) == 32, "failed frame publishes no prefix")
        return status, []
    at = 32
    result = []
    for _ in range(count):
        need(at + 32 <= len(body), "complete command response")
        op, error, value, size = struct.unpack_from("<4Q", body, at)
        at += 32
        need(error == 0 and size <= len(body) - at, "complete successful result")
        result.append((op, value, body[at:at + size]))
        at += size
    need(at == len(body), "no unparsed result bytes")
    return 0, result


def expected_values():
    def raw(fmt, values):
        return struct.pack("<" + fmt * len(values), *values)
    result = [("broadcast-backward", 10, raw("f", [2, 4, 6, 8])),
              ("broadcast-backward", 10, raw("f", [20])),
              ("broadcast-backward", 11, raw("f", [2, 2, 2, 2])),
              ("broadcast-backward", 11, raw("f", [4, 4, 4, 4])),
              ("broadcast-backward", 11, raw("f", [0, 0, 0, 0])),
              ("view-saved-backward", 10, raw("f", [0, 1, 0, 2])),
              ("view-saved-backward", 11, raw("f", [0, 0, 1, 1]))]
    formats = [lambda v: raw("d", v), lambda v: raw("e", v),
               lambda v: b"".join(raw("H", [struct.unpack("<I", raw("f", [x]))[0] >> 16]) for x in v)]
    for encode in formats:
        for values in ([1, 4, -8], [-0.5, -2, 4], [0.5, 2, -4]):
            result.append(("legacy-typed-arithmetic", 98, encode(values)))
    result.append(("legacy-typed-arithmetic", 14, struct.unpack("<I", raw("f", [5]))[0]))
    result.append(("saved-storage-public-release", 10, raw("f", [4, 9])))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    top_raw = (directory / "report.json").read_bytes()
    top = json.loads(top_raw)
    need(top["status"] == "PASS_FINITE_LEGACY_COEXISTENCE" and top["baseline_compared"]
         and top["sessions"] == 3 and not top["original_full35_executed"], "complete scoped comparison")
    names = ("baseline1317", "candidate-legacy", "candidate-mixed")
    total = refusals = rollback_bytes = 0
    observed_numerical = []
    for label, binding in zip(names, top["runs"], strict=True):
        path = directory / label
        run = json.loads((path / "report.json").read_bytes())
        transport = json.loads((path / "transport/transport.json").read_bytes())
        before = split((path / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        after = split((path / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        need(len(before) == len(after) == len(run["calls"]) == run["frames"] == transport["frames"],
             "all original frames present")
        need(run["status"] == "PASS_FINITE_LEGACY_COEXISTENCE" and run["exit_code"] == transport["exit_code"] == 0
             and run["stdout_EOF"] and run["stderr_EOF"] and transport["responses_before_stdin_eof"],
             "complete native process termination")
        need(transport["executable_sha256"] == binding["native_sha256"] == run["native_sha256"]
             and binding["source_sha256"] == run["source_sha256"], "source/image identity binding")
        numerical = []
        direct_guards = transactions = weak_expirations = 0
        for request, response, row in zip(before, after, run["calls"], strict=True):
            need(sha(request) == row["request_sha256"] and sha(response) == row["response_sha256"], "original frame hashes")
            magic, command_count, length, reserved = struct.unpack_from("<8s3Q", request)
            need(magic == b"HTORCH03" and length == len(request) and reserved == 0
                 and 32 + command_count * 64 <= length, "complete original command table")
            opcodes = [struct.unpack_from("<Q", request, 32 + 64 * i)[0] for i in range(command_count)]
            need(opcodes == row.get("opcodes", [row.get("opcode")]), "original command identities")
            status, actual = records(response)
            need(status == row["status"], "recorded status equals native bytes")
            if row["stage"] == "legacy-high-rank-refusals" and opcodes[0] not in (1, 41, 147, 53):
                need(status == 7, "unsupported high-rank operation refuses")
            if status:
                if row["stage"] == "legacy-high-rank-refusals":
                    need(status == 7 and len(opcodes) == 1, "direct high-rank boundary")
                    direct_guards += 1
                elif "opcodes" in row:
                    need(row["stage"] == "legacy-and-rankn-same-frame-rollback" and status == 7,
                         "late transaction refusal")
                    transactions += 1
                else:
                    need(row["stage"] == "saved-storage-public-release" and opcodes == [43] and status == 6,
                         "expected expired weakStorage refusal")
                    weak_expirations += 1
                prior, later = row["before_owner"], row["after_owner"]
                need(prior == later and prior["sha256"] == row["owner_sha256"], "same actual Owner pointer/length/bytes")
                owner = gzip.decompress((path / "owners" / (prior["sha256"] + ".bin.gz")).read_bytes())
                need(sha(owner) == prior["sha256"] and len(owner) == prior["length"] == row["rollback_bytes"],
                     "complete original Owner bytes retained")
                refusals += 1
                rollback_bytes += len(owner)
            else:
                need(len(actual) == command_count == 1, "complete successful command response")
                op, value, payload = actual[0]
                need(op == opcodes[0] and value == row["value"] and payload.hex() == row["payload_hex"],
                     "every recorded successful value and payload equals actual native bytes")
                stage = row["stage"]
                if (stage in ("broadcast-backward", "view-saved-backward") and op in (10, 11)
                    or stage == "legacy-typed-arithmetic" and op in (98, 14)
                    or stage == "saved-storage-public-release" and op == 10):
                    numerical.append((stage, op, value if op == 14 else payload))
        need(numerical == expected_values(), "independent exact numerical/autograd/typed values")
        need(weak_expirations == 1, "real SavedStorage expiry checked")
        need((direct_guards, transactions) == ((80, 2) if label == "candidate-mixed" else (0, 0)),
             "complete direct and transactional boundary cases")
        observed_numerical.append(numerical)
        total += len(before)
    need(observed_numerical[0] == observed_numerical[1] == observed_numerical[2], "actual1317/candidate/mixed equality")
    need(total == top["frames"] == 423 and refusals == 85, "complete declared finite run")
    result = dict(status="PASS_INDEPENDENT_LEGACY_COEXISTENCE_REPLAY", frames=total, sessions=3,
                  exact_numerical_observations_per_session=18, rollback_observations=refusals,
                  complete_rollback_bytes_read=rollback_bytes, native_report_sha256=sha(top_raw),
                  native_executed=False, original_full35_executed=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    if args.output:
        with args.output.open("xb") as stream:
            stream.write(raw)
    print(raw.decode(), end="")


if __name__ == "__main__":
    main()
