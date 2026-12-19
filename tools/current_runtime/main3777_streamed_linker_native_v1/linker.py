"""Bind a previously completed finite linker gate, then validate fresh same-workspace cold tools."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "36b115e9280dae3063e2e8a3bc5186df141547eca3ee7984877958b26a3de659":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3777_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save


import re

GATE_HEAD = "6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"
GATE_RUN = 50455917374
GATE_WORKFLOW = 460078825


def gate(inputs, base, upstream, contract):
    folder = common.relative(common.ROOT, contract["streamed_gate_namespace"])
    path = folder / "run.py"
    key = path.relative_to(common.ROOT).as_posix()
    module = inputs.module(path, "main3777_complete_original_streamed_gate",
                           contract["repository_inputs"][key])
    need(Path(module.C.HERE).resolve() == folder
         and Path(module.F.__file__).resolve() == folder / "cases.py"
         and module.C.ROOT == common.ROOT,
         "exact original complete streamed-gate imports")
    cfg = module.C.config()
    need(cfg["candidate_source"] == contract["streamed_linker_source"]
         and cfg["compiler"] == contract["compiler"]
         and cfg["limits"] == contract["limits"]
         and cfg["old_f5_global_capacity_inclusive"] == 32768
         and cfg["new_profile"]["per_object_nonzero_relocations_maximum_inclusive"] == 32768
         and cfg["new_profile"]["global_bitmap_retained_across_objects"] is True
         and cfg["new_profile"]["two_pass_full_count_equality_required"] is True,
         "whole published streamed source and unchanged compiler, bitmap and capacity contracts")
    for name, pin in cfg["current_inputs"].items():
        need(contract["repository_inputs"].get(name) == pin,
             "all complete original streamed-gate source dependencies")
    module.C.verify(base, upstream)
    return module, cfg


def historical(inputs, contract, module, cfg):
    q = contract.get("qualified_streamed_linker")
    need(contract.get("native_execution_enabled") is True and isinstance(q, dict),
         "HOLD: no native execution before an actual completed streamed-linker qualification is fixed")
    need(q["schema"] == "heptatorch.main3777.fixed-actual-streamed-linker-qualification.v1"
         and q["run_id"] == GATE_RUN and q["workflow_id"] == GATE_WORKFLOW
         and q["head_sha"] == GATE_HEAD and q["attempt"] == 1
         and isinstance(q["job_id"], int) and q["job_id"] > 0,
         "one exact completed official producer run, job, head and attempt")
    native = q["native"]
    need(set(native) == {"bytes", "sha256"} and isinstance(native["bytes"], int)
         and 0 < native["bytes"] <= 16 << 20
         and isinstance(native["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", native["sha256"])
         and native == contract["linker"] and native != cfg["old_linker"],
         "actual qualified candidate identity; no anticipated executable hash")
    required = {"run", "jobs", "artifacts", "source", "comparison", "behavior",
                "whole_log", "complete_transport_receipt"}
    need(set(q["evidence"]) == required, "complete original official, source, native and transport evidence")
    rows, evidence = {}, {}
    for name, row in q["evidence"].items():
        pin = {"bytes": row["bytes"], "sha256": row["sha256"]}
        need(contract["repository_inputs"].get(row["path"]) == pin,
             "qualified historical evidence is a full fixed repository input")
        raw = inputs.read(common.relative(common.ROOT, row["path"]), pin)
        evidence[name] = pin
        if name not in ("whole_log", "complete_transport_receipt"):
            rows[name] = decode(raw)
    run, jobs = rows["run"], rows["jobs"]
    need(run["id"] == GATE_RUN and run["workflow_id"] == GATE_WORKFLOW
         and run["head_sha"] == GATE_HEAD and run["run_attempt"] == q["attempt"]
         and run["status"] == "completed" and run["conclusion"] == "success"
         and run["repository"]["full_name"] == "TrillionniumFoundation/HeptaTorch",
         "actual successful official gate run; no source-only promotion")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "complete one-job producer metadata")
    job = jobs["jobs"][0]
    need(job["id"] == q["job_id"] and job["run_id"] == GATE_RUN
         and job["head_sha"] == GATE_HEAD and job["status"] == "completed"
         and job["conclusion"] == "success",
         "entire completed original job")
    upload_name = "Upload complete streamed-linker native evidence"
    retry_name = "Retry only this failed evidence upload once"
    upload = [step for step in job["steps"] if step["name"] == upload_name]
    retry = [step for step in job["steps"] if step["name"] == retry_name]
    need(len(upload) == len(retry) == 1
         and (upload[0]["conclusion"], retry[0]["conclusion"]) in
             (("success", "skipped"), ("failure", "success")),
         "only the exact original optional upload retry may be skipped or replace one failed upload")
    need(all(step["status"] == "completed"
             and (step["name"] in (upload_name, retry_name) or step["conclusion"] == "success")
             for step in job["steps"]),
         "every required original source/build/behavior/archive/finalization step succeeded")
    artifacts = rows["artifacts"]
    need(artifacts["total_count"] == len(artifacts["artifacts"]) > 0,
         "complete original official artifact population")
    for artifact in artifacts["artifacts"]:
        need(artifact["workflow_run"]["id"] == GATE_RUN
             and artifact["workflow_run"]["head_sha"] == GATE_HEAD
             and artifact["size_in_bytes"] > 0
             and re.fullmatch(r"sha256:[0-9a-f]{64}", artifact["digest"]),
             "all reported artifact identities bound to the original run")
    source = rows["source"]
    need(source["status"] == "PASS_COMPLETE_FIXED_SOURCE_ADMISSION"
         and source["whole_candidate"] == cfg["candidate_source"]
         and source["native_executed"] is False and source["Torch_executed"] is False,
         "complete original source admission remains source-only")
    env = source["producer_environment"]
    need(env["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and env["GITHUB_SHA"] == GATE_HEAD
         and str(env["GITHUB_RUN_ID"]) == str(GATE_RUN)
         and str(env["GITHUB_RUN_ATTEMPT"]) == str(q["attempt"])
         and env["GITHUB_JOB"] == q["job_key"],
         "actual source producer and official run tuple")
    composition = source["complete_candidate_composition"]
    need(composition["candidate"] == cfg["candidate_source"]
         and composition["changed_functions"] == ["f0", "f4"],
         "actual compiled source binds the exact two-function streamed implementation")
    fixture_path = module.C.HERE / "fixtures.json"
    fixture = decode(inputs.read(fixture_path, cfg["current_inputs"][
        fixture_path.relative_to(common.ROOT).as_posix()]))
    need(source["complete_fixture_binding"] == fixture,
         "all original finite specifications and eighteen fixed compiler sources")
    comparison = rows["comparison"]
    need(comparison["status"] == "PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS"
         and comparison["candidate_native"] == native
         and comparison["candidate_native_children"] == 8
         and comparison["original_control_native_children"] == 4
         and comparison["independently_cold_compiled_candidate_builds"] == 2
         and comparison["original_source_and_native_budgets_unchanged"] is True
         and comparison["Torch_executed"] is False
         and set(comparison["complete_builds"]) == {"old", "cold-a", "cold-b"},
         "complete original old control and two new cold tools")
    for label, item in comparison["complete_builds"].items():
        need(item["native"] == (cfg["old_linker"] if label == "old" else native)
             and len(item["complete_four_children"]) == 4,
             "all complete historical tool builds and actual identities")
        for child in item["complete_four_children"]:
            receipt = child["complete_original_receipt"]
            need(receipt["started"] and receipt["exit_code"] == 0
                 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                 and not receipt["timed_out"] and child["stderr"] == identity(b""),
                 "historical four-child native build EOF and acceptance")
    need(comparison["complete_equal_files"]
         and all(row["complete_bytes_equal"] is True
                 and len(row["separate_inodes"]) == 2
                 and row["separate_inodes"][0] != row["separate_inodes"][1]
                 for row in comparison["complete_equal_files"]),
         "whole historical cold-byte equivalence and original distinct physical files")
    behavior = rows["behavior"]
    need(behavior["status"] == "PASS_FINITE_COMPILER_AUTHORED_OBJECT_STREAMED_NATIVE_GATE"
         and behavior["native_executed"] is True and behavior["Torch_executed"] is False
         and behavior["old_inclusive_global32768_observed"] is True
         and behavior["new_cross_object32769_observed"] is True
         and behavior["per_object32768_native_extreme_executed"] is False
         and behavior["per_object_extreme_unreachable_with_original_compiler_limits"] is True
         and behavior["hand_authored_ELF_objects"] is False
         and behavior["all_fixed_inputs_unchanged"] is True
         and (behavior["actual_compiler_children"], behavior["actual_linker_children"],
              behavior["actual_generated_application_children"], behavior["actual_response_frames"],
              behavior["actual_recorded_child_processes"]) == (18, 24, 11, 22, 53),
         "actual finite native behavior gate with honest reachable boundary scope")
    sources, specs = module.F.sources(), module.F.specifications()
    need(set(behavior["objects"]) == set(sources)
         and len(behavior["cases"]) == len(specs) == 8
         and set(q["object_reports"]) == set(sources),
         "complete original eighteen object reports and eight native cases")
    for name, raw_source in sources.items():
        fact = behavior["objects"][name]
        row = q["object_reports"][name]
        pin = {"bytes": row["bytes"], "sha256": row["sha256"]}
        need(pin == fact["complete_report"] and contract["repository_inputs"].get(row["path"]) == pin,
             "entire original compiler object proof is fixed")
        obj = decode(inputs.read(common.relative(common.ROOT, row["path"]), pin))
        need(fact["source"] == obj["source"] == identity(raw_source)
             and fact["object"] == obj["object"]
             and obj["source_metrics"] == module.F.source_metrics(raw_source)
             and fact["relocation_count"] == obj["relocation_count"]
             == len(obj["complete_external_relocations"])
             == obj["source_metrics"]["external_call_sites"]
             and obj["object_bytes_authored_or_modified_by_host"] is False,
             "all complete compiler-authored relocation and original stack-inspection reports")
        need(isinstance(obj["complete_original_stack_and_call_inspection"], dict),
             "complete original source/machine stack oracle retained")
    ordered = []
    for name in sources:
        ordered.append(("compile-" + name, contract["compiler"], 0,
                        behavior["objects"][name]["object"], identity(sources[name])))
    for case, spec in zip(behavior["cases"], specs):
        need(case["specification"] == spec
             and case["actual_objects"] == len(spec["objects"])
             and case["actual_relocations"] ==
                 sum(behavior["objects"][name]["relocation_count"] for name in spec["objects"])
             and set(case["linkers"]) == {"old", "cold-a", "cold-b"},
             "exact original case order, complete inputs and actual relocation census")
        if "relocation_count" in spec:
            need(case["actual_relocations"] == spec["relocation_count"],
                 "actual 32767/32768/32769 counts from original compiler outputs")
        for label in ("old", "cold-a", "cold-b"):
            wanted = spec["old_accept"] if label == "old" else spec["candidate_accept"]
            item = case["linkers"][label]
            tool = cfg["old_linker"] if label == "old" else native
            need(item["accepted"] == wanted and item["receipt"]["tool"] == tool,
                 "whole actual linker selection and original expected result")
            ordered.append((spec["name"] + "-" + label, tool, 0 if wanted else 2,
                            item["actual_output"], case["request"]))
            if wanted:
                need(item["public_response_frames"] == 2,
                     "all actually executed generated applications preserve both public frames")
                ordered.append((spec["name"] + "-" + label + "-execute", item["actual_output"], 0,
                                identity(module.F.expected(spec["executed_additions"])), identity(module.F.wire())))
        if spec["candidate_accept"]:
            need(case["linkers"]["cold-a"]["actual_output"] == case["linkers"]["cold-b"]["actual_output"]
                 and case["comparisons"]["candidate_cold_ELFs_whole_equal"] is True
                 and case["comparisons"]["two_phase_equal_count_gate_required_by_bound_source"] is True
                 and case["comparisons"]["internal_workspace_counters_directly_observed"] is False,
                 "complete observed candidate ELF equality without invented internal counter observations")
            if spec["old_accept"]:
                need(case["linkers"]["old"]["actual_output"] == case["linkers"]["cold-a"]["actual_output"]
                     and case["comparisons"]["old_and_new_ELFs_whole_equal"] is True,
                     "complete ELF equality with the unchanged original linker where it accepts")
    need(len(ordered) == len(behavior["processes"]) == 53,
         "complete actual process population; no missing or extra native invocation")
    for ordinal, (row, wanted) in enumerate(zip(behavior["processes"], ordered), 1):
        label, tool, exit_code, stdout, stdin = wanted
        need(row["ordinal"] == ordinal and row["label"] == label
             and row["tool"] == tool and row["stdin"] == stdin and row["stdout"] == stdout
             and row["stderr"] == identity(b"") and row["exit_code"] == exit_code
             and row["started"] and row["stdin_EOF_sent"] and row["stdout_EOF"] and row["stderr_EOF"]
             and not row["timed_out"] and not row["output_truncated"] and not row.get("error")
             and row["timeout_seconds"] == 120 and row["environment"] == {"PATH": ""}
             and row["complete_tool_bytes_unchanged"] is True
             and row["tool_physical_unchanged"] is True
             and row["tool_physical_before"] == row["tool_physical_after"],
             "every complete original process, tool, request, response, status, EOF and preserved budget")
    return dict(schema="heptatorch.main3777.bound-historical-streamed-linker.v1",
                native=native, run_id=GATE_RUN, job_id=q["job_id"], attempt=q["attempt"],
                head_sha=GATE_HEAD, complete_fixed_evidence=evidence,
                complete_object_reports={name: behavior["objects"][name]["complete_report"] for name in sources},
                historical_native_processes_received=65, historical_application_frames_received=22,
                historical_binary_downloaded_here=False, original_physical_records_rewritten=False,
                current_native_executed=False, current_application_executed=False,
                main3777_native_qualification="PENDING_SEPARATE_CURRENT_DOUBLE_COLD_BUILD")


def admit(output, root, base, upstream, contract):
    inputs = common.bind_inputs(base, contract)
    module, cfg = gate(inputs, base, upstream, contract)
    qualification = historical(inputs, contract, module, cfg)
    stream_root = root / "streamed-linker"
    module.source(base, upstream, stream_root)
    source_raw = read(stream_root / "source/result.json")[0]
    source = decode(source_raw)
    need(source["status"] == "PASS_COMPLETE_FIXED_SOURCE_ADMISSION"
         and source["whole_candidate"] == cfg["candidate_source"],
         "fresh same-workspace complete source admission for both new linker builds")
    report = dict(schema="heptatorch.main3777.streamed-linker-current-source.v1",
                  status="PASS_QUALIFIED_STREAMED_LINKER_CURRENT_SOURCE",
                  historical_qualification=qualification, fresh_source=identity(source_raw),
                  complete_fixed_inputs=inputs.finish(), all_fixed_inputs_unchanged=True,
                  native_executed=False, application_executed=False, Torch_executed=False)
    save(output / "result.json", report)
    return report


def bind(output, root, base, upstream, contract):
    inputs = common.bind_inputs(base, contract)
    module, cfg = gate(inputs, base, upstream, contract)
    qualification = historical(inputs, contract, module, cfg)
    stream_root = root / "streamed-linker"
    source_raw, source_physical = read(stream_root / "source/result.json")
    source = decode(source_raw)
    before = module.C.verify(base, upstream)
    need(source["status"] == "PASS_COMPLETE_FIXED_SOURCE_ADMISSION"
         and source["complete_fixed_inputs"] == before,
         "both fresh linker builds use the original admitted producer workspace")
    reports = {label: module.build_receipt(stream_root, label, cfg) for label in ("cold-a", "cold-b")}
    names = ["bootstrap-authoring.txt", "bootstrap.hepta", "bootstrap-prefix.bin",
             "bootstrap-startup-authoring.txt", "linker.hepta", "derived-build.py",
             "stream-build-derivation.json", "source-admission.json",
             "generator-session-linker-object-stream"]
    for name in module.BUILD_NAMES:
        names.extend(name + "/" + leaf for leaf in ("input.bin", "stdout.bin", "stderr.bin"))
        names.append(name + "/" + ("object.o" if name.startswith("compile") else "tool"))
    snapshots = [sorted(path.name for path in (stream_root / label / "input-snapshots").iterdir())
                 for label in ("cold-a", "cold-b")]
    need(snapshots[0] == snapshots[1], "complete fresh cold snapshot populations")
    names.extend("input-snapshots/" + name for name in snapshots[0])
    equal = []
    for name in names:
        left, lp = module.C.read(stream_root / "cold-a" / name)
        right, rp = module.C.read(stream_root / "cold-b" / name)
        need(left == right and (lp["st_dev"], lp["st_ino"]) != (rp["st_dev"], rp["st_ino"]),
             "all fresh whole tool products, requests, streams and inputs equal with distinct files")
        equal.append(dict(path=name, identity=identity(left), complete_bytes_equal=True,
                          distinct_devices_and_inodes=True))
    need(reports["cold-a"]["native"] == reports["cold-b"]["native"] == qualification["native"],
         "both freshly compiled tools exactly match the actually qualified historical identity")
    need(read(stream_root / "source/result.json") == (source_raw, source_physical)
         and module.C.verify(base, upstream) == before,
         "entire fresh tool source and physical inputs remain unchanged")
    report = dict(schema="heptatorch.main3777.qualified-streamed-linker-fresh-colds.v1",
                  status="PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY",
                  native=qualification["native"], candidate_source=cfg["candidate_source"],
                  historical_qualification=qualification, complete_builds=reports,
                  complete_equal_files=equal, fresh_candidate_native_children=8,
                  independent_candidate_cold_builds=2, current_original_control_builds=0,
                  current_finite_behavior_executions=0, original_finite_behavior_evidence_reused=True,
                  complete_fixed_inputs=inputs.finish(), all_fixed_inputs_unchanged=True,
                  application_executed=False, Torch_executed=False,
                  main3777_native_qualification="PENDING_SEPARATE_CURRENT_DOUBLE_COLD_BUILD")
    save(output / "result.json", report)
    return report


def rebind(root, base, upstream, contract):
    original_raw, original_physical = read(root / "linker-bind/result.json")
    original = decode(original_raw)
    need(original["status"] == "PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY",
         "complete successful fresh linker pair already admitted")
    inputs = common.bind_inputs(base, contract)
    module, cfg = gate(inputs, base, upstream, contract)
    need(original["historical_qualification"] == historical(inputs, contract, module, cfg),
         "same complete fixed historical qualification")
    before = module.C.verify(base, upstream)
    need(before == decode(read(root / "streamed-linker/source/result.json")[0])["complete_fixed_inputs"],
         "fresh original input physical records remain bound in this producer workspace")
    for label in ("cold-a", "cold-b"):
        need(module.build_receipt(root / "streamed-linker", label, cfg) == original["complete_builds"][label],
             "every fresh original receipt, stream, source and executable rechecked")
    for row in original["complete_equal_files"]:
        for label in ("cold-a", "cold-b"):
            need(identity(module.C.read(root / "streamed-linker" / label / row["path"])[0]) == row["identity"],
                 "all complete fresh cold comparison inputs remain unchanged")
    need(module.C.verify(base, upstream) == before
         and read(root / "linker-bind/result.json") == (original_raw, original_physical),
         "whole fresh-pair binding and current input stability")
    inputs.finish()
    return original
