"""Run the additional float32 Owner cases with a separate original scalar API.

Original164/29 results and every original Runtime, EOF, journal and Owner guard
remain mandatory. The new hook never grants admission or replaces their counts.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import traceback

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
HOOK = json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native_regressions.py\",\"blob_sha\":\"be1344165fa9d8c3823dc85328c044b4aaa7d783\",\"bytes\":16795,\"sha256\":\"5572ba62b517350a1ea8cb18bebd074408fbff4e51384382f302ded5d12cdfcc\"}")
PLAN = json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-regression-cases.json\",\"blob_sha\":\"bcfa928592e38a6992a079262d1c58265d9a6187\",\"bytes\":11011,\"sha256\":\"ebcff5884b710a5ce35517e1ca11a1a1344fc3976952bb1abe880a422b29d88e\"}")
PASS_HOOK = "PASS_ADDITIONAL_LIVE_OWNER_REGRESSIONS_PENDING_ORIGINAL_RUNTIME_CLOSE"
PASS_CASE = "PASS_ACTUAL_OWNER_POINTER_LENGTH_LIVE_AND_COMPLETE_BYTES"
PASS_READBACK = "PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"


def need(ok, message):
    if not ok:
        raise AssertionError("separate float32 Owner regression binding: " + message)


def pin_identity(raw):
    need(type(raw) is bytes, "whole original byte input")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def strict_pin(value):
    need(type(value) is dict and set(value) == {"path", "blob_sha", "bytes", "sha256"}
         and type(value["path"]) is str and value["path"]
         and Path(value["path"]).as_posix() == value["path"]
         and not Path(value["path"]).is_absolute()
         and all(part not in ("", ".", "..") for part in value["path"].split("/"))
         and type(value["bytes"]) is int and value["bytes"] >= 0
         and type(value["blob_sha"]) is str and len(value["blob_sha"]) == 40
         and type(value["sha256"]) is str and len(value["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in value["blob_sha"] + value["sha256"]),
         "strict complete four-field source pin")
    return value


def source_binding(root, I, base, adapter, env):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root
         and Path(__file__).resolve(strict=True) == root / PREFIX / "float32_regression_binding.py",
         "exact current complete binding module")
    own = I["programs"]["float32_owner_binding"]
    hook = I["programs"]["float32_owner_regressions"]
    declaration = I["float32_owner_regressions"]
    need(type(declaration) is dict and set(declaration) == {
        "schema", "program", "plan", "cases_per_cold", "empty_Owner_checks_per_cold",
        "old_164_and29_replaced", "old_1320_comparisons180_controls74_empty_replaced"},
        "exact separate supplemental declaration fields")
    for pin in (own, hook, declaration["program"], declaration["plan"],
                I["programs"]["scalar_index_native_adapter"], I["owner_source"],
                I["owner_component"], I["complete_unit_inputs"]):
        strict_pin(pin)
    need(own["path"] == PREFIX + "float32_regression_binding.py" and hook == HOOK
         and declaration["schema"] == "heptatorch.float32-owner.separate-native-hook.v1"
         and declaration["program"] == HOOK and declaration["plan"] == PLAN
         and type(declaration["cases_per_cold"]) is int and declaration["cases_per_cold"] == 21
         and type(declaration["empty_Owner_checks_per_cold"]) is int
         and declaration["empty_Owner_checks_per_cold"] == 4
         and declaration["old_164_and29_replaced"] is False
         and declaration["old_1320_comparisons180_controls74_empty_replaced"] is False,
         "fixed separate supplemental declaration never changes the original populations")
    pins = {row["path"]: row for row in I["files"]}
    need(len(pins) == len(I["files"]), "unique current complete fixture rows")
    for pin in (own, HOOK, PLAN, I["programs"]["scalar_index_native_adapter"]):
        row = strict_pin(pins.get(pin["path"]))
        need(row == pin, "exact complete supplemental source declaration")
        raw = env["inputs"].read(root / pin["path"], pin)
        need(pin_identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "all three original complete supplemental source identities")
    module = adapter.module(env, root / HOOK["path"], "whole_float32_Owner_additional_regressions")
    need(module.FIXED["plan"] == PLAN
         and module.FIXED["owner"] == I["owner_source"]
         and module.FIXED["component"] == I["owner_component"]
         and module.FIXED["units"] == I["complete_unit_inputs"],
         "the additional native program names exactly the admitted current Owner and image")
    plan = base.decode(env["inputs"].read(root / PLAN["path"], PLAN))
    need(plan["candidate_owner"] == I["owner_source"]
         and plan["component"] == I["owner_component"]
         and plan["complete_unit_inputs"] == I["complete_unit_inputs"]
         and type(plan["case_count"]) is int and plan["case_count"] == len(plan["complete_cases"]) == 21
         and plan["metadata_cases"] == 16 and plan["index_refusals"] == 3
         and plan["positive_integer_index_cases"] == 2,
         "complete sixteen metadata, three refusal and two positive native cases")
    return module, plan


def run_additional(state, root, I, base, adapter, env, scalar_state, runtime, observer, output):
    need(type(state) is dict and not state and scalar_state["backend"] == "native"
         and scalar_state["suite_entered"] is True
         and scalar_state["returned"] is not None and scalar_state["after_close_returned"] is False,
         "the complete original29 suite precedes a fresh third API")
    binding = scalar_state["binding"]
    need(binding["base"] is base and binding["repository"] == Path(root).absolute()
         and scalar_state["api"].runtime is runtime and not runtime.closed,
         "the same actually admitted live Runtime and original physical helper")
    program, plan = source_binding(root, I, base, adapter, env)
    target = Path(output).absolute()
    need(target.resolve() == target and not target.exists() and not target.is_symlink(),
         "one fresh independent supplemental output directory")
    target.mkdir(parents=True, exist_ok=False)
    original = binding["modules"]["scalar_native_adapter"]
    need(Path(original.__file__).resolve(strict=True) == Path(root) / I["programs"]["scalar_index_native_adapter"]["path"],
         "complete current original scalar NativeAPI source")
    state.update(base=base, env=env, root=Path(root), target=target, program=program,
                 plan=plan, binding=binding, api=None, entered=False, returned=False,
                 after_close_returned=False, complete_hook=None, complete_readback=None)
    report = dict(schema="heptatorch.float32-owner.separate-native-binding-stage.v1",
        status="ENTERED", program=HOOK, plan=PLAN, actual_native=True, actual_Torch=False,
        same_admitted_Runtime=True, original_164_API_reused=False, original_29_API_reused=False,
        original_164_and29_replaced=False, original_counts_replaced=False,
        original_runtime_close_owned_by_caller=True, case_count=21, empty_Owner_count=4,
        complete_retention_errors=[], primary_present=False, numerical_qualification_granted=False,
        full_PyTorch_qualification=False)
    primary = None
    try:
        api = original.NativeAPI(base, target / "native-adapter", runtime, observer)
        state["api"] = api
        need(api is not scalar_state["api"] and type(api) is type(scalar_state["api"])
             and not api.checkpoints and not api.empty_checks and not api._cas_files
             and api._verified is False,
             "the exact original scalar adapter has fresh independent observation state")
        state["entered"] = True
        returned = program.run(api, root)
        state["returned"] = True
        state["returned_value"] = returned
        need(returned["status"] == PASS_HOOK and returned["primary_present"] is False
             and returned["complete_retention_errors"] == [] and len(returned["complete_cases"]) == 21,
             "all additional live cases passed, with original close still pending")
        report["status"] = "PASS_ADDITIONAL_21_PENDING_ORIGINAL_RUNTIME_CLOSE"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ADDITIONAL_NATIVE_REGRESSIONS"
        report["primary_present"] = True
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
                                          traceback="".join(traceback.format_exception(error)))
        raise
    finally:
        errors = []
        try:
            path = target / "native-adapter/float32-metadata-regressions/report.json"
            if path.is_file():
                saved, fact = base.whole(path)
                value = base.decode(saved)
                need(base.encode(value) == saved, "complete canonical original regression report")
                if state["returned"]:
                    expected = base.encode(state["returned_value"])
                    value = binding["modules"]["serialized_return"].verify_serialized_return(
                        base, expected, saved, fact, fact, state["returned_value"])
                state["complete_hook"] = dict(fact=fact, value=value)
                report["complete_original_regression_report"] = fact
        except BaseException as error:
            errors.append(error)
            report["complete_retention_errors"].append(dict(stage="whole-original-regression-report",
                type=type(error).__name__, message=str(error), traceback="".join(traceback.format_exception(error))))
            if primary is not None:
                primary.add_note("complete additional regression report: " + repr(error))
        if errors and primary is None:
            report["status"] = "FAIL_ADDITIONAL_COMPLETE_RETENTION"
        try:
            state["complete_stage"] = dict(fact=base.write(target / "binding-stage-report.json", report), value=report)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete additional binding stage retention failed: " + repr(error))
        if errors and primary is None:
            raise errors[0]


def after_close(state):
    need(type(state) is dict and state["api"] is not None
         and not state["after_close_returned"], "one original third API readback after caller close")
    readback = state["api"].verify_after_close()
    need(readback["status"] == PASS_READBACK
         and readback["actual_original_runtime_terminal_checked"] is True
         and readback["original_Runtime_overridden"] is False
         and readback["original_Session_overridden"] is False
         and readback["Tensor_methods_simulated"] is False
         and len(readback["complete_empty_Owner_checks"]) == 4,
         "the original scalar adapter verifies all original Runtime/EOF/journal/Owner predicates")
    state["complete_readback"] = readback
    state["after_close_returned"] = True
    return readback


def retained(state):
    need(type(state) is dict and "complete_stage" in state,
         "complete entered supplemental stage remains retained")
    return dict(stage=state["complete_stage"], hook=state["complete_hook"],
        entered=state["entered"], returned=state["returned"],
        after_close_returned=state["after_close_returned"],
        complete_original_native_readback=state["complete_readback"])


def validate_child(base, adapter, env, root, I, child_out, value, side):
    program, plan = source_binding(root, I, base, adapter, env)
    need(side in ("a", "b") and value["backend"] == "native" and value["side"] == side
         and value["float32_owner_regressions_entered"] is True
         and value["float32_owner_regressions_returned"] is True,
         "this actual native side ran the additional program")
    saved = value["complete_float32_owner_regressions"]
    need(saved["entered"] is saved["returned"] is saved["after_close_returned"] is True,
         "every actual additional phase and original close readback returned")
    target = Path(child_out) / "float32-owner-regressions"
    api_root = target / "native-adapter"
    expected_files = {}
    def bind(path, fact):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and fact["path"] == str(path),
             "one complete canonical supplemental output")
        raw, actual = base.whole(path, fact["identity"])
        need(actual == fact, "whole physical supplemental evidence remains identical")
        env["inputs"].bind(path, fact["identity"])
        if target == path or target in path.parents:
            old = expected_files.get(str(path))
            need(old is None or old == fact, "one whole repeated supplemental physical fact")
            expected_files[str(path)] = fact
        return raw
    def record(path, retained_value):
        raw = bind(path, retained_value["fact"])
        decoded = base.decode(raw)
        need(base.encode(decoded) == raw and base.encode(retained_value["value"]) == raw,
             "whole original retained supplemental JSON at the explicit encoding boundary")
        return decoded
    stage = record(target / "binding-stage-report.json", saved["stage"])
    hook = record(api_root / "float32-metadata-regressions/report.json", saved["hook"])
    need(stage["schema"] == "heptatorch.float32-owner.separate-native-binding-stage.v1"
         and stage["status"] == "PASS_ADDITIONAL_21_PENDING_ORIGINAL_RUNTIME_CLOSE"
         and stage["program"] == HOOK and stage["plan"] == PLAN
         and stage["primary_present"] is False and stage["complete_retention_errors"] == []
         and stage["actual_native"] is True and stage["actual_Torch"] is False
         and stage["same_admitted_Runtime"] is True
         and stage["original_164_API_reused"] is stage["original_29_API_reused"] is False
         and stage["original_164_and29_replaced"] is stage["original_counts_replaced"] is False
         and stage["original_runtime_close_owned_by_caller"] is True
         and stage["case_count"] == 21 and stage["empty_Owner_count"] == 4
         and stage["complete_original_regression_report"] == saved["hook"]["fact"]
         and stage["numerical_qualification_granted"] is stage["full_PyTorch_qualification"] is False,
         "complete separate native stage preserves every original population and close boundary")
    need(hook["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-native-regression.v1"
         and hook["status"] == PASS_HOOK and hook["cold_side"] == side
         and hook["complete_plan"] == PLAN and hook["candidate_owner"] == I["owner_source"]
         and hook["component"] == I["owner_component"]
         and hook["complete_unit_inputs"] == I["complete_unit_inputs"]
         and hook["primary_present"] is False and hook["complete_retention_errors"] == []
         and hook["original_164_and29_replaced"] is False
         and hook["original_1320_comparisons180_controls74_empty_checks_replaced"] is False
         and hook["original_runtime_close_EOF_exit_cleanup_and_full_readback_pending"] is True
         and hook["actual_native_regression_execution"] is True and hook["actual_Torch"] is False
         and hook["native_qualification_granted"] is hook["full_PyTorch_qualification"] is False,
         "whole original live-regression receipt remains scoped before the required close")
    plan_raw, plan_fact = base.whole(Path(root) / PLAN["path"], PLAN)
    need(plan_fact == hook["complete_plan_file"] and base.decode(plan_raw) == plan
         and pin_identity(plan_raw) == {key: PLAN[key] for key in ("blob_sha", "bytes", "sha256")},
         "original native plan physical fact matches the actual producer")
    env["inputs"].bind(Path(root) / PLAN["path"], plan_fact["identity"])
    readback = saved["complete_original_native_readback"]
    need(readback["status"] == PASS_READBACK
         and readback["actual_original_runtime_terminal_checked"] is True
         and readback["original_Runtime_overridden"] is readback["original_Session_overridden"] is False
         and readback["Tensor_methods_simulated"] is False
         and type(readback["checkpoint_count"]) is int and readback["checkpoint_count"] == 67,
         "all 63 per-case and four original empty-check observations were verified after close")
    original = value["complete_original_native_readback"]
    scalar = value["complete_scalar_index_native_readback"]["complete_original_native_readback"]
    common_roles = ("runtime_report", "runtime_state", "original_event_readback", "original_event_log",
                    "original_transport", "complete_requests", "complete_responses",
                    "original_closed_writer_state", "complete_actual_frame_checks")
    for role in common_roles:
        need(readback[role] == scalar[role] == original[role],
             "all three original APIs independently read the same complete Runtime record " + role)
    for role in common_roles[:7]:
        fact = readback[role]
        path = Path(fact["path"])
        path.relative_to(child_out)
        bind(path, fact)
    receipt = readback["receipt_file"]
    receipt_raw = bind(api_root / "complete-runtime-readback.json", receipt)
    need(receipt_raw == base.encode({key: item for key, item in readback.items() if key != "receipt_file"}),
         "complete original third adapter receipt without its late physical self-reference")
    checkpoints, cas_facts, byte_comparisons = {}, {}, []
    def checkpoint(row, label):
        need(type(row["sequence"]) is int and row["sequence"] >= 0 and row["label"] == label
             and row["original_Owner_read"] is True and row["native_request_sent"] is False,
             "actual original request-free checkpoint and explicit label")
        owner = row["owner"]
        need(set(owner) == {"pointer", "length", "live", "identity"}
             and all(type(owner[k]) is int for k in ("pointer", "length", "live"))
             and owner["pointer"] > 0 and 0 < owner["length"] <= 64 * (1 << 20)
             and owner["live"] == 1 and owner["identity"]["bytes"] == owner["length"],
             "unchanged complete live original Owner type and bound")
        fact = row["owner_file"]
        path = api_root / "owner-cas" / (owner["identity"]["sha256"] + ".bin")
        need(fact["identity"] == owner["identity"], "complete CAS content identity")
        raw = bind(path, fact)
        need(base.identity(raw) == owner["identity"], "entire original Owner CAS bytes")
        cas_facts[str(path)] = fact
        receipt_raw = bind(api_root / "checkpoints" / ("%04d.json" % row["sequence"]), row["receipt_file"])
        need(receipt_raw == base.encode({k: v for k, v in row.items() if k != "receipt_file"}),
             "complete original checkpoint receipt")
        old = checkpoints.get(row["sequence"])
        need(old is None or old == row, "one exact original checkpoint sequence")
        checkpoints[row["sequence"]] = row
        return raw
    need(type(hook["complete_cases"]) is list and len(hook["complete_cases"]) == 21,
         "all complete actual cases retained in original order")
    for ordinal, (case, observed) in enumerate(zip(plan["complete_cases"], hook["complete_cases"], strict=True)):
        need(type(observed["ordinal"]) is int and observed["ordinal"] == ordinal
             and observed["name"] == case["name"] and observed["complete_input_case"] == case
             and observed["status"] == PASS_CASE and observed["primary_present"] is False
             and observed["complete_retention_errors"] == []
             and observed["every_saved_Owner_byte_compared"] is True
             and observed["original_owner_unchanged_predicate_called"] is True
             and observed["preparation_excluded_from_measured_request_count"] is True,
             "every complete original additional case passed without replacing its strict predicates")
        raw = bind(api_root / "float32-metadata-regressions/cases" / ("%02d.json" % ordinal),
                   observed["complete_case_receipt"])
        need(raw == base.encode({k: v for k, v in observed.items() if k != "complete_case_receipt"}),
             "entire original case receipt without late physical self-reference")
        left = checkpoint(observed["before"], case["name"] + "/before-measured-operation")
        right = checkpoint(observed["after"], case["name"] + "/after-measured-operation")
        need(observed["before"]["owner"] == observed["after"]["owner"] and left == right,
             "same original pointer length live identity and every actual Owner byte")
        byte_comparisons.append(dict(name=case["name"], before=observed["before"]["owner_file"],
            after=observed["after"]["owner_file"], complete_bytes=len(left), entire_bytes_equal=True))
        before = observed["before"]["journal_prefix"]["writer_snapshot"]
        after = observed["after"]["journal_prefix"]["writer_snapshot"]
        count = case["expected_completed_requests"]
        need(type(observed["completed_measured_native_requests"]) is int
             and observed["completed_measured_native_requests"] == count
             and type(before["finished"]) is type(after["finished"]) is int
             and after["finished"] - before["finished"] == count
             and after["started"] == after["finished"] and before["started"] == before["finished"]
             and before["open_ordinal"] is after["open_ordinal"] is None
             and after["records"] - before["records"] == 2 * count,
             "complete measured original journal request count")
        metadata = observed["complete_preparation_metadata"]
        need(metadata["dtype_code"] == case["dtype_code"] and metadata["dtype_width"] == case["dtype_width"]
             and metadata["shape"] == case["shape"] and metadata["numel"] == 1
             and metadata["requires_grad"] == 0,
             "complete original preparation metadata and fixed input")
        if case["operation"] == "metadata":
            answers = observed["complete_actual_responses"]
            need([x["opcode"] for x in answers] == case["opcodes"], "all original requested metadata responses")
            for opcode, answer in zip(case["opcodes"], answers, strict=True):
                expected = metadata["native_query"] if opcode == 13 else metadata["native_dtype_query"]
                need(answer["complete_payload_hex"] == expected
                     and len(bytes.fromhex(expected)) == (128 if opcode == 13 else 32)
                     and type(answer["value"]) is int and (opcode != 13 or answer["value"] > 0)
                     and (opcode == 13 or answer["value"] == case["dtype_code"]),
                     "every original metadata payload byte")
        elif "expected_exception" in case:
            need(observed["complete_expected_exception"]["type"] == case["expected_exception"] == "TypeError"
                 and type(observed["complete_expected_exception"]["traceback"]) is str,
                 "entire original float refusal type and traceback")
        else:
            need(type(observed["complete_actual_result"]) is int
                 and observed["complete_actual_result"] == case["expected_result"],
                 "original positive Bool/I64 scalar result")
        close = observed["complete_original_empty_Owner_after_close"]
        checkpoint(close["checkpoint"], case["name"] + "/after-Tensor-close")
        need(close["complete_original_observer_proof"] == {"live_tensor_slots": 0, "live_descriptors": []}
             and close["counted_as_one_of_original_four_group_checks"] is False,
             "per-case close preserves the original empty observer without changing four-check population")
    empties = [hook["complete_original_initial_empty_Owner"], *hook["complete_original_group_empty_Owner_checks"]]
    labels = ["float32-metadata-regressions/initial-empty"] + [
        "float32-metadata-regressions/group-finished-%02d" % n for n in (15, 18, 20)]
    need(len(empties) == 4 and empties == readback["complete_empty_Owner_checks"],
         "exact original four third-adapter empty checks")
    for ordinal, (empty, label) in enumerate(zip(empties, labels, strict=True)):
        need(empty["label"] == label and empty["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
             and empty["complete_original_observer_proof"] == {"live_tensor_slots": 0, "live_descriptors": []},
             "whole original group-empty Owner result")
        checkpoint(empty["checkpoint"], label)
        raw = bind(api_root / "empty-proofs" / ("%02d.json" % ordinal), empty["receipt_file"])
        need(raw == base.encode({k: v for k, v in empty.items() if k != "receipt_file"}),
             "entire original empty-check receipt")
    need(sorted(checkpoints) == list(range(67)), "every original checkpoint exactly accounted")
    need({fact["path"]: fact for fact in readback["complete_Owner_CAS_files"]} == cas_facts
         and len(readback["complete_Owner_CAS_files"]) == len(cas_facts),
         "all and only complete original third-adapter CAS files independently read")
    prefixes = readback["complete_checkpoint_prefix_checks"]
    need(len(prefixes) == 67 and [x["sequence"] for x in prefixes] == list(range(67)),
         "every original terminal checkpoint prefix readback")
    journal = bind(Path(readback["original_event_log"]["path"]), readback["original_event_log"])
    for row in prefixes:
        original_checkpoint = checkpoints[row["sequence"]]
        prefix = original_checkpoint["journal_prefix"]
        count = prefix["identity"]["bytes"]
        need(type(count) is int and 0 <= count <= len(journal)
             and base.identity(journal[:count]) == prefix["identity"]
             and row["label"] == original_checkpoint["label"] and row["identity"] == prefix["identity"]
             and row["complete_prefix_equal"] is True
             and row["committed_records"] == prefix["writer_snapshot"]["records"],
             "each complete saved live journal prefix remains in the actual final log")
    wanted_dirs = {str(target)}
    for name in expected_files:
        current = Path(name).parent
        while current == target or target in current.parents:
            wanted_dirs.add(str(current))
            if current == target:
                break
            current = current.parent
    files, directories = set(), set()
    for dirname, dirnames, filenames in os.walk(target, followlinks=False):
        directory = Path(dirname)
        need(directory.resolve(strict=True) == directory and not directory.is_symlink(),
             "original supplemental output has no redirected directory")
        directories.add(str(directory))
        for name in dirnames:
            need(not (directory / name).is_symlink(), "no unbound supplemental directory link")
        for name in filenames:
            path = directory / name
            need(stat.S_ISREG(path.lstat().st_mode) and not path.is_symlink(),
                 "complete ordinary supplemental evidence only")
            files.add(str(path))
    need(files == set(expected_files) and directories == wanted_dirs,
         "complete exact original supplemental file and directory population")
    for path, fact in expected_files.items():
        need(base.whole(Path(path), fact["identity"])[1] == fact,
             "all saved supplemental physical facts remain unchanged")
    return dict(schema="heptatorch.float32-owner.complete-additional-stopped-readback.v1",
        status="PASS_COMPLETE_ADDITIONAL_21_AND_ORIGINAL_CLOSE_READBACK",
        cold_side=side, stage=saved["stage"], hook=saved["hook"],
        complete_original_native_readback=readback,
        complete_actual_cases=21, complete_metadata_cases=16, complete_index_refusals=3,
        complete_positive_index_cases=2, complete_original_empty_Owner_checks=4,
        complete_original_checkpoints=67, complete_Owner_byte_comparisons=byte_comparisons,
        complete_supplemental_file_facts=list(expected_files.values()),
        complete_supplemental_directories=sorted(directories),
        all_three_original_API_Runtime_records_equal=True,
        original_164_and29_replaced=False, original_counts_replaced=False,
        native_qualification_granted=False, full_PyTorch_qualification=False)
