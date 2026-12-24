#!/usr/bin/env python3
"""Run the byte-unchanged original32 controls, then focused offline diagnostic controls."""
import argparse
import base64
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types
import warnings
import zipfile

def bootstrap(args):
    root = Path(args.repository).absolute()
    request = Path(args.input).absolute()
    raw = request.read_bytes()
    if len(raw) > (1 << 20) or hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("fixed diagnostic controls input")
    value = json.loads(raw)
    pin = value["sources"]["offline_entry"]
    source = (root / pin["path"]).read_bytes()
    observed = dict(bytes=len(source), sha256=hashlib.sha256(source).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(source)).encode("ascii") + b"\0" + source).hexdigest())
    if observed != {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete fixed offline support source")
    module = types.ModuleType("fixed_mean_failure_diagnostic_support_SOURCE")
    module.__file__ = str(root / pin["path"])
    sys.modules[module.__name__] = module
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def run_original32(S, value, bodies, output):
    fixture = output / "original32-materialized-source"
    fixture.mkdir()
    request = S.decode(bodies["original_request"])
    source_roles = {"program": "diagnostic_reader", "controls": "original_controls",
                    "prior_input": "prior_input", "prior_program": "prior_program",
                    "prior_workflow": "prior_workflow"}
    for role, source_role in source_roles.items():
        pin = request["sources"][role]
        raw = bodies[source_role]
        if role == "program":
            pin.update(S.identity(raw))
        S.need(S.identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
               "ORIGINAL32_COMPLETE_DERIVED_SOURCE_PIN")
        path = fixture / pin["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        S.write(path, raw)
    request_path = fixture / "continuation/actual_collector_terminal_recovery_v1/mean-comparison-reader-immutable-parts-v1/session-request.json"
    request_raw = S.encode(request)
    S.write(request_path, request_raw)
    old_cwd, old_workspace = Path.cwd(), os.environ["GITHUB_WORKSPACE"]
    try:
        os.environ["GITHUB_WORKSPACE"] = str(fixture)
        os.chdir(fixture)
        controls = S.load_module(fixture, request["sources"]["controls"], bodies["original_controls"],
                                 "byte_unchanged_original32_mean_SOURCE")
        result = controls.run(types.SimpleNamespace(repository=str(fixture), request=str(request_path),
            request_sha256=S.identity(request_raw)["sha256"], output=str(output / "original32")))
        S.need(result["status"] == controls.PASS and result["control_count"] == 32
               and result["complete_primary"] is None
               and result["actual_network"] is False and result["archive_session_opened"] is False,
               "ALL_UNCHANGED_ORIGINAL32_CONTROLS_ACTUALLY_PASSED")
        report_raw, report_fact = S.whole(output / "original32/source-report.json", 1 << 20)
        return dict(status=result["status"], controls=32, source_report=report_fact,
            source_report_identity=S.identity(report_raw), materialized_request=S.identity(request_raw),
            original_controls_identity=S.identity(bodies["original_controls"]),
            tested_diagnostic_reader_identity=S.identity(bodies["diagnostic_reader"]),
            original32_source_bytes_unchanged=True, actual_network=False,
            archive_session_opened=False, actual_native=False, qualification=False)
    finally:
        os.chdir(old_cwd)
        os.environ["GITHUB_WORKSPACE"] = old_workspace

def make_outer(inner, member, others=(), compression=zipfile.ZIP_STORED, nested_kind=stat.S_IFREG):
    output = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(output, "w") as archive:
            for name, body, kind in [(member, inner, nested_kind)] + list(others):
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = (kind | 0o600) << 16
                info.compress_type = compression
                archive.writestr(info, body)
    return output.getvalue()

def mutate_first_header(raw, compression=None, compressed_size=None):
    changed = bytearray(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        first = archive.infolist()[0]
        central = archive.start_dir
        local = first.header_offset
    if changed[central:central + 4] != b"PK\x01\x02" or changed[local:local + 4] != b"PK\x03\x04":
        raise ValueError("synthetic first ZIP header")
    if compression is not None:
        struct.pack_into("<H", changed, central + 10, compression)
        struct.pack_into("<H", changed, local + 8, compression)
    if compressed_size is not None:
        struct.pack_into("<L", changed, central + 20, compressed_size)
    return bytes(changed)

def corrupt_member_body(raw, name):
    changed = bytearray(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        item = archive.getinfo(name)
        name_bytes, extra_bytes = struct.unpack_from("<HH", raw, item.header_offset + 26)
        offset = item.header_offset + 30 + name_bytes + extra_bytes
        if item.file_size == 0 or item.compress_type != zipfile.ZIP_STORED:
            raise ValueError("nonempty stored synthetic CRC input")
        changed[offset] ^= 1
    return bytes(changed)

def run(args):
    S = bootstrap(args)
    guard = S.offline_guard()
    root, value, bodies, facts = S.load_package(args.repository, args.input, args.input_sha256)
    S.need(root / value["sources"]["diagnostic_controls"]["path"] == Path(__file__).resolve(strict=True),
           "ACTUAL_FIXED_DIAGNOSTIC_CONTROLS")
    output = S.fresh_output(args.output, root)
    (output / "focused-inputs").mkdir()
    (output / "focused-results").mkdir()
    report = dict(schema="heptatorch.mean-failure-diagnostic.offline-source.v1",
        status="ENTERED", fixed_sources=facts, original32=None, focused_controls=[],
        focused_control_count=0, primary=None, network_guard=guard,
        actual_network=False, actual_native=False, qualification=False, archive_session_opened=False)
    try:
        report["patch"] = S.verify_patch(value, bodies)
        report["original32"] = run_original32(S, value, bodies, output)
        original = S.load_module(root, value["sources"]["original_reader"], bodies["original_reader"],
                                 "original_mean_core_focused_SOURCE")
        core = S.load_module(root, value["sources"]["diagnostic_reader"], bodies["diagnostic_reader"],
                             "diagnostic_mean_core_focused_SOURCE")
        old_controls = S.load_module(root, value["sources"]["original_controls"], bodies["original_controls"],
                                     "unchanged_mean_controls_fixture_helpers_SOURCE")
        S.need(core.same_value(original.FIXED_CONTRACT, core.FIXED_CONTRACT)
               and len(core.FIXED_CONTRACT["source_names"]) == 32, "ALL_ORIGINAL_CONTRACT_FIELDS_UNCHANGED")
        fixture_bodies, fixture_prior, targets = old_controls.synthetic_originals(
            core, S.decode(bodies["prior_input"]))
        valid_zip = old_controls.make_zip(core, fixture_bodies, targets)
        def expected(raw):
            return {key: S.identity(raw)[key] for key in ("bytes", "sha256")}
        def source_input(raw, selected_targets=None, extra=None):
            return S.encode(dict(explicit_synthetic_SOURCE=True, ZIP_base64=base64.b64encode(raw).decode("ascii"),
                                 targets=selected_targets, extra=extra))
        def add(name, raw, action):
            ordinal = len(report["focused_controls"])
            input_fact = S.write(output / "focused-inputs" / ("%02d.bin" % ordinal), raw)
            result = action()
            record = dict(name=name, status="PASS", input=input_fact, result=result,
                          actual_CPython=True, explicit_synthetic_SOURCE=True,
                          actual_network=False, actual_native=False, qualification=False)
            result_fact = S.write(output / "focused-results" / ("%02d.json" % ordinal), S.encode(record))
            report["focused_controls"].append(dict(name=name, status="PASS", input=input_fact,
                                                   result=result_fact, value=record))
        def refusal(raw, selected_targets, expected_code, first_failed=None, total_failed=False, digest=None):
            fact = expected(raw) if digest is None else digest
            observed = []
            diagnostic = {}
            for module in (original, core):
                try:
                    if module is core:
                        module.unpack_bundle(raw, fact, selected_targets, diagnostics=diagnostic)
                    else:
                        module.unpack_bundle(raw, fact, selected_targets)
                except module.ReaderError as error:
                    observed.append(str(error))
                else:
                    raise S.DiagnosticError("MISSING_ORIGINAL_OR_PATCHED_REFUSAL")
            S.need(observed == [expected_code, expected_code], "EXACT_ORIGINAL_AND_PATCHED_REFUSAL_EQUAL")
            if expected_code == "WHOLE_ARCHIVE_IDENTITY_MISMATCH":
                S.need(diagnostic["complete_central_directory_headers"] is None
                       and diagnostic["current_target"] is None, "NO_HEADERS_CLAIMED_BEFORE_ARCHIVE_CHECK")
            else:
                S.need(len(diagnostic["complete_central_directory_headers"]) == 10,
                       "ALL_TEN_CENTRAL_HEADERS_RETAINED")
                current = diagnostic["current_target"]
                if total_failed:
                    S.need(current["size_or_compression_guard"]["state"] == "passed"
                           and current["total_guard"]["state"] == "failed-original-guard"
                           and current["total_guard"]["candidate_total_bytes"] > core.MAX_TARGET_TOTAL,
                           "TOTAL_REFUSAL_AFTER_MEMBER_GUARD_NOT_CONFLATED")
                else:
                    S.need(current["size_or_compression_guard"]["state"] == "failed-original-guard"
                           and current["size_or_compression_guard"]["first_failed_predicate"] == first_failed
                           and current["total_guard"]["state"] == "not-reached-for-current-target"
                           and current["total_guard"]["candidate_total_bytes"] is None,
                           "FAILED_MEMBER_PREDICATE_AND_NOT_REACHED_CURRENT_TOTAL")
            return dict(original_code=observed[0], patched_code=observed[1], diagnostics=diagnostic)
        def positive():
            before = original.unpack_bundle(valid_zip, expected(valid_zip), targets)
            diagnostic = {}
            after = core.unpack_bundle(valid_zip, expected(valid_zip), targets, diagnostics=diagnostic)
            S.need(before == after and diagnostic["completed_targets"] == 10
                   and diagnostic["failure"] is None and diagnostic["current_target"]["total_guard"]["state"] == "passed",
                   "UNCHANGED_VALID_RESULTS_AND_COMPLETE_DIAGNOSTICS")
            return dict(complete_original_results_equal=True, diagnostics=diagnostic)
        add("unchanged-positive-results-and-complete-headers", source_input(valid_zip, targets), positive)
        for name, target_index, bad_limit, predicate in (
                ("member-byte-limit-and-current-total-not-reached", 1, len(fixture_bodies[targets[1]["role"]]) - 1,
                 "0 <= item.file_size <= limit"),
                ("non-int-limit-original-refusal", 0, True, "type(limit) is int"),
                ("negative-limit-original-refusal", 0, -1, "limit >= 0")):
            changed_targets = copy.deepcopy(targets)
            changed_targets[target_index]["limit"] = bad_limit
            add(name, source_input(valid_zip, changed_targets),
                lambda t=changed_targets, p=predicate: refusal(valid_zip, t, "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION", p))
        unsupported = mutate_first_header(valid_zip, compression=99)
        add("unsupported-compression-exact-original-refusal", source_input(unsupported, targets),
            lambda: refusal(unsupported, targets, "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION",
                            "item.compress_type in (ZIP_STORED, ZIP_DEFLATED)"))
        oversized_compressed = mutate_first_header(valid_zip, compressed_size=len(valid_zip) + 1)
        add("compressed-range-exact-original-refusal", source_input(oversized_compressed, targets),
            lambda: refusal(oversized_compressed, targets, "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION",
                            "0 <= item.compress_size <= archive_bytes"))
        large_body = b"x" * 7000000
        large_targets = [dict(target, identity=None, limit=len(large_body)) for target in targets]
        large_zip = old_controls.make_zip(core, {x["role"]: large_body for x in targets},
                                         large_targets, compression=zipfile.ZIP_DEFLATED)
        add("total-guard-refusal-is-distinct-and-executed", source_input(large_zip, large_targets),
            lambda: refusal(large_zip, large_targets, "TEN_TARGET_TOTAL_BYTE_BOUND", total_failed=True))
        bad_digest = dict(expected(valid_zip), sha256="0" * 64)
        add("archive-identity-refusal-does-not-claim-headers", source_input(valid_zip, targets, bad_digest),
            lambda: refusal(valid_zip, targets, "WHOLE_ARCHIVE_IDENTITY_MISMATCH", digest=bad_digest))
        inner = b"explicit offline synthetic nested archive bytes\n"
        member = S.NESTED_MEMBER
        outer = make_outer(inner, member, [("source/kept.bin", b"not consumed\n", stat.S_IFREG)])
        def outer_positive(raw=outer):
            nested, audit = S.read_nested(raw, expected(raw), expected(inner), member)
            S.need(nested == inner and len(audit["complete_central_directory_headers"]) == 2
                   and audit["other_member_bodies_read"] == 0
                   and audit["other_member_body_CRCS_verified"] is False
                   and audit["selected_CRC_verified"] is True, "ONLY_EXACT_NESTED_BYTES_CONSUMED")
            return audit
        add("outer-exact-target-whole-CRC-and-other-bodies-unread", source_input(outer), outer_positive)
        untouched = corrupt_member_body(outer, "source/kept.bin")
        add("nonselected-body-CRC-not-falsely-claimed", source_input(untouched),
            lambda: outer_positive(untouched))
        def outer_refusal(raw, code, inner_fact=None, outer_fact=None):
            try:
                S.read_nested(raw, expected(raw) if outer_fact is None else outer_fact,
                              expected(inner) if inner_fact is None else inner_fact, member)
            except S.DiagnosticError as error:
                S.need(str(error) == code, "EXACT_OUTER_SOURCE_REFUSAL")
                return dict(code=code)
            raise S.DiagnosticError("MISSING_OUTER_SOURCE_REFUSAL")
        bad_outer = dict(expected(outer), sha256="0" * 64)
        add("outer-digest-refusal-before-member", source_input(outer, extra=bad_outer),
            lambda: outer_refusal(outer, "EXACT_OUTER_ARCHIVE_IDENTITY", outer_fact=bad_outer))
        bad_inner = dict(expected(inner), sha256="0" * 64)
        add("inner-digest-refusal", source_input(outer, extra=bad_inner),
            lambda: outer_refusal(outer, "NESTED_COMPLETE_SHA256", inner_fact=bad_inner))
        wrong_size = dict(expected(inner), bytes=len(inner) + 1)
        add("inner-exact-size-refusal", source_input(outer, extra=wrong_size),
            lambda: outer_refusal(outer, "NESTED_EXACT_SIZE_AND_SUPPORTED_COMPRESSION", inner_fact=wrong_size))
        wrong_name = make_outer(inner, "other/" + member)
        add("no-nested-path-suffix-substitution", source_input(wrong_name),
            lambda: outer_refusal(wrong_name, "ONE_EXACT_RETAINED_NESTED_MEMBER"))
        duplicate = make_outer(inner, member, [(member, inner, stat.S_IFREG)])
        add("duplicate-outer-target-refusal", source_input(duplicate),
            lambda: outer_refusal(duplicate, "OUTER_DUPLICATE_PATH"))
        unsafe = make_outer(inner, member, [("../escape", b"x", stat.S_IFREG)])
        add("unsafe-nonselected-header-refusal", source_input(unsafe),
            lambda: outer_refusal(unsafe, "OUTER_HEADER_PATH"))
        symlink = make_outer(inner, member, nested_kind=stat.S_IFLNK)
        add("symlink-outer-target-refusal", source_input(symlink),
            lambda: outer_refusal(symlink, "OUTER_HEADER_REGULAR_OR_DIRECTORY"))
        bad_crc = corrupt_member_body(outer, member)
        add("selected-nested-CRC-refusal", source_input(bad_crc),
            lambda: outer_refusal(bad_crc, "OUTER_SELECTED_READ_OR_CRC_FAILED"))
        outer_method = mutate_first_header(outer, compression=99)
        add("outer-target-unsupported-compression-refusal", source_input(outer_method),
            lambda: outer_refusal(outer_method, "NESTED_EXACT_SIZE_AND_SUPPORTED_COMPRESSION"))
        S.need(len(report["focused_controls"]) == 19
               and len({x["name"] for x in report["focused_controls"]}) == 19,
               "ALL19_DISTINCT_FOCUSED_DIAGNOSTIC_CONTROLS")
        S.need(guard["blocked_events"] == [], "NO_ACTUAL_NETWORK_OR_SUBPROCESS_ATTEMPTS")
        unused_root, unused_value, after_bodies, after_facts = S.load_package(
            args.repository, args.input, args.input_sha256)
        S.need(after_bodies == bodies and after_facts == facts, "ALL_PACKAGE_SOURCES_PHYSICALLY_UNCHANGED")
        report["fixed_sources_after"] = after_facts
        report["focused_control_count"] = len(report["focused_controls"])
        report["status"] = "PASS_UNCHANGED32_AND19_FOCUSED_OFFLINE_DIAGNOSTIC_CONTROLS"
    except BaseException as error:
        report["status"] = "FAIL_CLOSED_OFFLINE_DIAGNOSTIC_CONTROLS"
        report["primary"] = dict(type=type(error).__name__,
            code=str(error), traceback="".join(traceback.format_exception(error)))
    raw = S.encode(report)
    S.write(output / "source-report.json", raw)
    print(json.dumps(dict(status=report["status"], report_identity=S.identity(raw),
        original_controls=report["original32"]["controls"] if report["original32"] is not None else 0,
        focused_controls=report["focused_control_count"], primary=report["primary"],
        actual_network=False, archive_session_opened=False, actual_native=False, qualification=False),
        sort_keys=True), flush=True)
    return 0 if report["primary"] is None else 1

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    return run(parser.parse_args())

if __name__ == "__main__":
    raise SystemExit(main())
