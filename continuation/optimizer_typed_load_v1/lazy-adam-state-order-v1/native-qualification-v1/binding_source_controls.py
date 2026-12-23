"""Actual source/file binding controls; no Runtime, Tensor, HIA or native execution."""
import copy
import hashlib
import re
from pathlib import Path
import sys
import traceback

FIXED = {
    "parent_numeric_input": {
        "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-progress-v1/complete-inputs.json",
        "blob_sha": "2c3e734422ffee8a303dd4ced84f2ec2a1296a12",
        "bytes": 55715,
        "sha256": "2494ace3045eb7a737f3626f1db959da81d7b1a7fd39b6e78ae0e07226b23e8d"
    },
    "parent_binding_program": {
        "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/candidate_binding.py",
        "blob_sha": "c99c33dd0129a6fe0349ba2e85d120e55eccdd9b",
        "bytes": 20834,
        "sha256": "01e901c49c74ae883481cbcc73f192a648ee26393611fbb5ea8bf1ee0fdff93e"
    },
    "parent_binding_component": {
        "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/complete-isolated-binding-component.json",
        "blob_sha": "084bf10f96d2d09e519ef4c26efb71ea42bbad02",
        "bytes": 483468,
        "sha256": "30920fde5bcb563c28d7efeee4c3a8a2fb9474c33c02eec0b48cdd910025f776"
    },
    "lazy_source_input": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/source-input.json",
        "blob_sha": "30e66ec39b6c14ca9ef2a42545c3e4fb912051ec",
        "bytes": 19641,
        "sha256": "182b1bbf0aa8c0205f13bc1a720921d314f79e7a525005643b941a222dac9547"
    },
    "lazy_source_program": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/check_source.py",
        "blob_sha": "f0ff62e4c8495057cf3c2234c24ffbdef1d71a38",
        "bytes": 43105,
        "sha256": "557fa0ab21498196e727af6d0f731991523177a90f4bd432398baee061665b44"
    },
    "lazy_actual_report": {
        "path": "continuation/actual_collector_terminal_recovery_v1/optimizer-adam-lazy-state-source/c40d1e04bb036a57533f7d1529136d26054f80e1/decoded/source-report.json",
        "blob_sha": "724cf4c2de8dac6726a96941e91b76b009dc14d7",
        "bytes": 103813,
        "sha256": "b5383c689e37d925c9e35e912452af2b9abf1810da1ad7f43fa54cc39d97a541"
    }
}
SCHEMA = "heptatorch.optimizer.lazy-adam-state.actual-binding-source.v1"
STATUS = "PASS_ACTUAL_LAZY_ADAM_BINDING_SOURCE_ONLY"
POSITIVE_NAMES = (
    "whole-original-and-current-binding-forward-inverse",
    "complete-Runtime-methods-and-five-installed-members",
    "exact-executed-parent-phase-context-and-current-driver-inverse",
)
NEGATIVE_NAMES = (
    "wrong-executed-parent-input",
    "wrong-original-stager",
    "wrong-original-binding-component",
    "wrong-original-loading-source",
    "wrong-preserved-loading-candidate",
    "wrong-preserved-loading-proof",
    "wrong-canonical-source-spec",
    "wrong-canonical-Runtime",
    "wrong-original-owned-source",
    "wrong-corrected-owned-source",
    "wrong-owned-three-edit-proof",
    "old-binding-component-cannot-admit-corrected-owned",
    "old-source-spec-cannot-admit-corrected-owned",
    "old-Runtime-checksum-cannot-admit-corrected-owned",
)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def wanted(pin):
    return {key:pin[key] for key in ("bytes", "sha256", "blob_sha")}

def read(context, pin):
    raw = context["env"]["inputs"].read(context["root"]/pin["path"], pin)
    context["C"].need(identity(raw) == wanted(pin), "whole fixed lazy-state binding source")
    return raw

