#!/usr/bin/env python3
"""Independently cold-build the exact recovered common2778 source twice."""

import argparse
import base64
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import traceback
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT = HERE / "source-contract.json"
PREFIX = "COMMON2778_LOSSLESS_EXPORT_"
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
BUILDER = "tools/current_runtime/linker_image16_v1/portable.py"
RNG = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
OWNERS = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
SUPERVISOR = "tests/current_runtime_process.py"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def state(value):
    return {key: getattr(value, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "complete canonical ordinary input: " + str(path))
    raw = path.read_bytes()
    need(state(before) == state(path.lstat()), "input changed during full read: " + str(path))
    return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
    temporary.replace(path)


def relative(name):
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts and ".." not in path.parts
         and "." not in path.parts and str(path) == name, "canonical repository path")
    return ROOT.joinpath(*path.parts)


def inputs(contract):
    facts = {}
    for name, expected in contract["fixed_inputs"].items():
        raw, fact = read(relative(name))
        need(identity(raw) == expected, "complete fixed input changed: " + name)
        facts[name] = fact
    for path in (Path(__file__).resolve(), CONTRACT):
        _, fact = read(path)
        facts[str(path.relative_to(ROOT))] = fact
    return facts


def provenance(contract):
    base = relative(contract["provenance"].rstrip("/"))
    run = decode(read(base / "run.json")[0])
    jobs = decode(read(base / "jobs.json")[0])["jobs"]
    artifacts = decode(read(base / "artifacts.json")[0])["artifacts"]
    origin = contract["source_origin"]
    need(run["id"] == origin["run_id"] and run["head_sha"] == origin["head"]
         and run["status"] == "completed" and run["conclusion"] == "success"
         and run["event"] == "push", "original complete source-producing run")
    need(len(jobs) == 1 and jobs[0]["id"] == origin["job_id"]
         and jobs[0]["run_id"] == origin["run_id"] and jobs[0]["status"] == "completed"
         and jobs[0]["conclusion"] == "success", "original complete source-producing job")
    need(len(artifacts) == 1 and artifacts[0]["id"] == origin["artifact_id"]
         and artifacts[0]["size_in_bytes"] == origin["artifact_bytes"]
         and artifacts[0]["digest"] == origin["artifact_digest"]
         and artifacts[0]["workflow_run"]["id"] == origin["run_id"]
         and artifacts[0]["workflow_run"]["head_sha"] == origin["head"],
         "original complete archive transport identity")
    records = []
    timestamp = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[0-9:.]+Z (.*)$")
    for line in read(base / "official-job.log")[0].decode("utf-8").splitlines():
        match = timestamp.fullmatch(line)
        if match and match[1].startswith("{"):
            record = decode(match[1])
            need(isinstance(record, dict), "whole source-job JSON record")
            records.append(record)
    need(len(records) == origin["complete_log_records"], "entire original JSON record count")
    exports = [row for row in records if str(row.get("record", "")).startswith(PREFIX)]
    need({row.get("channel") for row in exports} == set(contract["channels"]),
         "exact complete lossless channel population")
    recovered = {}
    for channel, expected in contract["channels"].items():
        rows = [row for row in exports if row["channel"] == channel]
        begin = [row for row in rows if row["record"] == PREFIX + "BEGIN"]
        chunks = [row for row in rows if row["record"] == PREFIX + "CHUNK"]
        end = [row for row in rows if row["record"] == PREFIX + "END"]
        need(len(begin) == len(end) == 1 and len(chunks) == expected["chunk_count"]
             and len(rows) == len(chunks) + 2, "complete unique lossless record census")
        first, last = begin[0], end[0]
        need(rows[0] == first and rows[-1] == last
             and first["encoding"] == "base64" and first["compression"] == "zlib"
             and first["chunk_bytes"] == expected["chunk_bytes"]
             and first["chunk_count"] == last["chunk_count"] == expected["chunk_count"]
             and first["raw"] == last["raw"] == expected["raw"]
             and first["compressed"] == last["compressed"] == expected["compressed"]
             and last["complete_zlib_EOF_and_byte_roundtrip"] is True,
             "entire lossless begin/end metadata")
        segments, offset = [], 0
        for index, row in enumerate(chunks):
            data = base64.b64decode(row["data"], validate=True)
            need(row["index"] == index and row["count"] == len(chunks)
                 and row["compressed_offset"] == offset
                 and len(data) == row["compressed_bytes"]
                 and 0 < len(data) <= expected["chunk_bytes"]
                 and (index == len(chunks) - 1 or len(data) == expected["chunk_bytes"])
                 and identity(data)["sha256"] == row["sha256"],
                 "complete ordered chunk identity and extent")
            segments.append(data)
            offset += len(data)
        compressed = b"".join(segments)
        need(identity(compressed) == expected["compressed"], "entire compressed channel")
        inflater = zlib.decompressobj()
        raw = inflater.decompress(compressed, expected["raw"]["bytes"] + 1)
        need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail,
             "exact complete zlib EOF without trailing or truncated bytes")
        raw += inflater.flush()
        need(identity(raw) == expected["raw"], "entire decoded channel")
        need(raw == read(relative(contract["channel_files"][channel]))[0],
             "every published source/evidence byte equals original complete channel")
        recovered[channel] = dict(raw=identity(raw), compressed=identity(compressed),
                                  chunks=len(chunks), complete_EOF=True)
    source = read(relative(contract["source"]))[0]
    starts = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", source, re.M))
    definitions = {}
    for index, match in enumerate(starts):
        name = match[1].decode("ascii")
        need(name not in definitions, "unique complete HIA function")
        end = starts[index + 1].start() if index + 1 < len(starts) else len(source)
        body = source[match.start():end]
        need(body.endswith(b"end\n"), "complete HIA body end")
        definitions[name] = body
    graph = decode(read(relative(contract["channel_files"]["callgraph"]))[0])
    nodes = {}
    reverse = {name: [] for name in definitions}
    external = {}
    calls = 0
    for name, body in definitions.items():
        ordered = [value.decode("ascii") for value in
                   re.findall(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', body)]
        nodes[name] = dict(body=identity(body), ordered_callees=ordered)
        calls += len(ordered)
        for callee in ordered:
            if callee in reverse:
                reverse[callee].append(name)
            else:
                external.setdefault(callee, []).append(name)
    need(len(definitions) == graph["functions"] == contract["functions"] == 2778
         and calls == 29876 and len(external) == 9,
         "all exact main functions and named call occurrences")
    need(graph["all_complete_function_nodes"] == nodes
         and graph["complete_reverse_callers"] == reverse
         and graph["all_named_external_callees"] == external
         and graph["source"]["bytes"] == len(source)
         and graph["source"]["sha256"] == identity(source)["sha256"],
         "every whole function body and all ordered forward/reverse/external calls")
    return dict(original_source_origin=origin, complete_log_records=len(records),
                channels=recovered, functions=len(definitions), named_calls=calls,
                external_names=sorted(external), every_published_channel_byte_equal=True,
                entire_function_and_callgraph_equal=True, compiler_executed=False,
                application_executed=False)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def check_receipt(receipt, directory):
    persisted = decode(read(directory / "runner.json")[0])
    need(persisted == receipt and receipt["started"] is True
         and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and not receipt.get("timed_out", False)
         and receipt["forced_cleanup"] is False and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == []
         and "execution_error" not in receipt,
         "complete successful supervised process and clean entire process tree")
    for name in ("stdout", "stderr"):
        raw = read(directory / ("runner." + name))[0]
        need(identity(raw) == dict(bytes=receipt[name + "_bytes"],
             sha256=receipt[name + "_sha256"]), "complete supervised output stream")
    need(receipt["stderr_bytes"] == 0, "original child stderr must remain empty")


def check_native(output, contract):
    report = decode(read(output / "build.json")[0])
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["functions"] == report["complete_core_bodies_matched"] == contract["functions"]
         and report["units_planned"] == len(report["units"]) == contract["units"]
         and report["compiler_sha256"] == contract["compiler"]["sha256"]
         and report["linker_sha256"] == contract["linker"]["sha256"]
         and report["source_sha256"] == contract["fixed_inputs"][contract["source"]]["sha256"]
         and report["limits"] == contract["limits"] and report["link_exit"] == 0
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["result_executable_executed"] is False
         and report["runtime_qualified"] is False and report["torch_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "complete original native build outcome and unchanged limits")
    need(report["stack"]["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"],
         "actual complete native stack budget")
    image, image_fact = read(output / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"]),
         "whole actual produced executable")
    units = report["units"]
    need([row["name"] for row in report["processes"]] == [row["name"] for row in units] + ["link"],
         "all original compiler children and final linker retained")
    files = {}
    for row in units:
        name = row["name"]
        source, _ = read(output / (name + ".hepta"))
        obj, fact = read(output / (name + ".o"))
        need(identity(source)["sha256"] == row["source_sha256"]
             and identity(obj) == dict(bytes=row["object_bytes"], sha256=row["object_sha256"])
             and row["compiler_exit"] == 0 and row["compiler_stderr_bytes"] == 0,
             "entire actual unit source and object")
        files[name] = fact
    for row in report["processes"]:
        name = row["name"]
        payload = read(output / ("link.request.bin" if name == "link" else name + ".hepta"))[0]
        stdout = image if name == "link" else read(output / (name + ".o"))[0]
        stderr = read(output / (name + ".stderr"))[0]
        need(row["started"] is True and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and not row.get("timed_out", False)
             and identity(payload) == dict(bytes=row["input_bytes"], sha256=row["input_sha256"])
             and identity(stdout) == dict(bytes=row["stdout_bytes"], sha256=row["stdout_sha256"])
             and identity(stderr) == dict(bytes=row["stderr_bytes"], sha256=row["stderr_sha256"])
             and len(stderr) == 0, "complete native process payload and both EOF streams")
    for name, expected in report["inputs"].items():
        raw, _ = read(Path(name))
        need(identity(raw) == expected, "all original native inputs remain byte-identical")
    return report, dict(executable=image_fact, objects=files)


def native_pair(output, contract, compiler, linker, report):
    need(compiler is not None and linker is not None, "fresh fixed compiler and linker paths required")
    for path, expected in ((compiler, contract["compiler"]), (linker, contract["linker"])):
        raw, _ = read(path)
        need(identity(raw) == expected, "whole fresh pinned native tool")
    root = output.parent
    for name, expected in (("toolchain", "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
                           ("linker32", "PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"),
                           ("linker16", "PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY")):
        tool_report = decode(read(root / name / "build.json")[0])
        need(tool_report["status"] == expected and tool_report["all_inputs_unchanged"] is True,
             "actual successful fixed toolchain stage: " + name)
    supervisor = module(relative(SUPERVISOR), "common2778_original_process_supervisor")
    process_root = output / "processes"
    process_root.mkdir()
    snapshots = {}
    reports = {}
    for side in ("a", "b"):
        source = output / side / "source"
        native = output / side / "native"
        commands = (
            ("partition", [sys.executable, "-I", "-S", "-B", str(relative(PARTITION)),
                "--runtime", str(relative(contract["source"])), "--rng", str(relative(RNG)),
                "--owners", str(relative(OWNERS)), "--name", "common2778-exact-double-cold-v1",
                "--prefix", "common2778", "--output", str(source)]),
            ("native", [sys.executable, "-I", "-S", "-B", str(relative(BUILDER)),
                "--manifest", str(source / "manifest.json"), "--source-root", str(source),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(native)]),
        )
        for phase, command in commands:
            directory = process_root / (side + "-" + phase)
            directory.mkdir()
            receipt = supervisor.execute(command, directory, contract["outer_phase_timeout_seconds"], cwd=ROOT)
            report["supervised_processes"].append(dict(side=side, phase=phase, receipt=receipt))
            save(output / "result.json", report)
            check_receipt(receipt, directory)
        reports[side], snapshots[side] = check_native(native, contract)
    left, right = reports["a"], reports["b"]
    for field in ("units", "source_sha256", "functions", "blocks", "instructions", "units_planned",
                  "complete_core_bodies_matched", "global_exports", "module_dependencies", "limits",
                  "native_sha256", "native_bytes", "stack", "linker_image16_derivation"):
        need(left[field] == right[field], "complete deterministic cold report field: " + field)
    compared = []
    names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]
    names += [row["name"] + suffix for row in left["units"] for suffix in (".hepta", ".o")]
    for name in names:
        a, fa = read(output / "a/native" / name)
        b, fb = read(output / "b/native" / name)
        need(a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])
             != (fb["stat"]["st_dev"], fb["stat"]["st_ino"]),
             "all independently produced cold bytes and distinct files: " + name)
        compared.append(dict(path=name, identity=identity(a), distinct_inodes=True))
    for side in ("a", "b"):
        check_native(output / side / "native", contract)
    total = sum(len(value["processes"]) for value in reports.values())
    need(total == contract["expected_application_compiler_linker_children"] == 108,
         "complete two-cold compiler/linker process count")
    report.update(status="PASS_EXACT_COMMON2778_DOUBLE_COLD_BUILD_ONLY",
                  native=dict(bytes=left["native_bytes"], sha256=left["native_sha256"]),
                  source=contract["fixed_inputs"][contract["source"]],
                  functions=2778, units_per_cold=53, independently_produced_objects=106,
                  application_compiler_linker_children=total, stack=left["stack"],
                  complete_compared_files=compared, physical_build_files=snapshots,
                  original_build_reports={side: identity(read(output / side / "native/build.json")[0])
                                          for side in ("a", "b")},
                  native_tools_executed=True, application_executed=False,
                  Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def custody(output, root, report):
    helper = module(relative("tools/current_runtime/linker_image16_v1/build.py"),
                    "common2778_original_input_snapshot")
    rows, missing = {}, []
    for name in ("toolchain", "linker32", "linker16"):
        source = root / name / "build.json"
        if not source.exists():
            missing.append(str(source))
            continue
        original, fact = read(source)
        document = decode(original)
        need(isinstance(document.get("inputs"), dict), "complete original attempted input table")
        destination = output / name
        destination.mkdir()
        (destination / "build.json").write_bytes(original)
        helper.snapshot_inputs(destination)
        copied = decode(read(destination / "build.json")[0])
        need(set(copied) == set(document) | {"complete_input_snapshots"},
             "derived custody adds only whole input snapshots")
        for key, value in document.items():
            if key != "complete_input_snapshots":
                need(copied[key] == value, "original attempted build report preserved")
        snapshots = copied["complete_input_snapshots"]
        need(set(snapshots) == set(document["inputs"]), "every attempted native-tool input retained")
        for path, expected in snapshots.items():
            raw, actual = read(destination / expected["path"])
            need(identity(raw) == dict(bytes=expected["bytes"], sha256=expected["sha256"])
                 and actual["mode"] == 0o400, "whole readonly snapshot payload")
        need(read(source) == (original, fact), "original build report never modified")
        rows[name] = dict(original=identity(original), source=str(source),
                          attempted_inputs=len(snapshots), copied_report=identity(read(destination / "build.json")[0]))
    report.update(status="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY",
                  original_reports=rows, missing_original_reports=missing,
                  earlier_failure_conclusions_changed=False, qualification="transport-only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("source", "native", "custody"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--toolchain-root", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B and assertions")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common2778.double-cold.v1", phase=args.phase,
                  status="FAIL_EXACT_COMMON2778_DOUBLE_COLD", supervised_processes=[],
                  application_executed=False, Torch_executed=False, runtime_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        contract = decode(read(CONTRACT)[0])
        need(contract["schema"] == "heptatorch.common2778.double-cold.source-contract.v1",
             "exact complete source contract")
        before = inputs(contract)
        report["complete_fixed_inputs"] = before
        save(output / "result.json", report)
        if args.phase == "custody":
            need(args.toolchain_root is not None, "toolchain root for complete attempted-input custody")
            custody(output, args.toolchain_root.resolve(strict=True), report)
        else:
            report["original_source_recovery"] = provenance(contract)
            if args.phase == "source":
                report["status"] = "PASS_COMPLETE_COMMON2778_SOURCE_READBACK_ONLY"
            else:
                native_pair(output, contract, args.compiler, args.linker, report)
        need(inputs(contract) == before, "every fixed source and tool unchanged after complete phase")
        report["all_fixed_inputs_unchanged"] = True
        save(output / "result.json", report)
        print(json.dumps({key: report[key] for key in
                          ("schema", "phase", "status", "application_executed",
                           "Torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status="FAIL_EXACT_COMMON2778_DOUBLE_COLD",
                      error_type=type(error).__name__, error=str(error))
        (output / "failure.txt").write_text(traceback.format_exc())
        save(output / "result.json", report)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
