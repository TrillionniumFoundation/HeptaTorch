#!/usr/bin/env python3
"""Read-only replay of the preserved F64 packet-control failure; no product process."""
from pathlib import Path, PurePosixPath
import argparse
import ast
import collections
import hashlib
import json
import lzma
import struct

PREFIX = "runner-temp/f64-view2077-original1124-ci/native/"
CONTROL = PREFIX + "packet-controls/"
ORIGINAL_HEAD = "015ec39204ee4882778745b58077711e5be5c94a"
ELF = "93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56"
SOURCE = "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8"
LAST_OWNER = "a6455ff6780aac299a012f41a83290e41245ece3bd0b934cb36ee78a33b53f1d"
LOG_PIN = {"bytes": 5500787, "sha256": "077d1ce6bc902f556e8b1ea794639bdf4349dc26537038967565a35dc092468c",
           "git_blob_sha1": "510a8f57ebdf47f7d460d63134bc8145b8c6d5c4"}
RESULT_PIN = {"bytes": 8690, "sha256": "4ede0d3803edbd742ee2d8fd4ab2a1d10d24e7646a81ca0fb74df7d2ff01062a"}
SOURCE_PINS = {
    "tests/differentiable_view_native_review/protocol.py": (4215, "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"),
    "tests/differentiable_view_native_review/owner_client.py": (9780, "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
    "tests/numeric_predicates/native.py": (12082, "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d"),
    "tests/f64_view/native.py": (28232, "9aea7263c366c1c596f9df7b5885b33858085a19b01861a3f278231d146be514"),
    "tests/f64_view/run.py": (13020, "4d5899f8c3a3f5592e18abc5c7c9d36229136d80a7512079149a0eaab83946ee"),
}

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def check_pin(raw, expected, label):
    actual = pin(raw)
    need(all(actual[k] == v for k, v in expected.items()), label)
    return actual

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def jread(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def frame_bodies(raw, magic):
    rows = []
    offset = 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), "whole frame header")
        marker, size = struct.unpack_from("<8sQ", raw, offset)
        need(marker == magic and 0 <= size <= 1 << 20, "fixed frame envelope")
        end = offset + 16 + size
        need(end <= len(raw), "whole frame body")
        rows.append((offset, raw[offset + 16:end]))
        offset = end
    need(offset == len(raw), "exact frame EOF")
    return rows

