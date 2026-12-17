#!/usr/bin/env python3
"""Reconstruct exact main common2778 with unchanged source producers; no native execution."""
import argparse
import base64
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT = HERE / "source-contract.json"
WORKFLOW = ROOT / ".github/workflows/hia-scoped-common2778-source-recovery.yml"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{[ \t]*"function"[ \t]*:[ \t]*"([A-Za-z_][A-Za-z0-9_]*)"[ \t]*\}')
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
CHANNELS = {"aggregate": "common2778/aggregate.hepta",
            "functions": "complete-eight-function-comparison.json",
            "callgraph": "complete-common2778-callgraph.json"}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def stable(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary full input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in FIELDS),
         "stable complete input: " + str(path))
    return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode))


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and str(p) == name and ".." not in p.parts
         and "\\" not in name and "\0" not in name, "normalized literal relative path")
    return p


def repository_file(name):
    p = ROOT.joinpath(*relative(name).parts)
    need(p.resolve(strict=True).is_relative_to(ROOT), "fixed repository input remains inside checkout")
    cursor = ROOT
    for part in relative(name).parts:
        cursor /= part
        need(not cursor.is_symlink(), "no source path traverses a symlink")
    return p


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def module(path, expected, name):
    raw, fact = stable(path)
    need({k: fact[k] for k in expected} == expected, "exact complete imported helper")
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    need(stable(path)[0] == raw, "whole imported helper unchanged")
    return result


def source_check():
    raw, contract_id = stable(CONTRACT)
    contract = json.loads(raw)
    need(contract["schema"] == "heptatorch.scoped-common2778.source-recovery-contract.v1"
         and contract["status"] == "FIXED_ORIGINAL_PRODUCERS_NO_NATIVE_EXECUTION"
         and len(contract["fixed_inputs"]) == 124 and len(contract["stages"]) == 12,
         "complete fixed source recovery contract")
    facts = {}
    for name, expected in sorted(contract["fixed_inputs"].items()):
        path = repository_file(name)
        content, actual = stable(path)
        need(actual == {k: expected[k] for k in ("bytes", "sha256", "mode")},
             "whole exact original input: " + name)
        facts[name] = actual
    own = {}
    for path in (Path(__file__).resolve(), CONTRACT, HERE / "README.md", WORKFLOW):
        raw, fact = stable(path)
        own[path.relative_to(ROOT).as_posix()] = fact
    need(len(set(facts) & set(own)) == 0, "original and new source paths are disjoint")
    return contract, dict(schema="heptatorch.scoped-common2778.source-check.v1",
        status="PASS_ALL124_ORIGINAL_SOURCE_INPUTS", fixed_inputs=facts, own_inputs=own,
        source_contract=contract_id, current_Python=sys.version, executable=str(Path(sys.executable).resolve()),
        compiler_executed=False, native_executed=False, Torch_executed=False)


def snapshot(output, admission):
    for name, expected in sorted({**admission["fixed_inputs"], **admission["own_inputs"]}.items()):
        raw, actual = stable(repository_file(name))
        need(actual == expected, "actual complete source snapshot")
        target = output / "captured-source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(expected["mode"])
        need(stable(target)[1] == expected, "source snapshot preserves every byte and mode")


def functions(raw, expected):
    rows = list(FUNCTION.finditer(raw))
    values = {row[1].decode("ascii"): row[0] for row in rows}
    need(len(rows) == len(values) == len(re.findall(rb"^fn ", raw, re.M)) == expected,
         "complete unique native function population")
    return values


def ordered_callees(body):
    matches = [m[1].decode("ascii") for m in CALL.finditer(body)]
    need(len(matches) == len(re.findall(rb"\bcall\(", body)),
         "every syntactic native call has one complete parsed function attribute")
    return matches


def checked_source(output, name, pin):
    raw, fact = stable(output / name)
    need({k: fact[k] for k in ("bytes", "sha256")} == {k: pin[k] for k in ("bytes", "sha256")},
         "exact entire source output: " + name)
    functions(raw, pin["functions"])
    return raw, fact


