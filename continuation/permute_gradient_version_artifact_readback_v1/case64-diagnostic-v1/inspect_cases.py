#!/usr/bin/env python3
"""Read-only diagnostics for 64 original stored Version16 cases.

Only fixed-source pure snapshot/relation projections are executed here. The
complete original comparator, NativeEvidence, Owner/CAS verification, Tensor
methods, and Torch are not executed. All historical failure states are retained.
"""
import argparse
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types
import zlib
FIXED = json.loads(r'''[{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/input.json","blob_sha":"6f6c4bf342158d2ce1d09b46a3f9aff2886736eb","bytes":11234,"sha256":"803c0bbefb8df545645391a54b52ea4a11056ef91e99a77f3e4ba07ee79a7aac"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"5679635241fdbbd64d590d88f48707bb4f7eb302","bytes":132358,"sha256":"5449f8f941d2ecd1ad9a06a75986cd61f4259c70d9410804dacf1081b439fb42"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/complete-artifacts-metadata.json","blob_sha":"e1b516746852204880f002b247b86d14811f9538","bytes":1894,"sha256":"61c84f373049872737a1c94373bdc0832b2377dfdbb49af9ac378db8df9a32fa"},{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture.json","blob_sha":"f068fcb6b6d86f097356b24606138ac3f9c02dda","bytes":9177,"sha256":"2e3c4996b23c0a99ee26bebda1d3220c085b8f5dce70527d474d39cbf8ecd99b"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture-intent.json","blob_sha":"d5097d7c988d4cf872282afde98776dba2ed9957","bytes":54715,"sha256":"0169228b53cae9e45d06bdf42e0c35430fad0aa8235679a73e934eaab45b2fa5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/workflow.yml","blob_sha":"43009f5e662f46e074eadc3779caf8f4220f5d20","bytes":167737,"sha256":"521a3b68792f192f63eab83ac38788059cab5fa5dcd8c104a8346bf19c84dad7"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_retained_permute.py","blob_sha":"367cafe00e0598b35975318056ac27196136c8f7","bytes":70801,"sha256":"d8283388ed54da7257ea67104f2da0d3bbe5c9e81cfdc795c60b855b0ee6481d"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/fixture-input.json","blob_sha":"e106f4637fd11cd7764ea7e79382c0ab1fd2a941","bytes":55276,"sha256":"e6dc32220bfeb09ebf80cbf039e2f80fcbe59d2f052aba58ec7dccb3484f57d8"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_native_pressure.py","blob_sha":"60a7731fa7f6deca4ad47ed29ff3fb04721b39a3","bytes":32442,"sha256":"49fed4798f5bb21524079a6f909208457ece1c9ee702e68a4181a09fb05303c5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/compare_actual_pressure.py","blob_sha":"ca9eff2b7c2ad99481ec4146567639580b9e4b62","bytes":68431,"sha256":"95cf55c266d9b0aedc8fb5bb08ed82e1f6a7b7ff05299bfbee06914f9c1838db"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_reference_pressure.py","blob_sha":"4c2ed8a7f1e0fb8fdbdf72dbaba62ae735716d1f","bytes":31381,"sha256":"106bcc95ffc4a2ec949b69b10251af44dee7049a71c8012b970d5fdabfb107f6"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_bounded_collector.py","blob_sha":"bbc422afffad24e03587779ebfecdeb654d9ddd3","bytes":31821,"sha256":"34f6c8a105daf881de9e3ae69e2fd815a0f36d49243a977b0f2502e4d94233de"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/complete-inputs.json","blob_sha":"20aae7404edf09a1d40cb76ba019f8e677eb1f85","bytes":40974,"sha256":"ecad57419a6266dcb1a21cd4762f3710540863acd3330f85288bc4594b7c50d9"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/check_source.py","blob_sha":"1239e328761c07edf0e68fe630c90a02e5dd0847","bytes":20369,"sha256":"362bc3992791f100e68ab3f9191da419916f9ee943c2b1bf1217333d34cd52ff"},{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/case-plan.json","blob_sha":"6676096b2d30b1b4f7de56f9b6172a71b65986cd","bytes":15565,"sha256":"190016512d616a8ac660d83a76c1c33c889e7d6717c5c0b736bb6fed19fe51da"},{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/suite.py","blob_sha":"de92fdd1fb3d5ebc6086ab52e97a1a22d8b81a67","bytes":26930,"sha256":"717e165aea011ce65d2dfafa7ce027443a51ffcad641197322a63bf227f8dccc"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/bounded-recovery-finding-v1/decoded-complete-diagnostic-report.json","blob_sha":"95bac70fa0a9ca33ff58c9a1372df7d06e6d82b3","bytes":136275,"sha256":"9b11e877a759626f301edfb3ae64f322db48206f0239989a2b98107197c4e2a3"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/input.json","blob_sha":"1cdda4716973ad53697210b63d11d2196382541d","bytes":31953,"sha256":"2f16e982f8d8facecbbf9aeb7cf5403929954bc5d5a1c9a56c3c8472beda31ff"}]''')
ROLES = json.loads(r'''{"input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/input.json","blob_sha":"1cdda4716973ad53697210b63d11d2196382541d","bytes":31953,"sha256":"2f16e982f8d8facecbbf9aeb7cf5403929954bc5d5a1c9a56c3c8472beda31ff"},"parent_input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/input.json","blob_sha":"6f6c4bf342158d2ce1d09b46a3f9aff2886736eb","bytes":11234,"sha256":"803c0bbefb8df545645391a54b52ea4a11056ef91e99a77f3e4ba07ee79a7aac"},"parent_checker":{"path":"continuation/permute_gradient_version_artifact_readback_v1/check_source.py","blob_sha":"1239e328761c07edf0e68fe630c90a02e5dd0847","bytes":20369,"sha256":"362bc3992791f100e68ab3f9191da419916f9ee943c2b1bf1217333d34cd52ff"},"reader":{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},"prior_report":{"path":"continuation/permute_gradient_version_artifact_readback_v1/bounded-recovery-finding-v1/decoded-complete-diagnostic-report.json","blob_sha":"95bac70fa0a9ca33ff58c9a1372df7d06e6d82b3","bytes":136275,"sha256":"9b11e877a759626f301edfb3ae64f322db48206f0239989a2b98107197c4e2a3"},"original_input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/complete-inputs.json","blob_sha":"20aae7404edf09a1d40cb76ba019f8e677eb1f85","bytes":40974,"sha256":"ecad57419a6266dcb1a21cd4762f3710540863acd3330f85288bc4594b7c50d9"},"plan":{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/case-plan.json","blob_sha":"6676096b2d30b1b4f7de56f9b6172a71b65986cd","bytes":15565,"sha256":"190016512d616a8ac660d83a76c1c33c889e7d6717c5c0b736bb6fed19fe51da"},"suite":{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/suite.py","blob_sha":"de92fdd1fb3d5ebc6086ab52e97a1a22d8b81a67","bytes":26930,"sha256":"717e165aea011ce65d2dfafa7ce027443a51ffcad641197322a63bf227f8dccc"},"comparator":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/compare_actual_pressure.py","blob_sha":"ca9eff2b7c2ad99481ec4146567639580b9e4b62","bytes":68431,"sha256":"95cf55c266d9b0aedc8fb5bb08ed82e1f6a7b7ff05299bfbee06914f9c1838db"},"native":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_native_pressure.py","blob_sha":"60a7731fa7f6deca4ad47ed29ff3fb04721b39a3","bytes":32442,"sha256":"49fed4798f5bb21524079a6f909208457ece1c9ee702e68a4181a09fb05303c5"},"reference":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_reference_pressure.py","blob_sha":"4c2ed8a7f1e0fb8fdbdf72dbaba62ae735716d1f","bytes":31381,"sha256":"106bcc95ffc4a2ec949b69b10251af44dee7049a71c8012b970d5fdabfb107f6"},"workflow":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/workflow.yml","blob_sha":"43009f5e662f46e074eadc3779caf8f4220f5d20","bytes":167737,"sha256":"521a3b68792f192f63eab83ac38788059cab5fa5dcd8c104a8346bf19c84dad7"}}''')