def definitions(raw):
    starts = list(re.finditer(rb"^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b", raw, re.M))
    result = {}
    for index, item in enumerate(starts):
        name = item.group(1).decode("ascii")
        if name in result:
            raise ValueError("duplicate complete definition region")
        end = starts[index+1].start() if index+1 < len(starts) else len(raw)
        result[name] = raw[item.start():end]
    return result

def replay(context, before, after, edits):
    need = context["C"].need
    value = before
    for edit in edits:
        a, b = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_before_bytes"]
        need(type(offset) is int and offset >= 0
            and edit["offset_in_current_after_bytes"] == offset
            and a and b and value.count(a) == 1
            and value[offset:offset+len(a)] == a, "one whole ordered binding literal")
        value = value[:offset]+b+value[offset+len(a):]
    need(value == after, "entire current binding forward endpoint")
    for edit in reversed(edits):
        a, b = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_after_bytes"]
        need(value.count(b) == 1 and value[offset:offset+len(b)] == b,
             "one whole ordered binding inverse literal")
        value = value[:offset]+a+value[offset+len(b):]
    need(value == before, "entire original binding source recovered")

def parent_phase_context(context):
    C, I = context["C"], context["I"]
    for name, pin in FIXED.items():
        C.need(I["lazy_adam_binding"][name] == pin, "fixed lazy-state boundary role " + name)
    parent = C.decode(read(context, FIXED["parent_numeric_input"]))
    registry = {pin["path"]:pin for pin in I["files"]}
    C.need(all(registry.get(pin["path"]) == pin for pin in parent["files"]),
           "all complete executed-parent physical sources remain declared")
    unchanged = ("population", "population_count", "expected_case_names", "reference_processes",
                 "native_processes", "supervisor_timeout_seconds", "pinned_Torch_source_tag",
                 "pinned_Torch_source_files", "fixed_reference", "native_Owners_per_process",
                 "progress_contract", "progress_derivation", "progress_workflow_python")
    for name in unchanged:
        C.need(I[name] == parent[name], "entire original numeric or phase boundary " + name)
    for role, pin in parent["roles"].items():
        if role != "candidate_binding":
            C.need(I["roles"][role] == pin, "unchanged original executable role " + role)
    C.need(I["population_count"] == 30 and I["native_processes"] == 2
        and I["reference_processes"] == 1 and I["supervisor_timeout_seconds"] == 600
        and I["native_Owners_per_process"] == 4,
        "original30, three fresh workers and all eight native Owners")
    return dict(context, I=parent)

def driver_inverse(context):
    C, I = context["C"], context["I"]
    parent = parent_phase_context(context)["I"]
    proof = C.decode(read(context, I["lazy_adam_binding"]["driver_derivation"]))
    C.need(proof["schema"] == "heptatorch.optimizer.lazy-adam-state.native-driver-derivation.v1"
        and proof["before"] == parent["program"] and proof["after"] == I["program"],
        "exact current and executed-parent driver endpoints")
    before, after = read(context, proof["before"]), read(context, proof["after"])
    C.need(proof["complete_before"].encode() == before
        and proof["complete_after"].encode() == after
        and proof["complete_restored"].encode() == before,
        "complete original and current driver bodies")
    replay(context, before, after, proof["edits"])
    a, b = definitions(before), definitions(after)
    expected = [name for name in a if name not in {"source", "collect"}]
    C.need(set(a) == set(b) and len(expected) == 19
        and [row["name"] for row in proof["protected_complete_definitions"]] == expected,
        "every original driver definition except explicit SOURCE/collection admission")
    for row in proof["protected_complete_definitions"]:
        C.need(a[row["name"]] == b[row["name"]]
            and identity(a[row["name"]]) == wanted(row),
            "complete unchanged original driver definition " + row["name"])
    marker = b'        binding = context["original"]("candidate_binding")\n'
    C.need(a["collect"].count(marker) == b["collect"].count(marker) == 1
        and a["collect"][a["collect"].index(marker):] ==
            b["collect"][b["collect"].index(marker):],
        "whole original staging/three-child/90-comparison/Owner/retention tail unchanged")
    return dict(before=proof["before"], after=proof["after"], full_forward_inverse=True,
        literal_edits=len(proof["edits"]), protected_complete_definitions=expected,
        original_numeric_collection_tail_unchanged=True)

