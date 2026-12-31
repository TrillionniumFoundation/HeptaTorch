"""Independent readback of build custody, fixed suites and native frame records."""
from pathlib import Path

import common as C


def build(candidate, index_path, source_index_sha256, binary, expected_sha256, build_report, frozen):
    C.need(C.file_pin(index_path)["sha256"] == source_index_sha256, "explicit integrated source index pin")
    index = C.read(index_path)
    C.need(index["schema"] == "heptatorch.integrated-compat.source110.r53.v1"
           and index["status"] == "PASS_INTEGRATED_SOURCE_ONLY"
           and index["actual_source"] is True and index["unit_count"] == 64,
           "complete integrated source-only composition required")
    C.need(index["limits"] == frozen["limits"] and len(index["limits"]) == 14,
           "all fourteen original build limits required")
    files = C.source_tree(candidate, index["files"])
    native = C.file_pin(binary)
    C.need(native["sha256"] == expected_sha256, "explicit new native image pin")
    record = C.read(build_report)
    C.need(record["schema"] == "heptatorch.complete-runtime-build.v1"
           and record["status"] == "PASS_NATIVE_BUILD_ONLY" and record["all_inputs_unchanged"] is True
           and record["objects_reused"] is False, "successful fresh native build record required")
    C.need(record["limits"] == frozen["limits"] and record["units_planned"] == 64,
           "original build limits and all sixty-four planned units")
    C.need(record["native_sha256"] == native["sha256"] and record["native_bytes"] == native["bytes"]
           and native["bytes"] <= frozen["limits"]["image_bytes"] and record["link_exit"] == 0,
           "complete linked ELF identity")
    C.need(binary.parent == build_report.parent and binary.name == record["native_basename"],
           "binary belongs to the selected complete native build directory")
    prefix = "source82/tools/current_runtime/source/"
    manifest = C.read(candidate / prefix / "manifest.json")
    C.need(record["manifest_sha256"] == files[prefix + "manifest.json"]["sha256"]
           and record["source_sha256"] == files[prefix + "runtime.hepta"]["sha256"]
           and manifest["runtime"]["sha256"] == record["source_sha256"],
           "build manifest and complete runtime bind to the selected composition")
    units = manifest["units"]
    C.need(len(units) == len(record["units"]) == 64 and len(record["processes"]) == 65,
           "all sixty-four compiler records and one linker record")
    C.need([u["name"] for u in units] == [u["name"] for u in record["units"]]
           == [p["name"] for p in record["processes"][:-1]], "complete original unit ordering")
    C.need(len({u["name"] for u in units}) == 64, "distinct planned source units")
    required_source_inputs = {
        "source82/tools/current_runtime/build.py", prefix + "manifest.json", prefix + "runtime.hepta",
        "source82/tools/stack_budget/inspect_stack.py",
        *(prefix + u["path"] for u in units),
    }
    observed_source_inputs, observed_tools = {}, {}
    for name, identity in record["inputs"].items():
        if "/source82/" in name:
            relative = "source82/" + name.rsplit("/source82/", 1)[1]
            C.need(relative in required_source_inputs and identity == files[relative],
                   "actual compiler source input belongs to the complete composition: " + relative)
            C.need(relative not in observed_source_inputs, "duplicate source input")
            observed_source_inputs[relative] = identity
        else:
            tool = Path(name).name
            C.need(tool in frozen["toolchain"] and identity == frozen["toolchain"][tool],
                   "exact original compiler/linker input pin")
            C.need(tool not in observed_tools, "duplicate toolchain input")
            observed_tools[tool] = identity
    C.need(set(observed_source_inputs) == required_source_inputs and len(observed_tools) == 2,
           "all seventy build inputs bind to sources and original tools")
    C.need(record["compiler_sha256"] == observed_tools["stack-module-compiler"]["sha256"]
           and record["linker_sha256"] == observed_tools["stack-linker-session"]["sha256"],
           "compiler and linker records agree with tool input pins")
    artifacts = {}
    for planned, unit, process in zip(units, record["units"], record["processes"]):
        source_name = prefix + planned["path"]
        C.safe_relative(source_name)
        C.need(unit["source_sha256"] == planned["sha256"] == files[source_name]["sha256"]
               == process["input_sha256"] and process["input_bytes"] == files[source_name]["bytes"],
               "compiler actually consumed the complete selected unit")
        C.need(unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0,
               "successful native compiler record")
        for field in ("functions", "blocks", "instructions", "object_bytes"):
            C.need(unit[field] <= frozen["limits"][field], "unchanged unit limit: " + field)
        C.need(files[source_name]["bytes"] <= frozen["limits"]["source_bytes"], "unit source limit")
        object_path = build_report.parent / (unit["name"] + ".o")
        actual = C.file_pin(object_path)
        C.need(actual == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
               == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]},
               "complete original compiler output bytes")
        artifacts[str(object_path)] = actual
        stderr_path = build_report.parent / (unit["name"] + ".stderr")
        C.need(C.file_pin(stderr_path) == C.pin(b""), "empty original compiler stderr")
        artifacts[str(stderr_path)] = C.pin(b"")
    for process in record["processes"]:
        C.need(process["started"] is True and process["exit_code"] == 0
               and process["stdout_EOF"] is True and process["stderr_EOF"] is True
               and process["stderr_bytes"] == 0 and process["stderr_sha256"] == C.pin(b"")["sha256"],
               "every original compiler/linker process exited with both EOFs")
    linker = record["processes"][-1]
    C.need(linker["name"] == "link" and linker["input_bytes"] <= frozen["limits"]["link_bytes"]
           and {"bytes": linker["stdout_bytes"], "sha256": linker["stdout_sha256"]} == native,
           "complete original linker output is the selected image")
    stack = record["stack"]
    C.need(stack["reserved_helper_and_startup_bytes"] == frozen["limits"]["stack_reserve_bytes"]
           and stack["maximum_path_bytes"] <= frozen["limits"]["stack_path_bytes"]
           and stack["required_stack_bytes"] <= frozen["limits"]["stack_bytes"],
           "recorded original stack limits preserved")
    bound = {str(candidate / name): identity for name, identity in files.items()}
    bound.update({str(binary): native, str(build_report): C.file_pin(build_report),
                  str(index_path): C.file_pin(index_path)})
    return {
        "native": native, "files": files, "bound_inputs": bound, "build_artifacts": artifacts,
        "build_report": C.file_pin(build_report), "source_index": C.file_pin(index_path),
        "limits": record["limits"], "compiler_and_linker_processes": record["processes"],
        "build_source_inputs": observed_source_inputs, "toolchain_input_pins": observed_tools,
        "complete_cold_build_bound": True,
        "machine_graph_reaudit_performed": False,
    }


