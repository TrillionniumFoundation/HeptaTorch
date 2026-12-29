#!/usr/bin/env python3
"""Read the original 104-case probe wires without starting native processes."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete owned-session envelope")
        size = struct.unpack_from("<Q", raw, offset + 8)[0]
        end = offset + 16 + size
        need(size >= 32 and end <= len(raw), "complete owned-session body")
        result.append(raw[offset:end])
        offset = end
    need(offset == len(raw), "no trailing transport bytes")
    return result


def response(raw, request):
    body, command = raw[16:], request[16:]
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    need(magic == b"HTORSP03" and version == 3 and status == 0, "successful original probe reply")
    requested, declared = struct.unpack_from("<2Q", command, 8)
    need(declared == len(command) and requested == count and 32 + 64 * requested <= len(command),
         "complete request count and body extent")
    rows, offset = [], 32
    for i in range(count):
        need(offset + 32 <= len(body), "complete native reply record")
        opcode, error, value, length = struct.unpack_from("<4Q", body, offset)
        offset += 32
        need(error == 0 and opcode == struct.unpack_from("<Q", command, 32 + 64 * i)[0]
             and offset + length <= len(body), "matching successful opcode and full payload")
        rows.append((opcode, value, body[offset:offset + length]))
        offset += length
    need(offset == len(body), "no unconsumed reply bytes")
    return rows


def packed(dtype, values):
    if dtype.startswith("complex"):
        lanes = [x for value in values for x in (complex(value).real, complex(value).imag)]
        return struct.pack("<" + str(len(lanes)) + ("f" if dtype == "complex64" else "d"), *lanes)
    values = [complex(value).real for value in values]
    if dtype == "bfloat16":
        words = [struct.unpack("<I", struct.pack("<f", value))[0] >> 16 for value in values]
        return struct.pack("<" + str(len(words)) + "H", *words)
    return struct.pack("<" + str(len(values)) + {"float16": "e", "float32": "f", "float64": "d"}[dtype], *values)


def read_role(root, role):
    directory = root / role
    paths = sorted(p for p in directory.rglob("*") if p.is_file())
    need(len(paths) == 625 and not any(p.is_symlink() for p in directory.rglob("*")),
         "complete 625-file original 104-case population")
    raw = {p.relative_to(directory).as_posix(): p.read_bytes() for p in paths}
    report = json.loads(raw["REPORT.json"])
    counts = {"cases": 104, "passed": 104, "live_owner_audits": 888,
              "gradient_checks": 512, "forward_checks": 256}
    need(report["status"] == "PASS_NATIVE_CAST_LIVE_OWNER" and report["counts"] == counts
         and report["native_unchanged_after"] and report["client_unchanged_after"], "passing exact original population")
    shapes = ((), (2,), (2, 2), (1, 2, 1, 2))
    expected = [(source, target, list(shape), chain, "none")
                for source in ("float32", "float64", "float16", "bfloat16", "complex64", "complex128")
                for target in ("complex64", "complex128") for shape in shapes for chain in (False, True)]
    expected += [("float64", "float16", list(shape), False, mutation)
                 for shape in shapes for mutation in ("source", "output")]
    need([(c["source"], c["target"], c["shape"], c["chain"], c["mutation"]) for c in report["cases"]] == expected,
         "unaltered 104-case plan")
    total_frames = total_audits = total_exports = total_gradients = 0
    names = {"REPORT.json"}
    for case in report["cases"]:
        need(case["status"] == "PASS" and case["cleanup_errors"] == []
             and case["cleanup_owner_audit"] is True, "successful case and final Owner audit")
        name = case["source"] + "-" + case["target"] + "-r" + str(len(case["shape"]))
        name += ("-chain" if case["chain"] else "-direct") + "-" + case["mutation"]
        def get(leaf):
            names.add(name + "/" + leaf)
            return raw[name + "/" + leaf]
        transport = json.loads(get("transport.json"))
        need(transport["exit_code"] == 0 and transport["clean_eof"] and transport["process_stopped"]
             and transport["error"] is None and transport["cleanup_errors"] == []
             and transport["automatic_request_retry"] is False
             and transport["binary_before"] == transport["binary_after"] == report["native_identity"],
             "clean original native process with the exact unchanged image")
        for leaf, key in (("frames.jsonl", "frames.jsonl"), ("requests.frames.bin", "requests.frames.bin"),
                          ("responses.frames.bin", "responses.frames.bin"), ("stderr.bin", "stderr"),
                          ("stdout-after-responses.bin", "stdout_after_responses")):
            need(pin(get(leaf)) == transport[key], "complete transport-file identity")
        need(get("stderr.bin") == get("stdout-after-responses.bin") == b"", "clean native EOF and stderr")
        requests = frames(get("requests.frames.bin"), b"HTOWNR01")
        replies = frames(get("responses.frames.bin"), b"HTOWNS01")
        events = [json.loads(line) for line in get("frames.jsonl").splitlines()]
        need(len(events) == len(requests) == len(replies)
             == transport["attempted_frames"] == transport["completed_frames"], "all attempted frames completed")
        rows = []
        for ordinal, (event, request, reply) in enumerate(zip(events, requests, replies), 1):
            need(event == {"frame": ordinal, "request": pin(request), "response": pin(reply), "status": 0},
                 "full request/reply bytes agree with each trace event")
            rows.extend(response(reply, request))
        audits = [(value, payload) for opcode, value, payload in rows if opcode == 53]
        need(audits == [(1, b"")] * (len(case["audits"]) + 1)
             and all(a["result"] is True and a["live_handles"] > 0 for a in case["audits"]),
             "all reported live Owner and cleanup audits have actual successful replies")
        n = math.prod(case["shape"])
        values = [complex(i + 1, -i - 2) if case["source"].startswith("complex") else i + 1 for i in range(n)]
        expected_exports = [packed(case["source"], values), packed(case["target"], values)]
        final_dtype = case["target"]
        if case["chain"]:
            final_dtype = "complex128" if case["target"] == "complex64" else "complex64"
            expected_exports.append(packed(final_dtype, values))
        if case["mutation"] != "none":
            expected_exports.append(packed(case["source"] if case["mutation"] == "source" else case["target"], [3] * n))
        seed = [complex(2 * i + 1, -3 * i - 2) if final_dtype.startswith("complex") else 2 * i + 1 for i in range(n)]
        for check in case["checks"]:
            gradient = packed(check["dtype"], [v * check["repetition"] for v in seed])
            need(check["raw_hex"] == gradient.hex(), "exact independent cast-adjoint gradient bytes")
            expected_exports.append(gradient)
        exports = [payload for opcode, _, payload in rows if opcode == 98]
        need(exports == expected_exports, "all ordered forward, mutation and gradient bytes equal the raw native replies")
        total_frames += len(events)
        total_audits += len(audits)
        total_exports += len(exports)
        total_gradients += len(case["checks"])
    need(names == set(raw) and total_audits == 992 and total_gradients == 512, "complete case/file and audit populations")
    need(all(p.read_bytes() == raw[p.relative_to(directory).as_posix()] for p in paths), "readback inputs changed")
    return report, {"counts": counts, "clean_processes": 104, "complete_request_response_pairs": total_frames,
                    "owner_audit_replies": total_audits, "ordered_export_replies": total_exports,
                    "gradient_exports_recomputed": total_gradients,
                    "files": {name: pin(data) for name, data in raw.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -S -B")
    need(not args.output.exists(), "fresh readback output required")
    reports, roles = {}, {}
    for role in ("client14", "canonical-client14"):
        reports[role], roles[role] = read_role(args.records, role)
    left, right = reports.values()
    need(left["cases"] == right["cases"] and left["native_identity"] == right["native_identity"]
         and left["controller"] == right["controller"], "same-image, same-plan client observations")
    result = {"status": "PASS_COMPLETE_LIVE_OWNER_READBACK", "native": left["native_identity"],
              "case_observations_equal": True, "native_executed": False, "compiler_executed": False,
              "linker_executed": False, "roles": roles}
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "native": result["native"], "processes": 208,
                      "frame_pairs": sum(r["complete_request_response_pairs"] for r in roles.values()),
                      "gradient_exports_recomputed": 1024, "output": str(args.output)}, sort_keys=True))


if __name__ == "__main__":
    main()