def lazy_source_contract(context, value):
    C, I = context["C"], context["I"]
    source_input = C.decode(read(context, FIXED["lazy_source_input"]))
    C.need(source_input["program"] == FIXED["lazy_source_program"]
        and source_input["roles"]["owned_candidate"] == I["owned_candidate"]
        and source_input["roles"]["owned_before"] == I["owned_before"]
        and source_input["roles"]["derivation"] == I["owned_component"],
        "original complete20 SOURCE targets this exact owned implementation")
    output = source_input["output_contract"]
    C.need(value["schema"] == output["schema"] and value["status"] == output["status"]
        and value["complete_control_count"] == len(value["checks"]) == 20
        and [row["name"] for row in value["checks"]] == source_input["expected_control_names"]
        and all(row["status"] == "PASS" for row in value["checks"])
        and all(value[key] is expected for key,expected in output["required_flags"].items())
        and value["complete_retention_errors"] == [],
        "all unchanged20 actual source controls with explicit non-native scope")
    C.need(value["complete_input"]["identity"] == wanted(FIXED["lazy_source_input"])
        and value["compiled"] == [pin for pin in source_input["files"] if pin["path"].endswith(".py")]
        and len(value["compiled"]) == source_input["compiled_python_count"] == 15
        and value["complete_fixed_inputs_after"] == value["complete_fixed_inputs_before"]
        and set(value["complete_fixed_inputs_after"]) == {pin["path"] for pin in source_input["files"]},
        "entire original20 SOURCE input, compile roster and custody")
    for pin in source_input["files"]:
        C.need(value["complete_fixed_inputs_after"][pin["path"]]["identity"] == wanted(pin),
               "whole original20 source physical record " + pin["path"])
    return dict(schema=value["schema"], status=value["status"], controls=20,
        compiled_python=15, input=FIXED["lazy_source_input"], program=FIXED["lazy_source_program"],
        source_only=True, numerical_qualification_transferred=False)

def binding_report_contract(context, value):
    C = context["C"]
    C.need(value["schema"] == SCHEMA and value["status"] == STATUS
        and value["source_only"] is True and value["actual_CPython"] is True
        and value["actual_native"] is False and value["actual_Torch"] is False
        and value["actual_HIA"] is False and value["actual_Runtime_constructed"] is False
        and value["actual_Tensor_operations"] is False
        and value["original30_cases_modified"] is False
        and value["original90_comparisons_modified"] is False
        and value["old_failure_reclassified"] is False
        and value["numerical_qualification_transferred"] is False
        and value["positive_controls"] == 3 and value["negative_controls"] == 14
        and value["total_controls"] == len(value["checks"]) == 17
        and [row["name"] for row in value["checks"]] == list(POSITIVE_NAMES)+list(NEGATIVE_NAMES)
        and all(row["status"] == "PASS" for row in value["checks"])
        and value["primary_present"] is False and value["complete_retention_errors"] == [],
        "complete actual current binding17 source/file controls")
    return value

