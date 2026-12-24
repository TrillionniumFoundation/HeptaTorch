"""Additional real native Owner regressions for the fixed float32 metadata repair.

The caller first completes the full current SOURCE/build/qualifier/stager/Runtime
admission. Use a fresh original NativeAPI/output for this hook. It never supplies
admission, never changes Runtime/Owner assertions, and never simulates a Tensor.
The original seven families, all164+29 cases and original Runtime close/readback
remain mandatory. SOURCE may compile this file but must never call it with mocks.
"""
import hashlib
import json
import operator
from pathlib import Path
import sys
import traceback

FIXED = json.loads("{\"plan\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-regression-cases.json\",\"blob_sha\":\"bcfa928592e38a6992a079262d1c58265d9a6187\",\"bytes\":11011,\"sha256\":\"ebcff5884b710a5ce35517e1ca11a1a1344fc3976952bb1abe880a422b29d88e\"},\"owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"}}")

def need(ok, message):
    if not ok:
        raise AssertionError("actual scalar integer Tensor API: " + message)


def owner_unchanged(api, before, after):
    if api.side == "native":
        need(set(before["owner"]) == set(after["owner"])
             == {"pointer", "length", "live", "identity"}
             and before["owner"] == after["owner"]
             and after["owner"]["live"] == 1,
             "all original Owner pointer, length, live and complete byte identity remain unchanged")
    else:
        need(before is None and after is None, "no simulated Torch Owner")


