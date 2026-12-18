#!/usr/bin/env python3
"""Finite negative controls; no native, Torch or original35 execution."""
import argparse, copy, importlib.util, io, json, os, sys, tarfile, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent

def run(output):
    spec = importlib.util.spec_from_file_location("deployment_under_test", HERE / "deployment.py")
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    inputs = d.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "deployment.py")
    files, lock = d.read_basis(inputs.bind)
    positive = d.contracts(files, lock)
    rows = []
    def reject(name, action, reason):
        try:
            action()
        except Exception as error:
            d.need(reason in str(error), "specific rejection for " + name + ": " + str(error))
            rows.append(dict(name=name, status="REJECTED_AS_REQUIRED",
                             error_type=type(error).__name__, reason=str(error),
                             traceback=traceback.format_exc()))
        else:
            raise ValueError("negative control accepted: " + name)
    package = {p.name:inputs.bind(p) for p in d.source_paths()}
    def bad_package(name, raw):
        def bind(path, expected=None):
            value = raw if Path(path).name == name else package[Path(path).name]
            d.need(expected is None or d.sha(value) == expected, "complete original package pin")
            return value
        return d.read_basis(bind)
    for name in ("inputs.json", "basis.tar.xz.part-000.b64", "basis.tar.xz.part-001.b64"):
        reject("truncated-" + name, lambda name=name:bad_package(name, package[name][:-1]),
               "complete original package pin")
    reader = d.original(files, d.ADMISSION + "validation_inputs.py", "original_validation_controls")
    tree = json.loads(files[d.ADMISSION + "frozen-validation-tree.json"])
    duplicate = copy.deepcopy(tree);duplicate["entries"].append(duplicate["entries"][0])
    reject("duplicate-validation-entry", lambda:reader.verify_manifest(duplicate), "duplicate Git tree paths")
    changed = copy.deepcopy(tree);changed["entries"][0]["sha"] = "0"*40
    reject("changed-validation-blob", lambda:reader.verify_manifest(changed), "complete immutable Git directory object")
    changed_size = copy.deepcopy(tree);changed_size["entries"][0]["size"] += 1
    reject("changed-validation-total", lambda:reader.verify_manifest(changed_size), "entire immutable validation inventory")
    raw = files["tools/current_runtime/canonical972_admission/preflight972.py"]
    dropped = raw.replace(b"stage('actual-build-and-complete-source-inverse'",
                          b"other('actual-build-and-complete-source-inverse'",1)
    reject("missing-original-source-gate", lambda:d.stage_inventory(dropped), "all original 33 distinct source stages")
    doubled = raw.replace(b"'actual-resource-domain'",b"'coordinator-actual-build'",1)
    reject("duplicate-original-source-gate", lambda:d.stage_inventory(doubled), "all original 33 distinct source stages")
    controller = d.ADMISSION + "run_original35_python312.py"
    smaller = dict(files);smaller[controller] = files[controller].replace(b'("bool27", 27)',b'("bool27", 26)',1)
    reject("smaller-original35-denominator", lambda:d.contracts(smaller,lock), "complete actual original35 controller census")
    longer = dict(files);longer[controller] = files[controller].replace(b"], 43200)",b"], 43201)",1)
    reject("extended-original35-deadline", lambda:d.contracts(longer,lock), "all original controller stages and budgets")
    f64 = d.ADMISSION + "run_f64.py"
    longer_f64 = dict(files);longer_f64[f64] = files[f64].replace(b"], 3600)",b"], 3601)",1)
    reject("extended-F64-deadline", lambda:d.contracts(longer_f64,lock), "all original F64 stages and budgets")
    anchor_path = "compatibility/pytorch-official-wheel-members.json"
    anchor = json.loads(files[anchor_path]);del anchor["members"][next(iter(anchor["members"]))]
    missing_anchor = dict(files);missing_anchor[anchor_path] = d.encoded(anchor)
    reject("omitted-official-wheel-member", lambda:d.reference_members(missing_anchor),
           "whole original independent wheel anchor")

    root = "validation/current-generator131-source"
    archive_path = root + "/complete.tar.xz"
    with tarfile.open(fileobj=io.BytesIO(files[archive_path]), mode="r:xz") as archive:
        members = [(copy.copy(row),archive.extractfile(row).read()) for row in archive]
    def changed_archive(rows):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:xz", format=tarfile.USTAR_FORMAT) as archive:
            for member, raw in rows:archive.addfile(member,io.BytesIO(raw))
        values = dict(files);values[archive_path] = buffer.getvalue()
        return d.inspect_generator_archive(values,root)
    reject("omitted-Generator-member",lambda:changed_archive(members[1:]),"no Generator member omitted")
    reject("duplicate-Generator-member",lambda:changed_archive(members+[members[0]]),"whole Generator member census")
    mode = copy.deepcopy(members);mode[0][0].mode ^= 0o100
    reject("changed-Generator-mode",lambda:changed_archive(mode),"complete Generator member bytes and mode")
    payload = copy.deepcopy(members);m,raw = payload[0];payload[0] = (m,bytes([raw[0]^1])+raw[1:])
    reject("changed-Generator-bytes",lambda:changed_archive(payload),"complete Generator member bytes and mode")
    path = output/"original-file";path.write_bytes(b"original input")
    hard = output/"hardlink";os.link(path,hard)
    reject("hardlinked-input",lambda:d.Inputs().bind(path),"one ordinary file")
    hard.unlink()
    symbolic = output/"symlink";symbolic.symlink_to(path)
    reject("symlinked-input",lambda:d.Inputs().bind(symbolic),"physical canonical path")
    bound = d.Inputs();bound.bind(path);path.write_bytes(b"changed input")
    reject("changed-bound-input",bound.recheck,"whole input SHA256")
    inputs.recheck()
    d.need(positive["source_gates"]["actual_stages_executed"]==0
           and positive["original35_qualified"] is False,"no execution qualification")
    return dict(schema="heptatorch.final3485.original35-deployment-controls.v1",
        status="PASS_FINITE_DEPLOYMENT_CORRUPTION_CONTROLS_ONLY",
        positive_complete_contracts=1,rejection_controls=len(rows),controls=rows,
        inputs=inputs.records,native_execution_performed=False,compiler_executed=False,
        Torch_executed=False,original35_qualified=False,numerical_qualification_transferred=False)

def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)):
        raise ValueError("CPython3.12 -I -S -B required")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute()
    if out.resolve()!=out or out.exists():raise ValueError("fresh explicit controls output")
    out.mkdir(parents=True);failed=False
    try:report=run(out)
    except BaseException:
        failed=True
        report=dict(status="FAIL_DEPLOYMENT_CONTROLS",error=traceback.format_exc(),
                    native_execution_performed=False,Torch_executed=False,original35_qualified=False)
    (out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(dict(status=report["status"],negative=report.get("rejection_controls"))),flush=True)
    return int(failed)

if __name__=="__main__":
    raise SystemExit(main())

