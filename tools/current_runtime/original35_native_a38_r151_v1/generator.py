#!/usr/bin/env python3
"""Generate every original Generator reader and read the actual tool bundle."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract as C


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(C.read(args.config.resolve(strict=True)))
    candidate, build, scope = C.check_inputs(config)
    directory = args.output.resolve()
    C.need(directory != candidate and not directory.is_relative_to(candidate), "separate generated package output")
    directory.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.original35-a38-generator-source.v1", status="FAIL_PRESERVED",
        native_executed=False, Torch_executed=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)

    def audit(event, arguments):
        if event.startswith(("subprocess.", "os.exec", "os.spawn")) or event in (
                "os.system", "os.fork", "os.posix_spawn"):
            raise RuntimeError("Generator source and tool readback cannot execute a process")
        if event == "import" and str(arguments[0]).split(".")[0] == "torch":
            raise RuntimeError("Generator source and tool readback cannot import Torch")

    sys.addaudithook(audit)
    try:
        sys.path.insert(0, str(candidate / "tests"))
        input_module = C.module(candidate / "tests/numeric_predicates/run.py", "generator_complete_source_inputs")
        ledger = input_module.Inputs()
        fixtures = C.module(candidate / "tests/current_runtime_generator_fixtures.py", "generator_complete_actual_fixture")
        package = fixtures.restore_qualifier(candidate, directory / "package", ledger)
        proof = fixtures.verify_qualifier(package, ledger)
        manifest_raw = ledger.bind(package / "package-manifest.json")
        manifest = json.loads(manifest_raw)
        files, modes = {}, {}
        for name, expected in manifest["files"].items():
            path = Path(name)
            C.need(not path.is_absolute() and ".." not in path.parts, "relative complete package member")
            files[name] = C.pinned(package / path, expected)
            modes[name] = expected["mode"]
        helper_root = candidate / "tools/current_runtime/generator131_full35_tools_r151_v1"
        source = C.module(helper_root / "source.py", "generator_complete_tool_source_inverse")
        previous, previous_modes, previous_manifest = source.restore_portable(files, modes, manifest)
        C.need(len(files) == 136 and len(previous) == 125 and set(previous) == set(previous_modes),
               "all original125 generated files and exactly11 explicit tool/process overlay files")
        C.need(previous_manifest["schema"] == "heptatorch.generator3397-original-qualification-source.v1"
               and previous_manifest["original_cases_and_controls_unchanged"] is True,
               "actual current3397 complete predecessor package")
        common = C.module(helper_root / "common.py", "generator_complete_physical_tool_reader")
        tool_proof = common.readback(Path(config["tool_build"]), C.TOOL_BUILD[1], ledger.bind)
        C.need(tool_proof["status"] == "PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES"
               and tool_proof["actual_native_processes"] == 6, "complete actual independent tool build readback")
        original26 = fixtures.restore_original26(candidate, directory / "original26", ledger)
        original_candidate = fixtures.restore_candidate(candidate, directory / "original-candidate", ledger)
        reader = C.module(candidate / "tests/current_runtime_generator131.py", "generator_complete_original131_reader")
        with reader.readers(package, ledger) as readers:
            actual_arguments = types.SimpleNamespace(repository=candidate, candidate=original_candidate,
                build_directory=build, tool_build=Path(config["tool_build"]),
                stack_build=Path(config["stack_build"]), original_package_root=original26,
                expected_native_sha256=C.NATIVE[1], expected_build_sha256=config["build_sha256"],
                expected_tool_build_sha256=C.TOOL_BUILD[1])
            cold_admission = readers["admission"].admit(actual_arguments, ledger)
            package_inverse = readers["run"].package(ledger)
        C.need(ledger.recheck() is None, "all original source and tool inputs unchanged")
        C.check_inputs(config)
        report.update(status="PASS_COMPLETE_GENERATOR_SOURCE_AND_TOOL_READBACK",
            package=str(package), generated_files=len(files), predecessor_files=len(previous),
            complete_generated_manifest=C.identity(manifest_raw), original_source_inverse=proof,
            predecessor_manifest=previous_manifest, separate_tool_readback=tool_proof,
            original26=str(original26), original_candidate=str(original_candidate),
            actual_cold_and_tool_admission=cold_admission, complete_original_package_inverse=package_inverse,
            inputs=ledger.records, all_inputs_unchanged=True)
    except BaseException:
        report["error"] = traceback.format_exc()
    C.save(directory / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "error", "generated_files", "predecessor_files")
                      if key in report}), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_GENERATOR_SOURCE_AND_TOOL_READBACK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
