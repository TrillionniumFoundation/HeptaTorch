#!/usr/bin/env python3
"""Execute every original ABI59 case using the exact2662 capsule and new ABI tools."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import support as S
import stage as source_stage
import resource_budget as E
assert sys.path.pop(0) == str(HERE)


def arguments(parser):
    for name in ("support", "capsule", "stage", "first", "second", "upstream", "toolchain", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--source-manifest-sha256", required=True)
    return parser


def whole_pair(args, inputs):
    path = HERE / "pair.py"
    reader = S.module(path, "original_workspace32_complete_pair", inputs)
    actual = reader.bind_pair(args.first, args.second,
        producer=args.project / "tools/current_runtime/generator_abi_workspace32_v2/build.py",
        upstream=args.upstream, stack=args.toolchain / "hepta-stack-budget", support=args.support)
    S.need(actual["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
           and actual["total_input_files"] == 425 and actual["total_artifacts"] == 108
           and actual["identical_nonreport_artifact_pairs"] == 53 and actual["native_processes"] == 20,
           "entire original ABI cold pair must actually pass")
    for table in (actual["inputs"], actual["reader_sources"]):
        for name, wanted in table.items():
            raw = inputs.bind(name, wanted["sha256"])
            S.need(len(raw) == wanted["bytes"] and
                   inputs.rows[str(Path(name).absolute())]["mode"] == wanted["mode"],
                   "pair joins complete actual bytes and modes")
    for build in actual["builds"]:
        for name, wanted in build["artifacts"].items():
            path = Path(build["path"]) / name
            raw = inputs.bind(path, wanted["sha256"])
            S.need(len(raw) == wanted["bytes"] and inputs.rows[str(path)]["mode"] == wanted["mode"],
                   "every complete actual cold product joins")
    return actual


def native_inventory(root, inputs):
    root = Path(root)
    inventory = {}
    for path in sorted(root.rglob("*")):
        S.need(not path.is_symlink(), "no native evidence symlink")
        if path.is_file():
            raw = inputs.bind(path)
            inventory[path.relative_to(root).as_posix()] = dict(
                S.pin(raw), mode=inputs.rows[str(path.absolute())]["mode"])
        else:
            S.need(path.is_dir(), "ordinary evidence directory")
    return inventory


def checked_tools(group, inputs):
    rows = group["tool_and_probe_processes"]
    S.need(len(rows) == 71 and [r["index"] for r in rows] == list(range(71)),
           "all71 ordered actual original tool and probe processes")
    pids = set()
    for row in rows:
        directory = Path(row["directory"])
        S.need(json.loads(inputs.bind(directory / "process.json")) == row,
               "complete original process receipt")
        S.need(row["started"] is True and type(row["pid"]) is int and row["pid"] > 0
               and row["pid"] not in pids and row["proc_exe_sha256"] == row["binary_sha256"]
               and row["stdout_EOF"] is True and row["stderr_EOF"] is True
               and row["timed_out"] is False and row["error"] is None
               and not row.get("outer_cleanup_required") and not row.get("cleanup_error"),
               "actual distinct PID, full ELF and clean terminal state")
        pids.add(row["pid"])
        inputs.bind(Path(row["argv"][0]).resolve(strict=True), row["binary_sha256"])
        values = {}
        for name in ("input", "stdout", "stderr"):
            raw = inputs.bind(directory / (name + ".bin"), row[name + "_sha256"])
            S.need(len(raw) == row[name + "_bytes"], "entire original tool stream")
            values[name] = raw
        S.need(values["stderr"] == b"" and row["exit_code"] in (0, 2)
               and (row["exit_code"] == 0 or values["stdout"] == b""),
               "unchanged successful tools or original empty exit2 refusals")
    S.need(sum(row["exit_code"] == 2 for row in rows) == 10
           and sum(row["kind"] == "qualification-owned-step-probe" for row in rows) == 47
           and sum(row["binary_sha256"] == S.COMPILER for row in rows) == 11,
           "all original tool and refusal denominators")
    E.checked_budget(S, rows)
    links = [r for r in rows if r["current51_object_probe_link"]]
    reordered = [r for r in rows if r["current51_object_reordered_link"]]
    S.need(len(links) == len(reordered) == 1
           and links[0]["binary_sha256"] == S.RUNTIME_LINKER
           and links[0]["input_bytes"] == 12967069 and links[0]["input_sha256"] == S.PROBE_REQUEST
           and links[0]["exit_code"] == reordered[0]["exit_code"] == 0,
           "same original52-object request and complete51 reordered request")
    return dict(processes=71, original_empty_exit2_refusals=10, compiler_processes=11,
                qualification_probe_processes=47, original_probe_request_sha256=S.PROBE_REQUEST)


def main():
    S.flags()
    parser = arguments(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    for name in ("support", "capsule", "stage", "first", "second", "upstream", "toolchain", "project"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    out = args.output.absolute()
    S.need(not out.exists(), "fresh original59 execution")
    out.mkdir(parents=True)
    inputs = S.Inputs()
    report = dict(schema="heptatorch.common2662.workspace32.original59.reordered300.v1", status="FAIL",
        source_sha256=S.SOURCE, native_sha256=S.IMAGE, cases=0, error=None,
        original131_qualified=False, original35_qualified=False,
        historical_full20_source_lineage_replayed=False,
        previous_failed_link_reclassified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        E.bind_sources(S, args, inputs)
        for name in ("native59.py", "stage.py", "support.py"):
            inputs.bind(HERE / name)
        inputs.bind(Path(sys.executable).resolve(strict=True))
        source = source_stage.verify_stage(args.stage, args.support, args.capsule, inputs)
        before = whole_pair(args, inputs)
        S.save(out / "complete-pair-before.json", before)
        package = args.stage / "qualifier"
        with E.qualifier_modules(S, package, inputs) as modules:
            run = modules["run"]
            actual_args = types.SimpleNamespace(build_directory=args.capsule / "native",
                                                 stack_build=args.first)
            group, tools = run.entry59(actual_args, inputs, out / "entry59")
            report["groups"] = {"entry59": group}
            S.need(group["status"] == "PASS" and group["cases"] == 59
                   and group["native_executed"] is True and group["Torch_executed"] is False
                   and group["error"] is None, "all original59 actual assertions pass")
            tools.require_complete()
            modules["observe"].require_children(group["native_children"])
            S.need(len(group["native_children"]) == 2
                   and sum(c["frames_completed"] for c in group["native_children"]) == 5
                   and sum(len(c["frames"]) * 2 for c in group["native_children"]) == 10,
                   "both actual services, five frames and all ten complete Owner endpoints")
            report["actual_tools"] = checked_tools(group, inputs)
        report["native_inventory"] = native_inventory(out / "entry59", inputs)
        after = whole_pair(args, inputs)
        S.save(out / "complete-pair-after.json", after)
        S.need(before == after, "all original pair sources and products unchanged around ABI59")
        S.need(source_stage.verify_stage(args.stage, args.support, args.capsule, inputs) == source,
               "all complete original qualifier and capsule inputs unchanged")
        report.update(status="PASS_ORIGINAL59_NUMERICS_WITH_EXPLICIT_REORDERED300_BUDGET", cases=59,
            native_executed=True, Torch_executed=False,
            full_original_expectations_reexecuted=True, persistent_services=2, persistent_frames=5,
            complete_Owner_endpoints=10, independent_pure_replay_performed=False,
            source_stage=S.pin(inputs.bind(args.stage / "report.json")),
            original_source_and_native_inputs_unchanged=True,
            resource_budget_policy=E.POLICY, original_30_second_execution_qualified=False)
        inputs.finish()
        code = 0
    except BaseException:
        report["error"] = traceback.format_exc()
    finally:
        report["inputs"] = dict(inputs.rows)
        S.save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in
        ("status", "cases", "original131_qualified", "historical_full20_source_lineage_replayed")}, sort_keys=True))
    if report["error"]:
        print(report["error"], file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
