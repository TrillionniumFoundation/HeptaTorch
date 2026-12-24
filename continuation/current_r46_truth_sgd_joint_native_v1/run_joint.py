#!/usr/bin/env python3
"""Fresh source gates, retained source, two cold HIA builds, and independent truth/SGD runs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import sys
import traceback
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}

def bootstrap():
    root = Path(__file__).resolve(strict=True).parents[2]
    path = root / COMMON["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {k: COMMON[k] for k in actual} or "truth_common" in sys.modules:
        raise ValueError("complete fresh current custody module")
    C = types.ModuleType("truth_common")
    C.__file__ = str(path)
    sys.modules[C.__name__] = C
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    C.physical(path, COMMON)
    return C


def stopped_phase(C, S, E, R, O, label, command, timeout):
    directory = O / "supervision" / label
    item = {"role": label, "command": command, "timeout_seconds": timeout,
            "status": "RUNNING", "primary": None}
    try:
        receipt = S.supervise_parent(command, directory, timeout, cwd=R)
        saved, saved_fact = E.read_json(C, directory / "runner.json")
        C.need(saved == receipt and saved["argv"] == command and saved["timeout_seconds"] == timeout,
               "complete original phase supervision")
        item["receipt"] = {"fact": saved_fact, "value": saved}
        streams = {}
        for name in ("stdout", "stderr"):
            raw, fact = C.physical(directory / ("runner." + name), track=False)
            C.need(fact["identity"]["bytes"] == receipt[name + "_bytes"]
                   and fact["identity"]["sha256"] == receipt[name + "_sha256"], "complete original phase stream")
            streams[name] = fact
        item["streams"] = streams
        C.need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
               and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and receipt["forced_cleanup"] is False and not receipt.get("timed_out", False)
               and "execution_error" not in receipt and receipt["cleanup_errors"] == []
               and receipt["running_descendants_after_cleanup"] == []
               and receipt["terminated_process_groups"] == [],
               "phase succeeded only after original complete process tree stopped")
        table = S.process_table()
        observations = []
        for row in receipt["tracked_processes"]:
            current = table.get(row["pid"])
            stopped = current is None or current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X")
            C.need(stopped, "all original phase incarnations remain stopped")
            observations.append({"pid": row["pid"], "start_ticks": row["start_ticks"],
                                 "original_incarnation_stopped": stopped,
                                 "current": current})
        C.need(receipt["stderr_bytes"] == 0, "successful complete phase stderr is empty")
        item.update(status="PASS_COMPLETE_CURRENT_PHASE", stopped_incarnations=observations)
    except BaseException as exc:
        item.update(status="FAIL_CURRENT_PHASE_PRESERVED", primary={**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("runner.json", "runner.stdout", "runner.stderr"):
            path = directory / name
            if path.exists():
                try:
                    item.setdefault("complete_failure_files", {})[name] = C.physical(path, track=False)[1]
                except BaseException as extra:
                    item.setdefault("retention", []).append({**C.error(extra), "traceback": traceback.format_exc()})
    C.put(O / "phase-records" / (label + ".json"), item)
    if item["primary"] is not None and item["primary"]["type"] == "KeyboardInterrupt":
        raise KeyboardInterrupt("current joint phase cancellation preserved: " + label)
    return item


def require_phase(C, item):
    C.need(item["status"] == "PASS_COMPLETE_CURRENT_PHASE", "current phase failed: " + item["role"])


def command(python, R, program, pin, output, extras=()):
    return [str(python), "-I", "-S", "-B", str(R / program["path"]),
            "--repository", str(R), "--input", str(R / pin["path"]),
            "--input-sha256", pin["sha256"], "--output", str(output), *extras]


def source_json(C, R, pin):
    return C.decode(C.physical(R / pin["path"], pin)[0])


def fixed_entry(C, R, T, a):
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and platform.machine() == "x86_64", "current isolated x86_64 interpreter")
    C.need(R.is_absolute() and R.resolve(strict=True) == R and Path.cwd() == R
           and T.is_absolute() and T.resolve(strict=True) == T and T != R, "canonical actual checkouts")
    raw, own = C.physical(Path(a.input))
    C.need(own["identity"]["sha256"] == a.input_sha256, "whole current joint input")
    I = C.decode(raw)
    C.need(I["schema"] == "heptatorch.r46-joint.current-native-input.v1"
           and Path(a.input) == R / I["self_path"], "complete fixed joint schema")
    context = {key: os.environ[key] for key in I["public_fields"]}
    C.need(len(context) == 10 and context["GITHUB_ACTIONS"] == "true"
           and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and context["GITHUB_WORKFLOW"] == I["workflow_name"] and context["GITHUB_JOB"] == "native"
           and len(context["GITHUB_SHA"]) == 40
           and all(x in "0123456789abcdef" for x in context["GITHUB_SHA"])
           and context["GITHUB_RUN_ID"].isdigit() and context["GITHUB_RUN_ATTEMPT"].isdigit(),
           "actual current GitHub job context")
    C.need(C.physical(R / ".git/HEAD")[0] == (context["GITHUB_SHA"] + "\n").encode()
           and C.physical(T / ".git/HEAD")[0] == (I["retained_commit"] + "\n").encode(),
           "two exact detached checkout commits")
    seen, compiled = set(), []
    for pin in I["files"]:
        C.checked_pin(pin)
        C.need(pin["path"] not in seen, "one exact current fixed source path")
        seen.add(pin["path"])
        body, _ = C.physical(R / pin["path"], pin)
        if pin["path"].endswith(".py"):
            compile(body, str(R / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    retained_seen = set()
    for pin in I["retained_files"]:
        C.checked_pin(pin)
        C.need(pin["path"] not in retained_seen, "one exact retained input")
        retained_seen.add(pin["path"])
        body, _ = C.physical(T / pin["path"], pin)
        if pin["path"] in I["retained_standalone_python"]:
            compile(body, str(T / pin["path"]), "exec", dont_inherit=True, optimize=0)
    expected = I["workflow_template"].replace("@JOINT_INPUT_SHA256@", a.input_sha256)
    workflow_raw, workflow_fact = C.physical(R / I["workflow_path"])
    C.need(workflow_raw == expected.encode(), "entire actual workflow and exact current input binding")
    C.need(I["programs"]["controller"]["path"] == str(Path(__file__).relative_to(R))
           and I["programs"]["controller"] in I["files"], "whole actual controller self identity")
    return I, own, context, {"compiled_current_python": compiled, "workflow": workflow_fact,
                             "current_fixed_files": len(seen), "retained_fixed_files": len(retained_seen)}


def outer_source_readback(C, S, E, directory, receipt):
    report, fact = E.read_json(C, directory / "report.json")
    C.need(report["status"] == "PASS_ACTUAL_R46_JOINT_PROCESS_TREE_SOURCE_ONLY"
           and report["primary"] is None and report["retention"] == []
           and report["actual_outer_processes"] == report["actual_independent_leaf_processes"] == 4
           and report["parallel_success_cases"] == report["complete_cross_session_cleanups"] == 2
           and report["native_execution"] is False and report["exact_original_ProcessTree_and_execute"] is True,
           "whole actual current ProcessTree SOURCE")
    C.need(report["public_child_context"] == S.source_parent_environment()
           and len(report["deadline_type_refusals"]) == 6
           and all(x["directory_created"] is False for x in report["deadline_type_refusals"]),
           "real current environment and all deadline refusals")
    table = S.process_table()
    names = ["normal-a", "normal-b", "deadline", "early-parent-exit"]
    C.need(len(report["complete_actual_controls"]) == len(names), "four complete actual process cases")
    for label, item in zip(names, report["complete_actual_controls"]):
        case = directory / label
        saved, _ = E.read_json(C, case / "complete-control.json")
        C.need(saved == item and item["status"] == "PASS_ACTUAL_PROCESS_TREE_SOURCE_CONTROL",
               "complete original stopped SOURCE case")
        runner, runner_fact = E.read_json(C, case / "runner/runner.json")
        C.need(runner == item["complete_original_receipt"] and runner_fact == item["complete_receipt_fact"],
               "whole original SOURCE nested receipt")
        for name in ("stdout", "stderr"):
            raw, current = C.physical(case / "runner" / ("runner." + name), track=False)
            C.need(current == item["complete_streams"][name]["fact"]
                   and raw.decode("utf-8", "strict") == item["complete_streams"][name]["raw"],
                   "both complete SOURCE streams re-read")
        for name, expected in item["complete_fixture_facts"].items():
            value, current = E.read_json(C, case / "fixture" / name)
            C.need(current == expected, "complete SOURCE fixture physical fact")
            if name in item["complete_fixture_values"]:
                C.need(value == item["complete_fixture_values"][name], "whole original SOURCE fixture value")
        parent = item["complete_fixture_values"]["parent.json"]["process"]
        leaf = item["complete_fixture_values"]["leaf.json"]["process"]
        C.need(parent["ppid"] == receipt["pid"] and leaf["ppid"] == parent["pid"],
               "current outer SOURCE producer and actual descendants")
        for row in (parent, leaf):
            current = table.get(row["pid"])
            C.need(current is None or current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X"),
                   "old SOURCE incarnation remains stopped")
    return {"fact": fact, "value": report, "complete_tree": E.complete_tree(C, directory)}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "retained-root", "input", "input-sha256", "output"):
        parser.add_argument("--" + key, required=True)
    a = parser.parse_args()
    C = bootstrap()
    R, T = Path(a.repository), Path(a.retained_root)
    O = C.output_directory(R, a.output)
    for name in ("supervision", "phase-records", "readbacks"):
        (O / name).mkdir()
    result = {"schema": "heptatorch.r46-joint.current-native-result.v1", "status": "RUNNING",
              "primary": None, "retention": [], "phases": [], "readbacks": {},
              "full_PyTorch_qualification": False, "default_runtime_promoted": False,
              "historical_numerical_qualification_transferred": False,
              "actual_native_workers_completed": []}
    prior_term = signal.getsignal(signal.SIGTERM)
    def terminated(signum, frame):
        raise KeyboardInterrupt("current joint controller received SIGTERM")
    signal.signal(signal.SIGTERM, terminated)
    try:
        I, own, public, entry = fixed_entry(C, R, T, a)
        result.update(input=own, actual_public_job=public, complete_entry=entry)
        python = Path(sys.executable).resolve(strict=True)
        result["actual_interpreter"] = C.physical(python)[1]
        S = C.load_module("joint_parent_supervisor", R / I["programs"]["outer"]["path"], I["programs"]["outer"])
        E = C.load_module("joint_complete_outputs", R / I["programs"]["reader"]["path"], I["programs"]["reader"])
        documents = {role: source_json(C, R, p) for role, p in I["inputs"].items()}
        truth = documents["truth"]
        sgd = documents["sgd_native"]
        C.need(truth["native_image"] == sgd["native"]["image"] == I["native_image"]
               and documents["materializer"]["expected_integrated_client14"] == sgd["native"]["client14_before"],
               "exact shared image and separate complete r46 client interface")
        suite = C.load_module("joint_truth_suite", R / truth["programs"]["suite"]["path"], truth["programs"]["suite"])
        support = C.load_module("joint_sgd_support", R / sgd["programs"]["support"]["path"], sgd["programs"]["support"])
        def execute(label, program, input_role, timeout, extras=()):
            argv = command(python, R, program, I["inputs"][input_role], O / label, extras)
            item = stopped_phase(C, S, E, R, O, label, argv, timeout)
            result["phases"].append(item)
            return item
        def save_readback(label, proof):
            result["readbacks"][label] = C.put(O / "readbacks" / (label + ".json"), proof)
        outer = execute("outer-source", I["programs"]["outer_source"], "outer_source", 600)
        require_phase(C, outer)
        save_readback("outer-source", outer_source_readback(C, S, E, O / "outer-source", outer["receipt"]["value"]))
        source_failures = []
        for label, program, role, reader in (
                ("truth-source", truth["programs"]["source"], "truth",
                 lambda: E.truth_source(C, R, I["inputs"]["truth"], truth, O / "truth-source", suite, public)),
                ("sgd-source", documents["sgd_source"]["programs"]["source_controls"], "sgd_source",
                 lambda: E.sgd_source(C, support, R, I["inputs"]["sgd_source"], documents["sgd_source"], O / "sgd-source"))):
            item = execute(label, program, role, 600)
            if item["status"] != "PASS_COMPLETE_CURRENT_PHASE":
                source_failures.append(label)
                continue
            try:
                save_readback(label, reader())
            except BaseException as exc:
                source_failures.append(label)
                result["retention"].append({"role": label, **C.error(exc), "traceback": traceback.format_exc()})
        C.need(not source_failures, "fresh complete truth79 and SGD34 SOURCE must both pass before HIA")
        result["all_fresh_SOURCE_gates_before_HIA"] = True
        recovery = execute("recovery", documents["recovery"]["programs"]["recover"], "recovery", 2040,
                           ("--retained-root", str(T)))
        require_phase(C, recovery)
        cold_module = C.load_module("joint_current_cold", R / I["programs"]["cold"]["path"], I["programs"]["cold"])
        cold_values = []
        for label in ("cold-a", "cold-b"):
            item = execute(label, I["programs"]["cold"], "cold", 2040, ("--recovery", str(O / "recovery")))
            require_phase(C, item)
            value, fact = E.read_json(C, O / label / "REPORT.json")
            C.need(value["status"] == "PASS_CURRENT_R46_COLD53_ALL56_IDENTICAL"
                   and value["compiler_processes_started"] == 52 and value["linker_processes_started"] == 1
                   and value["all53_exit_zero_and_full_streams"] is True
                   and value["all56_whole_products_exact"] is True
                   and value["all14_limits_unchanged"] is True
                   and value["objects_reused"] is False and value["actual_current_HIA_compilation"] is True,
                   "complete actual independent cold build")
            cold_values.append({"fact": fact, "value": value})
        contract = source_json(C, R, documents["cold"]["contract"])
        C.need(len(contract["products"]) == 56 and len(contract["limits"]) == 14, "original complete native contract")
        comparisons = {}
        for name, expected in contract["products"].items():
            left, lf = C.physical(O / "cold-a/native" / name, track=False)
            right, rf = C.physical(O / "cold-b/native" / name, track=False)
            C.need(left == right and {k: lf["identity"][k] for k in ("bytes", "sha256")} == expected
                   and lf["stat"]["st_ino"] != rf["stat"]["st_ino"],
                   "two independent complete current products, no object reuse")
            comparisons[name] = {"a": lf, "b": rf}
        save_readback("two-cold-builds", {"complete_original_reports": cold_values,
                                        "all56_complete_products": comparisons, "complete_limits": contract["limits"]})
        integration = execute("current-client", I["programs"]["materializer"], "materializer", 600,
                              ("--retained-root", str(T), "--parent", str(O / "recovery/hardsigmoid-client14"),
                               "--binary", str(O / "cold-a/native/heptatorch")))
        require_phase(C, integration)
        client, client_fact = E.read_json(C, O / "current-client/report.json")
        C.need(client["status"] == "PASS_CURRENT_R46_COMPLETE_CLIENT14"
               and len(client["complete_integrated_client14"]) == 14 and client["native_execution"] is False,
               "actual complete r46 client materializer")
        save_readback("current-client", {"fact": client_fact, "value": client})

        owner = C.load_module("joint_truth_owner", R / truth["owner_observer"]["path"], truth["owner_observer"])
        sgd_controller = C.load_module("joint_sgd_controller", R / sgd["programs"]["native_runner"]["path"],
                                       sgd["programs"]["native_runner"])
        native_failures = []
        for label, program, role, extras, reader in (
                ("truth-native", truth["programs"]["native"], "truth",
                 ("--binary", str(O / "cold-a/native/heptatorch")),
                 lambda: E.truth_native(C, R, I["inputs"]["truth"], truth, O / "truth-native",
                                        suite, owner, I["native_image"], public)),
                ("sgd-native", sgd["programs"]["native_runner"], "sgd_native",
                 ("--native", str(O / "cold-b/native/heptatorch"),
                  "--client14", str(O / "current-client/client14")),
                 lambda: E.sgd_native(C, R, I["inputs"]["sgd_native"], sgd, O / "sgd-native",
                                      sgd_controller, I["native_image"]))):
            item = execute(label, program, role, 2040, extras)
            if item["status"] != "PASS_COMPLETE_CURRENT_PHASE":
                native_failures.append(label)
                continue
            try:
                save_readback(label, reader())
                result["actual_native_workers_completed"].append(label)
            except BaseException as exc:
                native_failures.append(label)
                result["retention"].append({"role": label, **C.error(exc), "traceback": traceback.format_exc()})
        after = {}
        for label in ("cold-a", "cold-b"):
            actual = cold_module.verify_native(contract, O / label / "native/heptatorch",
                                               O / "recovery/source70", O / "recovery/hardsigmoid-client14")
            C.need(actual == cold_values[0 if label == "cold-a" else 1]["value"]["build"]["value"],
                   "complete original cold verification repeated after all workers")
            after[label] = {name: C.physical(O / label / "native" / name, track=False)[1]
                            for name in contract["products"]}
        for name, pair in comparisons.items():
            C.need(after["cold-a"][name] == pair["a"] and after["cold-b"][name] == pair["b"],
                   "all 112 full cold product physical facts remain unchanged")
        cold_module.stable()
        save_readback("cold-products-after", after)
        C.stable()
        C.need(not native_failures, "both complete independent actual native worker scopes must pass")
        result.update(status="PASS_CURRENT_R46_TRUTH79_SGD28_AND_TWO_COLD_BUILDS",
                      actual_compiler_processes=104, actual_linker_processes=2,
                      cold_builds=2, complete_products_per_build=56,
                      truth_native_cases=79, truth_native_original_and_replay_processes=158,
                      sgd_native_defect_cases=2, sgd_native_candidate_cases=26, sgd_native_processes=28,
                      actual_native_application_processes=186, original_limits_unchanged=True,
                      native_image=I["native_image"], full_output_files_retained=True)
    except BaseException as exc:
        result.update(status="FAIL_CURRENT_R46_JOINT_SCOPE_PRESERVED",
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        signal.signal(signal.SIGTERM, prior_term)
        try:
            C.stable()
        except BaseException as exc:
            result["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("joint_parent_supervisor", "joint_complete_outputs", "joint_truth_suite",
                     "joint_sgd_support", "joint_current_cold", "joint_truth_owner", "joint_sgd_controller"):
            sys.modules.pop(name, None)
    if result["retention"]:
        result["status"] = "FAIL_CURRENT_R46_JOINT_SCOPE_PRESERVED"
    saved = C.put(O / "report.json", result)
    print(json.dumps({"status": result["status"], "complete_report": saved,
                      "completed_native_workers": result["actual_native_workers_completed"],
                      "full_PyTorch_qualification": False}, sort_keys=True, allow_nan=False), flush=True)
    return 0 if result["status"] == "PASS_CURRENT_R46_TRUTH79_SGD28_AND_TWO_COLD_BUILDS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
