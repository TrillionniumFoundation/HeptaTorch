#!/usr/bin/env python3
"""Read the one complete successful Bool archive-receipt artifact; execute no received program."""
import hashlib
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
COMMON_SHA = "133f79f6449f67eb9d68c59971ef7bbd2686e95334e78afe84d4b6868eb64714"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("bool_receipt_materialize_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
import argparse
import io
import json
import os
import stat
import sys
import traceback
import zipfile

RUN = 50425922428
JOB = 155587349216
HEAD = "40667f56ca2256d2e3e948b3762fa4a9be974c05"
WORKFLOW = ".github/workflows/hia-bool25-original-archives-receipt.yml"
ARTIFACT_NAME = "hia-bool25-original-receipt-50425922428-1"
MAX_ZIP = 512 << 20
MAX_MEMBER = 64 << 20
MAX_EXPANDED = 512 << 20
MAX_FILES = 1024


def load_download():
    """Load only the fixed receipt downloader and bind its exact redirect-handler base."""
    import ast
    import types
    import urllib.request
    path = HERE / "receipt_download.py"
    expected = G.contract()["local_inputs"]["receipt_download.py"]
    G.need(expected == dict(bytes=51045, sha256="b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"),
           "one unchanged complete receipt downloader source")
    raw, physical = G.C.read(path)
    G.need(G.identity(raw) == expected, "complete fixed download module before import")
    tree = ast.parse(raw, filename=str(path))
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    functions = {node.name: node for node in tree.body if isinstance(node, kinds)}
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    G.need(len(functions) + len(classes) == sum(isinstance(node, kinds + (ast.ClassDef,)) for node in tree.body)
           and set(classes) == {"WholeStream", "NoRedirect", "MultipleFiles"},
           "complete unique fixed downloader definition inventory")
    for node in list(functions.values()) + list(classes.values()):
        G.need(not node.decorator_list, "fixed undecorated download definitions")
    base_ast = ast.dump(ast.parse("urllib.request.HTTPRedirectHandler", mode="eval").body, include_attributes=False)
    for name, node in classes.items():
        G.need(not node.keywords, "fixed download classes have no metaclass keywords")
        if name == "NoRedirect":
            G.need(len(node.bases) == 1 and ast.dump(node.bases[0], include_attributes=False) == base_ast,
                   "only the fixed urllib.request.HTTPRedirectHandler inheritance")
        else:
            G.need(not node.bases, "the other two original download classes remain plain")
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    codes = {item.co_name: item for item in compiled.co_consts
             if isinstance(item, types.CodeType) and item.co_name in set(functions) | set(classes)}
    G.need(set(codes) == set(functions) | set(classes), "whole fixed download code inventory")
    module_name = "bool25_fixed_receipt_download"
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    actual_functions = {key: value for key, value in vars(module).items()
                        if isinstance(value, types.FunctionType) and value.__module__ == module_name}
    actual_classes = {key: value for key, value in vars(module).items()
                      if isinstance(value, type) and value.__module__ == module_name}
    G.need(set(actual_functions) == set(functions) and set(actual_classes) == set(classes),
           "every original download function and class actually loaded")
    proof = {}
    for name, function in actual_functions.items():
        expected_code = G.C.code_value(codes[name])
        G.need(G.C.code_value(function.__code__) == expected_code, "all19 actual download code fields " + name)
        proof[name] = expected_code
    for name, node in classes.items():
        cls = actual_classes[name]
        bases = (urllib.request.HTTPRedirectHandler,) if name == "NoRedirect" else (object,)
        G.need(type(cls) is type and cls.__bases__ == bases, "exact actual fixed downloader class bases " + name)
        methods = {part.name: part for part in node.body if isinstance(part, kinds)}
        G.need(len(methods) == sum(isinstance(part, kinds) for part in node.body)
               and all(not part.decorator_list for part in methods.values()),
               "complete undecorated original downloader methods")
        method_codes = {part.co_name: part for part in codes[name].co_consts
                        if isinstance(part, types.CodeType) and part.co_name in methods}
        actual_methods = {key: value for key, value in vars(cls).items() if isinstance(value, types.FunctionType)}
        G.need(set(method_codes) == set(methods) == set(actual_methods), "all original downloader methods actually present")
        for key, function in actual_methods.items():
            expected_code = G.C.code_value(method_codes[key])
            G.need(G.C.code_value(function.__code__) == expected_code, "all19 actual download method fields " + name + "." + key)
            proof[name + "." + key] = expected_code
    G.need(G.C.read(path) == (raw, physical), "complete download bytes and physical identity unchanged after load")
    return module, proof


def official(R, admission, token, output, label):
    target = output / label
    target.mkdir(parents=True, exist_ok=False)
    api = dict(repository="TrillionniumFoundation/HeptaTorch")
    run = R.api_json(api, "/actions/runs/" + str(RUN), token, target / "run.json")
    jobs = R.api_json(api, "/actions/runs/" + str(RUN) + "/jobs?per_page=100", token, target / "jobs.json")
    artifacts = R.api_json(api, "/actions/runs/" + str(RUN) + "/artifacts?per_page=100", token, target / "artifacts.json")
    spec = admission["receipt_artifact"]
    artifact = R.api_json(api, "/actions/artifacts/" + str(spec["id"]), token, target / "artifact.json")
    G.need(run["id"] == RUN and run["run_attempt"] == 1 and run["head_sha"] == HEAD
           and run["path"] == WORKFLOW and run["event"] == "push"
           and run["repository"]["full_name"] == api["repository"]
           and run["status"] == "completed" and run["conclusion"] == "success",
           "only the actually successful fixed successor receipt")
    G.need(jobs["total_count"] == len(jobs["jobs"]) == 1, "whole sole-job metadata")
    job = jobs["jobs"][0]
    G.need(job["id"] == JOB and job["run_id"] == RUN and job["run_attempt"] == 1
           and job["head_sha"] == HEAD and job["name"] == "receive"
           and job["status"] == "completed" and job["conclusion"] == "success",
           "actual successful original receiver job")
    for name in (
            "Verify complete receiver bytes and all original source bindings",
            "Read only both fixed original archives and emit the complete original first observation",
            "Preserve all complete selected original reports and any receiver failure"):
        selected = [row for row in job["steps"] if row["name"] == name]
        G.need(len(selected) == 1 and selected[0]["status"] == "completed"
               and selected[0]["conclusion"] == "success", "complete successful receipt step: " + name)
    G.need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1
           and artifacts["artifacts"][0] == artifact
           and artifact["id"] == spec["id"] and artifact["name"] == ARTIFACT_NAME
           and artifact["size_in_bytes"] == spec["zip"]["bytes"]
           and artifact["digest"] == "sha256:" + spec["zip"]["sha256"]
           and artifact["expired"] is False
           and artifact["workflow_run"]["id"] == RUN
           and artifact["workflow_run"]["head_sha"] == HEAD,
           "complete direct and list artifact objects exactly bind actual immutable ZIP")
    return artifact


