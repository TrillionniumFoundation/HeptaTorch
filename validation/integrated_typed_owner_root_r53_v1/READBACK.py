#!/usr/bin/env python3
"""Independently read complete typed-owner archive, native processes and frames."""
import argparse, collections, gzip, hashlib, json, struct, tarfile
from pathlib import Path, PurePosixPath


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("archive", "index", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    archive_raw, index_raw = args.archive.read_bytes(), args.index.read_bytes()
    need(pin(archive_raw) == {"bytes":14750168,"sha256":"a972bc383a4a242270bb05d131f46a572c080844659c34e99fcdd6782c558514"}, "exact original archive")
    need(pin(index_raw) == {"bytes":210098,"sha256":"103b41a032a613674fa57322dcf37a0727b8693df17b123f75489a8881504de4"}, "exact original index")
    index, files = json.loads(gzip.decompress(index_raw)), {}
    with tarfile.open(args.archive, "r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and not name.is_absolute() and ".." not in name.parts
                 and str(name) == member.name and member.name in index["files"] and member.name not in files, "safe unique original member")
            raw = archive.extractfile(member).read()
            need(pin(raw) == index["files"][member.name], "complete member digest: " + member.name)
            files[member.name] = raw
    need(set(files) == set(index["files"]) and len(files) == 6586, "every original member read")
    native = pin(files["cold/native/heptatorch"])
    need(native == index["native"] == {"bytes":16773120,"sha256":"0ab903cf3efe08534ee336da88c91c6f8396fef063c1ae918224cde560d4ccb2"}, "exact successor ELF")
    source_raw = files["source/SOURCE_INDEX.json"]
    source = json.loads(source_raw)
    need(pin(source_raw) == index["source_index"] and pin(source_raw)["sha256"] == "aed0d8bc1af023a3430fd26e67388806a6f5e1f9947d19b510020a3ace1f88a2", "complete source identity")
    need(len(source["files"]) == 110 and source["unit_count"] == 64, "complete source census")
    for name, identity in source["files"].items():
        need(pin(files["source/candidate/" + name]) == identity, "every original source")
    build = json.loads(files["cold/native/build.json"])
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and not build["objects_reused"] and build["all_inputs_unchanged"]
         and len(build["units"]) == 64 and len(build["processes"]) == 65, "fresh complete build")
    need(build["limits"] == source["limits"] and len(build["limits"]) == 14
         and build["native_sha256"] == native["sha256"] and build["native_bytes"] == native["bytes"], "same-image original limits")
    for process in build["processes"]:
        need(process["started"] and process["exit_code"] == 0 and process["stdout_EOF"]
             and process["stderr_EOF"] and process["stderr_bytes"] == 0, "complete native child")
    for unit, process in zip(build["units"], build["processes"]):
        need(pin(files["cold/native/" + unit["name"] + ".o"]) == {"bytes":unit["object_bytes"],"sha256":unit["object_sha256"]}
             == {"bytes":process["stdout_bytes"],"sha256":process["stdout_sha256"]}, "complete original object bytes")
        name = "source82/tools/current_runtime/source/units/" + unit["name"] + ".hepta"
        need(unit["source_sha256"] == process["input_sha256"] == source["files"][name]["sha256"], "actual compiler source")
    groups, frame_count = collections.Counter(), 0
    for name, raw in sorted(files.items()):
        if not name.endswith("/transport.json"):
            continue
        directory, terminal = name[:-len("transport.json")], json.loads(raw)
        need(terminal["binary_before"] == terminal["binary_after"] == native
             and terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
             and not terminal["cleanup_errors"] and terminal["error"] is None
             and not terminal["automatic_request_retry"], "complete native terminal")
        events_raw = files[directory + "frames.jsonl"]
        events = [json.loads(line) for line in events_raw.splitlines()]
        need(len(events) == terminal["completed_frames"] == terminal["attempted_frames"]
             and pin(events_raw) == terminal["frames.jsonl"], "complete frame index")
        for filename, magic, key in (("requests.frames.bin",b"HTOWNR01","request"),("responses.frames.bin",b"HTOWNS01","response")):
            stream, offset = files[directory + filename], 0
            need(pin(stream) == terminal[filename], "complete terminal stream")
            for number, event in enumerate(events, 1):
                need(offset + 16 <= len(stream) and stream[offset:offset + 8] == magic, "whole envelope")
                end = offset + 16 + struct.unpack_from("<Q", stream, offset + 8)[0]
                need(end <= len(stream) and event["frame"] == number and pin(stream[offset:end]) == event[key], "complete indexed frame")
                offset = end
            need(offset == len(stream), "no unindexed trailing bytes")
        need(terminal["stderr"] == terminal["stdout_after_responses"] == pin(b""), "empty native trailing streams")
        groups[name.split("/",1)[0]] += 1
        frame_count += len(events)
    need(dict(groups) == {"initial-typed":76,"typed":76,"parameter":66,"ordinary":656}, "all 874 native processes")
    populations = []
    expected_failed = {"float16_strided","bfloat16_strided","float32_control_source0","float32_control_source1"}
    for group, total, passed in (("initial-typed",38,38),("typed",38,38),("parameter",33,29)):
        for role in ("canonical-client14","client14"):
            report = json.loads(files[group + "/" + role + "/report.json"])
            need(len(report["cases"]) == report["total"] == total and report["passed"] == passed
                 == sum(row["status"] == "PASS" for row in report["cases"])
                 and report["native"] == native and report["all_inputs_unchanged"], "exact original case census")
            failed = {row["case"]["name"] for row in report["cases"] if row["status"] != "PASS"}
            need(failed == (expected_failed if group == "parameter" else set()), "actual failures retained")
            if group == "typed":
                for row in report["cases"]:
                    for filename in ("requests.frames.bin","responses.frames.bin"):
                        suffix = role + "/" + row["case"]["name"] + "/" + filename
                        need(files["initial-typed/" + suffix] == files["typed/" + suffix], "original typed observations byte-identical")
            populations.append({"group":group,"role":role,"total":total,"passed":passed,"failed":sorted(failed)})
    ordinary = json.loads(files["ordinary/REPORT.json"])
    need(ordinary["status"] == "PASS" and ordinary["passed"] == ordinary["total"] == 656
         and len(ordinary["suites"]) == 10 and ordinary["all_inputs_unchanged"]
         and not ordinary["page12_executed"] and not ordinary["full680_qualified"], "separate ordinary 656")
    need(json.loads(files["initial-typed/REPORT.json"])["status"] == "FAIL", "original wrapper refusal retained")
    result = {"schema":"heptatorch.integrated-typed-owner.root-readback.r53.v1","status":"PASS_COMPLETE_RECORD_READBACK",
              "archive":pin(archive_raw),"index":pin(index_raw),"members":len(files),"decoded_member_bytes":sum(map(len,files.values())),
              "native":native,"source_index":pin(source_raw),"source_files":110,"cold_processes":65,
              "native_processes":sum(groups.values()),"native_frame_pairs":frame_count,"groups":dict(groups),"populations":populations,
              "ordinary656":{k:ordinary[k] for k in ("status","passed","total","native_frame_pairs")},
              "all_source_archive_object_and_frame_bytes_read":True,"initial_host_warning_refusal_preserved":True,
              "parameter_failures_preserved":True,"initial_final_typed_request_response_bytes_equal":True,
              "native_execution_performed_by_this_reader":False,"full680_qualified":False,
              "full_pytorch_rewrite_complete":False,"reader":pin(Path(__file__).read_bytes())}
    with args.output.open("x") as output:
        json.dump(result,output,indent=2,sort_keys=True)
        output.write("\n")
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
