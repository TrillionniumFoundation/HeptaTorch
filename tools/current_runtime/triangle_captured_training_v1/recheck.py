#!/usr/bin/env python3
"""Recheck complete triangle2305 construction records after native qualification."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXED_FILES = {
    "compose.py": "b448bd47c74490be4867fb9e25eebbabe0a60fa8b8f21136dbb08e41823ed89e",
    "build.py": "2b8a1530cdfc0a2d57d2afbf41b505c1e8360bbd89776d1fa87176234e322fdc",
    "derive.py": "9602beca7c34013d35ea637c1fb8b2ed67624d56cc37e864c8d1a84dbe713547",
    "build-edits.json": "08b3cf51468a46552d24e8298bcd1d44b19495094e3696300cd9fdaae1d1964f",
    "README.md": "18a9ef0bd638d6d16f83f7655b7ac88f2cf41e5326933d8ba917ed23b36b3da5",
}
SOURCE_SHA = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
NATIVE_SHA = "58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521"
CAPTURED_SHA = "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"
CAPTURED_NATIVE_SHA = "89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f"
TOP_SCHEMA = "heptatorch.triangle-captured-training.paired-build.v1"
PARENT_SCHEMA = "heptatorch.typed-owned-captured-training-build.v1"
NATIVE_SCHEMA = "heptatorch.complete-runtime-build.v1"
ALLOWED_CHILD_STATUSES = {
    "PASS_COMPLETE_SOURCE_INVERSE", "PASS_BOTH_COMPLETE_BRANCH_INVERSES",
    "SOURCE_CHECKED_NATIVE_NOT_RUN", "PASS_NATIVE_BUILD_ONLY",
    "PASS_REGISTERED_EXTENSION_RUNTIME_SOURCE_CONSISTENCY",
    "PASS_REGISTERED_REQUEST_MODE_RUNTIME_SOURCE",
    "PASS_TYPED_OWNED_CAPTURED_TRAINING_NATIVE_BUILD_ONLY",
    "PASS_UNIFIED_NATIVE_BUILD_ONLY", "PASS_EXACT_HISTORICAL_SOURCE_FETCH_ONLY",
    "PASS_COMPLETE_SOURCE_COMPOSITION", "PASS_SOURCE_COMPOSITION_ONLY",
    "PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load_helpers():
    raw = (HERE / "derive.py").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == FIXED_FILES["derive.py"],
         "exact frozen coordinator derivation before execution")
    scope = {"__file__": str(HERE / "derive.py"), "__name__": "post_execution_derivation"}
    exec(compile(raw, str(HERE / "derive.py"), "exec", dont_inherit=True, optimize=0), scope)
    body, proof = scope["derive"]()
    checked = dict(__file__=str(HERE / "build.py"), __name__="post_execution_checked_helpers",
                   COORDINATOR_DERIVATION=proof)
    exec(compile(body, str(HERE / "build.py"), "exec", dont_inherit=True, optimize=0), checked)
    need(proof["complete_original_inverse"]
         and proof["complete_paired_native_build_and_rechecks_byte_identical"],
         "complete admitted build-helper derivation")
    return checked, proof


def recheck(paths):
    helper, proof = load_helpers()
    read, identity, inventory = helper["read"], helper["identity"], helper["inventory"]
    observed, reports, native_products = {}, {}, {}
    counts = dict(stage_processes=0, native_compile_link_processes=0, native_builds=0,
                  paired_builds=0, complete_native_products=0, historical_fetch_processes=0)
    stages_without_explicit_eof_flags = []
    unhashed_historical_streams = []

    def bind(path, expected=None):
        path = Path(path)
        path = (path if path.is_absolute() else ROOT / path).absolute()
        actual = identity(path)
        if isinstance(expected, str):
            need(re.fullmatch(r"[0-9a-f]{64}", expected) is not None
                 and actual["sha256"] == expected, "whole partition input changed: " + str(path))
        elif expected is not None:
            need(actual == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
                 "whole bound file changed: " + str(path))
        previous = observed.get(str(path))
        need(previous is None or previous == actual, "file changed during independent recheck: " + str(path))
        observed[str(path)] = actual
        return path, actual

    def read_report(path, expected=None):
        path, current = bind(path, expected)
        value = json.loads(read(path))
        need(identity(path) == current, "whole report stable during parse: " + str(path))
        return path, value

    for name, digest in FIXED_FILES.items():
        path, row = bind(HERE / name)
        need(row["sha256"] == digest, "frozen integration producer: " + name)
    bind(__file__)

    def stage_processes(directory, rows, strict_eof, label_field="stage"):
        names = [row[label_field] for row in rows]
        need(len(names) == len(set(names)), "unique complete coordinator stage inventory")
        expected_paths = set()
        for row in rows:
            label = row[label_field]
            need(isinstance(label, str) and label and "/" not in label and label not in (".", ".."),
                 "one bounded coordinator stage name")
            path = directory / "processes" / label
            streams = {name: row.get(name, {"bytes": row.get(name + "_bytes"),
                       "sha256": row.get(name + "_sha256")}) for name in ("stdout", "stderr")}
            need(row["exit_code"] == 0 and row.get("timed_out", False) is False
                 and streams["stderr"]["bytes"] == 0, "successful original coordinator process: " + label)
            if strict_eof:
                need(row["stdout_EOF"] is True and row["stderr_EOF"] is True,
                     "original complete coordinator stream EOF: " + label)
            else:
                stages_without_explicit_eof_flags.append(str(path))
            for stream in ("stdout", "stderr"):
                actual, _ = bind(path / (stream + ".bin"), streams[stream])
                expected_paths.add(actual.relative_to(directory / "processes").as_posix())
            process_path, process = read_report(path / "process.json")
            need(process == row, "complete original process receipt: " + label)
            expected_paths.add(process_path.relative_to(directory / "processes").as_posix())
            counts["stage_processes"] += 1
        actual_paths = set()
        for path in (directory / "processes").rglob("*"):
            need(not path.is_symlink(), "ordinary complete coordinator process record")
            if path.is_file():
                actual_paths.add(path.relative_to(directory / "processes").as_posix())
        need(actual_paths == expected_paths, "complete original coordinator stream/receipt census")

    def native_build(path, report):
        directory = path.parent
        need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
             and report["objects_reused"] is False and report["link_exit"] == 0,
             "original fresh native build predicates")
        fixed = {
            2305: (SOURCE_SHA, NATIVE_SHA, 42, "linker_image16"),
            2299: (CAPTURED_SHA, CAPTURED_NATIVE_SHA, 42, "linker_image16"),
            2269: ("184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839",
                   "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126", 41, "linker_image16"),
            2191: ("e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d",
                   "7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18", 40, "linker"),
            2071: ("0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f",
                   "3ae131438dd35e6b2bd8d682ec9f604735560368daf945fa39ff79189cd34284", 38, "linker"),
        }
        need(report["functions"] in fixed, "declared joined/captured native build scope")
        source_sha, native_sha, unit_count, linker = fixed[report["functions"]]
        need(report["source_sha256"] == source_sha and report["native_sha256"] == native_sha,
             "complete fixed source and native identities")
        need(report["compiler_sha256"] == helper["TOOLS"]["compiler"]
             and report["linker_sha256"] == helper["TOOLS"][linker],
             "original fixed compiler and per-stage linker contract")
        if linker == "linker_image16":
            need(report["limits"]["image_bytes"] == 16777216
                 and report["linker_image16_derivation"]["complete_original_source_inverse"],
                 "complete original image16 linker derivation")
        units, processes = report["units"], report["processes"]
        names = [unit["name"] for unit in units]
        need(len(names) == len(set(names)) == report["units_planned"] == unit_count
             and [row["name"] for row in processes] == names + ["link"],
             "complete ordered original cold process population")
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for unit in units:
            name = unit["name"]
            need(name and "/" not in name and name not in (".", ".."), "bounded native unit name")
            required.update(name + suffix for suffix in (".hepta", ".o", ".stderr"))
            need(unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0,
                 "original compiler unit status")
            _, src = bind(directory / (name + ".hepta"))
            _, obj = bind(directory / (name + ".o"))
            need(src["sha256"] == unit["source_sha256"]
                 and obj == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]},
                 "whole unit source and native object")
        for process in processes:
            name = process["name"]
            need(process["started"] is True and process["exit_code"] == 0
                 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                 and process["stderr_bytes"] == 0, "complete successful native process: " + name)
            source = directory / ("link.request.bin" if name == "link" else name + ".hepta")
            result = directory / ("heptatorch" if name == "link" else name + ".o")
            error = directory / (name + ".stderr")
            for field, target in (("input", source), ("stdout", result), ("stderr", error)):
                bind(target, {"bytes": process[field + "_bytes"], "sha256": process[field + "_sha256"]})
            counts["native_compile_link_processes"] += 1
        bind(directory / "heptatorch", {"bytes": report["native_bytes"], "sha256": native_sha})
        _, runtime = bind(directory / "runtime.hepta")
        _, manifest = bind(directory / "manifest.json")
        need(runtime["sha256"] == source_sha and manifest["sha256"] == report["manifest_sha256"],
             "complete native runtime and manifest")
        for filename, digest in (("stack-module-compiler", helper["TOOLS"]["compiler"]),
                                 ("stack-linker-session", helper["TOOLS"][linker])):
            _, item = bind(directory / "toolchain" / filename)
            need(item["sha256"] == digest, "complete original copied native tool")
        products = inventory(directory)
        need(set(products) == required and len(products) == 7 + 3 * unit_count,
             "exact complete native product inventory")
        for filename, expected in products.items():
            bind(directory / filename, expected)
        native_products[str(directory)] = products
        counts["native_builds"] += 1
        counts["complete_native_products"] += len(products)

    def walk(path, expected=None, top=False):
        path, report = read_report(path, expected)
        key = str(path)
        if key in reports:
            need(reports[key] == report, "shared complete child report unchanged")
            return report
        reports[key] = report
        schema = report.get("schema")
        need(top or report.get("status") in ALLOWED_CHILD_STATUSES, "declared successful child report")
        for field in ("inputs", "input_files"):
            for filename, item in report.get(field, {}).items():
                need((isinstance(item, dict) and "bytes" in item and "sha256" in item)
                     or (isinstance(item, str) and report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
                         and re.fullmatch(r"[0-9a-f]{64}", item) is not None),
                     "whole-file bound input identity or original partition hash")
                bind(item.get("path", filename) if isinstance(item, dict) else filename, item)
        for child in report.get("child_reports", {}).values():
            walk(child["path"], child)
        for item in report.get("sources", {}).values():
            if isinstance(item, dict) and {"path", "bytes", "sha256"} <= set(item):
                source_path, _ = bind(item["path"], item)
                if "functions" in item:
                    need(len(re.findall(rb"^fn ", read(source_path), re.M)) == item["functions"],
                         "complete retained source-stage function census")
        if schema == NATIVE_SCHEMA:
            native_build(path, report)
        elif schema == "heptatorch.autograd-build.v1":
            need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == 2071
                 and report["all_inputs_unchanged"], "complete original autograd2071 coordinator")
            walk(Path(report["native_directory"]) / "build.json", report["native_build"])
            stage_processes(path.parent, report["processes"], True)
        elif schema == "heptatorch.unified-autograd-build.v1":
            need(report["status"] == "PASS_UNIFIED_NATIVE_BUILD_ONLY" and report["functions"] == 2191
                 and report["all_inputs_unchanged"], "complete original unified2191 coordinator")
            bind(report["native_path"], report["native"])
            stage_processes(path.parent, report["processes"], True)
        elif schema == "heptatorch.typed-chain2077.recovery.v1":
            need(report["status"] == "PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION"
                 and report["functions"] == 2077 and report["all_inputs_unchanged"]
                 and report["complete_parent_inverse"], "complete original typed2077 reconstruction")
            bind(report["source_path"], report["source"])
            walk(path.parent / "partition/partition.json", report["partition_report"])
            stage_processes(path.parent, report["stages"], False, "label")
        elif report.get("status") == "PASS_EXACT_HISTORICAL_SOURCE_FETCH_ONLY":
            need(report["commit"] == "89917308c0df1b0de215e500de9d4cfbadfd5d58"
                 and report["source"]["sha256"] == "50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102"
                 and len(report["processes"]) == 6, "exact original historical1572 source fetch")
            original, _ = bind(path.parent / "original1572.hepta", report["source"])
            for index, process in enumerate(report["processes"]):
                need(process["exit_code"] == 0, "successful original historical fetch process")
                for suffix in ("stdout", "stderr"):
                    stream, current = bind(path.parent / (str(index) + "." + suffix))
                    if index == 5 and suffix == "stdout":
                        need(read(stream) == read(original), "complete git-show bytes match pinned source")
                    else:
                        unhashed_historical_streams.append({"path": str(stream), **current})
                counts["historical_fetch_processes"] += 1
        elif schema == PARENT_SCHEMA:
            need(report["status"] == "PASS_TYPED_OWNED_CAPTURED_TRAINING_NATIVE_BUILD_ONLY"
                 and report["functions"] == 2299 and report["units"] == 42
                 and report["all_reported_inputs_rechecked_after_final_build"]
                 and report["all_declared_source_inverses_passed"],
                 "complete original captured parent construction")
            bind(report["native_path"], report["native"])
            stage_processes(path.parent, report["processes"], False)
        elif schema == TOP_SCHEMA:
            need(top and report["status"] == "PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY"
                 and report["functions"] == 2305 and report["source"]["sha256"] == SOURCE_SHA
                 and report["native_sha256"] == NATIVE_SHA and report["complete_parent_inverse"]
                 and report["complete_products_identical"] and report["all_inputs_unchanged"]
                 and report["coordinator_derivation"] == proof
                 and report["runtime_qualified"] is False and report["native_application_executed"] is False,
                 "complete original joined construction contract")
            stages = ["compose", "protocol-registry", "request-mode-registry", "partition",
                      "native-first", "native-second"]
            if report["parent_mode"] == "reconstructed_and_cold_built_2299":
                stages.insert(0, "parent2299")
            else:
                need(report["parent_mode"] == "provided_exact_2299_and_2269", "declared original parent mode")
            need(set(report["child_reports"]) == set(stages)
                 and [item["stage"] for item in report["processes"]] == stages,
                 "complete original joined child-report and stage census")
            need(set(report["builds"]) == {"native-first", "native-second"}
                 and report["paired_artifacts"] == 133, "complete original paired build population")
            for name, item in report["builds"].items():
                directory = Path(item["path"])
                need(directory == path.parent / name and item["units"] == 42
                     and item["native_sha256"] == NATIVE_SHA
                     and native_products[str(directory)] == item["artifacts"],
                     "every original paired complete product unchanged")
            need(report["builds"]["native-first"]["artifacts"] ==
                 report["builds"]["native-second"]["artifacts"], "complete paired artifacts still identical")
            for name in FIXED_FILES:
                need(str(HERE / name) in report["inputs"], "original frozen integration producer was bound")
            stage_processes(path.parent, report["processes"], True)
            composer_raw = read(HERE / "compose.py")
            composer = dict(__file__=str(HERE / "compose.py"), __name__="post_execution_source_inverse")
            exec(compile(composer_raw, str(HERE / "compose.py"), "exec", dont_inherit=True, optimize=0), composer)
            for parent_key in ("parent", "triangle_parent"):
                bind(report[parent_key]["path"], report[parent_key])
            complete_source, inverse = composer["compose"](Path(report["parent"]["path"]),
                                                          Path(report["triangle_parent"]["path"]))
            need(inverse["complete_parent_inverse"] and inverse["complete_original_triangle_inverse"]
                 and inverse["triangle_transitive_dependencies_count"] == 202
                 and inverse["triangle_transitive_dependencies_byte_identical"]
                 and inverse["source"] == report["source"], "regenerated whole source inverses and dependencies")
            admission = reports[str(path.parent / "composed/source-admission.json")]
            need(inverse == admission, "complete original source-admission report reproduced")
            for target in (path.parent / "composed/aggregate.hepta",
                           path.parent / "native-first/runtime.hepta",
                           path.parent / "native-second/runtime.hepta"):
                bind(target, report["source"])
                need(read(target) == complete_source, "every byte of regenerated source matches built application")
            counts["paired_builds"] += 1
        return report

    selected = [Path(path).absolute() for path in paths]
    need(len(selected) == len(set(selected)) and selected, "distinct selected original construction reports")
    for path in selected:
        walk(path, top=True)
    need(counts["paired_builds"] == len(selected), "every selected original paired build consumed")
    for filename, expected in observed.items():
        need(identity(filename) == expected, "complete original file changed at final recheck: " + filename)
    for directory, products in native_products.items():
        need(inventory(Path(directory)) == products, "complete native product census changed")
    return {
        "schema": "heptatorch.triangle-captured-training.post-execution-recheck.v1",
        "status": "PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK",
        "reports": {str(path): observed[str(path)] for path in selected},
        "source_sha256": SOURCE_SHA, "native_sha256": NATIVE_SHA,
        "counts": counts, "complete_reports_rechecked": len(reports),
        "complete_files_rechecked": len(observed),
        "complete_file_inventory": dict(sorted(observed.items())),
        "complete_parent_and_triangle_inverses_regenerated": True,
        "triangle_transitive_dependencies_byte_identical": 202,
        "all_original_bound_inputs_streams_products_rechecked": True,
        "original_reports_modified": False,
        "native_executed": False, "torch_executed": False, "runtime_qualified": False,
        "parent_stage_records_without_explicit_EOF_fields": stages_without_explicit_eof_flags,
        "historical_fetch_streams_without_original_recorded_hashes": unhashed_historical_streams,
        "scope": "All selected complete bound-input maps, declared child/native-build reports, coordinator streams and native products; inherited unlisted-constructor discovery remains outside this scope.",
        "full_pytorch_rewrite_complete": False,
    }


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use python3 -I -S -B with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, action="append", required=True,
                        help="Original joined paired report.json; repeat for both construction routes.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent post-execution report path")
    result = recheck(args.build_report)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
          ("status", "counts", "complete_reports_rechecked", "complete_files_rechecked",
           "source_sha256", "native_sha256", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