def complete_process(supervisor, contract, stage, output):
    directory = output / "processes" / stage["name"]
    directory.mkdir(parents=True, exist_ok=False)
    script = repository_file(stage["script"])
    argv = [str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(script)]
    for value in stage["arguments"]:
        argv.append(str(output / value[1:]) if value.startswith("@") else value)
    request = dict(argv=argv, cwd=str(ROOT), timeout_seconds=contract["source_host_timeout_seconds"],
                   purpose="fixed original source composition or complete capsule restoration",
                   compiler_executed=False, native_executed=False, Torch_executed=False)
    dump(directory / "request.json", request)
    receipt = supervisor.execute(argv, directory, request["timeout_seconds"], cwd=ROOT)
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == request["timeout_seconds"]
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []
         and receipt["terminated_process_groups"] == [],
         "complete actual source process returned zero with both EOFs and no cleanup: " + stage["name"])
    for stream in ("stdout", "stderr"):
        raw, actual = stable(directory / ("runner." + stream))
        need(len(raw) == receipt[stream + "_bytes"]
             and actual["sha256"] == receipt[stream + "_sha256"], "whole source process stream receipt")
    need(receipt["stderr_bytes"] == 0, "unchanged source producers have no hidden stderr")
    receipt_raw, receipt_id = stable(directory / "runner.json")
    need(json.loads(receipt_raw) == receipt, "whole persisted actual source receipt")
    actual_outputs = {}
    for name, pin in stage["outputs"].items():
        _, fact = checked_source(output, name, pin)
        actual_outputs[name] = fact
    report_raw, report_id = stable(output / stage["report"])
    report = json.loads(report_raw)
    need(report["status"] == stage["expected_status"], "exact original source/restoration report status")
    return dict(name=stage["name"], request=request, receipt=receipt, receipt_identity=receipt_id,
                original_report_path=stage["report"], original_report_identity=report_id,
                original_report=report, complete_outputs=actual_outputs)


def compare_sources(output, contract):
    main, main_id = checked_source(output, CHANNELS["aggregate"], contract["final_source"])
    ours_path = repository_file(contract["continuation_source_path"])
    ours, ours_id = stable(ours_path)
    need(ours_id == contract["fixed_inputs"][contract["continuation_source_path"]],
         "entire fixed continuation2487 comparison source")
    a, b = functions(ours, 2487), functions(main, 2778)
    common = sorted(a.keys() & b.keys())
    complete_differences = {}
    for name in common:
        if a[name] != b[name]:
            complete_differences[name] = dict(continuation=identity(a[name]), main=identity(b[name]))
    rows = []
    for name in contract["eight_integration_roots"]:
        need(name in a, "original complete integration root exists")
        rows.append(dict(name=name, continuation=dict(**identity(a[name]), body=a[name].decode("utf-8"),
            ordered_callees=ordered_callees(a[name])),
            main=None if name not in b else dict(**identity(b[name]), body=b[name].decode("utf-8"),
                ordered_callees=ordered_callees(b[name])),
            complete_body_equal=name in b and a[name] == b[name]))
    comparison = dict(schema="heptatorch.scoped-common2778.complete-source-comparison.v1",
        continuation_source=ours_id, main_source=main_id, continuation_functions=2487, main_functions=2778,
        complete_main_only_function_names=sorted(b.keys() - a.keys()),
        complete_continuation_only_function_names=sorted(a.keys() - b.keys()),
        complete_common_changed_functions=complete_differences,
        complete_common_unchanged_function_names=sorted(n for n in common if a[n] == b[n]),
        eight_roots=rows, whole_sources_compared=True, integration_implemented=False,
        native_executed=False, qualification_transferred=False)
    dump(output / CHANNELS["functions"], comparison)
    graph = {name: dict(body=identity(body),
                       ordered_callees=ordered_callees(body))
             for name, body in b.items()}
    reverse = {name: [] for name in b}
    external = {}
    for caller, row in graph.items():
        for callee in row["ordered_callees"]:
            (reverse if callee in reverse else external).setdefault(callee, []).append(caller)
    dump(output / CHANNELS["callgraph"], dict(
        schema="heptatorch.scoped-common2778.complete-callgraph.v1", source=main_id,
        functions=2778, all_complete_function_nodes=graph, complete_reverse_callers=reverse,
        all_named_external_callees=external, source_only=True))
    return dict(main=main_id, continuation=ours_id, shared=len(common),
                main_only=len(b.keys() - a.keys()), continuation_only=len(a.keys() - b.keys()),
                shared_changed=len(complete_differences),
                shared_unchanged=len(common) - len(complete_differences),
                complete_eight_root_comparison=identity(stable(output / CHANNELS["functions"])[0]),
                complete_callgraph=identity(stable(output / CHANNELS["callgraph"])[0]))


