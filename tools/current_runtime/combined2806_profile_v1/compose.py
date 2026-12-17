#!/usr/bin/env python3
"""Build the fixed combined2806 source from its complete repository ancestors."""
import argparse
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_DIRECTORY = "tools/current_runtime/clone_view2774_v1"
COMBINED_DIRECTORY = "tools/current_runtime/combined_matmul2806_v1"
PARENT = {"bytes": 9195082, "sha256": "2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"}
SOURCE = {"bytes": 9324076, "sha256": "5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"}
PARENT_PROFILE_SHA = "7cd07188e10b6436d6c6e6a67966ba45123b779fbff5f2d1407358fd3a2c8f32"
PARENT_COMPOSER_SHA = "65eb65ffe009054ef6a043e20ea7b0c4496183ed775d556045febee0e50076e1"
CONTRIBUTORS_SHA = "f49ce99620f03aff1d1b79643f8ac1e14f07f9441ab16a9a42a7dc0f07a1a127"
COMBINED_COMPOSER_SHA = "b6d839d635d55240fff102c91bdbb6b143e59753d09eefea66a901751d6b9d06"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
CHANGED = ["cloneview2748_chain_backward", "command_argument", "leaf_requires_grad",
           "matmul", "scalar_previous_typed_from_wire", "softmin_protocol_previous_command",
           "typed_descriptor", "u1542_rankn_adview_admit"]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, field) == getattr(after, field) for field in fields),
         "source changed while reading: " + str(path))
    return raw


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}

    def bind(path, expected=None):
        path = Path(path)
        raw = read(path)
        actual = pin(raw)
        if isinstance(expected, str):
            need(actual["sha256"] == expected, "SHA-256 mismatch: " + str(path))
        elif expected is not None:
            need(actual == expected, "complete source mismatch: " + str(path))
        resolved = path.resolve(strict=True)
        need(resolved.is_relative_to(ROOT), "repository source input: " + str(path))
        previous = inputs.get(str(resolved))
        need(previous is None or previous == actual, "bound input changed: " + str(path))
        inputs[str(resolved)] = actual
        return raw

    bind(Path(__file__))
    parent_root = ROOT / PARENT_DIRECTORY
    combined_root = ROOT / COMBINED_DIRECTORY
    parent_profile = json.loads(bind(parent_root / "profile.json", PARENT_PROFILE_SHA))
    need(parent_profile["source_sha256"] == PARENT["sha256"] and parent_profile["functions"] == 2774,
         "exact original parent profile")
    bind(parent_root / "compose.py", PARENT_COMPOSER_SHA)
    for relative, digest in parent_profile["source_pins"].items():
        need(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "bounded original source path")
        bind(ROOT / relative, digest)
    index = json.loads(bind(parent_root / "source-index.json",
                            parent_profile["source_pins"][PARENT_DIRECTORY + "/source-index.json"]))
    need(index["schema"] == "heptatorch.complete-hia-source-parts.v1" and
         index["source"] == PARENT and index["functions"] == 2774, "complete original parent source index")
    parts = index["parts"]
    need(len(parts) == 60 and [row["path"] for row in parts] ==
         ["source/part-%03d.hepta" % number for number in range(60)], "all sixty ordered source parts")
    payload = []
    for row in parts:
        raw = bind(parent_root / row["path"], {key: row[key] for key in ("bytes", "sha256")})
        need(len(re.findall(rb"^fn ", raw, re.M)) == row["functions"], "complete source part function census")
        payload.append(raw)
    parent_raw = b"".join(payload)
    need(pin(parent_raw) == PARENT and sum(row["functions"] for row in parts) == 2774,
         "complete parent source rejoined")
    del payload

    contributors = json.loads(bind(combined_root / "contributor-manifest.json", CONTRIBUTORS_SHA))
    need(len(contributors) == 49, "complete original contributor census")
    for relative, expected in contributors.items():
        need(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "bounded contributor path")
        bind(combined_root / relative, {key: expected[key] for key in ("bytes", "sha256")})
    bind(combined_root / "compose.py", COMBINED_COMPOSER_SHA)
    process_path = combined_root / "leaf/process.py"
    bind(process_path, PROCESS_SHA)

    # Every inherited source part is checked before creating output. The
    # original dispatch-mutation refusal therefore retains its early boundary.
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location("combined2806_fixed_supervisor", process_path)
    process = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = process
    spec.loader.exec_module(process)
    processes = []

    def execute(name, script, arguments):
        directory = output / "processes" / name
        directory.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        request = {"argv": command, "cwd": str(ROOT), "timeout_seconds": 180,
                   "supervisor": str(process_path), "supervisor_sha256": PROCESS_SHA}
        dump(directory / "request.json", request)
        inspect.signature(process.execute).bind(command, directory, 180, cwd=ROOT, mirror_stderr=True)
        receipt = process.execute(command, directory, 180, cwd=ROOT, mirror_stderr=True)
        need(receipt["argv"] == command and receipt["started"] is True and
             receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True and
             receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False and
             not receipt.get("timed_out") and not receipt.get("execution_error") and
             not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup") and
             not receipt.get("terminated_process_groups"), "complete successful actual source process: " + name)
        for channel in ("stdout", "stderr"):
            observed = pin(read(directory / ("runner." + channel)))
            need(observed == {"bytes": receipt[channel + "_bytes"],
                              "sha256": receipt[channel + "_sha256"]}, "whole source process stream: " + name)
        need(receipt["stderr_bytes"] == 0, "clean source process stderr: " + name)
        need(json.loads(read(directory / "runner.json")) == receipt, "whole source process receipt: " + name)
        processes.append({"name": name, "request": request, "receipt": receipt,
                          "receipt_pin": pin(read(directory / "runner.json"))})
        return receipt

    parent_output = output / "parent2774"
    execute("parent2774", parent_root / "compose.py", ["--output", parent_output])
    parent_file = parent_output / "aggregate.hepta"
    need(read(parent_file) == parent_raw, "actual original composer reproduced every parent byte")
    parent_report_path = parent_output / "source-admission.json"
    parent_report = json.loads(read(parent_report_path))
    need(parent_report["source_sha256"] == PARENT["sha256"] and parent_report["functions"] == 2774 and
         parent_report["complete_parent_inverse"] is True and
         parent_report["whole_native_callgraph_acyclic"] is True and
         parent_report["all_new_blocks_reachable"] is True and
         parent_report["all_new_direct_call_arities_verified"] is True and
         parent_report["snapshot_source_rejoined_exactly"] is True and
         parent_report["original_composer_reexecuted"] is True and
         parent_report["snapshot_parts"] == 60, "all original parent composition predicates")
    combined_output = output / "combined2806"
    execute("combined2806", combined_root / "compose.py",
            ["--parent", parent_file, "--output", combined_output])
    combined_report_path = combined_output / "source-admission.json"
    original = json.loads(read(combined_report_path))
    source_raw = read(combined_output / "aggregate.hepta")
    need(pin(source_raw) == SOURCE and original["source"] == SOURCE and original["functions"] == 2806 and
         original["complete_parent_inverse"] is True and original["added_functions"] == 32 and
         original["original_functions_unchanged"] == 2766 and original["changed_originals"] == CHANGED and
         original["all_seven_f64_helpers_unchanged"] is True and
         original["outer_highrank_argument_unchanged"] is True and
         original["retained_lowrank_opcode32_gate_only"] is True and
         original["whole_rankn_matmul_dispatch_retained"] is True and
         original["all_native_call_arities_valid"] is True and original["complete_call_graph_acyclic"] is True and
         original["audit"] == {"process_attempts": 0, "Torch_import_attempts": 0} and
         len(original["stages"]) == 5 and all(row["whole_inverse"] is True for row in original["stages"]),
         "all unchanged original combined source predicates")
    need(original["parent"]["path"] == str(parent_file) and
         {key: original["parent"][key] for key in ("bytes", "sha256")} == PARENT,
         "actual composed parent source linkage")
    for collection in (parent_report["inputs"], original["source_inputs"]):
        for filename, expected in collection.items():
            bind(Path(filename), expected)
    parent_inputs = dict(parent_report["parent_inputs"])
    for path in (parent_file, parent_report_path, combined_report_path, combined_output / "complete-delta.hepta"):
        parent_inputs[str(path)] = pin(read(path))
    for filename, expected in parent_inputs.items():
        need(pin(read(filename)) == expected, "complete generated source lineage: " + filename)
    for filename, expected in inputs.items():
        need(pin(read(filename)) == expected, "whole repository input unchanged: " + filename)

    with (output / "aggregate.hepta").open("xb") as stream:
        stream.write(source_raw)
    with (output / "complete-delta.hepta").open("xb") as stream:
        stream.write(read(combined_output / "complete-delta.hepta"))
    report = {
        "schema": "heptatorch.unified-combined2806.source.v1",
        "status": "PASS_UNIFIED_COMBINED2806_SOURCE_ONLY", "functions": 2806,
        "source_sha256": SOURCE["sha256"], "source": SOURCE, "parent_functions": 2774,
        "parent_source_sha256": PARENT["sha256"], "unchanged_parent_functions": 2766,
        "complete_parent_inverse": True, "whole_native_callgraph_acyclic": True,
        "all_new_direct_call_arities_verified": True,
        "snapshot_source_rejoined_exactly": True, "snapshot_subject": "complete2774_parent",
        "snapshot_parts": 60, "original_composer_reexecuted": True,
        "original_composers_reexecuted": ["clone_view2774_v1", "combined_matmul2806_v1"],
        "all_original_combined_gates_passed": True, "all_five_whole_source_inverses": True,
        "all_seven_f64_helpers_unchanged": True, "actual_source_processes": processes,
        "original_parent_report": {"path": str(parent_report_path), **pin(read(parent_report_path))},
        "original_combined_report": {"path": str(combined_report_path), **pin(read(combined_report_path))},
        "inputs": inputs, "parent_inputs": parent_inputs,
        "native_executed": False, "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    dump(output / "source-admission.json", report)
    print(json.dumps({key: report[key] for key in
                      ("status", "functions", "source_sha256", "complete_parent_inverse",
                       "snapshot_source_rejoined_exactly", "all_original_combined_gates_passed")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
