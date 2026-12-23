#!/usr/bin/env python3
"""Bind whole actual source evidence; every current gate still executes in this native job."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native-activation-v1/"
TARGETS = json.loads(r'''{"owner_source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-input.json","blob_sha":"73da5917cc16d749919c8dd58140707a1255aca4","bytes":39431,"sha256":"8fe323db6890fe5240c64b1d9e0752190374dbe291df6d9704c67acde9391439"},"pipeline_source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/pipeline-source-input.json","blob_sha":"e83013d0e4273fab93209d5c360057fe0f57fa22","bytes":120484,"sha256":"892fb30d8203be11cbe748e24d861d005c87ca4d79c23c6c623cf759c472c725"},"build_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json","blob_sha":"3acfe5f004f2d4892a2b99f61b906941a63a6d90","bytes":145292,"sha256":"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36"},"canonical_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"},"standalone_collector_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py","blob_sha":"c60d04c84283b7b0da9168734f24249d58cea225","bytes":102560,"sha256":"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e"},"standalone_collector_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source-input.json","blob_sha":"155c9705f27d359c5f5b08b578e63f01ec5af182","bytes":201107,"sha256":"3650c2ceb7f9ff1a8d4bd8c015ce39f3fae21cb27c1549f85a6f099a3b3b69af"},"native_layout_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source_collectors.py","blob_sha":"4498f33af2659ef76243cb4f32d2dc326e99dea1","bytes":104524,"sha256":"dd69043ef9879c25299990f467f4005d8a54e78a8faa7d6c1620ed57937b8171"},"native_layout_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source-input.json","blob_sha":"4fe090bdaac368560f1de8492a1bd61c5dc63f45","bytes":201717,"sha256":"ab422098dafa2f1ab97a0dd26e321453cb07eeda3b3e4e1bb8ea977ce67ac0ca"},"native_layout_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/derivation-native-source-layout.json","blob_sha":"dfc35dcb05b448f1716daad0f952042f70300dfa","bytes":394377,"sha256":"5aaaf43a291a33575d288a9c149b4ff699066da0609fed25eca1fab65e68a714"},"diagnostic_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/diagnostics/fixed-input.json","blob_sha":"a389132c97076604f820c21bf2840a4d058fa0fd","bytes":46389,"sha256":"1b88d72643579995eaa035a1a813d22b21883a35c5a8e365c0bac3ea47030303"}}''')
CONTRACTS = json.loads(r'''{"owner":{"schema":"heptatorch.scalar-index-owner-repair.actual-source-admission.v1","status":"PASS_ACTUAL_SCALAR_INDEX_OWNER_CPYTHON_SOURCE_ONLY","equal":{"actual_CPython":true,"actual_HIA_compiler":false,"actual_native":false,"actual_Torch":false,"primary_present":false,"complete_source_input_count":99,"compiled_python_input_count":11,"portable_rejection_control_count":9,"source_classifier_control_count":76,"source_classifier_positive_count":7,"source_classifier_fallback_count":69,"original_plan_pin_boundary_control_count":10,"full_PyTorch_qualification":false,"source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-input.json","blob_sha":"73da5917cc16d749919c8dd58140707a1255aca4","bytes":39431,"sha256":"8fe323db6890fe5240c64b1d9e0752190374dbe291df6d9704c67acde9391439"}}},"pipeline":{"schema":"heptatorch.scalar-index-owner-repair.actual-pipeline-source.v1","status":"PASS_ACTUAL_OWNER_SUCCESSOR_PIPELINE_SOURCE_ONLY","equal":{"actual_CPython":true,"actual_HIA_compiler":false,"actual_native":false,"actual_Torch":false,"primary_present":false,"complete_retention_errors":[],"complete_input_count":416,"compiled_python_count":139,"actual_imported_helper_count":7,"same_job_original_owner_source_controls":95,"input_rejection_control_count":2,"complete_parent_routes":256,"complete_current_owner_routes":64,"unchanged_units":63,"numerical_qualification_transferred":false,"full_PyTorch_qualification":false,"pipeline_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/pipeline-source-input.json","blob_sha":"e83013d0e4273fab93209d5c360057fe0f57fa22","bytes":120484,"sha256":"892fb30d8203be11cbe748e24d861d005c87ca4d79c23c6c623cf759c472c725"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json","blob_sha":"3acfe5f004f2d4892a2b99f61b906941a63a6d90","bytes":145292,"sha256":"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36"}}},"canonical":{"schema":"heptatorch.scalar-index-owner-repair.public-source-controls.v1","status":"PASS_SOURCE_IMPORT_CONTROLS_ONLY","equal":{"actual_CPython":true,"actual_HIA_compiler":false,"actual_native":false,"actual_Torch":false,"primary_present":false,"Runtime_instantiated":false,"Tensor_operations_executed":false,"complete_unique_input_paths":552,"original_full_package_import_controls":5,"actual_class_source_checks":44,"source_rejection_control_count":13,"scalar_behavior_source_controls":75,"terminal_owner_provenance_source_controls":14,"numerical_qualification_claimed":false,"complete_fixture_identity":{"blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"}}},"collectors":{"schema":"heptatorch.scalar-index-owner-repair.seven-collector-source.v1","status":"PASS_ACTUAL_OWNER_SUCCESSOR_SEVEN_COLLECTOR_SOURCE_ONLY","equal":{"actual_CPython":true,"source_only":true,"actual_HIA_compiler":false,"actual_native":false,"actual_Torch":false,"primary_present":false,"complete_retention_errors":[],"numerical_tensor_math_performed":false,"numerical_modes_invoked":false,"source_only_qualification_transferred":false,"full_PyTorch_qualification":false,"source_checker":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py","blob_sha":"c60d04c84283b7b0da9168734f24249d58cea225","bytes":102560,"sha256":"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e"},"source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source-input.json","blob_sha":"155c9705f27d359c5f5b08b578e63f01ec5af182","bytes":201107,"sha256":"3650c2ceb7f9ff1a8d4bd8c015ce39f3fae21cb27c1549f85a6f099a3b3b69af"}}},"diagnostics":{"schema":"heptatorch.unified7.stopped-failure.actual-source-controls.v1","status":"PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY","equal":{"actual_CPython":true,"source_only":true,"actual_file_IO":true,"actual_native":false,"actual_Torch":false,"actual_HIA":false,"actual_Runtime_constructed":false,"actual_Tensor_operations":false,"actual_native_Owner":false,"native_requests_sent":false,"numerical_qualification_granted":false,"old_failure_reclassified":false,"complete_primary":null,"complete_errors":[],"actual_consumer_controls":28,"actual_unchanged_emitter_controls":2,"whole_current_workflow_programs_match_manifest":true}},"native_layout":{"schema":"heptatorch.scalar-index-owner-repair.actual-native-layout-source.v1","status":"PASS_ACTUAL_OWNER_NATIVE_LAYOUT_AND_READBACK_SOURCE_ONLY","equal":{"actual_CPython":true,"actual_native":false,"actual_Torch":false,"actual_HIA_compiler":false,"full_PyTorch_qualification":false,"numerical_qualification_claimed":false,"source_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source_collectors.py","blob_sha":"4498f33af2659ef76243cb4f32d2dc326e99dea1","bytes":104524,"sha256":"dd69043ef9879c25299990f467f4005d8a54e78a8faa7d6c1620ed57937b8171"},"source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source-input.json","blob_sha":"4fe090bdaac368560f1de8492a1bd61c5dc63f45","bytes":201717,"sha256":"ab422098dafa2f1ab97a0dd26e321453cb07eeda3b3e4e1bb8ea977ce67ac0ca"},"readback_controls_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/helper-region-boundary-v1/source_readback_controls.py","blob_sha":"eeafb727e2df8d120b32dce6d025ebba7ce0095b","bytes":17561,"sha256":"47e50a7b818a2a8309f9766ab5cec0c3404f5059cba862ea7fafa5dbdf48e4d4"},"readback_source_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/derivation-native-readbacks.json","blob_sha":"f384b9a07c5db06ae6304ff28e1acaf5b3e6bfa7","bytes":143101,"sha256":"4df7d332a4711b366cfb7f0cbd78b786354b6b30bd3f12c5eb27fcc9a1793717"},"actual_SOURCE_processes":7,"distinct_original_collector_programs":6,"actual_original_smokes":6,"original_serialization_controls":96,"current_adapter_controls":21,"current_fixture_controls":16,"current_readback_provenance_controls":42,"original_native_readback_SOURCE_programs":2,"original_Owner_CAS_journal_frame_EOF_predicates_unchanged":true,"current_integer_axis_parser_included":true,"prior_numerical_qualification_transferred":false,"source_reports_copied_or_relocated":false,"complete_retention_errors":[],"primary_present":false,"exact_helper_region_boundary_controls":5,"complete_helper_region_boundary":{"original_region":{"blob_sha":"47a3801dae67c04ccc07dd8253c6184a87a42a70","bytes":2587,"sha256":"ff8f7ff8bb8b8228f8e0289329c8ec0f2317018b80fb2278205a8d493043c98c"},"helper_body":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"exact_original_separator":{"blob_sha":"8b137891791fe96927ad78e64b0aad7bded08bdc","bytes":1,"sha256":"01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b"},"complete_join_regions":{"core":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"public":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"reduction":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"}}}}}}''')
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")

def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def fixed(root, pin):
    need(type(pin) is dict and set(pin) == set(PIN_FIELDS),
         "one complete four-field physical evidence pin")
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts
         and str(relative) == pin["path"] and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= (1 << 24), "bounded explicit evidence pathname")
    return whole(root / relative, pin, 1 << 24)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.absolute(), args.output.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    need(root == root.resolve(strict=True) == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[4],
         "the complete current immutable checkout")
    need(not output.exists() and output.parent == output.parent.resolve(strict=True)
         and not output.is_relative_to(root), "fresh separate activation output")
    output.mkdir()
    report = dict(schema="heptatorch.scalar-index-owner-repair.native-source-activation.v1",
        status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
        actual_HIA_compiler=False, full_PyTorch_qualification=False,
        prior_numerical_qualification_transferred=False,
        fresh_same_job_gates_required=True, complete_actual_source_reports=[],
        whole_report_visibility_only=True, indexed_child_bodies_not_claimed_read=True,
        complete_retention_errors=[], primary_present=False)
    primary = None
    try:
        input_path = args.input.absolute()
        need(input_path == root / PREFIX / "activation-input.json",
             "the one fixed native activation input pathname")
        input_raw, input_fact = whole(input_path, limit=1 << 24)
        need(input_fact["identity"]["sha256"] == args.input_sha256,
             "whole caller-bound activation input")
        value = decode(input_raw)
        need(value["schema"] == "heptatorch.scalar-index-owner-repair.native-activation-input.v1"
             and value["targets"] == TARGETS and value["actual_report_contracts"] == CONTRACTS,
             "the exact current source/build/profile and all six report contracts")
        need(value["status"] == "ACTIVE_WITH_COMPLETE_SOURCE_PARENTS_AND_FRESH_SAME_JOB_GATES"
             and value["native_activation_enabled"] is True,
             "HELD candidate cannot launch native qualification")
        need(value["fresh_same_job_gates_required"] is True
             and value["source_success_is_native_success"] is False
             and value["prior_numerical_qualification_transferred"] is False,
             "source evidence never transfers numerical qualification")
        need(set(value["actual_source_reports"]) == set(CONTRACTS),
             "all six distinct complete actual source evidence roles")
        loaded = []
        for key, target in TARGETS.items():
            body, fact = fixed(root, target)
            loaded.append((target, body))
        program_raw, program_fact = fixed(root, value["program"])
        need(root / value["program"]["path"] == Path(__file__).resolve(strict=True),
             "whole invoked activation program")
        loaded.append((value["program"], program_raw))
        for role, contract in CONTRACTS.items():
            entry = value["actual_source_reports"][role]
            need(type(entry) is dict and set(entry) == {"report", "origin", "visibility"},
                 "complete explicit actual SOURCE report and origin")
            need(entry["visibility"] == "COMPLETE_ORIGINAL_REPORT_BYTES"
                 and entry["origin"]["attempt"] == 1
                 and type(entry["origin"]["run_id"]) is int
                 and type(entry["origin"]["job_id"]) is int
                 and len(entry["origin"]["head"]) == 40,
                 "explicit successful original job metadata without inherited native claims")
            body, fact = fixed(root, entry["report"])
            actual = decode(body)
            need(actual["schema"] == contract["schema"] and actual["status"] == contract["status"],
                 "successful complete actual SOURCE report: " + role)
            for name, expected in contract["equal"].items():
                need(actual[name] == expected and type(actual[name]) is type(expected),
                     "exact actual SOURCE predicate " + role + "." + name)
            if role == "diagnostics":
                need(actual["complete_source_input"]["identity"] == wanted(TARGETS["diagnostic_input"]),
                     "actual diagnostic result binds this exact current producer configuration")
            loaded.append((entry["report"], body))
            report["complete_actual_source_reports"].append(dict(
                role=role, original_report=entry["report"], original_origin=entry["origin"],
                complete_physical_readback=fact, complete_report_status=actual["status"],
                visibility=entry["visibility"], nested_index_only_bodies_not_claimed_read=True))
        for target, prior in loaded:
            again, unused = fixed(root, target)
            need(again == prior, "all original evidence bytes retained unchanged")
        need(whole(input_path, limit=1 << 24)[0] == input_raw,
             "complete activation declaration unchanged")
        report.update(status="PASS_FIXED_OWNER_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED",
            input=input_fact, program=program_fact, targets=TARGETS,
            complete_actual_source_report_count=6,
            current_build_fixture=TARGETS["build_fixture"],
            current_public_fixture=TARGETS["canonical_fixture"],
            current_runtime_profile_fallback=False,
            fresh_native_source_layout=TARGETS["native_layout_derivation"])
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_OR_HELD_OWNER_NATIVE_SOURCE_ACTIVATION"
        report["complete_primary"] = dict(type=type(error).__qualname__, message=str(error),
                                          traceback="".join(traceback.format_exception(error)))
    finally:
        report["primary_present"] = primary is not None
        write(output / "report.json", report)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