def suite(directory, spec, plan, role_files, native, frozen, page):
    is_page = spec["name"] == "page12"
    report_path = directory / ("REPORT.json" if is_page else "report.json")
    report = C.read(report_path)
    C.need(report["schema"] == spec["schema"] and report["native"] == native,
           "suite schema and explicit native identity")
    C.need(report["total"] == spec["cases"] and len(report["cases"]) == spec["cases"],
           "complete frozen case population")
    C.need(report["runner"] == frozen["files"][spec["runner"]], "unchanged standalone runner")
    C.need((directory / "plan.json").read_bytes() == C.json_bytes(plan), "complete frozen plan bytes")
    expected_sources = role_files if is_page else {Path(name).name: p for name, p in role_files.items()}
    C.need(report["client_files" if is_page else "sources"] == expected_sources,
           "suite used exactly the selected complete client")
    C.need(report["inputs_unchanged" if is_page else "all_inputs_unchanged"] is True,
           "suite source/client/native custody")
    if spec["name"] == "requires160":
        C.need(report["trace_checker"] == frozen["files"]["tests/python_sgd_lifecycle_r52_v1/run.py"],
               "unchanged frozen trace-check dependency")
    if spec["name"] == "truth26":
        C.need(report["helper"] == frozen["files"]["tests/python_adam_gradient_lifecycle_r53_v1/run.py"],
               "unchanged frozen Adam helper")
    expected_cases = plan["cases"] if is_page else plan
    C.need([row["case"] for row in report["cases"]] == expected_cases, "exact case contents and ordering")
    traces, failures = [], []
    frame_count, replay_count = 0, 0
    for row in report["cases"]:
        name = row["case"] if is_page else row["case"]["name"]
        if row["status"] != "PASS":
            failures.append({"case": name, "failure": row})
        case_path = directory / name / "REPORT.json" if is_page else directory / (name + ".json")
        C.need(C.read(case_path) == row, "complete individual case report agrees with aggregate")
        modes = ("capture", "replay") if is_page else (None,)
        case_streams = []
        for mode in modes:
            trace_path = directory / name if mode is None else directory / name / mode
            try:
                trace = C.trace_record(page, trace_path, native)
                trace.update(case=name, mode=mode or "capture")
                traces.append(trace)
                case_streams.append(trace)
                if mode == "replay":
                    replay_count += trace["completed_frames"]
                else:
                    frame_count += trace["completed_frames"]
                C.need(trace["completed_frames"] == row.get("frame_count" if is_page else "frames"),
                       "case frame count agrees with complete native trace")
            except Exception as error:
                failures.append({"case": name, "mode": mode, "trace_error": repr(error)})
        if is_page and len(case_streams) == 2:
            C.need(case_streams[0]["requests"] == case_streams[1]["requests"] == row["request"]
                   and case_streams[0]["responses"] == case_streams[1]["responses"] == row["response"]
                   and row["all_original_request_response_frames_equal"] is True,
                   "all original page-cursor capture/replay bytes")
            for filename in ("requests.frames.bin", "responses.frames.bin"):
                C.need((directory / name / "capture" / filename).read_bytes()
                       == (directory / name / "replay" / filename).read_bytes(), "full replay byte equality")
    if is_page:
        C.need(report["adapter"] == C.file_pin(C.HERE / "page_cursor.py")
               and report["frozen_module_globals_changed"] is False, "explicit unchanged-function adapter")
    else:
        C.need(frame_count == report["frames"], "all native frames counted")
    C.need(report["passed"] == sum(row["status"] == "PASS" for row in report["cases"]),
           "truthful aggregate pass count")
    passed = report["status"] == "PASS" and report["passed"] == spec["cases"] and not failures
    return {"status": "PASS" if passed else "FAIL", "passed": report["passed"],
            "total": spec["cases"], "cases_reported": len(report["cases"]),
            "report": C.file_pin(report_path), "plan": spec["plan"],
            "capture_frames": frame_count, "replay_frames": replay_count,
            "native_processes": traces, "failures": failures}