def inventory(output):
    records = {}
    for base, dirs, files in os.walk(output, followlinks=False):
        dirs.sort()
        for name in dirs:
            p = Path(base) / name
            need(not p.is_symlink() and p.is_dir(), "ordinary recovery output directory")
        for name in sorted(files):
            path = Path(base) / name
            relative_name = path.relative_to(output).as_posix()
            if relative_name in ("report.json", "failure.json"):
                continue
            records[relative_name] = stable(path)[1]
    return records


def recover(output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "explicit host CPython3.12 source producer")
    output = output.absolute()
    need(output == output.resolve() and not output.exists() and not output.is_relative_to(ROOT),
         "fresh source-only output outside immutable checkout")
    output.mkdir(parents=True, exist_ok=False)
    stages = []
    try:
        contract, before = source_check()
        dump(output / "source-check-before.json", before)
        snapshot(output, before)
        process_path = repository_file("tests/current_runtime_process.py")
        supervisor = module(process_path, before["fixed_inputs"]["tests/current_runtime_process.py"],
                            "complete_common2778_original_process_supervisor")
        for stage in contract["stages"]:
            row = complete_process(supervisor, contract, stage, output)
            stages.append(row)
            print(json.dumps(dict(record="COMPLETE_SOURCE_STAGE", name=stage["name"],
                status=row["original_report"]["status"], receipt=row["receipt_identity"],
                complete_outputs=row["complete_outputs"]), sort_keys=True), flush=True)
        comparison = compare_sources(output, contract)
        _, after = source_check()
        need(before == after, "every complete original/new source unchanged after all compositions")
        dump(output / "source-check-after.json", after)
        outputs = inventory(output)
        report = dict(schema="heptatorch.scoped-common2778.complete-source-recovery.v1",
            status="PASS_COMPLETE2778_ORIGINAL_SOURCE_RECONSTRUCTION_ONLY",
            original_main_commit=contract["original_main_commit"], stage_count=len(stages),
            source_check_before=before, source_check_after=after, stages=stages,
            final_source=contract["final_source"], comparison=comparison,
            complete_output_inventory=outputs, complete_output_files=len(outputs),
            complete_output_bytes=sum(row["bytes"] for row in outputs.values()),
            complete_capsules_and_all_original_members_preserved=True,
            compiler_executed=False, native_executed=False, Torch_executed=False,
            new_scoped_source_implemented=False, numerical_qualification_transferred=False)
        need(len(stages) == 12, "all two restorations and ten complete original compositions")
        dump(output / "report.json", report)
        need(inventory(output) == outputs, "whole final output inventory re-read unchanged")
        print(json.dumps({key: report[key] for key in ("status", "stage_count", "final_source",
            "comparison", "complete_output_files", "complete_output_bytes",
            "compiler_executed", "native_executed", "Torch_executed")}, sort_keys=True), flush=True)
    except BaseException as error:
        dump(output / "failure.json", dict(status="FAIL_SOURCE_RECONSTRUCTION_PRESERVED",
            error_type=type(error).__name__, error=str(error), completed_stages=stages,
            compiler_executed=False, native_executed=False, Torch_executed=False))
        raise