def whole_plan(api, repository):
    root = Path(repository).resolve(strict=True)
    pin = FIXED["plan"]
    path = root / pin["path"]
    need(path == path.resolve(strict=True) and root in path.parents,
         "fixed native regression plan remains inside the real checkout")
    raw, fact = api.base.whole(path, {key: pin[key] for key in ("bytes", "sha256")})
    need(type(raw) is bytes and len(raw) == pin["bytes"]
         and hashlib.sha256(raw).hexdigest() == pin["sha256"]
         and hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest() == pin["blob_sha"],
         "all three complete native regression plan identities")
    def unique(pairs):
        out = {}
        for key, value in pairs:
            need(key not in out, "unique complete native regression JSON key")
            out[key] = value
        return out
    plan = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda unused: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
    need(plan["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-native-regression-cases.v1"
         and plan["candidate_owner"] == FIXED["owner"]
         and plan["component"] == FIXED["component"]
         and plan["complete_unit_inputs"] == FIXED["units"]
         and plan["case_count"] == len(plan["complete_cases"]) == 21,
         "exact complete current regression population")
    return plan, fact


def whole_checkpoint(api, row):
    owner = row["owner"]
    need(type(row) is dict and row["original_Owner_read"] is True
         and row["native_request_sent"] is False
         and set(owner) == {"pointer", "length", "live", "identity"}
         and all(type(owner[key]) is int for key in ("pointer", "length", "live"))
         and owner["pointer"] > 0 and 0 < owner["length"] <= 64 * (1 << 20)
         and owner["live"] == 1 and owner["identity"]["bytes"] == owner["length"],
         "unchanged full live original Owner observation and byte bound")
    raw, fact = api.base.whole(Path(row["owner_file"]["path"]), owner["identity"])
    need(type(raw) is bytes and len(raw) == owner["length"]
         and fact == row["owner_file"] and api.base.identity(raw) == owner["identity"],
         "whole original CAS bytes and exact saved physical identity")
    receipt = row["receipt_file"]
    saved, saved_fact = api.base.whole(Path(receipt["path"]), receipt["identity"])
    need(saved_fact == receipt
         and saved == api.base.encode({key: value for key, value in row.items() if key != "receipt_file"}),
         "entire original checkpoint receipt physically re-read")
    return raw


def require_current_runtime(api):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 native child")
    need(type(api).__name__ == "NativeAPI" and api.side == "native"
         and type(api.runtime).__name__ == "Runtime"
         and not api.checkpoints and not api.empty_checks
         and not api._cas_files and api._verified is False,
         "a fresh original native adapter around the admitted actual Runtime")
    R = api.runtime
    with R._lock:
        R._check_open()
        proof = R._proof
        need(type(proof) is dict
             and proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
             and proof["owner_source"] == FIXED["owner"]
             and proof["owner_component"] == FIXED["component"]
             and proof["complete_unit_inputs"] == FIXED["units"]
             and proof["exact_owner_successor_verified"] is True
             and proof["all63_predecessor_non_owner_units_unchanged"] is True
             and proof["actual_ELF_relocation_rows_per_cold"] == 31889
             and proof["all_source_call_sites"] == 45478
             and proof["original_strict_global_relocation_limit"] == 32768
             and proof["original_Session_source_unchanged"] is True
             and proof["original_EventJournal_source_unchanged"] is True
             and proof["old_image_qualification_transferred"] is False
             and proof["cold_side"] == R._side and R._side in ("a", "b")
             and R._session is not None and R._eventlog is not None
             and not R._pending and not R._handles,
             "fixed complete current Owner/image at an empty Runtime hook boundary, no historical transfer")
    return proof


def execute_case(api, case, ordinal):
    R = api.runtime
    tensor = None
    row = dict(ordinal=ordinal, name=case["name"], complete_input_case=case, status="FAIL",
               primary_present=False, complete_retention_errors=[])
    primary = None
    try:
        tensor = api.make(case["shape"], case["values"], case["dtype"],
                          requires_grad=case["requires_grad"])
        with R._lock:
            R._check_open()
            R._require_tensor(tensor)
            need(not R._pending and len(R._handles) == 1,
                 "one explicitly held real Tensor and no deferred releases")
            baseline = R._metadata_locked(tensor)
        need(baseline["dtype_code"] == case["dtype_code"]
             and baseline["dtype_width"] == case["dtype_width"]
             and list(baseline["shape"]) == case["shape"]
             and baseline["numel"] == 1 and baseline["requires_grad"] == 0,
             "actual complete metadata confirms the fixed native regression input")
        row["complete_preparation_metadata"] = baseline
        row["preparation_excluded_from_measured_request_count"] = True
        before = api.checkpoint(case["name"] + "/before-measured-operation")
        row["before"] = before
        before_raw = whole_checkpoint(api, before)
        if case["operation"] == "metadata":
            commands = [(opcode, tensor._handle, 0) for opcode in case["opcodes"]]
            with R._lock:
                R._check_open()
                R._require_tensor(tensor)
                returned = R._exchange_locked(commands)
            need(len(returned) == len(case["opcodes"])
                 and [record["opcode"] for record in returned] == case["opcodes"],
                 "entire actual metadata response sequence")
            results = []
            for opcode, record in zip(case["opcodes"], returned):
                need(type(record["payload"]) is bytes, "original native metadata bytes")
                expected_hex = baseline["native_query"] if opcode == 13 else baseline["native_dtype_query"]
                need(record["payload"].hex() == expected_hex
                     and len(record["payload"]) == (128 if opcode == 13 else 32)
                     and record["value"] == (tensor._handle if opcode == 13 else case["dtype_code"]),
                     "all actual13/96 payload bytes and values match the complete baseline")
                results.append(dict(opcode=opcode, value=record["value"],
                                    complete_payload_hex=record["payload"].hex()))
            row["complete_actual_responses"] = results
        else:
            need(case["operation"] == "operator.index", "one fixed integer protocol operation")
            caught, returned = None, None
            try:
                returned = operator.index(tensor)
            except BaseException as error:
                caught = error
                row["complete_expected_exception"] = dict(
                    type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            if "expected_exception" in case:
                need(caught is not None and type(caught) is TypeError
                     and case["expected_exception"] == "TypeError",
                     "actual float Tensor integer boundary retains the original TypeError")
            else:
                if caught is not None:
                    raise caught
                need(type(returned) is int and returned == case["expected_result"],
                     "actual original Bool/I64 integer protocol result")
                row["complete_actual_result"] = returned
        after = api.checkpoint(case["name"] + "/after-measured-operation")
        row["after"] = after
        after_raw = whole_checkpoint(api, after)
        owner_unchanged(api, before, after)
        need(before_raw == after_raw, "every actual saved Owner byte remains equal")
        left, right = before["journal_prefix"]["writer_snapshot"], after["journal_prefix"]["writer_snapshot"]
        need(type(left["finished"]) is type(right["finished"]) is int
             and right["finished"] - left["finished"] == case["expected_completed_requests"]
             and right["started"] == right["finished"] and left["started"] == left["finished"]
             and left["open_ordinal"] is None and right["open_ordinal"] is None
             and right["records"] - left["records"] == 2 * case["expected_completed_requests"],
             "whole original committed journal records exactly the measured native requests")
        row.update(status="PASS_ACTUAL_OWNER_POINTER_LENGTH_LIVE_AND_COMPLETE_BYTES",
                   every_saved_Owner_byte_compared=True, original_owner_unchanged_predicate_called=True,
                   completed_measured_native_requests=right["finished"] - left["finished"])
    except BaseException as error:
        primary = error
        row["primary_present"] = True
        row["complete_primary"] = dict(type=type(error).__name__, message=str(error),
                                       traceback=traceback.format_exc())
    finally:
        if tensor is not None:
            try:
                api.close(tensor)
            except BaseException as error:
                row["complete_retention_errors"].append(dict(stage="close-real-Tensor",
                    type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        try:
            checkpoint = api.checkpoint(case["name"] + "/after-Tensor-close")
            raw = whole_checkpoint(api, checkpoint)
            empty = api.observer.Memory(raw).empty_public_and_graph()
            need(empty == {"live_tensor_slots": 0, "live_descriptors": []},
                 "complete original empty Owner predicate after every real Tensor close")
            row["complete_original_empty_Owner_after_close"] = dict(checkpoint=checkpoint,
                complete_original_observer_proof=empty, counted_as_one_of_original_four_group_checks=False)
        except BaseException as error:
            row["complete_retention_errors"].append(dict(stage="original-empty-Owner",
                type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        if primary is not None:
            row["status"] = "FAIL"
        try:
            row["complete_case_receipt"] = api.base.write(
                api.output / "float32-metadata-regressions" / "cases" / ("%02d.json" % ordinal), row)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete regression case retention failed: " + repr(error))
    if primary is not None:
        primary.add_note("complete original regression case: " + repr(row))
        raise primary
    return row


def run(api, repository):
    proof = require_current_runtime(api)
    plan, plan_fact = whole_plan(api, repository)
    target = api.output / "float32-metadata-regressions"
    need(not target.exists() and not target.is_symlink(), "fresh complete additional regression output")
    target.mkdir()
    (target / "cases").mkdir()
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-native-regression.v1",
        status="FAIL", cold_side=proof["cold_side"], complete_plan=FIXED["plan"],
        complete_plan_file=plan_fact, candidate_owner=FIXED["owner"], component=FIXED["component"],
        complete_unit_inputs=FIXED["units"], complete_cases=[], primary_present=False,
        complete_retention_errors=[], original_164_and29_replaced=False,
        original_1320_comparisons180_controls74_empty_checks_replaced=False,
        original_runtime_close_EOF_exit_cleanup_and_full_readback_pending=True,
        actual_native_regression_execution=True, actual_Torch=False,
        native_qualification_granted=False, full_PyTorch_qualification=False)
    primary = None
    try:
        report["complete_original_initial_empty_Owner"] = api.assert_empty("float32-metadata-regressions/initial-empty")
        report["complete_original_group_empty_Owner_checks"] = []
        for ordinal, case in enumerate(plan["complete_cases"]):
            report["complete_cases"].append(execute_case(api, case, ordinal))
            if ordinal in (15, 18, 20):
                report["complete_original_group_empty_Owner_checks"].append(
                    api.assert_empty("float32-metadata-regressions/group-finished-%02d" % ordinal))
        need(len(report["complete_cases"]) == 21
             and all(row["status"] == "PASS_ACTUAL_OWNER_POINTER_LENGTH_LIVE_AND_COMPLETE_BYTES"
                     and row["primary_present"] is False and row["complete_retention_errors"] == []
                     for row in report["complete_cases"]),
             "every fixed additional real native regression passes")
        need(len(api.empty_checks) == 4
             and len(report["complete_original_group_empty_Owner_checks"]) == 3,
             "the unchanged original adapter still receives exactly its four empty Owner checks")
        report["status"] = "PASS_ADDITIONAL_LIVE_OWNER_REGRESSIONS_PENDING_ORIGINAL_RUNTIME_CLOSE"
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
                                          traceback=traceback.format_exc())
        raise
    finally:
        try:
            api.base.write(target / "report.json", report)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete native regression report retention failed: " + repr(error))
    return report
