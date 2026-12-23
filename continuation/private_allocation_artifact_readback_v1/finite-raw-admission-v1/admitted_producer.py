#!/usr/bin/env python3
"""Source-bound read-only raw CAS constructor and verifier.

The fixed controller performs two selection phases on one new original RangeFile.
Both earlier invocations retain separate ledgers. No native or Torch execution.
"""
import argparse
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types
import zlib

ADMITTED_DISCOVERY_REPORTS = json.loads(r'''{"source":{"path":"source-controls/source-report.json","bytes":20612,"sha256":"47121585195c6c01923a8423fbba4f814a9f1d6d44b7060d45bb23411ba27c53","blob_sha":"7a34817e5dc773afb38c51cc611d1badac7a68df"},"reader":{"path":"recovery/diagnostic-report.json","bytes":841165,"sha256":"f521584eb18562dfa2fd97a41339ada421ee690c97749cabe6d74c0c75bc8226","blob_sha":"13c1b995de340e79a2ea082d344c0dae260f2261"},"readback":{"path":"discovery-check/discovery-report.json","bytes":40640,"sha256":"29d815fd88b3957adf5e2bc59a98c90d0588a7cb65c1c44589460596ea5a6563","blob_sha":"af4be9f8f58a3fa96891627595538f633c4ff0a0"}}''')
FIXED = json.loads(r'''{"held_replay":{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/replay_finite.py","blob_sha":"d3dd8c391001b41aa0c75471145c4a56f1e01eef","bytes":60771,"sha256":"bfc2f33ee1c9d9071300de15a2bb56e10d0c4aeb93a2066176db244a20b11281"},"held_input":{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/replay-input.json","blob_sha":"fab12f14548d465e2b2188e70002f2c3f8c2362b","bytes":40309,"sha256":"28e65af5c3185a54872f9761c998ec1b0b7d958f402f3bb002a47e7d30d1b376"},"held_manifest":{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/original-function-bodies.json","blob_sha":"3c3c1c5858765df9b07441fd74be1f481ddb0630","bytes":69698,"sha256":"66cebe3cfe3daf573e57b7ce967e09dcf2f973302781de8fc6efcae72abb5b49"},"discovery_checker":{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/check_source.py","blob_sha":"4e44028a481c8de3548bdf7d474b787830cabc23","bytes":37372,"sha256":"90d27055447deea3a853d423e6937e63713f2ddcb8f9c44d301dad9b1c98f26a"},"discovery_input":{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/input.json","blob_sha":"a6b43ca27efe2c31dbb0e6adec18a0ab5b24e252","bytes":29719,"sha256":"49a7d305121da9939a9e43ab6ce49ac92c84c3cbad2fabd5dcbb91cb78a83889"},"reader":{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},"prior_bounded_readback":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/original-prior-bounded-readback.json","blob_sha":"f962df332b2e9bc01b26b3b5972d6eb1e3cbbf80","bytes":26585,"sha256":"38aea0ab3671946754fd29a38689f8e6521bd47ee30ac064dbc5345724a995c9"},"prior_input":{"path":"continuation/private_allocation_artifact_readback_v1/input.json","blob_sha":"b5e1f9b2c3f28405b61253facd8910cca6506354","bytes":7210,"sha256":"3e45b963f75d9c16bcf31f49d4cd8491b8e948d754137edbfbe30903e5cf1301"}}''')
LIMITS = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
TARGET = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51230088484,"original_job":158241013732,"original_head":"cb43218671edf7a2019cc080233ca19c671797cc","original_workflow":".github/workflows/hia-nested-sub-allocation-qualification.yml","original_artifact":17629489027,"original_artifact_name":"nested-sub-allocation-qualification-51230088484-1","original_artifact_bytes":6842352125,"original_artifact_declared_digest":"sha256:7740fbcd279c82f76700722417a738bb46c95bbe49947956061206336f71eb98"}''')

SOURCE_CAP = 1048576
MEMBER_CAP = 16777216
REPORT_CAP = 68157440
MAXIMUM_STDOUT_BYTES = 16777304
PART = 24576
MARKER = "HEPTA_ALLOCATION_RAW_PRODUCER "
HELD_MESSAGE = "HELD: no source-bound complete actual discovery reports"
STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_PATHS = dict(source="source-controls/source-report.json",
                   reader="recovery/diagnostic-report.json",
                   readback="discovery-check/discovery-report.json")

def need(condition, message):
    if not condition:
        raise ValueError("allocation raw producer: " + message)

def identity(raw):
    need(type(raw) is bytes, "whole bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def ids(pin):
    return {key:pin[key] for key in ("bytes", "sha256", "blob_sha")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        output = {}
        for key, value in items:
            need(key not in output, "duplicate-free original JSON")
            output[key] = value
        return output
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def integer(value, label, maximum=None):
    need(type(value) is int and value >= 0 and (maximum is None or value <= maximum), label)
    return value

def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "closed relative file path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(item not in (".", "..") for item in path.parts), "normalized relative file path")
    result = root.joinpath(*path.parts)
    need(result.resolve(strict=True) == result, "canonical physical file path")
    return result

def whole(path, expected=None, bound=SOURCE_CAP):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical whole input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "bounded single-link regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(opened, key) for key in STABLE), "same opened original physical file")
        raw = stream.read(bound+1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole file through EOF")
        after_fd = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(value, key) for key in STABLE) for value in (after_fd, after)),
         "complete stable physical read")
    pin = identity(raw)
    if expected is not None:
        need(pin == ids(expected), "whole three-identity equality")
    return raw, dict(path=str(path), identity=pin, complete_EOF=True,
                     physical={key:getattr(after, key) for key in STABLE})

def save(path, value, bound=REPORT_CAP):
    raw = value if type(value) is bytes else encode(value)
    need(len(raw) <= bound, "complete output within declared local report bound")
    path = Path(path).absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent and not path.exists(), "fresh output file")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete file written")
        stream.flush()
        os.fsync(stream.fileno())
    checked, fact = whole(path, identity(raw), bound)
    need(checked == raw, "complete written bytes read back")
    return fact

def load_module(root, pin, raw, label):
    module = types.ModuleType(label)
    module.__file__ = str(root/pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def load_context(root):
    bodies, facts, compiled = {}, [], []
    for role, pin in FIXED.items():
        raw, fact = whole(root/pin["path"], pin)
        bodies[role] = raw
        facts.append(dict(role=role, pin=pin, physical_fact=fact))
        if pin["path"].endswith(".py"):
            compile(raw, str(root/pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    R = load_module(root, FIXED["held_replay"], bodies["held_replay"], "unchanged_held_finite_replay")
    D = load_module(root, FIXED["discovery_checker"], bodies["discovery_checker"], "unchanged_finite_discovery")
    M = load_module(root, FIXED["reader"], bodies["reader"], "unchanged_original_bounded_allocation_reader")
    held = decode(bodies["held_input"])
    config = decode(bodies["discovery_input"])
    need(R.ADMITTED_DISCOVERY_REPORTS is None and R.ADMITTED_RAW_CLOSURE_REPORT is None
         and held["admitted_discovery_reports"] is None and held["admitted_raw_closure_report"] is None,
         "original HELD replay and both admission barriers remain untouched")
    need(held["program"] == FIXED["held_replay"]
         and held["function_manifest"] == FIXED["held_manifest"]
         and held["discovery_input"] == config and held["fixed_source_files"] == R.FIXED,
         "complete original HELD program/input/function-manifest binding")
    need(decode(bodies["held_manifest"])["fixed_source_files"] == R.FIXED,
         "whole original function-manifest source binding")
    need(R.MAX_MEMBER == R.MAX_OWNER == MEMBER_CAP
         and R.MAX_SELECTED == LIMITS["max_selected_bytes"]
         and R.MAX_TRANSFERRED == LIMITS["max_transferred_bytes"]
         and config["limits"] == D.LIMITS == LIMITS
         and config["program_identity"] == ids(FIXED["reader"]),
         "all unchanged original native Owner and reader limits")
    D.validate_discovery_config(config)
    M.admit_original(config)
    need({key:config[key] for key in TARGET} == TARGET, "exact immutable original target")
    selected = []
    for role, names in (
            ("held_replay", ("required_raw_members", "small_member")),
            ("discovery_checker", ("verify_discovery", "validate_discovery_config")),
            ("reader", ("selected_members", "RangeFile", "selftest", "admit_original"))):
        text = bodies[role].decode("utf-8")
        nodes = {node.name:node for node in ast.parse(text).body
                 if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        for name in names:
            fragment = ast.get_source_segment(text, nodes[name]).encode("utf-8")
            selected.append(dict(source=FIXED[role], name=name,
                                 whole_unchanged_body_identity=identity(fragment)))
    need(len(FIXED) == 8 and len(compiled) == 3 and len(selected) == 8, "closed producer source census")
    return dict(root=root, bodies=bodies, facts=facts, compiled=compiled, R=R, D=D, M=M,
                config=config, held=held, unchanged_bodies=selected,
                prior=decode(bodies["prior_bounded_readback"]),
                prior_input=decode(bodies["prior_input"]))

def ledger(report, config):
    attempts, receipts = report["complete_HTTP_range_attempts"], report["complete_HTTP_range_receipts"]
    need(type(attempts) is list and type(receipts) is list
         and len(attempts) == report["HTTP_attempt_count"] <= config["limits"]["max_requests"],
         "every prior/current request slot retained")
    requested = reserved = transferred = 0
    rebuilt = []
    failed = set()
    for row in attempts:
        start, end = row["start"], row["end_exclusive"]
        integer(start, "actual range start")
        integer(end, "actual range end")
        need(start < end <= TARGET["original_artifact_bytes"], "exact original archive interval")
        length = end-start
        need(row["requested_range_bytes"] == length
             and row["reserved_response_read_bytes"] == length+1
             and length+1 <= config["limits"]["max_single_range_bytes"],
             "complete requested bytes plus original one-byte response reservation")
        need((start,end) not in failed, "no failed exact range retry")
        requested += length
        reserved += length+1
        need(reserved <= config["limits"]["max_transferred_bytes"], "all HTTP reservations charged")
        if row["status"] == "CONFIRMED_COMPLETE_RANGE":
            need(row["returned_body_bytes"] == row["complete_identity"]["bytes"] == length,
                 "whole confirmed range length")
            rebuilt.append(dict(start=start, end_exclusive=end, identity=row["complete_identity"]))
            transferred += length
        else:
            need(row["status"] == "FAILED_FETCH_OR_RANGE_VALIDATION", "original explicit range failure")
            failed.add((start,end))
    need(receipts == rebuilt and report["requested_HTTP_range_bytes"] == requested
         and report["reserved_HTTP_response_read_bytes"] == reserved
         and report["actual_archive_bytes_transferred"] == transferred
         and report["HTTP_budget_includes_failed_attempts"] is True
         and report["transferred_bytes_are_confirmed_successes_only"] is True,
         "whole report ledger equals every attempt and confirmed response")
    rows = report["members"]
    need(type(rows) is list and len(rows) == len(config["selectors"]),
         "every selected role recorded in order")
    used, attempted, complete = set(), 0, 0
    for selector, row in zip(config["selectors"], rows):
        need(row["role"] == selector["role"] and row["requested_suffix"] == selector["suffix"]
             and row["attempted_selected_bytes_before"] == attempted,
             "complete ordered member attempts")
        if row["present"]:
            need(row["archive_path"] == selector["suffix"]
                 or row["archive_path"].endswith("/"+selector["suffix"]), "exact original member suffix")
            need(row["archive_path"] not in used, "unique original selected path")
            used.add(row["archive_path"])
        if row["attempted_member_read"]:
            size = integer(row["original_bytes"], "bounded original member", config["limits"]["max_member_bytes"])
            need(row["attempted_member_bytes"] == size, "full declared member charge")
            attempted += size
            need(row["attempted_selected_bytes_after"] == attempted <= config["limits"]["max_selected_bytes"],
                 "all selected-byte attempts retained")
        else:
            need(row["attempted_member_bytes"] == 0 and "attempted_selected_bytes_after" not in row,
                 "unopened member has no invented bytes")
        if row["complete_member_read"]:
            need(row["attempted_member_read"] is True
                 and row["retained"]["bytes"] == row["original_bytes"],
                 "whole member length retained")
            complete += row["original_bytes"]
    need(report["attempted_selected_bytes"] == attempted
         and report["complete_selected_bytes"] == complete, "exact selected-byte accounting")
    return dict(attempted_selected_bytes=attempted, complete_selected_bytes=complete,
                requested_HTTP_range_bytes=requested, reserved_HTTP_response_read_bytes=reserved,
                HTTP_attempt_count=len(attempts), actual_archive_bytes_transferred=transferred)

def prior_stage(context):
    report, config = context["prior"], context["prior_input"]
    need(config["limits"] == LIMITS and config["program_identity"] == ids(FIXED["reader"])
         and {key:config[key] for key in TARGET} == TARGET, "same exact original prior target and reader bounds")
    need(report["status"] == "FAIL_RECOVERY" and report["error"] is not None
         and report["original_qualification_granted"] is False
         and report["original_archive_complete_digest_verified"] is False
         and ids(report["input"]) == ids(FIXED["prior_input"]),
         "original oversized-report readback remains failed")
    charged = ledger(report, config)
    need(charged["attempted_selected_bytes"] == charged["complete_selected_bytes"] == 390438
         and charged["reserved_HTTP_response_read_bytes"] == 15550330
         and charged["HTTP_attempt_count"] == 5, "whole fixed earlier actual usage")
    return dict(stage="original-bounded-readback", original_report=FIXED["prior_bounded_readback"],
                original_status=report["status"], reader=FIXED["reader"], charged=charged,
                separate_original_reader_invocation=True)


def admitted_discovery(context, manifest, directory):
    # This is the first gate in both data-bearing modes. Caller JSON cannot
    # replace the source constant, and the original replay barriers stay None.
    need(ADMITTED_DISCOVERY_REPORTS is not None, HELD_MESSAGE)
    need(type(ADMITTED_DISCOVERY_REPORTS) is dict and set(ADMITTED_DISCOVERY_REPORTS) == set(REPORT_PATHS)
         and manifest["admitted_discovery_reports"] == ADMITTED_DISCOVERY_REPORTS,
         "closed source-bound actual discovery report identities")
    R, D, M = context["R"], context["D"], context["M"]
    need(R.ADMITTED_DISCOVERY_REPORTS is None and R.ADMITTED_RAW_CLOSURE_REPORT is None,
         "producer does not mutate or admit the old HELD replay")
    directory = Path(directory).resolve(strict=True)
    records = {}
    for role, pin in ADMITTED_DISCOVERY_REPORTS.items():
        need(type(pin) is dict and set(pin) == {"path", "bytes", "sha256", "blob_sha"}
             and pin["path"] == REPORT_PATHS[role], "exact original discovery output role path")
        raw, fact = whole(relative(directory, pin["path"]), pin, REPORT_CAP)
        records[role] = dict(value=decode(raw), raw=raw, fact=fact, declared_pin=pin)
    source = records["source"]["value"]
    need(source["schema"] == "heptatorch.private-allocation-finite-discovery.SOURCE.v1"
         and source["status"] == "PASS_PRIVATE_ALLOCATION_FINITE_DISCOVERY_SOURCE_ONLY"
         and source["actual_CPython"] is True and source["actual_HTTP"] is False
         and source["actual_native"] is False and source["actual_Torch"] is False
         and source["original_qualification_granted"] is False
         and source["original_full_admission_remains_blocked"] is True
         and source["error"] is None
         and source["whole_forward_inverse"] is True and source["all_source_inputs_unchanged"] is True
         and source["complete_source_inputs"] == D.PINS,
         "complete original actual47 SOURCE report and whole source closure")
    need(source["exact_target_controls"] == len(source["controls"]) == 18
         and source["exact_selector_controls"] == len(source["complete_selector_controls"]) == 17
         and [row["status"] for row in source["controls"]] == ["PASS"]+["PASS_REFUSAL"]*17
         and [row["status"] for row in source["complete_selector_controls"]] == ["PASS"]+["PASS_REFUSAL"]*16,
         "all exact original target and selector controls passed")
    ranges = source["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]
    need(source["original_range_controls"] == len(ranges["checks"]) == 12
         and ranges["status"] == "PASS" and ranges["actual_CPython"] is True
         and ranges["actual_HTTP"] is False and ranges["actual_native"] is False
         and [(row["case"], row["status"]) for row in ranges["checks"]] == [
             ("zip32", "PASS"), ("zip64", "PASS"),
             *[("invalid-range-%d"%index, "REJECTED") for index in range(6)],
             ("network-budget-before-fetch", "REJECTED"),
             ("oversized-between-complete-diagnostics", "PASS"),
             ("bad-crc-reserves-selected-budget-before-next-member", "PASS"),
             ("failed-fetch-reservations-and-request-slots", "PASS")],
         "all complete original12 Range/ZIP/CRC controls")
    reader = records["reader"]["value"]
    independently_verified = D.verify_discovery(directory/"recovery", context["config"], M)
    readback = records["readback"]["value"]
    need(readback["schema"] == "heptatorch.private-allocation-finite-discovery.readback.v1"
         and readback["status"] ==
             "PASS_COMPLETE_SMALL_ORIGINAL_MEMBERS_DISCOVERED_FULL_ADMISSION_BLOCKED"
         and readback["actual_CPython"] is True and readback["actual_HTTP"] is False
         and readback["actual_native"] is False and readback["actual_Torch"] is False
         and readback["original_qualification_granted"] is False
         and readback["original_full_admission_remains_blocked"] is True
         and readback["error"] is None and readback["all_source_inputs_unchanged"] is True
         and readback["complete_source_inputs"] == D.PINS
         and encode(readback["complete_discovery_verification"]) == encode(independently_verified)
         and independently_verified["complete_original_reader_report"] ==
             records["reader"]["fact"]["identity"],
         "whole discovery physical verification repeated using the unchanged checker")
    charged = ledger(reader, context["config"])
    maximum = independently_verified["explicit_maximum_output_refusal"]
    need(maximum["status"] == "NOT_READ_METADATA_BOUND"
         and maximum["original_bytes"] == MAXIMUM_STDOUT_BYTES > MEMBER_CAP
         and maximum["complete_member_read"] is False and maximum["attempted_member_read"] is False
         and "retained" not in maximum, "maximum stdout stays a whole-member cap refusal")
    return dict(directory=directory, records=records, reader=reader,
                physical_verification=independently_verified,
                stage=dict(stage="finite-discovery", original_report=ADMITTED_DISCOVERY_REPORTS["reader"],
                           original_status=reader["status"], reader=FIXED["reader"], charged=charged,
                           separate_original_reader_invocation=True),
                maximum_stdout_refusal=maximum)

def remaining_limits(stages):
    need(type(stages) is list and len(stages) == 2
         and [row["stage"] for row in stages] == ["original-bounded-readback", "finite-discovery"],
         "both completed earlier invocations charged separately")
    keys = ("attempted_selected_bytes", "reserved_HTTP_response_read_bytes", "HTTP_attempt_count")
    consumed = {key:sum(integer(stage["charged"][key], "complete prior nonnegative charge")
                       for stage in stages) for key in keys}
    result = copy.deepcopy(LIMITS)
    for limit_key, used_key in (
            ("max_selected_bytes", "attempted_selected_bytes"),
            ("max_transferred_bytes", "reserved_HTTP_response_read_bytes"),
            ("max_requests", "HTTP_attempt_count")):
        need(consumed[used_key] <= LIMITS[limit_key], "prior actual usage does not exceed original total")
        result[limit_key] -= consumed[used_key]
    need(result["max_requests"] > 0 and result["max_transferred_bytes"] > 0,
         "positive actual request and response allowance remains")
    need(all(result[key] == LIMITS[key] for key in LIMITS
             if key not in ("max_selected_bytes", "max_transferred_bytes", "max_requests")),
         "all other original 745 reader bounds remain exactly unchanged")
    return consumed, result

def current_discovery_stage(context, admitted, prior_limits):
    directory = admitted["directory"]
    raw, fact = whole(directory.parent/"current-discovery-readback.json", bound=REPORT_CAP)
    value = decode(raw)
    need(value["schema"] == "heptatorch.private-allocation-current-discovery-reread.v1"
         and value["status"] == "PASS_CURRENT_COMPLETE_ORIGINAL_SMALL_MEMBERS_REREAD"
         and value["actual_CPython"] is True and value["actual_HTTP"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["original_qualification_granted"] is False
         and value["original_archive_complete_digest_verified"] is False
         and value["error"] is None, "complete current physical reread, not a historical invocation")
    need(value["reader"] == FIXED["reader"] and value["limits"] == prior_limits
         and value["original_target"] == TARGET
         and value["historical_reader_report"] == ADMITTED_DISCOVERY_REPORTS["reader"]
         and value["execution_controller"] == context["controller_pin"],
         "current source, original target and independent historical report binding")
    need(value["invocation"] == context["invocation"]
         and type(value["current_range_file_instance"]) is int
         and value["current_range_file_instance"] > 0
         and value["current_range_file_instances"] == 1
         and value["selected_members_calls_so_far"] == 1,
         "the new invocation has its own one live original RangeFile")
    historical = admitted["reader"]
    need(encode(value["members"]) == encode(historical["members"])
         and value["original_member_index"] == historical["original_member_index"]
         and value["archive_members"] == historical["archive_members"],
         "all111 current ZIP rows and all48 body identities match historical discovery")
    labels = original_metadata_guards(context, directory.parent/"transport", value, context["config"])
    need(value["complete_original_metadata_guard_labels"] == labels,
         "all four original guards ran on complete current actual API metadata")
    charged = ledger(value, dict(context["config"], limits=prior_limits))
    need(charged["attempted_selected_bytes"] == charged["complete_selected_bytes"] ==
         admitted["stage"]["charged"]["complete_selected_bytes"],
         "every reread original small byte is charged again")
    return dict(stage="current-producer-small-member-reread", current_report=fact,
                reader=FIXED["reader"], charged=charged, complete_value=value,
                original_HTTP_and_selection_functions_unchanged=True,
                historical_RangeFile_reuse_claimed=False)

def current_range_continuation(derived, current):
    prefix = derived["current_discovery_stage"]["complete_value"]
    need(current["current_range_file_instance"] == prefix["current_range_file_instance"]
         and current["invocation"] == prefix["invocation"]
         and current["current_range_file_instances"] == 1
         and current["selected_members_calls_so_far"] == 2,
         "both current selection phases use the same new live original RangeFile")
    for prefix_key, complete_key in (
            ("complete_HTTP_range_attempts", "complete_current_invocation_HTTP_range_attempts"),
            ("complete_HTTP_range_receipts", "complete_current_invocation_HTTP_range_receipts")):
        need(encode(prefix[prefix_key] + current[prefix_key]) == encode(current[complete_key]),
             "current prefix and actual raw delta form the whole current RangeFile ledger")
    for key in ("requested_HTTP_range_bytes", "reserved_HTTP_response_read_bytes",
                "HTTP_attempt_count", "actual_archive_bytes_transferred"):
        need(prefix[key] + current[key] == current["complete_current_invocation_usage"][key],
             "all current actual range charges are retained")
    return True

def derive(context, manifest, discovery_root):
    admitted = admitted_discovery(context, manifest, discovery_root)
    stages = [prior_stage(context), admitted["stage"]]
    historical_consumed, prior_limits = remaining_limits(stages)
    current_stage = current_discovery_stage(context, admitted, prior_limits)
    consumed = dict(historical_consumed)
    limits = copy.deepcopy(prior_limits)
    for limit_key, used_key in (
            ("max_selected_bytes", "attempted_selected_bytes"),
            ("max_transferred_bytes", "reserved_HTTP_response_read_bytes"),
            ("max_requests", "HTTP_attempt_count")):
        charge = current_stage["charged"][used_key]
        need(charge <= limits[limit_key], "current reread stays inside original remaining allowance")
        consumed[used_key] += charge
        limits[limit_key] -= charge
    need(limits["max_requests"] > 0 and limits["max_transferred_bytes"] > 0,
         "positive shared current allowance remains before the raw phase")
    # This is the unchanged full HELD replay planner. Every path and size is
    # obtained from physically verified complete original session/private rows.
    plan, sessions, private = context["R"].required_raw_members(
        admitted["directory"]/"recovery", admitted["reader"])
    need(type(plan) is list and bool(plan)
         and len({row["role"] for row in plan}) == len({row["suffix"] for row in plan}) == len(plan),
         "one entire source-derived original raw CAS closure")
    need(all(row["kind"] in ("setup-owner", "private-raw") and row["side"] in ("a", "b")
             and row["json"] is False for row in plan), "only original setup Owner and private raw CAS")
    total = sum(integer(row["expected_identity"]["bytes"], "whole referenced raw file size", MEMBER_CAP)
                for row in plan)
    need(total <= limits["max_selected_bytes"], "entire actual raw closure fits remaining selected budget")
    selectors = [dict(role=row["role"], suffix=row["suffix"], json=False) for row in plan]
    config = copy.deepcopy(context["config"])
    config.update(
        schema="heptatorch.private-allocation-cross-run-raw-cas-reader-input.v1",
        status="DERIVED_ONLY_FROM_SOURCE_BOUND_COMPLETE_ACTUAL_DISCOVERY",
        limits=limits, selectors=selectors, required_roles=[row["role"] for row in plan],
        scope=dict(read_only_original_run=True, original_job_log_not_refetched=True,
                   whole_original_archive_download=False, whole_original_archive_digest_verified=False,
                   no_native_or_Torch_reexecution=True, no_original_status_reclassification=True,
                   canonical_contract_admission=False, raw_closure_only=True,
                   all_required_raw_members_complete=True, per_member_bound_unchanged=True,
                   earlier_run_usage_deducted=True, shared_RangeFile_across_jobs_claimed=False,
                   old_HELD_replay_admission=False, maximum_stdout_remains_unread=True),
        preceding_actual_reports=ADMITTED_DISCOVERY_REPORTS,
        complete_prior_stages=stages, complete_prior_usage=historical_consumed,
        current_discovery_reread={key:value for key,value in current_stage.items()
                                 if key != "complete_value"},
        complete_usage_before_raw_phase=consumed,
        raw_plan_identity=identity(encode(plan)),
        earlier_original_bounded_report=FIXED["prior_bounded_readback"],
        whole_raw_reference_bytes=total)
    # These fields described discovery-only selectors, not the new whole raw
    # closure. Preserve them explicitly as source provenance, never as a verdict.
    provenance = {}
    for key in ("specific_source_proven_blocker", "next_stage_requirements"):
        provenance[key] = config.pop(key)
    config["original_discovery_only_contract"] = provenance
    context["M"].admit_original(config)
    need(config["program_identity"] == ids(FIXED["reader"])
         and {key:config[key] for key in TARGET} == TARGET, "unchanged whole reader and original target")
    return dict(admitted=admitted, plan=plan, plan_raw=encode(plan), input=config,
                input_raw=encode(config), stages=stages, consumed=consumed, remaining=limits,
                current_discovery_stage=current_stage, historical_consumed=historical_consumed,
                whole_raw_reference_bytes=total,
                actual_private_process_counts={side:len(rows) for side, rows in private.items()},
                actual_setup_snapshot_counts={side:len(pair[1]["whole_owner_snapshots"])
                                              for side, pair in sessions.items()})

def construct(context, manifest, args, report):
    derived = derive(context, manifest, args.discovery_root)
    plan_fact = save(args.output/"complete-required-raw-members.json", derived["plan_raw"])
    input_fact = save(args.output/"reader-input.json", derived["input_raw"], SOURCE_CAP)
    report.update(
        status="COMPLETE_SOURCE_BOUND_ORIGINAL_RAW_READER_INPUT_ONLY",
        complete_required_member_plan=derived["plan"], complete_plan_file=plan_fact,
        complete_reader_input=input_fact, complete_prior_stages=derived["stages"],
        complete_prior_usage=derived["historical_consumed"],
        complete_usage_before_raw_phase=derived["consumed"],
        complete_current_discovery_reread={key:value for key,value in
                                           derived["current_discovery_stage"].items()
                                           if key != "complete_value"},
        remaining_reader_limits=derived["remaining"],
        whole_raw_reference_bytes=derived["whole_raw_reference_bytes"],
        actual_private_process_counts=derived["actual_private_process_counts"],
        actual_setup_snapshot_counts=derived["actual_setup_snapshot_counts"],
        actual_discovery_report_pins=ADMITTED_DISCOVERY_REPORTS,
        complete_discovery_verification=derived["admitted"]["physical_verification"],
        maximum_stdout_refusal=derived["admitted"]["maximum_stdout_refusal"],
        raw_reader_not_yet_executed=True, raw_member_bytes_not_yet_recovered=True,
        old_HELD_replay_can_accept_this_report=False)
    return derived


def original_metadata_guards(context, raw_directory, reader_report, config):
    loaded = {}
    roles = (
        ("original_run_metadata", "original-run.json", "run"),
        ("original_artifact_metadata", "original-artifact.json", "artifact"),
        ("original_jobs_metadata", "original-jobs.json", "jobs"))
    for report_key, name, variable in roles:
        pin = reader_report[report_key]
        need(pin["path"] == name, "exact original reader metadata filename")
        raw, fact = whole(relative(raw_directory, name), pin)
        loaded[variable] = decode(raw)
    text = context["bodies"]["reader"].decode("utf-8")
    main = next(node for node in ast.parse(text).body
                if isinstance(node, ast.FunctionDef) and node.name == "main")
    labels = (
        "exact completed original successful allocation workflow",
        "exact unexpired original artifact metadata",
        "one original allocation job",
        "exact completed original allocation job")
    statements = []
    for index, label in enumerate(labels):
        if index == 3:
            assignments = [node for node in ast.walk(main) if isinstance(node, ast.Assign)
                           and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                           and node.targets[0].id == "job"]
            need(len(assignments) == 1, "unique original actual job assignment")
            statements.append(copy.deepcopy(assignments[0]))
        found = [node for node in ast.walk(main) if isinstance(node, ast.Expr)
                 and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                 and node.value.func.id == "need" and len(node.value.args) == 2
                 and isinstance(node.value.args[1], ast.Constant) and node.value.args[1].value == label]
        need(len(found) == 1, "one exact original metadata guard "+label)
        statements.append(copy.deepcopy(found[0]))
    environment = dict(need=context["M"].need, config=config, **loaded)
    exec(compile(ast.Module(body=statements, type_ignores=[]),
                 context["M"].__file__, "exec", dont_inherit=True, optimize=0), environment)
    return list(labels)

def verify(context, manifest, args, report):
    derived = derive(context, manifest, args.discovery_root)
    raw_directory = Path(args.raw_recovery).resolve(strict=True)
    need(raw_directory.is_dir(), "complete actual bounded raw reader output directory")
    raw, reader_fact = whole(raw_directory/"diagnostic-report.json", bound=REPORT_CAP)
    original = decode(raw)
    report["complete_original_raw_reader_report"] = dict(fact=reader_fact, value=original)
    need(original["schema"] == "heptatorch.private-allocation-current-raw-phase-readback.v1"
         and original["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
         and original["error"] is None and original["actual_native_executed"] is False
         and original["actual_Torch"] is False and original["original_native_reexecuted"] is False
         and original["original_qualification_granted"] is False
         and original["original_archive_complete_digest_verified"] is False,
         "actual unchanged reader recovered every required raw member")
    need(original["input"]["path"] == "complete-input.json", "actual complete input filename")
    input_raw, input_fact = whole(raw_directory/"complete-input.json", original["input"], REPORT_CAP)
    need(input_raw == derived["input_raw"], "whole actual reader input equals physical discovery constructor")
    need(original["controls"]["path"] == "source-controls.json", "actual complete original control filename")
    control_raw, control_fact = whole(raw_directory/"source-controls.json", original["controls"])
    controls = decode(control_raw)
    need(controls["status"] == "PASS" and controls["actual_CPython"] is True
         and controls["actual_HTTP"] is False and controls["actual_native"] is False
         and len(controls["checks"]) == 12
         and sum(row["status"] == "PASS" for row in controls["checks"]) == 5
         and sum(row["status"] == "REJECTED" for row in controls["checks"]) == 7,
         "unchanged reader actually retained all twelve source controls")
    metadata_guards = original_metadata_guards(context, raw_directory, original, derived["input"])
    need(original["original_member_index"]["path"] == "selection-index.json",
         "actual complete raw member index filename")
    index_raw, index_fact = whole(raw_directory/"selection-index.json", original["original_member_index"])
    index = decode(index_raw)
    plan, selected = derived["plan"], original["members"]
    need(index["metadata_only"] is True and index["selected_member_bytes_verified"] is False
         and index["archive_members"] == original["archive_members"] ==
             derived["admitted"]["reader"]["archive_members"] <= LIMITS["max_archive_members"]
         and len(index["complete_requested_metadata"]) == len(selected) == len(plan),
         "entire raw closure from the same complete original ZIP member directory")
    current_range_continuation(derived, original)
    charged = ledger(original, derived["input"])
    physical, used = [], set()
    report["whole_original_raw_readbacks"] = physical
    for planned, row, metadata in zip(plan, selected, index["complete_requested_metadata"]):
        need(row["role"] == metadata["role"] == planned["role"]
             and row["requested_suffix"] == metadata["requested_suffix"] == planned["suffix"]
             and all(row[key] == value for key, value in metadata.items())
             and row["status"] == "COMPLETE_ORIGINAL_MEMBER"
             and row["present"] is True and row["complete_member_read"] is True
             and row["attempted_member_read"] is True and row["encrypted"] is False
             and row["is_directory"] is False and row["compression_method"] in (0, 8)
             and 0 <= row["original_bytes"] <= MEMBER_CAP
             and 0 <= row["compressed_bytes"] <= MEMBER_CAP,
             "every complete source-derived raw member present and bounded")
        name = planned["role"]+".bin"
        need(row["retained"]["path"] == name, "closed whole raw member basename")
        body, fact = whole(relative(raw_directory, name), row["retained"], MEMBER_CAP)
        need(len(body) == row["original_bytes"]
             and (zlib.crc32(body) & 0xffffffff) == row["zip_crc32"]
             and all(fact["identity"][key] == value for key, value in planned["expected_identity"].items()),
             "independent EOF/physical/three-identity/CRC match to entire original CAS reference")
        key = (planned["side"], planned["application_relative_path"])
        need(key not in used, "all unique original same-side CAS paths")
        used.add(key)
        physical.append(dict(plan=planned, original_member=row, actual_physical_file=fact,
                             whole_EOF_and_CRC_reverified=True))
    need(charged["attempted_selected_bytes"] == charged["complete_selected_bytes"] ==
             derived["whole_raw_reference_bytes"],
         "all and only the complete raw closure bytes are accounted")
    raw_stage = dict(stage="current-producer-raw-cas-phase", original_report=reader_fact,
                     original_status=original["status"], reader=FIXED["reader"], charged=charged)
    current_charged = {key:derived["current_discovery_stage"]["charged"][key] + charged[key]
                       for key in ("attempted_selected_bytes", "complete_selected_bytes",
                                   "requested_HTTP_range_bytes", "reserved_HTTP_response_read_bytes",
                                   "HTTP_attempt_count", "actual_archive_bytes_transferred")}
    current_saved = {key:value for key,value in derived["current_discovery_stage"].items()
                     if key != "complete_value"}
    stages = derived["stages"] + [dict(
        stage="current-source-bound-raw-producer", original_report=reader_fact,
        original_status=original["status"], reader=FIXED["reader"], charged=current_charged,
        complete_subphases=[current_saved, raw_stage],
        separate_original_reader_invocation=True, current_range_file_instances=1,
        current_selected_members_calls=2)]
    cumulative = {key:sum(stage["charged"][key] for stage in stages)
                  for key in ("attempted_selected_bytes", "complete_selected_bytes",
                              "requested_HTTP_range_bytes", "reserved_HTTP_response_read_bytes",
                              "HTTP_attempt_count", "actual_archive_bytes_transferred")}
    need(cumulative["attempted_selected_bytes"] <= LIMITS["max_selected_bytes"]
         and cumulative["reserved_HTTP_response_read_bytes"] <= LIMITS["max_transferred_bytes"]
         and cumulative["HTTP_attempt_count"] <= LIMITS["max_requests"],
         "all three distinct invocations stay inside one original aggregate allowance")
    for row in physical:
        fact = row["actual_physical_file"]
        whole(Path(fact["path"]), fact["identity"], MEMBER_CAP)
    # Explicit cross-run accounting. These are three real independent reader
    # invocations; no prior ledger is relabeled as one live RangeFile session.
    report.update(
        schema="heptatorch.private-allocation-finite-raw-cas-cross-run-readback.v2",
        status="PASS_COMPLETE_REQUIRED_ORIGINAL_RAW_CAS_MEMBERS_ONLY",
        original_target=TARGET, original_limits=LIMITS, successor_limits=derived["remaining"],
        complete_required_member_plan=plan, complete_plan_identity=identity(derived["plan_raw"]),
        complete_prior_stages=derived["stages"], complete_actual_stages=stages,
        complete_cumulative_actual_usage=cumulative,
        separate_bounded_reader_invocations=3, one_live_RangeFile_across_jobs_claimed=False,
        cumulative_ledger_is_a_stage_sum_not_a_single_instance_prefix=True,
        current_invocation_has_one_new_RangeFile_and_two_selection_calls=True,
        complete_current_discovery_reread=current_saved,
        actual_discovery_report_pins=ADMITTED_DISCOVERY_REPORTS,
        complete_discovery_verification=derived["admitted"]["physical_verification"],
        original_raw_member_index=index_fact, complete_actual_raw_input=input_fact,
        complete_original_range_controls=dict(fact=control_fact, value=controls),
        original_actual_metadata_guard_labels=metadata_guards,
        complete_raw_member_count=len(physical),
        all_required_raw_members_complete=True, all_raw_files_unchanged=True,
        maximum_stdout_refusal=derived["admitted"]["maximum_stdout_refusal"],
        old_HELD_replay_can_accept_this_report=False,
        separately_versioned_cross_run_consumer_still_required=True)
    return derived

def source_controls(context, manifest, args, report):
    need(ADMITTED_DISCOVERY_REPORTS is None and manifest["admitted_discovery_reports"] is None
         and args.discovery_root is None and args.raw_recovery is None,
         "HELD SOURCE has no discovery or raw artifact inputs")
    controls = []
    # Invoke the actual production constructor, not a duplicate guard helper.
    # The tripwire raises if a source-only negative control tries to read a
    # discovery path before the None barrier.
    class NoDiscoveryPath:
        def __fspath__(self):
            raise AssertionError("unbound discovery path was touched")
    for label, supplied in (
            ("no-actual-report", None),
            ("empty-report-map", {}),
            ("forged-complete-report-map", {
                key:dict(path=path, bytes=0, sha256="0"*64, blob_sha="0"*40)
                for key,path in REPORT_PATHS.items()}),
            ("forged-complete-raw-admission", {
                "source":{"status":"PASS"}, "reader":{"status":"PASS"},
                "readback":{"status":"PASS"}, "raw_closure":{"status":"PASS"}})):
        changed = copy.deepcopy(manifest)
        changed["admitted_discovery_reports"] = supplied
        try:
            derive(context, changed, NoDiscoveryPath())
        except ValueError as error:
            need(str(error) == "allocation raw producer: "+HELD_MESSAGE,
                 "actual constructor rejects before any unbound file access")
            controls.append(dict(name=label, status="PASS_REFUSAL",
                                 actual_constructor_entered=True,
                                 original_discovery_file_accessed=False,
                                 raw_selector_or_input_generated=False,
                                 complete_error=error_record(error)))
        else:
            raise AssertionError("source caller admission overrode the None barrier")
    need(len(controls) == 4
         and context["R"].ADMITTED_DISCOVERY_REPORTS is None
         and context["R"].ADMITTED_RAW_CLOSURE_REPORT is None,
         "all strict refusal controls and both untouched original replay barriers")
    report.update(
        status="PASS_HELD_RAW_PRODUCER_SOURCE_ONLY",
        controls=controls, actual_held_constructor_refusals=4,
        complete_prior_recorded_usage=prior_stage(context),
        complete_original_planner_loaded=True,
        actual_required_raw_member_plan_generated=False,
        actual_reader_input_generated=False, actual_raw_member_recovery=False,
        compiled_fixed_python_count=len(context["compiled"])+1,
        actual_finite_replay=False)


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))

def emit(path):
    raw, fact = whole(path, bound=REPORT_CAP)
    if len(raw) > SOURCE_CAP:
        print(MARKER+json.dumps(dict(kind="index-only", name=path.name, identity=fact["identity"],
                                    complete_report_retained=True, partial_JSON_emitted=False),
                               sort_keys=True), flush=True)
        return
    count = (len(raw)+PART-1)//PART
    print(MARKER+json.dumps(dict(kind="begin", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)
    for ordinal in range(count):
        chunk = raw[ordinal*PART:(ordinal+1)*PART]
        print(MARKER+json.dumps(dict(kind="part", name=path.name, ordinal=ordinal, offset=ordinal*PART,
                                    identity=identity(chunk), base64=base64.b64encode(chunk).decode("ascii")),
                               sort_keys=True), flush=True)
    print(MARKER+json.dumps(dict(kind="end", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)

def validate_manifest(manifest):
    need(type(manifest) is dict and set(manifest) == {
        "schema", "status", "program", "fixed_source_files", "admitted_discovery_reports",
        "original_target", "original_limits", "maximum_stdout_blocker",
        "final_required_selectors", "final_reader_input", "cross_run_contract", "scope"},
        "closed immutable producer manifest")
    need(manifest["schema"] == "heptatorch.private-allocation-finite-raw-producer-input.v1"
         and manifest["status"] == (
             "HELD_NO_ACTUAL_DISCOVERY_BINDING" if ADMITTED_DISCOVERY_REPORTS is None else
             "SOURCE_BOUND_COMPLETE_ACTUAL_DISCOVERY")
         and manifest["fixed_source_files"] == FIXED
         and manifest["admitted_discovery_reports"] == ADMITTED_DISCOVERY_REPORTS
         and manifest["original_target"] == TARGET and manifest["original_limits"] == LIMITS
         and manifest["final_required_selectors"] is None and manifest["final_reader_input"] is None,
         "manifest cannot supply or replace discovery/selector admission")
    need(manifest["maximum_stdout_blocker"] == dict(
        whole_bytes=MAXIMUM_STDOUT_BYTES, original_member_cap=MEMBER_CAP,
        original_complete_bytes_stay_unread=True, expected_bytes_cannot_substitute=True),
        "original whole maximum output remains outside the unchanged member cap")
    need(manifest["cross_run_contract"] == dict(
        distinct_reader_invocations=True, old_RangeFile_reuse_claimed=False,
        prior_complete_ledgers_charged=True, original_HELD_replay_unchanged=True,
        original_HELD_replay_remains_unadmitted=True,
        separately_versioned_cross_run_replay_consumer_required=True),
        "honest cross-run interface, without implicit legacy consumer admission")
    need(manifest["scope"] == dict(
        source_candidate_only=ADMITTED_DISCOVERY_REPORTS is None,
        actual_CPython=False, actual_HTTP=False, actual_native=False, actual_Torch=False,
        original_qualification_granted=False, whole_original_archive_digest_verified=False,
        old_failures_reclassified=False), "bounded source candidate claim boundary")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--mode", choices=("source", "construct", "verify"), required=True)
    parser.add_argument("--discovery-root", type=Path)
    parser.add_argument("--raw-recovery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated CPython3.12 with assertions")
    need(not os.environ.get("GH_TOKEN"), "no HTTP token in the source constructor or physical verifier")
    root = args.repository.resolve(strict=True)
    args.output = args.output.absolute()
    need(args.output.resolve() == args.output and not args.output.exists()
         and args.output != root and root not in args.output.parents,
         "fresh output outside the repository")
    args.output.mkdir(parents=True)
    report = dict(
        schema="heptatorch.private-allocation-finite-raw-producer.v1", mode=args.mode,
        status="FAIL_UNADMITTED_RAW_PRODUCER", actual_CPython=True, actual_HTTP=False,
        actual_native=False, actual_Torch=False, original_qualification_granted=False,
        complete_original_gate_replayed=False, complete_original_private_admission_replayed=False,
        original_full_admission_remains_blocked=True, original_archive_complete_digest_verified=False,
        original_large_reports_remain_unread=True, original_maximum_stdout_bytes=MAXIMUM_STDOUT_BYTES,
        original_per_member_bound=MEMBER_CAP, expected_bytes_substituted=False,
        one_live_RangeFile_across_jobs_claimed=False,
        original_HELD_replay_modified=False, original_HELD_replay_admission=False,
        old_failure_statuses_unchanged=True, primary_present=False,
        complete_primary_error=None, complete_retention_errors=[])
    primary = None
    context = None
    try:
        input_path = args.input.resolve(strict=True)
        need(root in input_path.parents and input_path == args.input.absolute(),
             "fixed producer manifest in repository")
        manifest_raw, manifest_fact = whole(input_path)
        need(manifest_fact["identity"]["sha256"] == args.input_sha256, "complete caller-bound manifest")
        manifest = decode(manifest_raw)
        validate_manifest(manifest)
        program_raw, program_fact = whole(Path(__file__), manifest["program"])
        need(Path(__file__).resolve(strict=True) == root/manifest["program"]["path"],
             "exact executing held producer path")
        compile(program_raw, str(Path(__file__)), "exec", dont_inherit=True, optimize=0)
        context = load_context(root)
        report["complete_fixed_source_inputs"] = context["facts"]
        report["unchanged_original_helper_bodies"] = context["unchanged_bodies"]
        report["program"] = program_fact
        report["fixed_manifest"] = manifest_fact
        if args.mode == "source":
            source_controls(context, manifest, args, report)
        elif args.mode == "construct":
            need(args.raw_recovery is None, "constructor does not claim any new raw member read")
            construct(context, manifest, args, report)
        else:
            verify(context, manifest, args, report)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_primary_error"] = error_record(error)
    finally:
        if context is not None:
            try:
                for role, pin in FIXED.items():
                    raw, unused = whole(root/pin["path"], pin)
                    need(raw == context["bodies"][role], "all original source and evidence files unchanged")
                whole(Path(__file__), report["program"]["identity"])
                whole(args.input, report["fixed_manifest"]["identity"])
                need(context["R"].ADMITTED_DISCOVERY_REPORTS is None
                     and context["R"].ADMITTED_RAW_CLOSURE_REPORT is None,
                     "producer never changes the original replay barriers")
                report["all_complete_source_inputs_unchanged"] = True
                report["both_original_replay_barriers_still_None"] = True
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="final-whole-source-and-barrier-readback", complete_error=error_record(error)))
                if primary is None:
                    primary = error
                    report["primary_present"] = True
                    report["complete_primary_error"] = error_record(error)
                    report["status"] = "FAIL_COMPLETE_SOURCE_RETENTION"
        name = {"source":"producer-source-report.json", "construct":"constructor-report.json",
                "verify":"raw-closure-report.json"}[args.mode]
        target = args.output/name
        save(target, report)
        emit(target)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    raise SystemExit("Use the fixed source-bound raw recovery controller; this module is read-only.")