def export(output, channel):
    contract, before = source_check()
    output = output.resolve(strict=True)
    need(not (output / "failure.json").exists() and not (output / "failure.json").is_symlink(),
         "a preserved failed reconstruction cannot be exported as complete")
    raw_report, report_id = stable(output / "report.json")
    report = json.loads(raw_report)
    need(report["status"] == "PASS_COMPLETE2778_ORIGINAL_SOURCE_RECONSTRUCTION_ONLY"
         and report["stage_count"] == 12 and report["final_source"] == contract["final_source"]
         and report["source_check_before"] == before == report["source_check_after"]
         and all(report[name] is False for name in ("compiler_executed", "native_executed",
             "Torch_executed", "new_scoped_source_implemented", "numerical_qualification_transferred")),
         "entire independent source report and exact scope")
    need(inventory(output) == report["complete_output_inventory"],
         "every original capsule/member, input, receipt, stream and output re-read before export")
    raw, actual = stable(output / CHANNELS[channel])
    need(actual == report["complete_output_inventory"][CHANNELS[channel]],
         "entire selected source-data channel")
    if channel == "aggregate":
        need(identity(raw) == {k: contract["final_source"][k] for k in ("bytes", "sha256")},
             "whole exact common2778 aggregate exported")
        functions(raw, 2778)
    need(len(raw) <= contract["maximum_export_raw_bytes"], "bounded complete lossless source export")
    packed = zlib.compress(raw, level=9)
    need(len(packed) <= contract["maximum_export_compressed_bytes"], "bounded compressed source export")
    decoder = zlib.decompressobj()
    restored = decoder.decompress(packed) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored == raw,
         "complete zlib roundtrip including EOF")
    width = contract["export_compressed_chunk_bytes"]
    count = (len(packed) + width - 1) // width
    header = dict(record="COMMON2778_LOSSLESS_EXPORT_BEGIN", channel=channel,
        path=CHANNELS[channel], raw=identity(raw), compressed=identity(packed),
        compression="zlib", encoding="base64", chunk_count=count, chunk_bytes=width,
        complete_source_report=report_id, native_executed=False, compiler_executed=False)
    print(json.dumps(header, sort_keys=True), flush=True)
    for index in range(count):
        offset = index * width
        chunk = packed[offset:offset + width]
        print(json.dumps(dict(record="COMMON2778_LOSSLESS_EXPORT_CHUNK", channel=channel,
            index=index, count=count, compressed_offset=offset, compressed_bytes=len(chunk),
            sha256=hashlib.sha256(chunk).hexdigest(), data=base64.b64encode(chunk).decode("ascii")),
            sort_keys=True), flush=True)
    print(json.dumps(dict(record="COMMON2778_LOSSLESS_EXPORT_END", channel=channel,
        raw=identity(raw), compressed=identity(packed), chunk_count=count,
        complete_zlib_EOF_and_byte_roundtrip=True), sort_keys=True), flush=True)
    need(source_check()[1] == before and stable(output / "report.json")[0] == raw_report
         and stable(output / CHANNELS[channel])[0] == raw, "all exported source data unchanged")