def run(context, output):
    C, I, root = context["C"], context["I"], context["root"]
    output = Path(output).absolute()
    C.need(output.resolve(strict=True) == output and output.is_dir()
        and not list(output.iterdir()), "fresh actual binding SOURCE output")
    report = dict(schema=SCHEMA, status="ENTERED", source_only=True, actual_CPython=True,
        actual_native=False, actual_Torch=False, actual_HIA=False,
        actual_Runtime_constructed=False, actual_Tensor_operations=False,
        original30_cases_modified=False, original90_comparisons_modified=False,
        old_failure_reclassified=False, numerical_qualification_transferred=False,
        checks=[], complete_retention_errors=[], primary_present=False)
    primary = None
    try:
        binder = context["original"]("candidate_binding")
        B, old_loader, loader, bindings = binder.verify_binding(context)
        report["checks"].append(dict(name=POSITIVE_NAMES[0], status="PASS",
            complete_parent_stager=FIXED["parent_binding_program"],
            current_binding_component=I["binding_component"], owned=I["owned_candidate"],
            exact_owned_literals=3, exact_identity_literals=2))
        parent = parent_phase_context(context)["I"]
        old_runtime = read(context, parent["runtime_binding"])
        new_runtime = read(context, I["runtime_binding"])
        old_defs, new_defs = definitions(old_runtime), definitions(new_runtime)
        C.need(old_defs == new_defs and len(old_defs) == 19
            and len(B["exact_changed_installed_paths"]) == 5
            and B["exact_changed_installed_paths"][-1] == "heptatorch/_optimizer/owned.py",
            "actual whole Runtime definitions and explicit fifth staged file")
        report["checks"].append(dict(name=POSITIVE_NAMES[1], status="PASS",
            complete_unchanged_Runtime_definition_regions=list(old_defs),
            installed_changed_paths=B["exact_changed_installed_paths"],
            total_original_installed_files=26, core_functions=4005, native_definitions=4033))
        route = driver_inverse(context)
        report["checks"].append(dict(name=POSITIVE_NAMES[2], status="PASS",
            original_phase_input=FIXED["parent_numeric_input"], driver_route=route))
        negative_specs = [
            (("lazy_adam_binding","parent_numeric_input"), "exact complete executed optimizer30 parent binding", None),
            (("lazy_adam_binding","parent_binding_program"), "exact complete executed optimizer30 parent binding", None),
            (("lazy_adam_binding","parent_binding_component"), "exact complete executed optimizer30 parent binding", None),
            (("loading_before",), "whole original binding ancestor loading_before", None),
            (("loading_candidate",), "whole original binding ancestor loading_candidate", None),
            (("loading_component",), "whole original binding ancestor loading_component", None),
            (("source_spec_before",), "whole original binding ancestor source_spec_before", None),
            (("runtime_before",), "whole original binding ancestor runtime_before", None),
            (("owned_before",), "one explicitly fixed lazy-state implementation", None),
            (("owned_candidate",), "one explicitly fixed lazy-state implementation", None),
            (("owned_component",), "one explicitly fixed lazy-state implementation", None),
            (("binding_component",), "closed two-identity successor", parent["binding_component"]),
            (("source_spec_candidate",), "exact current identity successor endpoints", parent["source_spec_candidate"]),
            (("runtime_binding",), "exact current identity successor endpoints", parent["runtime_binding"]),
        ]
        for name, (path, expected, replacement) in zip(NEGATIVE_NAMES, negative_specs):
            changed = copy.deepcopy(I)
            target = changed
            for part in path[:-1]:
                target = target[part]
            if replacement is None:
                target[path[-1]]["sha256"] = "0"*64
            else:
                target[path[-1]] = copy.deepcopy(replacement)
            env = dict(context["env"], inputs=context["adapter"].Inputs())
            attempted = dict(context, I=changed, env=env)
            error = None
            try:
                binder.verify_binding(attempted)
            except ValueError as caught:
                error = caught
            C.need(error is not None and expected in str(error),
                   "actual original/current binder rejects " + name)
            checked = env["inputs"].recheck()
            report["checks"].append(dict(name=name, status="PASS", mutated_input_path=list(path),
                rejection_type=type(error).__name__, rejection_message=str(error),
                complete_physical_inputs_after=checked))
        historical = C.decode(read(context, FIXED["lazy_actual_report"]))
        report["complete_prior_SOURCE20_contract"] = lazy_source_contract(context, historical)
        report["complete_prior_SOURCE20_pin"] = FIXED["lazy_actual_report"]
        report.update(status=STATUS, positive_controls=3, negative_controls=14, total_controls=17)
        binding_report_contract(context, report)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_LAZY_ADAM_BINDING_SOURCE"
        report["primary_present"] = True
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
            traceback="".join(traceback.format_exception(error)))
    finally:
        try:
            report["complete_fixed_inputs_after"] = context["env"]["inputs"].recheck()
        except BaseException as error:
            report["complete_retention_errors"].append(dict(type=type(error).__name__,message=str(error)))
            if primary is None:
                primary = error
                report["status"] = "FAIL_LAZY_ADAM_BINDING_SOURCE"
                report["primary_present"] = True
            else:
                primary.add_note("binding SOURCE custody also failed: "+repr(error))
        try:
            C.write(output/"report.json", report)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("binding SOURCE report retention also failed: "+repr(error))
    if primary is not None:
        raise primary
    return report

