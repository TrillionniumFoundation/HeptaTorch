#!/usr/bin/env python3
"""Admit and consume one complete same-run SOURCE receipt; never creates an image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "7e20c4d71f17f10ec1291854db4c805a1dd4db2cfb7c7dd680761b6c42f2f9b4":
    raise ValueError("complete same-run activation common")
C = types.ModuleType("mse3991_activation_common_entry")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def emit(rows, name):
    path = Path(os.environ[name]).absolute()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    C.need(path.resolve(strict=True) == path and temporary in path.parents
         and not path.is_symlink(), "EXACT_RUNNER_FILE_COMMAND_PATH")
    before, unused = C.E.read_regular(path.parent, path.name)
    values = []
    for key, value in rows.items():
        C.need(re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*", key)
             and type(value) in (str, int) and type(value) is not bool
             and re.fullmatch(r"[0-9a-f]+", str(value)), "BOUNDED_SCALAR_JOB_OUTPUT")
        C.need(not any(line.startswith(key + "=") for line in before.decode("utf-8").splitlines()),
               "NO_PREVIOUS_JOB_OUTPUT_OVERWRITE")
        values.append(key + "=" + str(value) + "\n")
    addition = "".join(values).encode("ascii")
    with path.open("ab") as stream:
        stream.write(addition)
        stream.flush()
        os.fsync(stream.fileno())
    after, unused = C.E.read_regular(path.parent, path.name)
    C.need(after == before + addition, "ENTIRE_RUNNER_FILE_COMMAND_READBACK")


def publish_document(git, raw, role, ctx, output, progress):
    C.need(type(raw) is bytes and 0 < len(raw) <= C.E.MAX_FILE_BYTES, "BOUNDED_COMPLETE_DOCUMENT")
    raw.decode("ascii", errors="strict")
    C.E.write_new(output / (role + ".json"), raw)
    rows = []
    for ordinal, offset in enumerate(range(0, len(raw), C.E.MAX_BLOB_BYTES)):
        piece = raw[offset:offset + C.E.MAX_BLOB_BYTES]
        expected = C.identity(piece)
        progress["pending_document_part"] = dict(role=role, ordinal=ordinal, expected=expected)
        actual = git.ensure_blob(piece)
        rows.append(dict(ordinal=ordinal, offset=offset, end=offset + len(piece), **actual))
        progress["last_complete_document_part"] = dict(role=role, part=rows[-1])
    manifest = {"schema": "heptatorch.training-unified.complete-admission-document.v1",
                "context": ctx, "role": role, "whole": C.identity(raw), "parts": rows,
                "encoding": "ordered-complete-ASCII", "native_qualification_granted": False}
    encoded = C.encode(manifest)
    C.E.write_new(output / (role + "-index.json"), encoded)
    progress["pending_document_index"] = dict(role=role, expected=C.identity(encoded))
    result = git.ensure_blob(encoded)
    progress["last_complete_document_index"] = dict(role=role, pin=result)
    return result


def read_document(git, expected, role, ctx):
    raw = C.read_blob(git, expected)
    manifest = C.decode(raw)
    C.need(manifest["schema"] == "heptatorch.training-unified.complete-admission-document.v1"
         and manifest["role"] == role and C.equal(manifest["context"], ctx)
         and manifest["encoding"] == "ordered-complete-ASCII"
         and manifest["native_qualification_granted"] is False
         and type(manifest["parts"]) is list and 1 <= len(manifest["parts"]) <= 25,
         "EXACT_SOURCE_ADMISSION_DOCUMENT")
    whole = C.pin(manifest["whole"], C.E.MAX_FILE_BYTES)
    pieces, offset = [], 0
    for ordinal, row in enumerate(manifest["parts"]):
        piece = C.read_blob(git, row)
        C.need(row["ordinal"] == ordinal and row["offset"] == offset
             and row["end"] == offset + len(piece) and piece, "ALL_ORDERED_DOCUMENT_PARTS")
        piece.decode("ascii", errors="strict")
        pieces.append(piece); offset += len(piece)
        C.need(offset <= whole["bytes"], "DECLARED_DOCUMENT_EXTENT")
    result = b"".join(pieces)
    C.need(C.identity(result) == whole, "WHOLE_ORIGINAL_ADMISSION_DOCUMENT")
    return C.decode(result), result


def exact_artifact_population(snap, spec):
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    manifest = C.decode(C.source_file(source["manifest"]))
    expected = {"public/source.json", "native/runtime.hepta", "native/manifest.json",
                "native/source-check/source-report.json", "native/qualification/owners_probe.hepta",
                "native/source-check/complete-parent3963-source/source-report.json",
                "native/source-check/complete-parent3963-source/complete-parent3960-source/source-report.json",
                "native/complete-source-facts.json", "native/qualification/complete-source-facts.json",
                "native/qualification/composition.json", "native/source.json"}
    expected.update("native/" + row["path"] for row in manifest["units"])
    C.need(len(expected) == spec["required_source_reports"]["complete_artifact_files"] == 75
           and set(snap["data"]) == expected,
           "ALL75_SOURCE_ARTIFACT_FILES_AND_NO_EXTRA_INPUT")


def receipt_output(spec, args, output):
    C.need("GH_RECEIPT_TOKEN" not in os.environ and "GH_ACTIVATION_TOKEN" not in os.environ
         and os.environ.get("GITHUB_JOB") == "source_receipts", "READONLY_RECEIPT_OUTPUT_HANDOFF")
    ctx = C.E.context(C.KIND, os.environ)
    root = C.E.directory_root(args.receipt)
    raw = C.E.read_regular(root, "complete-index.json")[0]
    terminal = C.decode(C.E.read_regular(root, "terminal.json")[0])
    index = C.decode(raw)
    expected = C.identity(raw)
    C.need(terminal["status"] == "COMPLETE_SOURCE_RECEIPT_INDEX_PUBLISHED"
         and terminal["qualification_granted"] is False and terminal["refs_written"] is False
         and terminal["index"] == expected and C.equal(terminal["context"], ctx)
         and terminal["primary_io_failure"] is None and not terminal["secondary_io_failures"]
         and not terminal.get("secondary_local_failures")
         and terminal["last_known_export_progress"]["complete_index"] == expected
         and index["schema"] == "heptatorch.ci.complete-source-receipt-index.v1"
         and C.equal(index["context"], ctx) and index["qualification_granted"] is False,
         "COMPLETE_EXPORTED_INDEX_BEFORE_JOB_OUTPUT")
    C.E.write_new(output / "receipt-output.json", C.encode({
        "schema": "heptatorch.training-unified.receipt-output-handoff.v1",
        "context": ctx, "index": expected, "complete_export_terminal": terminal,
        "qualification_granted": False}))
    return {"status": "PASS_COMPLETE_RECEIPT_OUTPUT_HANDOFF_ONLY", "index": expected,
            "qualification_granted": False}, {
        "receipt_blob": expected["blob_sha"], "receipt_bytes": expected["bytes"],
        "receipt_sha256": expected["sha256"]}


def admit(spec, args, git, ctx, output, progress):
    official = C.official(git, ctx, "admit", output)
    index_pin = C.context_pin(os.environ, "HEPTA_RECEIPT")
    index, manifest = C.read_receipt(git, index_pin, ctx)
    root = C.E.directory_root(args.input)
    C.need(root != output and root not in output.parents and output not in root.parents,
           "SEPARATE_COMPLETE_SOURCE_INPUT_AND_ADMISSION_OUTPUT")
    snap = C.E.snapshot(root, report_mode=True)
    exact_artifact_population(snap, spec)
    complete_binding = C.compare_snapshot(snap, manifest)
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_source_reports_admission")
    semantic = R.admit_reports(spec, ctx, snap, output)
    semantic["complete_artifact_binding"] = complete_binding
    semantic["transport_index"] = index_pin
    semantic["transport_manifest"] = index["manifest"]
    semantic_pin = publish_document(git, C.encode(semantic), "complete-semantic-evidence",
                                     ctx, output, progress)
    official_pin = publish_document(git, C.encode(official), "complete-official-evidence",
                                     ctx, output, progress)
    source_report = snap["data"]["native/source-check/source-report.json"]
    public_report = snap["data"]["public/source.json"]
    qualification = C.qualification(ctx, spec, source_report, public_report,
                                     index_pin, semantic_pin, official_pin)
    C.validate_qualification(qualification, ctx, spec)
    C.E.recheck(snap)
    raw = C.encode(qualification)
    C.need(len(raw) <= C.E.MAX_BLOB_BYTES, "COMPLETE_QUALIFICATION_ROOT_LIMIT")
    C.E.write_new(output / "source-qualification.json", raw)
    progress["source_qualification_expected"] = C.identity(raw)
    got = git.ensure_blob(raw)
    progress["source_qualification"] = got
    C.E.recheck(snap)
    return {"status": "PASS_COMPLETE_SAME_RUN_SOURCE_QUALIFICATION_PUBLISHED",
            "source_qualification": got, "context": ctx,
            "complete_transport_index": index_pin, "complete_semantic_evidence": semantic_pin,
            "complete_official_evidence": official_pin, "actual_SOURCE_qualified": True,
            "native_qualification_granted": False, "actual_native": False,
            "image": None, "refs_written": False}, {
        "qualification_blob": got["blob_sha"], "qualification_bytes": got["bytes"],
        "qualification_sha256": got["sha256"]}


def native_contract_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def verify_original_official(value, ctx):
    receipts = value["complete_raw_response_receipts"]
    C.need(type(receipts) is list and len(receipts) == 3, "ALL_ORIGINAL_OFFICIAL_RESPONSE_BODIES")
    data = {}
    for row in receipts:
        raw = row["complete_response_utf8"].encode("utf-8")
        C.need(C.identity(raw) == C.pin(row["complete_response"], C.E.MAX_HTTP_BYTES)
             and C.equal(C.decode(raw), row["complete_metadata"]), "WHOLE_ORIGINAL_OFFICIAL_RESPONSE")
        C.need(row["local_complete_response"] not in data, "UNIQUE_ORIGINAL_OFFICIAL_ROLE")
        data[row["local_complete_response"]] = row["complete_metadata"]
    checked = C.validate_official(ctx, "admit", data["official-run.json"],
                                  data["official-jobs.json"], data["official-artifact.json"])
    C.need(C.equal(checked, value["semantic_validation"]), "ORIGINAL_FULL_OFFICIAL_ADMISSION_REPLAY")


def consume(spec, args, git, ctx, output, progress):
    official = C.official(git, ctx, "consume", output)
    qpin = C.context_pin(os.environ, "HEPTA_QUALIFICATION")
    qraw = C.read_blob(git, qpin)
    q = C.decode(qraw)
    C.validate_qualification(q, ctx, spec)
    C.need(q["complete_transport_index"] == C.context_pin(os.environ, "HEPTA_RECEIPT"),
           "SAME_DEPENDENCY_RECEIPT_OUTPUT")
    semantic, semantic_raw = read_document(git, q["complete_semantic_evidence"],
                                          "complete-semantic-evidence", ctx)
    original_official, official_raw = read_document(git, q["complete_official_evidence"],
                                                   "complete-official-evidence", ctx)
    verify_original_official(original_official, ctx)
    C.need(semantic["schema"] == "heptatorch.training-unified.complete-same-run-source-admission.v1"
         and semantic["status"] == "PASS_COMPLETE_ORIGINAL_SOURCE_REPORTS_AND_PREDICATES"
         and C.equal(semantic["context"], ctx) and semantic["candidate_source"] == C.SOURCE
         and semantic["transport_index"] == q["complete_transport_index"]
         and semantic["actual_CPython_SOURCE_reapplied"] is True
         and semantic["actual_compiler"] is False and semantic["actual_native"] is False
         and semantic["actual_Torch"] is False and semantic["native_qualification_granted"] is False
         and semantic["image"] is None, "COMPLETE_QUALIFIED_SOURCE_SEMANTICS")
    index, manifest = C.read_receipt(git, q["complete_transport_index"], ctx)
    C.need(index["manifest"] == semantic["transport_manifest"], "QUALIFIED_WHOLE_TRANSPORT_MANIFEST")
    original_snapshot, original_binding = C.original_artifact_snapshot(
        args.original_source, manifest, index["manifest"], ctx,
        (args.source, args.public_source, output))
    exact_artifact_population(original_snapshot, spec)
    progress["qualified_original_artifact"] = original_binding
    C.E.write_new(output / "qualified-original-source-artifact.json", C.encode(original_binding))
    prior = original_snapshot["data"][q["source_report_artifact_path"]]
    prior_public = original_snapshot["data"][q["complete_public_source_report"]["path"]]
    C.need(C.identity(prior) == C.pin(q["complete_source_report"], C.E.MAX_REPORT_BYTES)
         and C.identity(prior_public) == C.pin(q["complete_public_source_report"], C.E.MAX_REPORT_BYTES)
         and semantic["native_source"]["complete_HIA_report"] == C.identity(prior)
         and semantic["public_source"]["whole_prior_report"] == C.identity(prior_public),
         "ORIGINAL_REPORTS_QUALIFICATION_AND_COMPLETE_SEMANTICS_AGREE")
    source_directory = C.E.directory_root(args.source)
    source_snapshot = C.E.snapshot(source_directory, report_mode=True)
    current_public = C.E.read_regular(C.E.directory_root(args.public_source), "source.json",
        maximum_file_bytes=C.E.MAX_REPORT_BYTES,
        remaining_tree_bytes=C.E.MAX_TREE_BYTES - source_snapshot["bytes"])[0]
    snap = {"data": {"native/" + name: raw for name, raw in source_snapshot["data"].items()}}
    snap["data"]["public/source.json"] = current_public
    exact_artifact_population(snap, spec)
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_current_source_reports")
    template_raw = C.source_file(spec["dependencies"]["native_template"])
    template, source, expected = R.hia_expected(spec)
    R.hia_report(prior, spec, expected)
    R.hia_report(snap["data"]["native/source-check/source-report.json"], spec, expected)
    preparation, normalized = R.preparation_report(snap["data"]["native/source.json"],
                                                   spec, template, source, snap)
    try:
        public = R.compare_public(prior_public, current_public, spec)
    except BaseException as error:
        detail = (getattr(error, "complete_public_source_difference", None)
                  if type(error) is R.C.ReceiptError else None)
        if (type(detail) is dict
                and set(detail) == {"schema", "difference", "whole_prior_report", "whole_current_report"}
                and detail["schema"] == "heptatorch.bound-public-source-comparison-difference.v1"
                and detail["whole_prior_report"] == C.identity(prior_public)
                and detail["whole_current_report"] == C.identity(current_public)):
            capture = {"complete_diagnostic": detail, "original_error_type": type(error).__name__,
                       "original_message_exported": False, "complete_outputs": [], "secondary_errors": []}
            progress["public_source_comparison_failure"] = capture
            diagnostic_remaining = C.E.MAX_TREE_BYTES
            for name, raw in (
                    ("public-source-prior.json", prior_public),
                    ("public-source-current.json", current_public),
                    ("public-source-difference.json", C.encode(detail))):
                row = {"path": name, "identity": C.identity(raw), "status": "WRITE_NOT_COMPLETED"}
                capture["complete_outputs"].append(row)
                try:
                    if len(raw) > C.E.MAX_REPORT_BYTES or len(raw) > diagnostic_remaining:
                        raise ValueError("original complete diagnostic tree budget")
                    diagnostic_remaining -= len(raw)
                    C.E.write_new(output / name, raw)
                    stored = C.E.read_regular(output, name,
                        maximum_file_bytes=C.E.MAX_REPORT_BYTES,
                        remaining_tree_bytes=len(raw))[0]
                    if stored != raw:
                        raise ValueError("complete public comparison diagnostic readback")
                    row["status"] = "WHOLE_WRITE_AND_READBACK_CONFIRMED"
                except BaseException as secondary:
                    capture["secondary_errors"].append({
                        "phase": "comparison-diagnostic-persistence", "path": name,
                        "error_type": type(secondary).__name__, "original_message_exported": False,
                        "complete_original_traceback_frames": [
                            {"filename": item.filename, "line": item.lineno, "function": item.name}
                            for item in traceback.extract_tb(secondary.__traceback__)]})
        raise
    path = C.ROOT / C.prior_report_path(ctx)
    C.need(not path.exists(), "FRESH_NATIVE_SOURCE_RECEIPT_PATH")
    path.parent.mkdir(parents=True, exist_ok=False)
    C.E.write_new(path, prior)
    active = C.active_contract(template, q)
    B = C.module(spec["dependencies"]["native_build"], "mse3991_final_source_admission_only")
    inputs = B.C.Inputs()
    returned = B.source_admission(active, source_directory, inputs)
    C.need(returned is q and C.equal(inputs.rows, inputs.recheck()),
           "ALL_ORIGINAL_SOURCE_ADMISSION_PREDICATES_BEFORE_ACTIVATION")
    C.E.recheck(source_snapshot)
    C.E.recheck(original_snapshot)
    C.need(native_contract_bytes(template) == template_raw,
           "ORIGINAL_NATIVE_CONTRACT_ENCODING_IS_EXACT")
    active_raw = native_contract_bytes(active)
    inverse = dict(active)
    for key in spec["activation_changes"]:
        inverse[key] = template[key]
    C.need(native_contract_bytes(inverse) == template_raw, "ENTIRE_THREE_FIELD_ACTIVATION_INVERSE")
    proof = {"schema": "heptatorch.training-unified.runtime-three-field-activation.v1",
        "context": ctx, "before": dict(complete_utf8=template_raw.decode("utf-8"), **C.identity(template_raw)),
        "after": dict(complete_utf8=active_raw.decode("utf-8"), **C.identity(active_raw)),
        "complete_changed_fields": spec["activation_changes"], "whole_inverse_equal": True,
        "qualification": qpin, "complete_public_SOURCE_comparison": public,
        "qualified_original_artifact": original_binding,
        "complete_current_preparation_inputs": normalized, "original_source_admission": returned,
        "official_dependency_revalidation": official, "native_qualification_granted": False,
        "actual_compiler": False, "actual_native": False, "refs_written": False}
    C.E.write_new(output / "complete-activation-before-and-after.json", C.encode(proof))
    C.E.write_new(output / "source-qualification.json", qraw)
    target = C.ROOT / spec["dependencies"]["native_template"]["path"]
    C.need(C.source_file(spec["dependencies"]["native_template"]) == template_raw,
           "NATIVE_TEMPLATE_STILL_EXACT_BEFORE_REPLACEMENT")
    temporary = target.parent / ("contract.same-run-" + str(ctx["run_id"])
                                  + "-" + str(ctx["run_attempt"]) + ".json")
    C.need(not temporary.exists(), "FRESH_NATIVE_CONTRACT_TEMPORARY")
    C.E.write_new(temporary, active_raw)
    progress["activation_before_replace"] = {"before": C.identity(template_raw),
        "after": C.identity(active_raw), "target": spec["dependencies"]["native_template"]["path"]}
    os.replace(temporary, target)
    readback = C.E.read_regular(target.parent, target.name)[0]
    C.need(readback == active_raw, "WHOLE_ACTIVE_NATIVE_CONTRACT_READBACK")
    installed_template = spec["dependencies"]["package_template"]
    C.need(C.source_file(installed_template) == template_raw, "PACKAGE_SOURCE_TEMPLATE_REMAINS_UNCHANGED")
    progress["active_native_contract"] = C.identity(readback)
    C.E.write_new(output / "active-native-contract.json", active_raw)
    return {"status": "PASS_EXACT_SAME_RUN_SOURCE_ACTIVATION_NEW_NATIVE_REQUIRED",
            "context": ctx, "source_qualification": qpin, "native_contract": C.identity(active_raw),
            "complete_before_after_proof": C.identity(C.encode(proof)),
            "native_execution_authorized_for_this_job": True,
            "native_qualification_granted": False, "Module_qualification_granted": False,
            "Optimizer_qualification_granted": False, "actual_native": False,
            "native_image": None, "refs_written": False}, {
        "OPTIMIZER_NATIVE_CONTRACT_SHA256": C.identity(active_raw)["sha256"]}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receipt-output", "admit", "consume"), required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--public-source", type=Path)
    parser.add_argument("--original-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = C.contract(args.contract_sha256)
    output = args.output.absolute()
    C.need(output.parent.resolve(strict=True) == output.parent and not output.exists(),
           "FRESH_ACTIVATION_OUTPUT")
    output.mkdir()
    journal = C.E.Journal(output / "complete-io-journal.jsonl")
    progress, outputs = {}, None
    git, primary = None, None
    terminal = {"schema": "heptatorch.training-unified.activation-terminal.v1",
                "phase": args.phase, "status": "FAIL_SAME_RUN_SOURCE_ACTIVATION",
                "native_qualification_granted": False, "refs_written": False}
    code = 1
    try:
        if args.phase == "receipt-output":
            C.need(args.receipt is not None and args.input is None and args.source is None
                   and args.public_source is None and args.original_source is None,
                   "EXACT_RECEIPT_OUTPUT_ARGUMENTS")
            result, outputs = receipt_output(spec, args, output)
        else:
            ctx = C.context(os.environ, args.phase)
            terminal["context"] = ctx
            token = os.environ.pop("GH_ACTIVATION_TOKEN", None)
            C.need("GH_RECEIPT_TOKEN" not in os.environ, "NO_OTHER_GIT_CREDENTIAL")
            git = C.RunGit(token, journal.append, ctx, read_only=args.phase == "consume")
            token = None
            if args.phase == "admit":
                C.need(args.input is not None and args.source is None and args.receipt is None
                       and args.public_source is None and args.original_source is None,
                       "EXACT_ADMISSION_ARGUMENTS")
                result, outputs = admit(spec, args, git, ctx, output, progress)
            else:
                C.need(args.source is not None and args.public_source is not None
                       and args.original_source is not None
                       and args.input is None and args.receipt is None, "EXACT_CONSUME_ARGUMENTS")
                result, outputs = consume(spec, args, git, ctx, output, progress)
        terminal.update(result)
        code = 0
    except BaseException as error:
        primary = error
        terminal["error_type"] = type(error).__name__
        terminal["error_code"] = (str(error) if isinstance(error, C.ReceiptError)
                                  else "ORIGINAL_SOURCE_OR_LOCAL_PREDICATE_FAILED")
        terminal["original_message_exported"] = isinstance(error, C.ReceiptError)
        terminal["complete_original_traceback_frames"] = [
            {"filename": item.filename, "line": item.lineno, "function": item.name}
            for item in traceback.extract_tb(error.__traceback__)]
        outputs = None
    finally:
        os.environ.pop("GH_ACTIVATION_TOKEN", None)
        if git is not None:
            git._token = None
        terminal, code = C.E.finalize(terminal, code, journal, output, progress, git)
    if code == 0:
        try:
            emit(outputs, "GITHUB_ENV" if args.phase == "consume" else "GITHUB_OUTPUT")
            terminal["complete_runner_handoff_written"] = True
        except BaseException as error:
            failure = {"schema": "heptatorch.training-unified.activation-output-failure.v1",
                       "complete_primary_terminal": terminal,
                       "secondary_phase": "runner_output_handoff",
                       "secondary_error_type": type(error).__name__,
                       "original_message_exported": False, "native_qualification_granted": False}
            try:
                C.E.write_new(output / "output-handoff-failure.json", C.encode(failure))
            except BaseException as secondary:
                failure["secondary_persistence_error_type"] = type(secondary).__name__
            terminal = failure
            code = 1
    try:
        print("HEPTA_MSE3991_ACTIVATION_TERMINAL " + json.dumps(
            terminal, sort_keys=True, ensure_ascii=True, allow_nan=False))
    except BaseException:
        return 1
    return code


if __name__ == "__main__":
    raise SystemExit(main())
