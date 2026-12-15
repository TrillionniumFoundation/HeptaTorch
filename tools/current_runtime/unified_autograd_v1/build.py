#!/usr/bin/env python3
"""Reconstruct both typed autograd families and cold-build one native layout runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
PINS = {
    "source2019": (2019, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"),
    "source2071": (2071, "0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f"),
    "source2077": (2077, "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8"),
    "expand2030": (2030, "043e70e3561614e59b8af45d724d5ae57b0ff3e893d1c3c84e83df647900f718"),
    "layout2038": (2038, "35bbfce96fc2472860289fc44b91a77fc07b5161bc7757ff8927c57a3b627927"),
    "unfold2191": (2191, "8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf"),
    "repeat_guard2191": (2191, "e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"),
}
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary input file required: " + str(path))
    return path.read_bytes()


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n")


def source_identity(path, stage, count=None):
    raw = read(path)
    functions = len(re.findall(rb"^fn ", raw, re.M))
    if stage in PINS:
        expected_count, expected_sha = PINS[stage]
        need((functions, sha(raw)) == (expected_count, expected_sha), "whole fixed source: " + stage)
    else:
        need(functions == count, "complete composed function population: " + stage)
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw), functions=functions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source2019", type=Path,
                        help="Reuse an exact pinned source; otherwise reconstruct all 2019 source stages.")
    historical = parser.add_mutually_exclusive_group()
    historical.add_argument("--original1572", type=Path,
                            help="Exact historical transpose source for unchanged 2077 constructors.")
    historical.add_argument("--source2077", type=Path,
                            help="Reuse an exact complete 2077 source instead of reconstructing it.")
    parser.add_argument("--ca-bundle", type=Path, help="Trusted CA bundle for historical Git fetch.")
    parser.add_argument("--timeout", type=int, default=1800, help="Seconds per subprocess stage.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with python3 -I -S -B without optimization")
    need(args.timeout > 0, "positive subprocess timeout")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    started = time.monotonic()
    report = dict(schema="heptatorch.unified-autograd-build.v1", status="BUILDING",
                  inputs={}, sources={}, processes=[], child_reports={},
                  source2019_mode="provided_exact_source" if args.source2019 else "reconstructed",
                  source2077_mode="provided_exact_source" if args.source2077 else "reconstructed",
                  historical1572_mode=("unused" if args.source2077 else
                                       "provided_exact_source" if args.original1572 else "exact_git_source_fetch"),
                  native_application_built=False, native_application_executed=False,
                  native_toolchain_rebuilt=False, tests_executed=False, torch_executed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False)

    def save():
        dump(output / "report.json", report)

    def bind(path):
        path = Path(path).resolve(strict=True)
        actual = identity(path)
        prior = report["inputs"].get(str(path))
        need(prior is None or prior == actual, "input changed: " + str(path))
        report["inputs"][str(path)] = actual
        return path

    def bind_package(name):
        for path in (CURRENT / name).rglob("*"):
            if path.is_file() and (path.suffix in (".py", ".js", ".hepta")
                                   or path.name == "upstream-source-lock.json"):
                bind(path)

    def run(label, script, arguments):
        script = bind(script)
        folder = output / "processes" / label
        folder.mkdir()
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        before = time.monotonic()
        row = dict(stage=label, argv=command, timed_out=False)
        with subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              start_new_session=True) as child:
            try:
                stdout, stderr = child.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
                row["timed_out"] = True
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        (folder / "stdout.bin").write_bytes(stdout)
        (folder / "stderr.bin").write_bytes(stderr)
        row.update(elapsed_seconds=time.monotonic() - before,
                   stdout=dict(bytes=len(stdout), sha256=sha(stdout)),
                   stderr=dict(bytes=len(stderr), sha256=sha(stderr)))
        dump(folder / "process.json", row)
        report["processes"].append(row)
        save()
        need(not row["timed_out"] and row["exit_code"] == 0 and not stderr,
             "stage failed; complete output retained: " + label)
        print(label + ": complete", flush=True)

    def admit(stage, path, count=None):
        report["sources"][stage] = source_identity(path, stage, count)
        save()
        return path

    def child_report(label, path, expected_status):
        record = json.loads(read(path))
        need(record["status"] == expected_status, "completed child stage: " + label)
        report["child_reports"][label] = dict(path=str(path), **identity(path))
        return record

    try:
        bind(__file__)
        native_tools = {name: bind(getattr(args, name)) for name in TOOLS}
        for name, pin in TOOLS.items():
            need(identity(native_tools[name])["sha256"] == pin, "fixed native tool: " + name)

        auto_arguments = ["--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
                          "--output", output / "autograd2071", "--timeout", args.timeout]
        if args.source2019:
            auto_arguments += ["--source2019", bind(args.source2019)]
        run("autograd2071", CURRENT / "autograd_v1/build.py", auto_arguments)
        auto = child_report("autograd2071", output / "autograd2071/report.json", "PASS_NATIVE_BUILD_ONLY")
        need(auto["functions"] == 2071 and auto["units"] == 38 and auto["all_inputs_unchanged"],
             "complete cold 2071 build")
        source2019 = admit("source2019", Path(auto["sources"]["source2019"]["path"]))
        source2071 = admit("source2071", Path(auto["sources"]["ieee2071"]["path"]))

        if args.source2077:
            original = bind(args.source2077)
            source_identity(original, "source2077")
            copied = output / "source2077.hepta"
            copied.write_bytes(read(original))
            source2077 = admit("source2077", copied)
        else:
            recovery = CURRENT / "typed_chain2077_recovery_v1"
            bind_package("typed_chain2077_recovery_v1")
            if args.original1572:
                historical_input = bind(args.original1572)
            else:
                arguments = ["--output", output / "historical1572"]
                if args.ca_bundle:
                    arguments += ["--ca-bundle", bind(args.ca_bundle)]
                run("historical1572", recovery / "recover_input.py", arguments)
                child_report("historical1572", output / "historical1572/report.json",
                             "PASS_EXACT_HISTORICAL_SOURCE_FETCH_ONLY")
                historical_input = output / "historical1572/original1572.hepta"
            run("source2077", recovery / "build.py",
                ["--parent", source2019, "--original1572", historical_input,
                 "--source-only", "--output", output / "source2077"])
            recovered = child_report("source2077", output / "source2077/report.json",
                                     "PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION")
            need(recovered["all_inputs_unchanged"] and recovered["complete_parent_inverse"],
                 "unchanged original constructors and complete parent inverse")
            source2077 = admit("source2077", Path(recovered["source_path"]))

        bind_package("unified_autograd_v1")
        run("unified2166", HERE / "compose.py",
            ["--source2019", source2019, "--source2071", source2071,
             "--source2077", source2077, "--output", output / "unified2166"])
        unified_report = child_report("unified2166", output / "unified2166/source-admission.json",
                                      "PASS_SOURCE_COMPOSITION_ONLY")
        need(unified_report["all_three_complete_parent_inverses"], "all three source inverses")
        unified = admit("unified2166", output / "unified2166/aggregate.hepta", 2166)

        for label, package, parent in (("expand2030", "rankn_expand_v1", source2019),
                                       ("layout2038", "rankn_repeat_v1", output / "expand2030/aggregate.hepta")):
            bind_package(package)
            run(label, CURRENT / package / "compose.py", ["--parent", parent, "--output", output / label])
            admit(label, output / label / "aggregate.hepta")
        bind_package("layout_autograd_v1")
        run("layout2185", CURRENT / "layout_autograd_v1/compose.py",
            ["--parent", unified, "--common-parent", source2019,
             "--layout-source", output / "layout2038/aggregate.hepta", "--output", output / "layout2185"])
        layout = child_report("layout2185", output / "layout2185/source-admission.json",
                              "PASS_COMPLETE_SOURCE_COMPOSITION")
        need(layout["complete_parent_inverse"], "complete unified parent inverse after layout composition")
        with_layout = admit("layout2185", output / "layout2185/aggregate.hepta", 2185)
        bind_package("rankn_unfold_v1")
        run("unfold2191", CURRENT / "rankn_unfold_v1/compose.py",
            ["--parent", with_layout, "--output", output / "unfold2191"])
        unfold = child_report("unfold2191", output / "unfold2191/source-admission.json",
                              "PASS_COMPLETE_SOURCE_INVERSE")
        need(unfold["complete_parent_inverse"], "complete layout parent inverse after unfold composition")
        unguarded = admit("unfold2191", output / "unfold2191/aggregate.hepta", 2191)
        guard_package = CURRENT / "repeat_empty_guard_v1"
        bind_package("repeat_empty_guard_v1")
        for name in ("SymInt.h", "SymIntArrayRef.h", "LICENSE"):
            bind(guard_package / "upstream" / name)
        run("repeat_guard2191", guard_package / "compose.py",
            ["--parent", unguarded, "--output", output / "repeat_guard2191"])
        guard = child_report("repeat_guard2191", output / "repeat_guard2191/source-admission.json",
                             "PASS_COMPLETE_SOURCE_INVERSE")
        need(guard["complete_parent_inverse"] and guard["complete_helper_inverse"]
             and guard["changed_parent_functions"] == ["rankn_repeat226_shape"]
             and guard["unchanged_parent_functions"] == 2190
             and guard["added_functions"] == [],
             "sole repeat guard change with complete unified parent and helper inverses")
        final = admit("repeat_guard2191", output / "repeat_guard2191/aggregate.hepta", 2191)

        partition = CURRENT / "integrated_is_set_to1317_v1"
        for path in (partition / "partition_portable.py", partition / "build_portable.py",
                     partition / "rng03.hepta", partition / "owners.hepta",
                     CURRENT / "linker_input32_v1/portable.py", ROOT / "tools/stack_budget/inspect_stack.py"):
            bind(path)
        run("partition", partition / "partition_portable.py",
            ["--runtime", final, "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
             "--name", "unified-autograd-layout2191-v1", "--prefix", "hiaunified_full", "--output", output / "source"])
        run("native", CURRENT / "linker_input32_v1/portable.py",
            ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
             "--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
             "--output", output / "native"])
        build = child_report("native", output / "native/build.json", "PASS_NATIVE_BUILD_ONLY")
        native = identity(output / "native/heptatorch")
        need(build["functions"] == 2191 and build["units_planned"] == 40
             and build["source_sha256"] == report["sources"]["repeat_guard2191"]["sha256"]
             and not build["objects_reused"] and build["all_inputs_unchanged"]
             and build["native_sha256"] == native["sha256"], "complete cold 40-unit native application")
        for path, expected in report["inputs"].items():
            need(identity(path) == expected, "input changed: " + path)
        for stage, expected in report["sources"].items():
            need(source_identity(Path(expected["path"]), stage, expected["functions"]) == expected,
                 "complete source stage changed: " + stage)
        for label, expected in report["child_reports"].items():
            need(identity(expected["path"]) == {k: expected[k] for k in ("bytes", "sha256")},
                 "child report changed: " + label)
        report.update(status="PASS_UNIFIED_NATIVE_BUILD_ONLY", native_application_built=True,
                      native_path=str(output / "native/heptatorch"), native=native, functions=2191,
                      units=40, final_compile_link_processes=41, all_inputs_unchanged=True,
                      source_constructor_mutation=False, repeat_symint_guard_applied=True,
                      final_source_stage="repeat_guard2191")
    except BaseException as exc:
        report.update(status="FAIL_UNIFIED_BUILD", error_type=type(exc).__name__, error=str(exc))
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save()
    print(json.dumps({key: report[key] for key in ("status", "functions", "units", "native",
          "source2019_mode", "source2077_mode", "tests_executed", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