def read_only_parse(source_text):
    module = ast.parse(source_text)
    definitions = [node for node in module.body
                   if isinstance(node, ast.FunctionDef) and node.name == "parse"]
    need(len(definitions) == 1, "one original pure protocol decoder")
    definition = definitions[0]
    # Execute the exact original pure decoder definition only. No imports, transport,
    # subprocess, OwnerSession constructor, or product source is executed.
    unit = ast.fix_missing_locations(ast.Module(body=[definition], type_ignores=[]))
    namespace = {"struct": struct}
    exec(compile(unit, "<exact-original-protocol.parse>", "exec"), namespace)
    return namespace["parse"], ast.get_source_segment(source_text, definition)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    output = args.output
    need(not output.exists(), "create-only read-only result")
    result_path = root / "recovered-bom-v2/result.json"
    receiver_bytes = result_path.read_bytes()
    check_pin(receiver_bytes, RESULT_PIN, "exact original successful receiver result")
    receiver = jread(receiver_bytes)
    check_pin((root / "original-job.log").read_bytes(), LOG_PIN, "whole original diagnostic log")
    need(receiver["status"] == "PASS_COMPLETE_ORIGINAL_CARRIER"
         and receiver["frames"] == 494 and receiver["product_execution"] is False,
         "original transport receiver result")
    need((receiver["diagnostic_run"], receiver["diagnostic_job"]) == (49502512061, 152396285502),
         "exact diagnostic job")
    role_rows = receiver["carrier"]["roles"]
    need(len(role_rows) == 27 and len({row["role"] for row in role_rows}) == 27,
         "all 27 original roles")
    bodies = {}
    role_pins = {}
    for row in role_rows:
        local_name = row["body_file"]
        need(PurePosixPath(local_name).name == local_name, "flat restored body name")
        raw = (root / "recovered-bom-v2/original-roles" / local_name).read_bytes()
        role_pins[row["role"]] = check_pin(raw, {"bytes": row["bytes"], "sha256": row["sha256"]},
                                         "whole original role " + row["role"])
        bodies[row["role"]] = raw
    need(sum(len(body) for body in bodies.values()) == 27514079
         and receiver["carrier"]["uncompressed_bytes"] == 27519288,
         "all original role bytes plus the original 5209-byte carrier header")
    diagnostic = jread(bodies["diagnostic-result.json"])
    manifest = jread(bodies["original-manifest.json"])
    need(diagnostic["product_rerun"] is False and diagnostic["raw_bytes_transformed"] is False,
         "transport preserved original bytes")
    need(all(diagnostic[key] is False for key in ("native", "Torch", "SOURCE", "cold")),
         "no product execution by diagnostic")
    original = diagnostic["original"]
    need(original == receiver["original_run"], "same original job identity")
    need(original["run_id"] == 49486911778 and original["job_id"] == 152343781186
         and original["head_sha"] == ORIGINAL_HEAD and original["conclusion"] == "failure",
         "original failed job")
    need(diagnostic["artifact"] == receiver["original_artifact"], "original archive identity")
    need(manifest["archive"]["size"] == 2410864640
         and manifest["archive"]["sha256"] == receiver["full_tar"]["sha256"],
         "whole original inner TAR identity")
    manifest_rows = manifest["members"]
    need(len(manifest_rows) == 60457
         and len({row["path"] for row in manifest_rows}) == 60457,
         "whole original manifest unique member population")
    by_path = {row["path"]: row for row in manifest_rows}
    kinds = dict(collections.Counter(row["kind"] for row in manifest_rows))
    need(kinds == {"directory": 5232, "file": 55212, "symlink": 13},
         "original manifest type population")
    selection = diagnostic["full_tar"]["selection"]
    need(len(selection) == 21 and diagnostic["absent_selected_paths"] == [],
         "all selected original bodies")
    need(sorted(row["original_record"]["path"] for row in selection) == sorted(diagnostic["requested_paths"]),
         "exact selected path scope")
    for selected in selection:
        original_row = selected["original_record"]
        path = original_row["path"]
        need(by_path[path] == original_row, "lossless complete original metadata, including ns")
        need(original_row["kind"] == "file", "selected original regular file")
        check_pin(bodies[path], {"bytes": original_row["size"], "sha256": original_row["sha256"]},
                  "selected original whole file")
    need(sum(len(bodies[path]) for path in diagnostic["requested_paths"]) == 5431336,
         "all selected original body bytes")

    sources = jread((root / "frozen-sources.json").read_bytes())
    need(sources["head"] == ORIGINAL_HEAD and set(sources["files"]) == set(SOURCE_PINS),
         "frozen source input scope")
    for name, (size, sha) in SOURCE_PINS.items():
        row = sources["files"][name]
        raw = row["text"].encode("utf-8")
        check_pin(raw, row["identity"], "complete source identity")
        need((len(raw), hashlib.sha256(raw).hexdigest()) == (size, sha), "fixed original source bytes")
    parse, parse_text = read_only_parse(sources["files"]["tests/differentiable_view_native_review/protocol.py"]["text"])
    native_text = sources["files"]["tests/f64_view/native.py"]["text"]
    native_ast = ast.parse(native_text)
    invalid_sites = []
    for function in native_ast.body:
        if isinstance(function, ast.FunctionDef):
            for node in ast.walk(function):
                if isinstance(node, ast.Constant) and type(node.value) is int and node.value == 125:
                    invalid_sites.append({"function": function.name, "line": node.lineno, "column": node.col_offset})
    need(len(invalid_sites) == 2 and {row["function"] for row in invalid_sites} == {"factory_view_packet", "packet_controls"},
         "the two exact old unknown-suffix literals")

    requests_raw = bodies[CONTROL + "raw/requests.frames.bin"]
    responses_raw = bodies[CONTROL + "raw/responses.frames.bin"]
    requests = frame_bodies(requests_raw, b"HTOWNR01")
    responses = frame_bodies(responses_raw, b"HTOWNS01")
    need(len(requests) == len(responses) == 65, "all 65 original exchanges")
    transport = jread(bodies[CONTROL + "raw/transport.json"])
    finish = jread(bodies[CONTROL + "finish.json"])
    need(transport["frames"] == 65 and len(transport["rows"]) == 65 and transport["pid"] == 2666
         and transport["exit_code"] == 0 and transport["responses_before_stdin_eof"] is True
         and transport["executable_sha256"] == ELF, "exact original transport terminal")
    need(finish == {"executable_sha256": ELF, "exit_code": 0, "forced_cleanup": False,
                    "frames": 65, "mapping_reads": 1, "owner_reads": 53,
                    "stderr_EOF": True, "stdout_EOF": True}, "original child complete terminal and EOF")
    frames = []
    for number, ((request_offset, request), (response_offset, response), row) in enumerate(
            zip(requests, responses, transport["rows"]), 1):
        need(row == {"frame": number, "pid": 2666, "response_bytes": len(response), "stdin_open": True},
             "every original transport row")
        status, records = parse(response)
        header = None
        commands = []
        if len(request) >= 32:
            magic, count, declared_bytes, flags = struct.unpack_from("<8s3Q", request)
            header = {"magic_hex": magic.hex(), "declared_count": count,
                      "declared_bytes": declared_bytes, "flags": flags}
            # Intentionally invalid requests remain invalid; decode only complete
            # physically present command words without normalizing headers.
            if magic == b"HTORCH03":
                for offset in range(32, min(len(request), 32 + count * 64) - 63, 64):
                    commands.append(list(struct.unpack_from("<8Q", request, offset)))
        frames.append({
            "frame": number, "request_offset": request_offset, "response_offset": response_offset,
            "request": pin(request), "response": pin(response), "request_header": header,
            "commands_physically_present": commands, "status": status,
            "records": [{"opcode": record["opcode"], "value": record["value"],
                         "payload": pin(record["payload"])} for record in records],
        })
    last_request = requests[-1][1]
    last_response = responses[-1][1]
    need(len(last_request) == 240 and last_request[:8] == b"HTORCH03"
         and struct.unpack_from("<3Q", last_request, 8) == (2, 240, 0), "exact failed request header")
    need(struct.unpack_from("<8Q", last_request, 32) == (111, 4311744513, 160, 80, 0, 0, 0, 0)
         and struct.unpack_from("<8Q", last_request, 96) == (125, 4311744513, 0, 0, 0, 0, 0, 0),
         "exact original direct-view plus125 request")
    need(last_response.hex() == "48544f5253503033030000000000000000000000000000000700000000000000"
         and parse(last_response) == (7, []), "original exact status7 and zero records")

    owners = jread(bodies[CONTROL + "owners.json"])
    need(len(owners) == 53, "all original Owner observations")
    unique_owner_hashes = sorted({row["sha256"] for row in owners})
    need(len(unique_owner_hashes) == 12, "all twelve complete Owner bodies")
    decoded = {}
    owner_bodies = []
    for sha in unique_owner_hashes:
        raw = bodies[CONTROL + sha + ".owner.xz"]
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
        body = decoder.decompress(raw, max_length=(64 << 20) + 1)
        need(decoder.eof and not decoder.unused_data and len(body) <= 64 << 20, "bounded whole XZ Owner EOF")
        need(hashlib.sha256(body).hexdigest() == sha and len(body) == 699024,
             "complete decompressed Owner hash and length")
        decoded[sha] = body
        owner_bodies.append({"compressed_role": CONTROL + sha + ".owner.xz",
                             "compressed": pin(raw), "decompressed": pin(body)})
    previous_frame = 0
    for owner in owners:
        need(set(owner) == {"frame", "length", "live", "pointer", "sha256"}, "exact Owner observation schema")
        need(previous_frame <= owner["frame"] <= 65 and owner["frame"] >= 1, "Owner original frame order")
        need(owner["live"] == 1 and owner["pointer"] in (139951917023248, 139951917723664)
             and owner["length"] == len(decoded[owner["sha256"]]), "all original Owner observation bindings")
        previous_frame = owner["frame"]
    before = [row for row in owners if row["frame"] == 64]
    after = [row for row in owners if row["frame"] == 65]
    need(len(before) == 2 and len(after) == 1, "exact last before/after Owner observations")
    expected_owner = {"length": 699024, "live": 1, "pointer": 139951917023248, "sha256": LAST_OWNER}
    need(all({key: value for key, value in row.items() if key != "frame"} == expected_owner
             for row in before + after), "all physical Owner metadata equal")
    need(decoded[before[-1]["sha256"]] == decoded[after[0]["sha256"]],
         "complete byte-for-byte Owner rollback at the actual failed frame")
    maps = jread(bodies[CONTROL + "maps.json"])
    need(len(maps) == 1 and maps[0]["frame"] == 64 and maps[0]["path"] == "maps-000.txt",
         "only the actual before-failure maps observation")
    check_pin(bodies[CONTROL + maps[0]["path"]],
              {"bytes": maps[0]["bytes"], "sha256": maps[0]["sha256"]}, "full original maps text")
    observation = jread(bodies[CONTROL + "observation.json"])
    report = jread(bodies[PREFIX + "report.json"])
    need(observation["status"] == "FAIL" and observation["name"] == "packet-controls"
         and observation["checks"] == 318 and observation["finish"] == {"frames": 65, "owner_reads": 53, "mapping_reads": 1},
         "actual original test failure")
    need(observation["error"]["message"] == "allocated direct view and invalid suffix roll back complete root retention"
         and observation["error"]["type"] == "ValueError", "original unchanged strict failure")
    need(report["status"] == "FAIL" and report["failures"] == ["packet-controls"]
         and report["source_sha256"] == SOURCE and report["native_sha256"] == ELF, "whole original report status and candidate")
    need(len(report["results"]) == report["native_sessions"] == 1175 and report["cases"] == 1124,
         "complete original1124/1175 report")
    need([row for row in report["results"] if row["status"] != "PASS"] == [observation],
         "exactly the preserved packet-control failure in the original complete report")
    need(sum(row["checks"] for row in report["results"]) == report["checks"] == 391954,
         "full original report check total")
    need(sum(row["finish"]["frames"] for row in report["results"]) == report["frames"] == 55551
         and sum(row["finish"]["owner_reads"] for row in report["results"]) == report["owner_reads"] == 30192
         and sum(row["finish"]["mapping_reads"] for row in report["results"]) == report["mapping_reads"] == 7,
         "full original report observed process totals")
    result = {
        "schema": "heptatorch.f64.original-packet-control-complete-readonly-diagnosis.v1",
        "status": "PASS_ORIGINAL_FAILURE_FULLY_BOUND",
        "original": original,
        "diagnostic": {"run_id": 49502512061, "job_id": 152396285502, "log": LOG_PIN,
                       "receiver_result": pin(receiver_bytes)},
        "complete_roles": role_pins, "whole_original_manifest": {
            "members": 60457, "kinds": kinds, "selected_original_files": 21,
            "selected_bytes": 5431336, "metadata_preserved_losslessly": True},
        "frozen_sources": {name: row["identity"] for name, row in sources["files"].items()},
        "original_protocol_parse": pin(parse_text.encode("utf-8")),
        "frame_count": 65, "frames": frames,
        "all_request_bytes": pin(requests_raw), "all_response_bytes": pin(responses_raw),
        "status_population": dict(collections.Counter(str(row["status"]) for row in frames)),
        "owner_observations": owners, "owner_bodies": owner_bodies,
        "decompressed_owner_unique_bytes": sum(len(body) for body in decoded.values()),
        "original_final_request_hex": last_request.hex(), "original_final_response_hex": last_response.hex(),
        "failure": {"frame": 65, "request_opcodes": [111, 125], "actual_status": 7,
                    "expected_status": 4, "records": 0, "owner_before": before, "owner_after": after,
                    "complete_owner_equal": True, "mapping_after_failure_observed": False,
                    "later_factory_invalid_suffix_executed": False,
                    "original_observation": observation},
        "original_report": {"identity": pin(bodies[PREFIX + "report.json"]), "status": "FAIL",
                            "cases": 1124, "native_sessions": 1175, "frames": 55551,
                            "checks": 391954, "owner_reads": 30192, "mapping_reads": 7,
                            "protocol_controls": report["protocol_controls"],
                            "protocol_refusals": report["protocol_refusals"],
                            "protocol_view_successors": report["protocol_view_successors"],
                            "sole_failed_result": "packet-controls"},
        "original_unknown_suffix_sites": invalid_sites,
        "boundaries": {"no_source_or_product_reexecution": True, "no_Torch": True,
                       "no_original_file_mutation": True, "all_recovered_Owner_bytes_decoded": True,
                       "not_a_new_numerical_qualification": True,
                       "other_original_native_child_raw_bodies_not_selected": True,
                       "all_other1174_PASS_are_original_report_claims_only": True},
    }
    serialized = (json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    with output.open("xb") as handle:
        handle.write(serialized)
    print(json.dumps({"status": result["status"], "result": pin(serialized),
                      "original_status": "FAIL", "actual_frame_status": 7,
                      "original_expected_status": 4, "frames": 65, "owner_rows": 53,
                      "owner_bodies": 12, "whole_owner_bytes": sum(map(len, decoded.values())),
                      "complete_owner_equal": True, "product_execution": False}, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