SOURCE_STATUS = "PASS_ORIGINAL64_CASE_DIAGNOSTIC_SOURCE_ONLY"
PROJECT_STATUS = "COMPLETE_ORIGINAL64_SNAPSHOT_RELATION_DIAGNOSTIC_ONLY"
MARKER = "HEPTA_ORIGINAL64_CASE_DIAGNOSTIC "
SOURCE_CAP = 1048576
MEMBER_CAP = 16777216
CONSOLE_CAP = 1048576
PART = 24576
STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SMALL_FIELDS = ("name", "status", "native_numeric_qualification", "source_prediction_used_as_verdict")
CONSUMED = dict(attempted_selected_bytes=10399590,
                reserved_HTTP_response_read_bytes=23239209, HTTP_attempt_count=14)
PURE_NAMES = ("need", "keys", "identical", "same", "integer", "boolean",
              "hex_bytes", "shape_count", "normalized_dtype",
              "project_snapshot", "project_relation", "differences")

def need(value, message):
    if not value:
        raise ValueError("original64 diagnostic: " + message)

def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def pin_identity(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON key " + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def whole(path, bound=SOURCE_CAP, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical regular input " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "complete regular single-link bounded input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(opened, key) for key in STABLE), "same physical file before complete read")
        raw = stream.read(bound + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "complete file through EOF")
        after_fd = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(item, key) for key in STABLE) for item in (after_fd, after)),
         "same complete physical file after read")
    fact = identity(raw)
    if expected is not None:
        need(fact == pin_identity(expected), "whole three-identity match")
    return raw, dict(path=str(path), identity=fact,
                     physical={key: getattr(after, key) for key in STABLE},
                     complete_EOF=True)

def save(path, value, bound=MEMBER_CAP):
    raw = value if type(value) is bytes else encode(value)
    need(len(raw) <= bound, "whole derived output fits explicit bound before write")
    path = Path(path).absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent and not path.exists(),
         "fresh canonical complete output")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole output written")
        stream.flush()
        os.fsync(stream.fileno())
    checked, fact = whole(path, bound, identity(raw))
    need(checked == raw, "whole output readback")
    return fact

def integer(value, message, maximum=None):
    need(type(value) is int and value >= 0
         and (maximum is None or value <= maximum), message)
    return value