def baseline_comparison(baseline, expected_report_sha256, candidate, page, frozen, plan):
    """Optional historical comparison; changed clients are explicitly identified."""
    C.need(C.file_pin(baseline / "REPORT.json")["sha256"] == expected_report_sha256,
           "explicit historical baseline report pin")
    left, right = C.read(baseline / "REPORT.json"), C.read(candidate / "REPORT.json")
    C.need(left["status"] == "PASS" and left["passed"] == left["total"] == 12
           and left["inputs_unchanged"] is True, "complete successful historical baseline")
    C.need(left["native"]["sha256"] == "3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72",
           "original combined47 baseline image")
    C.need(left["runner"] == frozen["files"][C.PAGE_RUNNER]
           == C.file_pin(baseline / "CONTROLLER.py"), "frozen original baseline controller")
    C.need((baseline / "plan.json").read_bytes() == C.json_bytes(plan)
           and [r["case"] for r in left["cases"]] == plan["cases"], "complete historical case plan")
    checks = []
    for before, after in zip(left["cases"], right["cases"]):
        name = before["case"]
        C.need(before["status"] == "PASS" and before["all_original_request_response_frames_equal"] is True,
               "original baseline capture/replay passed")
        equal = {}
        for mode in ("capture", "replay"):
            trace = C.trace_record(page, baseline / name / mode, left["native"])
            C.need(trace["completed_frames"] == before["frame_count"]
                   and trace["requests"] == before["request"] and trace["responses"] == before["response"],
                   "all original baseline frame bytes remain bound")
            for filename in ("requests.frames.bin", "responses.frames.bin"):
                equal[mode + "/" + filename] = ((baseline / name / mode / filename).read_bytes()
                                               == (candidate / name / mode / filename).read_bytes())
        C.need(C.file_pin(baseline / name / "observations.json") == before["observations"],
               "original baseline observations remain bound")
        equal["observations.json"] = ((baseline / name / "observations.json").read_bytes()
                                       == (candidate / name / "observations.json").read_bytes())
        checks.append({"case": name, "equal": equal, "all_bytes_equal": all(equal.values())})
    equal = all(row["all_bytes_equal"] for row in checks)
    return {"status": "PASS_BYTE_EQUIVALENCE" if equal else "DIFFERENT",
            "all_bytes_equal": equal, "cases": checks,
            "baseline_report": C.file_pin(baseline / "REPORT.json"),
            "candidate_report": C.file_pin(candidate / "REPORT.json"),
            "baseline_native": left["native"], "candidate_native": right["native"],
            "client_sources_identical": left["client_files"] == right["client_files"],
            "same_client_control": left["client_files"] == right["client_files"],
            "baseline_client_files": left["client_files"], "candidate_client_files": right["client_files"],
            "scope": dict(C.SCOPE)}