def materialize(provided_zip, output):
    contract, reads = G.contract(), G.Reads()
    G.source_inventory(reads)
    admission_raw = reads.bind(HERE / "receipt-admission.json",
                              contract["local_inputs"]["receipt-admission.json"])
    admission = G.parse(admission_raw)
    G.need(admission["schema"] == "heptatorch.bool25.existing-image-receipt-input.v1"
           and admission["receipt_run"] == dict(id=RUN, attempt=1, head=HEAD, workflow_path=WORKFLOW)
           and admission["receipt_terminal_success"] is True,
           "complete actual successor admission, never a planned or unknown receipt")
    expected = admission["receipt_artifact"]
    G.need(type(expected["id"]) is int and expected["id"] > 0
           and type(expected["zip"]["bytes"]) is int and 0 < expected["zip"]["bytes"] <= MAX_ZIP
           and len(expected["zip"]["sha256"]) == 64,
           "one bounded exact whole actual receipt artifact")
    P, pcode = G.local("receipt_zip_reader.py")
    R, rcode = load_download()
    token = os.environ["GH_TOKEN"]
    before = official(R, admission, token, output, "official-before")
    zip_path = output / "complete-original-receipt.zip"
    if provided_zip is None:
        R.download(dict(repository="TrillionniumFoundation/HeptaTorch",
                        artifact_id=expected["id"], zip=expected["zip"]), token, zip_path)
    else:
        raw = reads.bind(provided_zip, expected["zip"])
        with zip_path.open("xb") as stream:
            stream.write(raw)
    raw = reads.bind(zip_path, expected["zip"])
    with zipfile.ZipFile(io.BytesIO(raw), "r") as central:
        infos = central.infolist()
        names = [row.filename for row in infos]
        G.need(0 < len(infos) == len(set(names)) <= MAX_FILES
               and all(not row.is_dir() and row.orig_filename == row.filename
                       and 0 <= row.file_size <= MAX_MEMBER
                       and (row.filename.startswith("source/") or row.filename.startswith("actual/"))
                       for row in infos)
               and sum(row.file_size for row in infos) <= MAX_EXPANDED,
               "whole immutable ZIP population and complete byte bounds before extraction")
    required = {
        "actual/report.json": admission["receipt_report"],
        "actual/application/complete-original-diagnostic.json": admission["diagnostic"],
    }
    G.need(set(required) <= set(names), "whole original report and diagnostic in the pinned receipt ZIP")
    complete = P.whole_zip(raw, names, required, MAX_MEMBER, output)
    G.need(complete["status"] == "PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"
           and complete["ZIP"] == expected["zip"]
           and complete["member_count"] == len(names)
           and sum(row["identity"]["bytes"] for row in complete["complete_members"].values())
                 == sum(row.file_size for row in infos),
           "full independent local/central/CRC/deflate EOF and payload verification")
    G.dump(output / "complete-ZIP-readback.json", complete)
    root = output / "complete-members" / "actual"
    receipt = G.parse(reads.bind(root / "report.json", admission["receipt_report"]))
    G.need(receipt["schema"] == "heptatorch.bool25.original-archives.receipt.v1"
           and receipt["status"] == "PASS_WHOLE_ORIGINAL_BOOL_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY"
           and receipt["original_archives_fully_received"] is True
           and receipt["original_run_id"] == 50411623228 and receipt["original_attempt"] == 1
           and receipt["original_head"] == "3ae87b3da2f15b868b42129f029454540bf30716"
           and receipt["complete_original_diagnostic"] == admission["diagnostic"]
           and receipt["original_native_executed"] is False
           and receipt["original_Torch_executed"] is True
           and receipt["original_failure_reclassified"] is False
           and receipt["qualification"] == "HOLD",
           "whole original failure remains unqualified after transport")
    source_proof = G.parse(reads.bind(root / "source-proof.json", receipt["source_proof"]))
    G.need(source_proof["schema"] == "heptatorch.bool25.original-archives.source-admission.v1"
           and source_proof["status"] == "PASS_FIXED_ORIGINAL_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY"
           and source_proof["complete_source_lock"] ==
               dict(bytes=1944, sha256="05bade9ef0973bd494867c32d214a1e963d1f6d5e852cd084465b16aa3858ec6"),
           "original receiver actually admitted the exact unchanged producer source lock")
    after = official(R, admission, token, output, "official-after")
    G.need(before == after, "the complete actual finalized receipt artifact did not change")
    return dict(schema="heptatorch.bool25.existing-image-receipt-materialization.v1",
        status="PASS_COMPLETE_ACTUAL_RECEIPT_ARTIFACT_ONLY",
        receipt_run=admission["receipt_run"], complete_artifact=after,
        complete_ZIP=complete, complete_receipt=receipt,
        complete_original_receiver_source_proof=source_proof,
        current_receipt_root=str(root), complete_source_code=dict(zip=pcode, download=rcode),
        complete_input_custody=reads.unchanged(),
        archive_transport_modes_are_current_not_original_filesystem_modes=True,
        archived_code_executed=False, native_executed=False, Torch_executed=False,
        compiler_executed=False, original_failure_reclassified=False, qualification="HOLD")


def main():
    G.need(__debug__ and sys.implementation.name == "cpython"
           and sys.version_info[:2] == (3, 12) and sys.flags.isolated
           and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
           "original isolated CPython3.12 receipt flags")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    G.need(not output.exists() and not output.is_symlink()
           and output.parent.resolve(strict=True) == output.parent
           and not output.is_relative_to(G.ROOT) and not G.ROOT.is_relative_to(output),
           "fresh complete receipt transport outside immutable source")
    output.mkdir()
    result = dict(schema="heptatorch.bool25.existing-image-receipt-materialization.v1",
                  status="FAIL_COMPLETE_ACTUAL_RECEIPT_ARTIFACT", native_executed=False,
                  Torch_executed=False, compiler_executed=False, qualification="HOLD")
    try:
        result = materialize(args.zip.resolve(strict=True) if args.zip is not None else None, output)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        G.dump(output / "materialization-report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