def load_module(root, pin, body, name):
    value = types.ModuleType(name)
    value.__file__ = str(root / pin["path"])
    exec(compile(body, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def load_context(root, self_sha256):
    program_raw, program_fact = whole(Path(__file__), SOURCE_CAP)
    need(program_fact["identity"]["sha256"] == self_sha256, "whole caller-bound executing diagnostic")
    compile(program_raw, str(Path(__file__)), "exec", dont_inherit=True, optimize=0)
    bodies, facts, compiled = {}, [], [dict(path=str(Path(__file__)), identity=identity(program_raw))]
    for pin in FIXED:
        raw, fact = whole(root / pin["path"], SOURCE_CAP, pin)
        bodies[pin["path"]] = raw
        facts.append(dict(pin=pin, fact=fact))
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(len(FIXED) == 21 and len(compiled) == 11, "complete fixed source and Python census")
    reader = load_module(root, ROLES["reader"], bodies[ROLES["reader"]["path"]],
                         "unchanged_main_version_range_reader")
    original = load_module(root, ROLES["comparator"], bodies[ROLES["comparator"]["path"]],
                           "unchanged_main_version_original_pure_projection")
    text = bodies[ROLES["comparator"]["path"]].decode("utf-8")
    tree = ast.parse(text)
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    pure = []
    for name in PURE_NAMES:
        need(name in functions and getattr(original, name).__code__.co_filename == original.__file__,
             "direct unchanged original function binding " + name)
        fragment = ast.get_source_segment(text, functions[name]).encode("utf-8")
        pure.append(dict(name=name, complete_function_identity=identity(fragment),
                         original_source=ROLES["comparator"]))
    return dict(root=root, program=program_fact, bodies=bodies, facts=facts,
                compiled=compiled, reader=reader, original=original, pure=pure,
                config=decode(bodies[ROLES["input"]["path"]]),
                parent_input=decode(bodies[ROLES["parent_input"]["path"]]),
                prior=decode(bodies[ROLES["prior_report"]["path"]]),
                construction=decode(bodies[ROLES["original_input"]["path"]]),
                plan=decode(bodies[ROLES["plan"]["path"]]))

def verify_http_ledger(report, limits):
    attempts, receipts = report["complete_HTTP_range_attempts"], report["complete_HTTP_range_receipts"]
    need(type(attempts) is list and type(receipts) is list, "complete HTTP ledger arrays")
    need(len(attempts) == report["HTTP_attempt_count"] <= limits["max_requests"],
         "all charged request slots")
    reserved = requested = transferred = 0
    reconstructed = []
    failed = set()
    for row in attempts:
        start = integer(row["start"], "actual range start")
        end = integer(row["end_exclusive"], "actual range end")
        need(start < end <= 5602704104, "actual range within fixed archive")
        size = end - start
        need(row["requested_range_bytes"] == size
             and row["reserved_response_read_bytes"] == size + 1
             and size + 1 <= limits["max_single_range_bytes"],
             "whole response length-plus-one reservation")
        need((start, end) not in failed, "no failed exact range retried")
        requested += size
        reserved += size + 1
        need(reserved <= limits["max_transferred_bytes"], "cumulative HTTP reservations")
        if row["status"] == "CONFIRMED_COMPLETE_RANGE":
            need(row["returned_body_bytes"] == size and row["complete_identity"]["bytes"] == size,
                 "whole confirmed response length")
            for key, length in (("sha256", 64), ("blob_sha", 40)):
                value = row["complete_identity"][key]
                need(type(value) is str and len(value) == length
                     and all(ch in "0123456789abcdef" for ch in value), "full recorded digest syntax")
            reconstructed.append(dict(start=start, end_exclusive=end, identity=row["complete_identity"]))
            transferred += size
        else:
            need(row["status"] == "FAILED_FETCH_OR_RANGE_VALIDATION", "original explicit failed range")
            failed.add((start, end))
    need(receipts == reconstructed and report["requested_HTTP_range_bytes"] == requested
         and report["reserved_HTTP_response_read_bytes"] == reserved
         and report["actual_archive_bytes_transferred"] == transferred
         and report["HTTP_budget_includes_failed_attempts"] is True
         and report["transferred_bytes_are_confirmed_successes_only"] is True,
         "entire HTTP receipts join charged attempts without refund")
    return dict(HTTP_attempt_count=len(attempts), requested_HTTP_range_bytes=requested,
                reserved_HTTP_response_read_bytes=reserved, actual_archive_bytes_transferred=transferred)

def verify_selected_ledger(report, config):
    rows = report["members"]
    need(type(rows) is list and len(rows) == len(config["selectors"]), "every exact requested role recorded")
    used, attempted, complete = set(), 0, 0
    for selector, row in zip(config["selectors"], rows):
        need(row["role"] == selector["role"] and row["requested_suffix"] == selector["suffix"]
             and row["attempted_selected_bytes_before"] == attempted,
             "ordered selectors and unrefunded selected-byte ledger")
        need(type(row["attempted_member_read"]) is bool and type(row["complete_member_read"]) is bool,
             "actual member-read flags")
        if row["present"]:
            need(row["archive_path"] == selector["suffix"]
                 or row["archive_path"].endswith("/" + selector["suffix"]), "exact original archive suffix")
            need(row["archive_path"] not in used, "no reused original member")
            used.add(row["archive_path"])
            integer(row["original_bytes"], "whole original member length")
            integer(row["compressed_bytes"], "whole compressed member length")
            integer(row["zip_crc32"], "complete CRC32", 4294967295)
        else:
            need(row["status"] == "ABSENT_IN_ORIGINAL_ARCHIVE", "explicit absent member")
        if row["attempted_member_read"]:
            need(row["present"] is True and row["attempted_member_bytes"] == row["original_bytes"]
                 and row["original_bytes"] <= config["limits"]["max_member_bytes"]
                 and row["compressed_bytes"] <= config["limits"]["max_member_bytes"],
                 "bounded complete member attempt")
            attempted += row["original_bytes"]
            need(attempted <= config["limits"]["max_selected_bytes"]
                 and row["attempted_selected_bytes_after"] == attempted, "charged attempted member bytes")
        else:
            need(row["attempted_member_bytes"] == 0 and "attempted_selected_bytes_after" not in row,
                 "unopened member has no invented read or after counter")
        if row["status"] == "COMPLETE_ORIGINAL_MEMBER":
            need(row["attempted_member_read"] is True and row["complete_member_read"] is True
                 and row["retained"]["bytes"] == row["original_bytes"],
                 "complete original member retained")
            complete += row["original_bytes"]
        else:
            need(row["complete_member_read"] is False, "failed or refused member is not complete")
    need(attempted == report["attempted_selected_bytes"] and complete == report["complete_selected_bytes"],
         "all actual selected bytes account exactly")
    return dict(attempted_selected_bytes=attempted, complete_selected_bytes=complete,
                complete_member_count=sum(row["status"] == "COMPLETE_ORIGINAL_MEMBER" for row in rows))


def verify_configuration(context, config=None):
    config = context["config"] if config is None else config
    parent, prior, construction, plan = (context[key] for key in
                                         ("parent_input", "prior", "construction", "plan"))
    reader = context["reader"]
    reader.admit_original(config)
    need(set(config) == set(parent) | {"budget_debit"}, "closed diagnostic input fields")
    altered = {"schema", "limits", "selectors", "required_roles", "scope", "budget_debit"}
    for key in set(parent) - altered:
        need(config[key] == parent[key] and type(config[key]) is type(parent[key]),
             "unchanged fixed original input field " + key)
    need(config["schema"] == "heptatorch.permute-version.original64-case-diagnostic-input.v1",
         "dedicated diagnostic input schema")
    need(prior["status"] == "FAIL_RECOVERY" and prior["original_qualification_granted"] is False
         and prior["original_native_reexecuted"] is False
         and prior["original_archive_complete_digest_verified"] is False,
         "complete prior failed bounded recovery remains failed")
    need(pin_identity(prior["input"]) == pin_identity(ROLES["parent_input"])
         and prior["input"]["path"] == "complete-input.json", "prior complete input identity")
    old_http = verify_http_ledger(prior, parent["limits"])
    old_selected = verify_selected_ledger(prior, parent)
    actual = {key: prior[key] for key in CONSUMED}
    need(actual == CONSUMED and old_http["HTTP_attempt_count"] == 14
         and old_http["reserved_HTTP_response_read_bytes"] == 23239209
         and old_selected["attempted_selected_bytes"] == 10399590
         and old_selected["complete_selected_bytes"] == 10399590
         and old_selected["complete_member_count"] == 21,
         "actual complete prior ledger, not predicted consumption")
    refused = [row for row in prior["members"] if row["status"] != "COMPLETE_ORIGINAL_MEMBER"]
    need([row["role"] for row in refused] ==
         ["comparison-report", "native16-collection", "reference16-collection", "comparison-stdout"]
         and all(row["status"] == "NOT_READ_METADATA_BOUND"
                 and row["original_bytes"] > MEMBER_CAP and not row["attempted_member_read"]
                 for row in refused), "the four original oversized refusals remain explicit")
    remaining = copy.deepcopy(parent["limits"])
    remaining["max_selected_bytes"] -= actual["attempted_selected_bytes"]
    remaining["max_transferred_bytes"] -= actual["reserved_HTTP_response_read_bytes"]
    remaining["max_requests"] -= actual["HTTP_attempt_count"]
    need(config["limits"] == remaining and remaining["max_member_bytes"] == MEMBER_CAP
         and remaining["max_selected_bytes"] == 56709274
         and remaining["max_transferred_bytes"] == 110978519
         and remaining["max_requests"] == 242, "all three prior budget debits, all other limits unchanged")
    need(config["budget_debit"] == dict(
        complete_prior_readback=ROLES["prior_report"], prior_status="FAIL_RECOVERY",
        original_total_limits=parent["limits"], actual_consumed=actual, remaining_limits=remaining,
        prior_25_selector_failure_unchanged=True), "complete fixed prior-report budget binding")
    names = construction["expected_case_names"]
    need(type(names) is list and len(names) == len(set(names)) == construction["case_count"] == 16
         and names == [row["name"] for row in plan["cases"]], "all sixteen original ordered construction cases")
    for role in ("plan", "suite"):
        need(construction["roles"][role] == ROLES[role], "unchanged original " + role)
    for role, name in (("driver", "native"), ("reference_driver", "reference"),
                       ("comparator", "comparator")):
        need(pin_identity(construction["roles"][role]) == pin_identity(ROLES[name]),
             "complete original copied producer " + role)
    selectors = []
    for backend in ("native", "reference"):
        for side in ("a", "b"):
            for index, name in enumerate(names):
                selectors.append(dict(role=backend+"-"+side+"-case-"+str(index).zfill(2),
                    suffix=parent["original_scope_directory"]+"/seed-alias-pressure/"+backend+
                        "/children/"+side+"/cases/"+str(index).zfill(2)+"-"+name+".json",
                    json=True, complete_json=False, fields=list(SMALL_FIELDS)))
    need(config["selectors"] == selectors
         and len({row["role"] for row in selectors}) == len({row["suffix"] for row in selectors}) == 64,
         "exact complete source-derived four-by-sixteen case paths")
    need(config["required_roles"] == [row["role"] for row in selectors],
         "all 64 complete cases mandatory, without report substitution")
    scope = dict(read_only_original_run=True, original_job_log_not_refetched=True,
        whole_original_archive_download=False, whole_original_archive_digest_verified=False,
        no_native_or_Torch_reexecution=True, no_full_original_comparator_reexecution=True,
        original_pure_snapshot_relation_functions_only=True, no_original_status_reclassification=True,
        canonical_contract_admission=False, per_member_limit_unchanged=True,
        remaining_global_limits_deduct_prior_actual_usage=True, all_64_whole_case_files_required=True,
        no_large_report_summary_substitution=True, NativeEvidence_Owner_CAS_replay_performed=False,
        full_original_qualification_revalidated=False)
    need(config["scope"] == scope, "explicit limited diagnostic scope")
    source = {key: context["bodies"][ROLES[key]["path"]].decode("utf-8")
              for key in ("native", "reference", "workflow")}
    literals = dict(
        native=[
            'for index, row in enumerate(returned["cases"]):',
            'out/"cases"/(str(index).zfill(2)+"-"+row["name"]+".json"), row))',
            'child_out = out/"children"/side'],
        reference=[
            'for ordinal, value in enumerate(observed["cases"]):',
            'name = I["expected_case_names"][ordinal]',
            'fact = C.write(out/"cases"/(str(ordinal).zfill(2)+"-"+name+".json"), value)',
            'child_out = out/"children"/side'],
        workflow=[
            '--output "$VERSION_PERMUTE_SCOPE/seed-alias-pressure/native"',
            '--output "$VERSION_PERMUTE_SCOPE/seed-alias-pressure/reference"'])
    for role, values in literals.items():
        need(all(value in source[role] for value in values), "whole original case producer path " + role)
    inverse = copy.deepcopy(config)
    inverse.pop("budget_debit")
    for key in ("schema", "limits", "selectors", "required_roles", "scope"):
        inverse[key] = copy.deepcopy(parent[key])
    need(inverse == parent, "complete original input inverse, all other fields preserved")
    canonical = lambda value: (json.dumps(value, indent=2, allow_nan=False)+"\n").encode("utf-8")
    need(canonical(parent) == context["bodies"][ROLES["parent_input"]["path"]]
         and canonical(config) == context["bodies"][ROLES["input"]["path"]],
         "entire canonical before/after input bytes")
    return dict(prior_report=ROLES["prior_report"], prior_complete_HTTP_ledger=old_http,
                prior_selected_ledger=old_selected, original_total_limits=parent["limits"],
                remaining_limits=remaining, exact_case_count=64, required_case_count=64,
                complete_source_literals=literals, original_25_selector_recovery_status=prior["status"],
                old_oversized_members=[dict(role=row["role"], bytes=row["original_bytes"],
                                           status=row["status"]) for row in refused])

def verify_parent_source(path):
    raw, fact = whole(path)
    value = decode(raw)
    need(value["schema"] == "heptatorch.permute-gradient-version-readback.SOURCE.v1"
         and value["status"] == "PASS_EXACT_PERMUTE_VERSION_READBACK_SOURCE_ONLY"
         and value["actual_CPython"] is True
         and value["actual_HTTP"] is value["actual_native"] is value["actual_Torch"] is False
         and value["error"] is None, "actual unchanged parent SOURCE process passed")
    need(value["exact_target_controls"] == 19 and value["actual_metadata_source_controls"] == 10
         and value["complete_control_count"] == 29
         and len(value["controls"]) == len({row["name"] for row in value["controls"]}) == 29
         and all(row["status"] in ("PASS", "PASS_REFUSAL") for row in value["controls"]),
         "all nineteen original target and ten original recorded-metadata controls")
    ranges = value["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]
    need(value["original_range_controls"] == len(ranges["checks"]) == 12
         and ranges["status"] == "PASS" and ranges["actual_CPython"] is True
         and ranges["actual_HTTP"] is ranges["actual_native"] is False
         and sum(row["status"] == "PASS" for row in ranges["checks"]) == 5
         and sum(row["status"] == "REJECTED" for row in ranges["checks"]) == 7,
         "all twelve unchanged actual Range/ZIP/CRC/refusal controls")
    need(value["complete_source_inputs"] == FIXED[:16]
         and value["whole_source_input_count"] == 16
         and value["whole_forward_inverse"] is True and value["all_source_inputs_unchanged"] is True,
         "entire original source-control input closure")
    return dict(fact=fact, value=value)

def source(context, args, report):
    report["configuration"] = verify_configuration(context)
    report["complete_parent_SOURCE"] = verify_parent_source(args.parent_source)
    config = context["config"]
    controls = [dict(name="exact-64-paths-and-prior-actual-debits", status="PASS")]
    negative = []
    for key in ("max_selected_bytes", "max_transferred_bytes", "max_requests"):
        changed = copy.deepcopy(config)
        changed["limits"][key] = context["parent_input"]["limits"][key]
        negative.append(("refuse-restored-total-"+key, changed, "all three prior budget debits"))
    changed = copy.deepcopy(config)
    changed["selectors"].pop()
    changed["required_roles"].pop()
    negative.append(("refuse-missing-sixty-fourth-case", changed, "exact complete source-derived"))
    changed = copy.deepcopy(config)
    changed["selectors"][0]["suffix"] = changed["selectors"][1]["suffix"]
    negative.append(("refuse-wrong-or-duplicate-original-case-path", changed, "exact complete source-derived"))
    changed = copy.deepcopy(config)
    changed["selectors"][0]["complete_json"] = True
    negative.append(("refuse-complete-case-in-console-projection", changed, "exact complete source-derived"))
    for name, changed, expected_message in negative:
        try:
            verify_configuration(context, changed)
        except ValueError as error:
            need(expected_message in str(error), "changed contract rejected by its specific live guard")
            controls.append(dict(name=name, status="PASS_REFUSAL", complete_error=error_record(error)))
        else:
            raise AssertionError("changed bounded diagnostic input accepted: "+name)
    need(len(controls) == 7, "one exact binding and six necessary path/budget refusals")
    report["controls"] = controls
    report["original_target_controls"] = 19
    report["original_metadata_controls"] = 10
    report["original_range_controls"] = 12
    report["new_binding_controls"] = 7
    report["complete_control_count"] = 48
    report["actual_original_pure_projection_calls"] = 0
    report["status"] = SOURCE_STATUS


def partial_case_projection(original, row, backend, plan):
    # Exactly the original case header and the two original pure projections.
    # project_case/project_operation/NativeEvidence are deliberately not called.
    original.keys(row, original.CASE_FIELDS, original.CASE_OPTIONAL, "complete actual case")
    original.need(row["name"] == plan["name"] and row["status"] == "ACTUAL_OUTCOMES_RECORDED"
                  and row["error"] is None and row["native_numeric_qualification"] is False
                  and row["source_prediction_used_as_verdict"] is False,
                  "complete successful observation, not inferred qualification")
    original.same(row["complete_case_plan"], plan, "exact whole fixed construction plan")
    classes, snapshots, projected = {}, {}, []
    original.need(type(row["snapshots"]) is list and bool(row["snapshots"]),
                  "actual complete snapshot sequence")
    for item in row["snapshots"]:
        view = original.project_snapshot(item, backend, classes)
        original.need(item["label"] not in snapshots, "unique actual snapshot label")
        snapshots[item["label"]] = item
        projected.append(view)
    original.need(type(row["relations"]) is list, "ordered original relation list")
    relations = [original.project_relation(item, snapshots, backend) for item in row["relations"]]
    original.need(len({item["label"] for item in relations}) == len(relations),
                  "unique ordered actual relation labels")
    return dict(name=row["name"], status=row["status"], snapshots=projected, relations=relations)

def verify_original_metadata(context, recovery, report):
    for report_key, filename in (
            ("input", "complete-input.json"), ("controls", "source-controls.json"),
            ("original_run_metadata", "original-run.json"),
            ("original_artifact_metadata", "original-artifact.json"),
            ("original_jobs_metadata", "original-jobs.json"),
            ("original_member_index", "selection-index.json")):
        pin = report[report_key]
        need(pin["path"] == filename, "exact retained original metadata basename")
        raw, fact = whole(recovery/filename, SOURCE_CAP, pin)
        value = decode(raw)
        if report_key == "input":
            need(raw == context["bodies"][ROLES["input"]["path"]], "complete actual diagnostic input")
        elif report_key == "controls":
            need(value["status"] == "PASS" and len(value["checks"]) == 12
                 and value["actual_HTTP"] is False and value["actual_native"] is False,
                 "actual reader re-executed original twelve controls")
        elif report_key == "original_run_metadata":
            c = context["config"]
            need(value["id"] == c["original_run"] and value["head_sha"] == c["original_head"]
                 and value["run_attempt"] == 1 and value["status"] == "completed"
                 and value["conclusion"] == "failure" and value["path"] == c["original_workflow"],
                 "original failed run metadata remains exact")
        elif report_key == "original_artifact_metadata":
            c = context["config"]
            need(value["id"] == c["original_artifact"] and value["name"] == c["original_artifact_name"]
                 and value["size_in_bytes"] == c["original_artifact_bytes"]
                 and value["digest"] == c["original_artifact_declared_digest"]
                 and value["expired"] is False
                 and value["workflow_run"]["id"] == c["original_run"]
                 and value["workflow_run"]["head_sha"] == c["original_head"],
                 "exact original artifact metadata, not a whole-archive digest claim")
        elif report_key == "original_jobs_metadata":
            c = context["config"]
            need(value["total_count"] == len(value["jobs"]) == 1, "exact original job population")
            job = value["jobs"][0]
            need(job["id"] == c["original_job"] and job["run_id"] == c["original_run"]
                 and job["head_sha"] == c["original_head"] and job["run_attempt"] == 1
                 and job["status"] == "completed" and job["conclusion"] == "failure"
                 and job["name"] == "native", "exact failed original job")
            failed = [step for step in job["steps"] if step["number"] == 51]
            need(len(failed) == 1 and failed[0]["status"] == "completed"
                 and failed[0]["conclusion"] == "failure"
                 and failed[0]["name"] ==
                     "Compare all32 actual pressure pairs and both complete cold observation populations",
                 "original comparison step remains failed")
        else:
            need(value["metadata_only"] is True and value["selected_member_bytes_verified"] is False
                 and value["archive_members"] == report["archive_members"],
                 "complete original central-directory index scope")
            index = value["complete_requested_metadata"]
            rows = report["members"]
            need(len(index) == len(rows) == 64, "complete sixty-four metadata rows")
            for selected, row in zip(index, rows):
                need(all(key in row and row[key] == item for key, item in selected.items()),
                     "complete original index row joins selected member row")
    return True

def project(context, args, report):
    report["configuration"] = verify_configuration(context)
    parent = verify_parent_source(args.parent_source)
    source_raw, source_fact = whole(args.source_report)
    source_value = decode(source_raw)
    need(source_value["status"] == SOURCE_STATUS and source_value["primary_present"] is False
         and source_value["complete_retention_errors"] == []
         and source_value["program"]["identity"] == context["program"]["identity"]
         and source_value["fixed_inputs"] == FIXED
         and source_value["new_binding_controls"] == 7
         and source_value["complete_control_count"] == 48
         and source_value["complete_parent_SOURCE"]["fact"] == parent["fact"],
         "same actual successful new and original SOURCE reports before range readback")
    report["complete_new_SOURCE"] = dict(fact=source_fact, value=source_value)
    recovery = args.recovery.resolve(strict=True)
    need(recovery.is_dir() and recovery == args.recovery.absolute(), "canonical recovery directory")
    raw, recovery_fact = whole(recovery/"diagnostic-report.json", SOURCE_CAP)
    value = decode(raw)
    report["complete_recovery_report"] = dict(fact=recovery_fact, value=value)
    # A failed/partial recovery remains a failure, with its complete original
    # report retained above. No missing case is replaced by expected data.
    need(value["schema"] == "heptatorch.permute-gradient-version-original-artifact-readback.v1"
         and value["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
         and value["error"] is None and value["actual_native_executed"] is False
         and value["actual_Torch"] is False and value["original_native_reexecuted"] is False
         and value["original_qualification_granted"] is False
         and value["original_archive_complete_digest_verified"] is False,
         "all sixty-four whole original case members recovered before projection")
    verify_original_metadata(context, recovery, value)
    http = verify_http_ledger(value, context["config"]["limits"])
    selected = verify_selected_ledger(value, context["config"])
    need(selected["complete_member_count"] == 64
         and selected["complete_selected_bytes"] == selected["attempted_selected_bytes"],
         "all required original cases complete, with no failed selected reads")
    totals = dict(
        attempted_selected_bytes=CONSUMED["attempted_selected_bytes"]+selected["attempted_selected_bytes"],
        reserved_HTTP_response_read_bytes=CONSUMED["reserved_HTTP_response_read_bytes"]+
            http["reserved_HTTP_response_read_bytes"],
        HTTP_attempt_count=CONSUMED["HTTP_attempt_count"]+http["HTTP_attempt_count"])
    original_limits = context["parent_input"]["limits"]
    need(totals["attempted_selected_bytes"] <= original_limits["max_selected_bytes"]
         and totals["reserved_HTTP_response_read_bytes"] <= original_limits["max_transferred_bytes"]
         and totals["HTTP_attempt_count"] <= original_limits["max_requests"],
         "combined old and new actual ledger stays within original global caps")
    report["combined_actual_budgets"] = dict(prior=CONSUMED, new_HTTP=http, new_selected=selected,
                                           combined=totals, original_limits=original_limits)
    names = context["construction"]["expected_case_names"]
    populations = {key: [] for key in ("native/a", "native/b", "reference/a", "reference/b")}
    complete_cases = []
    report["whole_case_readbacks"] = complete_cases
    original = context["original"]
    for ordinal, (selector, member) in enumerate(zip(context["config"]["selectors"], value["members"])):
        backend = "native" if ordinal < 32 else "reference"
        side = "a" if (ordinal // 16) % 2 == 0 else "b"
        index = ordinal % 16
        need(member["status"] == "COMPLETE_ORIGINAL_MEMBER"
             and member["retained"]["path"] == selector["role"]+".json"
             and member["present"] is True and member["encrypted"] is False
             and member["is_directory"] is False and member["compression_method"] in (0, 8)
             and 0 <= member["header_offset"] < context["config"]["original_artifact_bytes"],
             "whole original regular case member")
        case_raw, case_fact = whole(recovery/member["retained"]["path"], MEMBER_CAP, member["retained"])
        need(len(case_raw) == member["original_bytes"]
             and (zlib.crc32(case_raw) & 0xffffffff) == member["zip_crc32"],
             "independent whole-file EOF, three identities and original ZIP CRC")
        case = original.decode(case_raw)
        need(type(case) is dict and case.get("name") == names[index]
             and member["complete_top_level_keys"] == list(case)
             and member["diagnostic_projection"] ==
                 {key:case[key] for key in SMALL_FIELDS if key in case},
             "original case name, complete key inventory and small console projection")
        record = dict(role=selector["role"], backend=backend, side=side, ordinal=index,
                      name=names[index], original_archive_path=member["archive_path"],
                      complete_original_case=case_fact, whole_zip_crc32_verified=True,
                      projection_status="ENTERED")
        complete_cases.append(record)
        view = partial_case_projection(original, case, "native" if backend == "native" else "torch",
                                       context["plan"]["cases"][index])
        view_fact = save(args.output/"projections"/(selector["role"]+".json"), dict(
            schema="heptatorch.permute-version.partial-original-case-projection.v1",
            source=ROLES["comparator"], original_case=case_fact, backend=backend, side=side,
            only_original_snapshot_and_relation_projection=view,
            NativeEvidence_Owner_CAS_replayed=False, complete_original_comparator_replayed=False,
            source_prediction_used_as_verdict=False, full_PyTorch_qualification=False))
        record.update(projection_status="COMPLETE_ORIGINAL_PURE_PROJECTION",
                      snapshot_count=len(view["snapshots"]), relation_count=len(view["relations"]),
                      complete_projection=view_fact)
        populations[backend+"/"+side].append(dict(case_fact=case_fact, view=view, view_fact=view_fact))
    need(len(complete_cases) == 64 and all(len(rows) == 16 for rows in populations.values()),
         "complete four original case populations")
    pairs = []
    report["snapshot_relation_pairs"] = pairs
    specifications = [("cross-backend", "native/"+side, "reference/"+side)
                      for side in ("a", "b")]
    specifications += [("native-cold-stability", "native/a", "native/b"),
                       ("reference-cold-stability", "reference/a", "reference/b")]
    for kind, left_label, right_label in specifications:
        for index, name in enumerate(names):
            left, right = populations[left_label][index], populations[right_label][index]
            need(left["view"]["name"] == right["view"]["name"] == name,
                 "original ordered case name on both sides")
            delta = original.differences(left["view"], right["view"])
            pair = dict(schema="heptatorch.permute-version.original-pure-projection-pair.v1",
                        kind=kind, ordinal=index, name=name, left=left_label, right=right_label,
                        complete_left_original_case=left["case_fact"],
                        complete_right_original_case=right["case_fact"],
                        complete_left_partial_projection=left["view"],
                        complete_right_partial_projection=right["view"],
                        equal_within_snapshot_relation_scope=not delta,
                        complete_differences=delta, difference_count=len(delta),
                        complete_original_comparator_replayed=False,
                        NativeEvidence_Owner_CAS_replayed=False,
                        original_failure_status_unchanged=True, full_PyTorch_qualification=False)
            pair_fact = save(args.output/"pairs"/(str(len(pairs)).zfill(2)+"-"+kind+"-"+name+".json"), pair)
            brief = dict(kind=kind, ordinal=index, name=name, left=left_label, right=right_label,
                         equal_within_snapshot_relation_scope=not delta,
                         difference_count=len(delta), complete_pair=pair_fact)
            delta_raw = encode(delta)
            brief["complete_difference_identity"] = identity(delta_raw)
            if len(delta_raw) <= 8192:
                brief["complete_differences"] = delta
            else:
                brief["console_difference_is_index_only"] = True
            pairs.append(brief)
    need(len(pairs) == 64, "all32 cross-backend and both16 cold snapshot/relation pairs")
    # Retest the physical originals after all pure projections, without any
    # mutable alias to case objects or unverified replacement.
    for row in complete_cases:
        fact = row["complete_original_case"]
        whole(Path(fact["path"]), MEMBER_CAP, fact["identity"])
    report.update(
        status=PROJECT_STATUS, complete_original_case_count=64,
        exact_pure_snapshot_relation_pair_count=64,
        cross_backend_snapshot_relation_pairs=32,
        native_cold_snapshot_relation_pairs=16, reference_cold_snapshot_relation_pairs=16,
        equal_snapshot_relation_pairs=sum(row["equal_within_snapshot_relation_scope"] for row in pairs),
        unequal_snapshot_relation_pairs=sum(not row["equal_within_snapshot_relation_scope"] for row in pairs),
        complete_difference_leaves=sum(row["difference_count"] for row in pairs),
        actual_original_pure_projection_calls=sum(row["snapshot_count"]+row["relation_count"]
                                                 for row in complete_cases),
        all_original_case_files_unchanged=True)


def emit(path, report):
    raw, fact = whole(path, MEMBER_CAP)
    if len(raw) > CONSOLE_CAP:
        value = dict(schema="heptatorch.permute-version.original64-complete-report-index.v1",
                     status=report["status"], complete_report=fact, console_is_index_only=True,
                     complete_report_retained=True, original_failure_status_unchanged=True,
                     NativeEvidence_Owner_CAS_replayed=False, actual_native=False, actual_Torch=False,
                     complete_original_case_count=report.get("complete_original_case_count"),
                     unequal_snapshot_relation_pairs=report.get("unequal_snapshot_relation_pairs"),
                     complete_difference_leaves=report.get("complete_difference_leaves"),
                     complete_primary_error=report.get("complete_primary_error"),
                     complete_retention_errors=report["complete_retention_errors"])
        path = path.with_name("complete-report-console-index.json")
        save(path, value, SOURCE_CAP)
        raw, fact = whole(path, SOURCE_CAP)
    count = (len(raw)+PART-1)//PART
    print(MARKER+json.dumps(dict(kind="begin", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)
    for ordinal in range(count):
        part = raw[ordinal*PART:(ordinal+1)*PART]
        print(MARKER+json.dumps(dict(kind="part", name=path.name, ordinal=ordinal,
                                    offset=ordinal*PART, identity=identity(part),
                                    base64=base64.b64encode(part).decode("ascii")),
                               sort_keys=True), flush=True)
    print(MARKER+json.dumps(dict(kind="end", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)

def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--self-sha256", required=True)
    parser.add_argument("--mode", choices=("source", "project"), required=True)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--source-report", type=Path)
    parser.add_argument("--recovery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated non-optimized CPython3.12")
    need(not os.environ.get("GH_TOKEN"), "no HTTP token in local source/projection process")
    root = args.repository.resolve(strict=True)
    args.output = args.output.absolute()
    need(args.output.resolve() == args.output and not args.output.exists()
         and root != args.output and root not in args.output.parents,
         "fresh canonical output outside repository")
    args.output.mkdir(parents=True)
    report = dict(schema="heptatorch.permute-version.original64-case-diagnostic.v1",
                  mode=args.mode, status="FAIL_SOURCE" if args.mode == "source" else "FAIL_DIAGNOSTIC",
                  actual_CPython=True, actual_HTTP=False, actual_native=False, actual_Torch=False,
                  complete_original_comparator_replayed=False, NativeEvidence_Owner_CAS_replayed=False,
                  original_suite_rerun=False, original_case_functions_modified=False,
                  original_54_comparator_modified=False, numerical_tolerance_changed=False,
                  source_prediction_used_as_verdict=False, original_failure_status_unchanged=True,
                  prior_25_selector_readback_status="FAIL_RECOVERY",
                  full_original_qualification_revalidated=False, canonical_contract_admission=False,
                  full_PyTorch_qualification=False, complete_retention_errors=[],
                  primary_present=False, complete_primary_error=None)
    primary = None
    context = None
    try:
        context = load_context(root, args.self_sha256)
        report["program"] = context["program"]
        report["fixed_inputs"] = FIXED
        report["complete_fixed_physical_inputs"] = context["facts"]
        report["compiled_python"] = context["compiled"]
        report["unchanged_original_pure_functions"] = context["pure"]
        if args.mode == "source":
            need(args.source_report is None and args.recovery is None, "source-only has no artifact inputs")
            source(context, args, report)
        else:
            need(args.source_report is not None and args.recovery is not None,
                 "actual source and bounded recovery paths required")
            project(context, args, report)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_primary_error"] = error_record(error)
    finally:
        if context is not None:
            try:
                for pin in FIXED:
                    raw, unused_fact = whole(root/pin["path"], SOURCE_CAP, pin)
                    need(raw == context["bodies"][pin["path"]], "whole fixed source remains unchanged")
                whole(Path(__file__), SOURCE_CAP, context["program"]["identity"])
                report["all_complete_source_inputs_unchanged"] = True
            except BaseException as error:
                report["complete_retention_errors"].append(dict(stage="final-complete-source-readback",
                                                               complete_error=error_record(error)))
                if primary is None:
                    primary = error
                    report["primary_present"] = True
                    report["complete_primary_error"] = error_record(error)
                    report["status"] = "FAIL_SOURCE_RETENTION"
        output = args.output/("source-report.json" if args.mode == "source" else "case-diagnostic-report.json")
        try:
            save(output, report, MEMBER_CAP)
        except BaseException as error:
            # All raw case, pair, and projection files remain in the artifact.
            # A retention failure is a failure, never an empty successful report.
            if primary is not None:
                error.add_note("earlier complete failure: "+repr(primary))
            raise
        emit(output, report)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
