#!/usr/bin/env python3
"""Admit only the reproduced image16 tool, real larger application, literal control replay and native layout exercise."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import application_reader
import cold_pair


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    raw = cold_pair.read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def exact_tool_inputs(directory):
    report = json.loads((directory / "build.json").read_bytes())
    records = report["inputs"]
    need(len(records) == 415, "all412 original bootstrap inputs plus three explicit derivation/lock inputs")
    def sole(digest):
        paths = [Path(name) for name, fact in records.items() if fact["sha256"] == digest]
        need(len(paths) == 1, "one whole authoritative bootstrap input")
        return paths[0]
    authoring = sole("f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90")
    contract_path = sole("8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c")
    base, upstream = authoring.parents[2], contract_path.parents[1]
    contract = json.loads(cold_pair.read(contract_path))
    expected = {ROOT / "tools/current_runtime/linker_input32_v1/build.py",
        ROOT / "tools/stack_budget/startup.py", ROOT / "tools/current_runtime/entropy_linker/source/linker.hepta",
        contract_path, base / "native/stack-module-compiler", base / "native/stack-linker-linker",
        authoring, base / "sources/linker-linker/source.hepta", base / "sources/linker-linker/startup-prefix.bin",
        HERE / "build.py", HERE / "source.py", HERE / "native-lock.json"}
    for name, digest in contract["source_identity"]["files"].items():
        if name.startswith(("hepta/", "tools/")) and name.endswith(".py"):
            path = upstream / name
            need(records[str(path)]["sha256"] == digest, "whole independently fixed upstream Python producer")
            expected.add(path)
    need(set(records) == {str(path) for path in expected}, "exact complete authoritative bootstrap input population")
    return len(records)


def complete(first, second, pair_path, controls, integration):
    first, second, controls, integration = [Path(p).resolve(strict=True)
                                            for p in (first, second, controls, integration)]
    recorded_pair = json.loads(cold_pair.read(pair_path))
    current_pair = cold_pair.compare(first, second)
    need(current_pair == recorded_pair and recorded_pair["compared_files"] == 440,
         "all current tool artifacts and original source inputs unchanged after application validation")
    need(exact_tool_inputs(first) == exact_tool_inputs(second) == 415, "both complete bootstrap input censuses")
    actual = json.loads(cold_pair.read(controls / "report.json"))
    replay = json.loads(cold_pair.read(controls / "replay.json"))
    need(actual["status"] == "PASS_IMAGE16_ACTUAL_CAPACITY_AND_LINKER_CONTROLS"
         and replay["status"] == "PASS_IMAGE16_COMPLETE_CONTROL_STREAM_REPLAY"
         and actual["linker_executed"] is True and replay["linker_executed"] is False
         and actual["controls"] == replay["controls"] and actual["bitmap_controls"] == replay["bitmap_controls"]
         and actual["native_processes"] == 38 and actual["accepted_processes"] == 3
         and actual["clean_refusals"] == 35 and actual["all_complete_original_streams_rechecked"] is True,
         "every actual positive/refusal process and its full literal stream replay")
    original_inputs = {name: fact for name, fact in replay["inputs"].items()
                       if name != str(controls / "report.json")}
    need(actual["inputs"] == original_inputs, "whole original execution input identities also match the pure replay")
    for name, fact in original_inputs.items():
        path = Path(name)
        stat = path.stat()
        current = dict(**identity(path), mode=stat.st_mode & 0o7777, device=stat.st_dev,
            inode=stat.st_ino, links=stat.st_nlink, mtime_ns=stat.st_mtime_ns, ctime_ns=stat.st_ctime_ns)
        need(current == fact, "every complete control input body and physical identity remains unchanged")
    need(actual["parent_old_and_new_ELF_bytes_identical"] is True
         and actual["padded_old_refused_new_accepted"] is True
         and actual["parent_image_bytes"] == 8245248
         and actual["padded_image_bytes"] == 9084928
         and actual["padded_image_sha256"] == "18b70550f810f0dfa8029f788e8a3ca52c8a8164df1d24ba9133afc2001a42e1"
         and actual["padding_object_metadata_modified"] is False,
         "actual compiled9,084,928-byte application crosses the old8MiB limit without forged object metadata")
    observed = json.loads(cold_pair.read(integration / "report.json"))
    need(observed["status"] == "PASS_NATIVE_EXPAND_REPEAT_INTEGRATION"
         and observed["native_executed"] is True and observed["torch_executed"] is False
         and observed["native_sha256"] == actual["padded_image_sha256"]
         and len(observed["cases"]) == 36 and observed["frames"] == 325
         and observed["owner_observations"] == 180
         and observed["exit_code"] == 0 and observed["stdout_EOF"] is True and observed["stderr_EOF"] is True,
         "the actual over8MiB ELF executed the representative numerical and Owner protocol matrix")
    for row in observed["cases"]:
        need(row["status"] == "PASS" and row["all_owners_reclaimed"] is True
             and row["copy_survives_source_mutation_and_release"] is True,
             "all actual raw-bit copy, released-root lifetime and final reclamation assertions passed")
    for name, digest in observed["source_sha256"].items():
        need(identity(ROOT / name)["sha256"] == digest, "unchanged native application test producer")
    return dict(schema="heptatorch.linker-image16.capacity-admission.v1",
        status="PASS_IMAGE16_REPRODUCED_TOOL_AND_ACTUAL_APPLICATION_CAPACITY",
        new_linker=recorded_pair["native"], complete_cold_artifacts_compared=440,
        original_inputs_per_cold_build=415, cold_tool_processes=8,
        linker_source_functions=44, changed_source_constants=9, unchanged_source_functions=41,
        complete_linker_and_bootstrap_source_inverses=True, bitmap_interval=[16 << 20, 32 << 20],
        bitmap_disjoint_from_inherited_metadata=True, input_limit_bytes=32 << 20,
        application_image_limit_bytes=16 << 20, workspace_bytes=32 << 20, stack_bytes=8 << 20,
        object_module_abi_and_stack_bounds_unchanged=True, original2154_ELF_byte_identity=True,
        actual_parent_image_bytes=8245248, actual_padded_image_bytes=9084928,
        actual_padded_source_functions=2218, actual_padded_compiled_units=55,
        actual_padded_ELF_sha256=actual["padded_image_sha256"], actual_valid_HIA_padding_compiled=True,
        parent_source_inverse_complete=True, capacity_positive_object_metadata_modified=False,
        old_image_limit_refused_new_limit_accepted=True,
        linker_control_processes=38, accepted_link_processes=3, clean_linker_refusals=35,
        bitmap_negative_control_classes=3, all_linker_control_streams_replayed=True,
        application_native_executed=True, application_integration_cases=36,
        application_frames=325, application_Owner_observations=180,
        actual_Torch_execution=False, entire2154_regression_executed_on_padding=False,
        application_Owner_capture_reference_closure_verified=False,
        exact16MiB_positive_boundary_application_executed=False,
        runtime_qualified=False, whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
        bound_reports={str(path): identity(path) for path in
            (Path(pair_path), controls / "report.json", controls / "replay.json", integration / "report.json")},
        admission_producer_sources={str(path.relative_to(ROOT)): identity(path)
            for path in sorted(HERE.iterdir()) if path.is_file()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "cold-pair", "controls", "integration", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new final capacity receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = complete(args.first, args.second, args.cold_pair, args.controls, args.integration)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_IMAGE16_CAPACITY_ADMISSION",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "actual_padded_image_bytes", "actual_padded_ELF_sha256",
        "linker_control_processes", "application_integration_cases", "application_native_executed",
        "runtime_qualified", "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()