def readback_source_gates(context, source):
    C, I, root, env = context["C"], context["I"], context["root"], context["env"]
    binding = source["complete_lazy_binding_source_controls"]
    raw, fact = C.whole(binding["fact"]["path"])
    value = C.decode(raw)
    C.need(fact == binding["fact"] and value == binding["value"],
           "entire same-job binding SOURCE report and original physical identity")
    binding_report_contract(context, value)
    env["inputs"].read(fact["path"], fact["identity"])
    row = source["complete_lazy_state_source_process"]
    C.need(source["lazy_binding_SOURCE_controls"] == 17 and source["lazy_state_SOURCE_controls"] == 20
        and row["status"] == "PASS_COMPLETE_ORIGINAL_LAZY_STATE_SOURCE20"
        and row["complete_process_retention_errors"] == [], "same-job binding17 and original20 gates")
    runner_raw, runner_fact = C.whole(row["complete_original_supervisor_fact"]["path"])
    runner = C.decode(runner_raw)
    C.need(runner_fact == row["complete_original_supervisor_fact"]
        and runner == row["complete_original_supervisor"], "entire original SOURCE20 runner")
    directory = Path(runner_fact["path"]).parent
    child_raw, child_fact = C.whole(row["complete_child_report"]["fact"]["path"])
    child = C.decode(child_raw)
    C.need(child_fact == row["complete_child_report"]["fact"] and child == row["complete_child_report"]["value"],
           "entire same-job original20 report before native staging")
    child_directory = Path(child_fact["path"]).parent
    argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
        str(root/FIXED["lazy_source_program"]["path"]),
        "--repository", str(root), "--input", str(root/FIXED["lazy_source_input"]["path"]),
        "--output", str(child_directory), "--self-sha256", FIXED["lazy_source_program"]["sha256"]]
    C.need(row["argv"] == runner["argv"] == argv and runner["timeout_seconds"] == 600
        and runner["started"] is True and runner["exit_code"] == 0
        and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
        and runner["forced_cleanup"] is False and not runner.get("timed_out")
        and not runner.get("execution_error") and not runner.get("error")
        and runner["cleanup_errors"] == [] and runner["running_descendants_after_cleanup"] == []
        and runner["terminated_process_groups"] == []
        and runner["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
        "same-job original600s SOURCE20 process fully stopped before native staging")
    for channel in ("stdout", "stderr"):
        saved = row["complete_streams"][channel]
        stream, current = C.whole(directory/("runner."+channel))
        C.need(current == saved and current["identity"] ==
            dict(bytes=runner[channel+"_bytes"],sha256=runner[channel+"_sha256"]),
            "entire SOURCE20 stopped stream and EOF identity")
        env["inputs"].read(current["path"], current["identity"])
    context["adapter"].check_process(env, directory, runner, argv, 600, root)
    env["inputs"].read(runner_fact["path"], runner_fact["identity"])
    env["inputs"].read(child_fact["path"], child_fact["identity"])
    contract = lazy_source_contract(context, child)
    return dict(binding_report=fact, lazy_state_report=child_fact, lazy_state_runner=runner_fact,
        original_SOURCE20=contract, binding_controls=17, same_job_source_only=True,
        candidate_owned=I["owned_candidate"], numerical_qualification_transferred=False)
