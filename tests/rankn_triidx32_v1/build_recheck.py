#!/usr/bin/env python3
"""Recheck every original paired product and regenerate the full source inverse."""
import argparse
import contextlib
import io
import tempfile
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[2] / "tools/current_runtime/rankn_triidx32_fill_v1"
SOURCE = "b93d5a96bd4fe3b1a3b0062ddc810c13f8c96f6b6884e7b17a94a5ec53815c7f"
NATIVE = "3ccc1c500ebecf76f86ba14fc20bd1a671a072d2ab12cfeda6b8fbf0c935421b"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    helper = load(HERE / "build.py", "indices_complete_build_helpers")
    compose = load(HERE / "compose.py", "indices_complete_source_inverse")
    need, identity, read = helper.need, helper.identity, helper.read
    inputs, reports, counts = {}, {}, dict(native_products=0, native_processes=0, coordinator_processes=0)
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        actual = identity(path)
        if expected is not None:
            need(all(actual[k] == expected[k] for k in ("bytes", "sha256")), "complete original input: " + str(path))
        prior = inputs.setdefault(str(path), actual)
        need(prior == actual, "bound input remains unchanged: " + str(path))
        return path
    def report(path, expected=None):
        path = bind(path, expected)
        value = json.loads(read(path))
        reports[str(path)] = inputs[str(path)]
        return value
    top_path = args.build_report.resolve(strict=True)
    top = report(top_path)
    need(top["status"] == "PASS_INT32_FILL_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY"
         and top["functions"] == 2326 and top["native_sha256"] == NATIVE
         and top["source"]["sha256"] == SOURCE and top["complete_products_identical"]
         and top["all_inputs_unchanged"] and top["complete_parent_inverse"], "complete original paired indices build")
    bind(__file__)
    for path, expected in top["inputs"].items():
        bind(path, expected)
    for item in top["child_reports"].values():
        report(item["path"], item)
    parent = bind(top["parent"]["path"], top["parent"])
    source, inverse = compose.compose(parent)
    need(inverse["complete_parent_inverse"] and inverse["functions"] == 2326
         and inverse["source"] == top["source"], "fresh whole-parent source inverse")
    for path, expected in inverse["inputs"].items():
        bind(path, expected)
    inventories = []
    for label in ("native-first", "native-second"):
        directory = Path(top["builds"][label]["path"])
        original = report(directory / "build.json")
        need(original["status"] == "PASS_NATIVE_BUILD_ONLY" and original["all_inputs_unchanged"]
             and original["objects_reused"] is False and original["link_exit"] == 0
             and original["functions"] == original["complete_core_bodies_matched"] == 2326
             and original["source_sha256"] == SOURCE and original["native_sha256"] == NATIVE
             and original["compiler_sha256"] == helper.TOOLS["compiler"]
             and original["linker_sha256"] == helper.TOOLS["linker_image16"], "original cold compile/link predicates")
        need(read(directory / "runtime.hepta") == source, "all complete emitted source bytes equal regenerated source")
        names = [unit["name"] for unit in original["units"]]
        need(len(names) == len(set(names)) == original["units_planned"] == 42
             and [p["name"] for p in original["processes"]] == names + ["link"], "complete ordered native process census")
        for process in original["processes"]:
            name = process["name"]
            need(name and "/" not in name and name not in (".", ".."), "bounded unit name")
            need(process["started"] and process["exit_code"] == 0 and process["stdout_EOF"]
                 and process["stderr_EOF"] and process["stderr_bytes"] == 0, "original complete native process")
            files = dict(input="link.request.bin" if name == "link" else name + ".hepta",
                         stdout="heptatorch" if name == "link" else name + ".o", stderr=name + ".stderr")
            for field, filename in files.items():
                bind(directory / filename, dict(bytes=process[field + "_bytes"], sha256=process[field + "_sha256"]))
            counts["native_processes"] += 1
        actual = helper.inventory(directory)
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        required.update(name + ext for name in names for ext in (".hepta", ".o", ".stderr"))
        need(set(actual) == required and len(actual) == 133
             and actual == top["builds"][label]["artifacts"], "every original product and exact file census")
        for path, expected in actual.items():
            bind(directory / path, expected)
        inventories.append(actual)
        counts["native_products"] += len(actual)
    need(inventories[0] == inventories[1], "all paired products still byte-identical")
    process_files = set()
    for process in top["processes"]:
        name = process["stage"]
        need(name and "/" not in name and name not in (".", ".."), "bounded stage name")
        need(process["exit_code"] == 0 and not process["timed_out"]
             and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr"]["bytes"] == 0,
             "original complete coordinator process")
        directory = top_path.parent / "processes" / name
        for stream in ("stdout", "stderr"):
            bind(directory / (stream + ".bin"), process[stream])
            process_files.add((directory / (stream + ".bin")).relative_to(top_path.parent / "processes").as_posix())
        need(report(directory / "process.json") == process, "entire original process receipt")
        process_files.add((directory / "process.json").relative_to(top_path.parent / "processes").as_posix())
        counts["coordinator_processes"] += 1
    actual_process_files = set(helper.inventory(top_path.parent / "processes"))
    need(actual_process_files == process_files, "complete coordinator stream and receipt census")
    parent_result = None
    if top["parent_mode"] == "reconstructed_and_cold_built_2313":
        parent_path = HERE.parent / "rankn_triangle_indices_v1/recheck.py"
        parent_reader = load(parent_path, "complete_indices_parent_reader")
        bind(parent_path)
        saved_argv = list(sys.argv)
        try:
            with tempfile.TemporaryDirectory(prefix="int32-complete-parent-recheck-") as directory:
                output = Path(directory) / "parent.json"
                sys.argv = [str(parent_path), "--build-report",
                            str(top_path.parent / "parent2313/report.json"), "--output", str(output)]
                with contextlib.redirect_stdout(io.StringIO()):
                    parent_reader.main()
                parent_result = json.loads(output.read_bytes())
        finally:
            sys.argv = saved_argv
        need(parent_result["status"] == "PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK",
             "every complete original I64 ancestor source/build predicate rechecked")
        for path, expected in parent_result["inputs"].items():
            bind(path, expected)
    else:
        need(top["parent_mode"] == "provided_exact_2313", "explicit original parent mode")
    for path, expected in inputs.items():
        need(identity(path) == expected, "all complete bound files unchanged after full read")
    result = dict(schema="heptatorch.triidx32.complete-build-recheck.v1",
        status="PASS_COMPLETE_INT32_INDICES_BUILD_RECORD_RECHECK", source_sha256=SOURCE,
        native_sha256=NATIVE, source_inverse_regenerated=True, counts=counts,
        complete_files_rechecked=len(inputs), complete_reports_rechecked=len(reports),
        inputs=inputs, reports=reports, parent_mode=top["parent_mode"], parent_result=parent_result,
        original_reports_modified=False, native_executed=False, torch_executed=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as out:
        out.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("inputs","reports","parent_result")}, sort_keys=True))


if __name__ == "__main__":
    main()
