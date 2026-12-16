#!/usr/bin/env python3
"""Restore and completely consume the one retained failed clone5850 run."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
_path = HERE / "api.py"
_raw = _path.read_bytes()
assert len(_raw) == 17163 and hashlib.sha256(_raw).hexdigest() == "78ae28adcee56044e584f6f205ad88b45ffcba7acc5b3d6587364968b72f0b16"
_spec = importlib.util.spec_from_file_location("clone5850_actual_readback_API", _path)
api = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), api.__dict__)
assert _path.read_bytes() == _raw
CHECK = dict(bytes=4458, sha256="319018765e4db6941835e960d0440c6f14b81824b6e6ed72c451f20a37b9f4d4")
ARCHIVE = dict(bytes=17239, sha256="2f1945ff77298a653c03f0aa91ba0f8d0bff9c460b0c7d8a8d16341ad2ee923d")
STATUSES = {
    "forward-custody": "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE4944_REFERENCE",
    "autograd-custody": "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE_AUTOGRAD906_REFERENCE",
    "gradient-control": "PASS_CHANGED_GRADIENT_REJECTED",
    "forward": "PASS_CLONE2413_COMPLETE_ORIGINAL4944_TRIANGLE_AND_RESOURCE12",
    "autograd": "PASS_RECOVERED_CLONE2413_COMPLETE_ORIGINAL906_TRIANGLE_AD_AND_RESOURCE12",
    "join": "PASS_RECOVERED_CLONE2413_COMPLETE_ORIGINAL5850_AND_RESOURCE24",
}


def result_path(recovery, name):
    if name.endswith("-custody"):
        return recovery.custody_path(name.removesuffix("-custody"))
    if name == "gradient-control":
        return recovery.directory / "gradient-control/report.json"
    if name == "join":
        return recovery.directory / "complete-original5850-resource24.json"
    return recovery.directory / (name + "-qualification.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    api.sources.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                     and sys.flags.dont_write_bytecode, "host Python -I -S -B")
    api.sources.need(Path.cwd() == api.sources.ORIGINAL_ROOT, "exact retained source absolute checkout")
    output = api.sources.external(args.output)
    api.sources.need({path.name for path in output.iterdir()} ==
                     {"consumer-source-inputs.json", "source-preflight.json", "derived"},
                     "only the complete successful source preflight exists before restoration")
    checker = api.sources.load(HERE / "check.py", "clone5850_actual_complete_checker", CHECK)
    archive = api.sources.load(HERE / "archive.py", "clone5850_actual_complete_archive", ARCHIVE)
    before = checker.package()
    api.sources.need(json.loads((output / "consumer-source-inputs.json").read_bytes()) == before,
                     "every actual current consumer source equals preflight inventory")
    packed = api.sources.external(args.zip)
    metadata = api.sources.external(args.metadata)
    zip_identity = archive.file_identity(packed)
    metadata_raw = metadata.read_bytes()
    recovery = api.RecoveryAPI(output)
    adm = api.admission()
    gate = adm.current_binding()
    inputs = gate.Inputs()
    api.sources.need(set(STATUSES) == set(api.STAGES), "all six current pure consumers")
    supervisor = api.sources.load(api.sources.ORIGINAL_ROOT / "tests/current_runtime_process.py",
        "clone5850_exact_original_process_supervisor", api.sources.ORIGINAL_PINS["tests/current_runtime_process.py"])
    manifest = None
    failure = None
    stages = []
    result = dict(schema="heptatorch.clone5850.complete-retained-readback.v1", status="FAIL",
        original_producer_run=49713170190, original_producer_job=153138391950,
        original_producer_head="3dea3b6685d8b2f0cb7af0806266e84fc163eedf",
        original_producer_conclusion="failure", original_failure_reclassified=False,
        original_artifact=archive.ARTIFACT, current_consumer_argv=list(sys.orig_argv),
        stages=stages, actual_native_execution=False, actual_Torch_execution=False,
        compiler_executed=False, original_reports_rewritten=False,
        any_other_image_qualification_transferred=False, whole_pytorch_rewrite_complete=False)
    try:
        manifest, restored = archive.restore(packed, metadata, output / "restoration")
        result["complete_original_restoration"] = restored
        recovery.bind_consumer(inputs)
        build = adm.bind(recovery.binary, recovery.candidate)
        api.sources.need(build["functions"] == 2413 and build["units_planned"] == 43
                         and build["source_sha256"] ==
                             "74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9"
                         and build["native_sha256"] ==
                             "ef8ef6ae13780a6c6bb8d38d20e8941e3a2b84f1eccbd03cc4bb8c98a646e01b",
                         "complete exact original2413 source,43 units and original ELF")
        result["entire_original_build"] = build
        result["original_failed_negative_process"] = recovery.old_failure(inputs, build)
        (output / "processes").mkdir()
        for name in api.STAGES:
            execution = output / "processes" / name
            execution.mkdir(parents=False, exist_ok=False)
            argv = recovery.argv(name)
            receipt = supervisor.execute(argv, execution, 2400, cwd=api.sources.ORIGINAL_ROOT)
            actual_receipt, process = recovery.process(inputs, name)
            api.sources.need(receipt == actual_receipt, "entire actual supervisor receipt reproducible")
            path = result_path(recovery, name)
            report = inputs.json(path)
            api.sources.need(report["status"] == STATUSES[name], "complete actual pure consumer outcome")
            current_code = None
            if name in ("gradient-control", "forward", "autograd", "join"):
                current_code = recovery.execution(inputs, "negative" if name == "gradient-control" else name,
                                                  actual_receipt)
            stage = dict(name=name, argv=argv, pid=receipt["pid"], timeout_seconds=2400,
                process=process, report=api.sources.identity(inputs.read(path)),
                status=report["status"], actual_source_execution=current_code)
            stages.append(stage)
            print(json.dumps(stage, sort_keys=True, allow_nan=False), flush=True)
        final = inputs.json(output / "complete-original5850-resource24.json")
        api.sources.need(final["status"] == STATUSES["join"]
                         and final["actual_original_inputs"] == 5850
                         and final["actual_original_backward_comparisons"] == 3624
                         and final["actual_native_sessions"] == 210
                         and final["actual_resource_sessions"] == 24
                         and final["source_sha256"] == build["source_sha256"]
                         and final["native_sha256"] == build["native_sha256"]
                         and final["original_producer_conclusion"] == "failure"
                         and final["original_producer_failure_reclassified"] is False
                         and final["new_native_or_Torch_execution"] is False,
                         "the complete original join retains all5850/3624/210/24 predicates and exact failed producer")
        for path, expected in final["complete_inputs"].items():
            inputs.read(path, expected)
        api.sources.need(adm.bind(recovery.binary, recovery.candidate) == build,
                         "entire original source,process,build and cold pair unchanged after pure recovery")
        recovery.bind_consumer(inputs)
        result.update(complete_original5850_join=api.sources.identity(
            inputs.read(output / "complete-original5850-resource24.json")),
            actual_original_inputs=5850, actual_original_backward_comparisons=3624,
            actual_original_native_sessions=210, actual_original_resource_sessions=24,
            complete_owner_bytes_read=final["complete_owner_bytes_read"],
            numerical=final["numerical"], resources=final["resources"],
            current_pure_processes_completed=len(stages), new_gradient_reader_inner_timeout_seconds=1800,
            new_gradient_reader_outer_timeout_seconds=2400,
            original_native_resource_limits=[20 << 20, 128 << 20],
            complete_inputs=inputs.recheck(), all_bound_complete_inputs_unchanged=True)
    except BaseException:
        failure = sys.exc_info()
        result["traceback"] = traceback.format_exc()
    finally:
        if manifest is not None:
            try:
                preservation = archive.recheck(manifest)
                api.sources.dump(output / "complete-original-after.json", preservation)
                result["complete_original_after"] = preservation
            except BaseException:
                result["original_preservation_error"] = traceback.format_exc()
                if failure is None:
                    failure = sys.exc_info()
        try:
            api.sources.need(checker.package() == before
                             and metadata.read_bytes() == metadata_raw
                             and archive.file_identity(packed) == zip_identity,
                             "all current source files, entire original ZIP and official metadata unchanged")
            result["current_sources_archive_and_metadata_unchanged"] = True
        except BaseException:
            result["consumer_preservation_error"] = traceback.format_exc()
            if failure is None:
                failure = sys.exc_info()
        if failure is None:
            api.sources.need(manifest is not None and len(stages) == 6, "complete retained recovery")
            result["status"] = "PASS_COMPLETE_RETAINED_CLONE2413_ORIGINAL5850_AND_RESOURCE24"
        api.sources.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
            ("status", "original_producer_run", "original_producer_conclusion",
             "original_failure_reclassified", "actual_native_execution", "actual_Torch_execution")},
            sort_keys=True), flush=True)
    if failure is not None:
        raise failure[1].with_traceback(failure[2])


if __name__ == "__main__":
    main()