def archive(output):
    contract = json.loads(stable(CONTRACT)[0])
    output = output.absolute()
    base = output.parent
    base.mkdir(parents=True, exist_ok=True)
    need(not output.exists(), "fresh complete transport")
    helper = module(repository_file("tools/archive_evidence.py"),
        contract["fixed_inputs"]["tools/archive_evidence.py"], "common2778_original_complete_archive")
    roots = {"workspace": ROOT, "runner": base}
    includes = ["workspace/tools", "workspace/tests", "workspace/artifacts", "workspace/reports",
                "workspace/.github/workflows/hia-scoped-common2778-source-recovery.yml",
                "runner/source-check", "runner/reconstruction"]
    manifest = helper.pack(output, roots, includes)
    # Failed source stages still archive their complete existing data; transport
    # never makes their failed workflow step successful.
    allowed_missing = {"runner/source-check", "runner/reconstruction"}
    need(set(manifest["missing_inputs"]) <= allowed_missing, "only failed-stage output may be absent")
    sequence, seen, payload_bytes = manifest["members"], {}, 0
    with tarfile.open(output / "native-evidence.tar", "r:") as stream:
        for index, member in enumerate(stream):
            need(index < len(sequence), "entire archive population")
            row = sequence[index]
            need(row["path"] == member.name and row["mode"] == format(member.mode, "04o")
                 and (row["uid"], row["gid"]) == (member.uid, member.gid)
                 and row["mtime_ns"] == int(Decimal(member.pax_headers["mtime"]) * Decimal(1000000000)),
                 "all original archive paths, modes and metadata in order")
            if member.isreg():
                need(row["kind"] == "file" and member.size == row["size"], "entire regular member extent")
                digest, size = hashlib.sha256(), 0
                with stream.extractfile(member) as original:
                    for block in iter(lambda: original.read(1 << 20), b""):
                        digest.update(block); size += len(block)
                need(size == row["size"] and digest.hexdigest() == row["sha256"], "every complete archive byte")
                label, relative_name = member.name.split("/", 1)
                path = roots[label] / relative_name
                need(stable(path)[1] == dict(bytes=size, sha256=digest.hexdigest(), mode=member.mode),
                     "complete archive bytes and mode equal their actual original")
                payload_bytes += size
            elif member.isdir():
                need(row["kind"] == "directory" and member.size == 0, "complete directory member")
            elif member.issym():
                need(row["kind"] == "symlink" and row["target"] == member.linkname
                     and row["target_sha256"] == hashlib.sha256(os.fsencode(member.linkname)).hexdigest(),
                     "literal symlink transport")
            elif member.islnk():
                need(row["kind"] == "file" and row["hardlink_to"] == member.linkname
                     and member.linkname in seen and all(row[k] == seen[member.linkname][k]
                     for k in ("size", "sha256")), "complete prior hardlink member identity")
            else:
                raise ValueError("unsupported archived member")
            need(member.name not in seen, "unique complete archive member")
            seen[member.name] = row
        end = stream.offset
    need(len(seen) == len(sequence), "complete archive census at EOF")
    with (output / "native-evidence.tar").open("rb") as stream:
        stream.seek(end)
        need(not any(stream.read()), "entire zero TAR tail")
    need(helper.sha256_file(output / "native-evidence.tar") == manifest["archive"]["sha256"],
         "whole archive hash after complete member readback")
    readback = dict(status="PASS_COMPLETE_SOURCE_RECOVERY_ARCHIVE_READBACK", qualification="transport-only",
        members=len(seen), full_payload_bytes=payload_bytes, archive=manifest["archive"],
        missing_inputs=manifest["missing_inputs"], compiler_executed=False, native_executed=False)
    dump(output / "native-member-readback.json", readback)
    print(json.dumps(readback, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--mode", required=True, choices=("check", "recover", "export", "archive"))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--channel", choices=tuple(CHANNELS))
    args = parser.parse_args()
    need((args.mode == "export") == (args.channel is not None), "channel only for complete pure export")
    if args.mode == "check":
        contract, admission = source_check()
        args.output.mkdir(parents=True, exist_ok=False)
        dump(args.output / "source-check.json", admission)
        print(json.dumps(dict(status=admission["status"], original_inputs=124,
            own_inputs=len(admission["own_inputs"]), compiler_executed=False,
            native_executed=False, Torch_executed=False), sort_keys=True), flush=True)
    elif args.mode == "recover":
        recover(args.output)
    elif args.mode == "export":
        export(args.output, args.channel)
    else:
        archive(args.output)


if __name__ == "__main__":
    main()
