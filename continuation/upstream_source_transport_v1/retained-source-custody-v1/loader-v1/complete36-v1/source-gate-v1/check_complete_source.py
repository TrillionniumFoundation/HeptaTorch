#!/usr/bin/env python3
"""Actual complete36 retained-source materialization with original35 and blocked13 controls."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import shutil
import types
import traceback

LOADER = json.loads("{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/load_complete_retained.py\",\"blob_sha\":\"ac5302fcaf447687b70652356721f6046e84bc08\",\"bytes\":40005,\"sha256\":\"acf4e68fa8ca4f666d31409559b19fc35f3b5d887d1a698bf9bcd68e6615962c\"}")
NAMES = json.loads("[\"complete36-current-provenance-and-original-profiles\",\"missing-body-refused-before-complete-output\",\"false-complete-admission-refused-before-output\",\"actual-original900s-supervisor-materializes-all88-source-files\",\"three-original-verifiers-and-all88-physical-bodies-read-back\",\"existing-complete-output-refused-without-new-evidence\",\"all-three-original-verifiers-refuse-same-length-output-mutation\",\"all-three-original-verifiers-refuse-missing-output-body\"]")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def full(path, pin=None, limit=1048576):
    path = Path(path)
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size <= limit, "whole ordinary bounded SOURCE input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    need(eof == b"" and len(raw) == before.st_size <= limit
         and all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
                 for s in (opened, finished, after)), "whole EOF and stable physical SOURCE input")
    fact = dict(identity=identity(raw), physical={k: getattr(after, k) for k in fields}, complete_EOF=True)
    if pin is not None:
        need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "three complete SOURCE identities")
    return raw, fact


def save(path, value):
    raw = value if type(value) is bytes else encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(full(path, limit=16777216)[0] == raw, "complete SOURCE result physical readback")
    return identity(raw)


def record_error(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def reject(action, kind, fragment=None):
    try:
        action()
    except BaseException as error:
        need(isinstance(error, kind) and (fragment is None or fragment in str(error)),
             "expected exact refusal class and boundary")
        return record_error(error)
    raise ValueError("missing required SOURCE rejection")


def controls(L, context, output, report):
    rows = report["checks"]
    state = {}
    def check(name, action):
        need(name == NAMES[len(rows)], "fixed ordered complete36 SOURCE control")
        row = dict(name=name, status="ENTERED")
        rows.append(row)
        row["evidence"] = action()
        row["status"] = "PASS"
    def complete_context():
        need(context["missing"] == [] and len(context["bodies"]) == 36,
             "all36 actual complete source bodies")
        need(sum(map(len, context["bodies"].values())) == 1234365
             and context["inventory"]["available_unique_files"] == 36
             and context["inventory"]["materialization_admitted"] is True,
             "complete36 inventory and original full-byte population")
        L.admit(context)
        return dict(complete_bodies={path:L.identity(raw) for path,raw in context["bodies"].items()},
                    original_verify_functions=context["verify_regions"],
                    original_pair_count=44, original_physical_source_files=88,
                    loader_input_count=L.recheck(context), actual_HTTP=False)
    check(NAMES[0], complete_context)
    def missing_body():
        candidate = dict(context)
        absent = next(iter(context["bodies"]))
        candidate["missing"] = [absent]
        candidate["bodies"] = dict(context["bodies"])
        del candidate["bodies"][absent]
        target = output / "missing-body-must-not-exist"
        need(not target.exists(), "missing control target initially absent")
        error = reject(lambda:L.materialize(candidate,target), ValueError,
                       "all36 complete immutable source bodies")
        need(not target.exists(), "incomplete context refuses before any output")
        return dict(missing_original_path=absent, error=error, output_created=False,
                    forged_true_inventory_did_not_admit=True)
    check(NAMES[1], missing_body)
    def false_admission():
        candidate = dict(context)
        candidate["inventory"] = dict(context["inventory"])
        candidate["inventory"]["materialization_admitted"] = False
        target = output / "false-admission-must-not-exist"
        need(not target.exists(), "false admission target initially absent")
        error = reject(lambda:L.materialize(candidate,target), ValueError,
                       "explicit complete retained inventory admission")
        need(not target.exists(), "false admission refuses before output")
        return dict(error=error, output_created=False, complete_bodies=36)
    check(NAMES[2], false_admission)
    def actual_materialization():
        destination = output / "actual-source88"
        evidence = output / "actual-supervision"
        args = types.SimpleNamespace(repository=context["root"],output=destination,evidence=evidence)
        returned = L.supervise(args)
        raw, fact = full(evidence / "supervised-report.json", limit=4194304)
        value = json.loads(raw)
        need(value == returned and value["status"] ==
             "PASS_ORIGINAL900S_SUPERVISION_AND_RETAINED_SOURCE_ONLY",
             "actual unchanged supervisor returned and saved complete36 success")
        runner = value["complete_runner"]
        need(value["original_supervisor_timeout_seconds"] == runner["timeout_seconds"] == 900
             and runner["started"] is True and runner["exit_code"] == 0
             and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
             and runner["forced_cleanup"] is False and runner["cleanup_errors"] == []
             and runner["running_descendants_after_cleanup"] == []
             and not runner.get("timed_out",False) and not runner.get("execution_error")
             and value["complete_primary"] is None and value["retention_errors"] == [],
             "actual original900s custody EOF and stopped process conditions")
        need(value["complete_worker"]["status"] == "PASS_RETAINED_SOURCE_CUSTODY_ONLY"
             and value["complete_worker"]["materialized_original_files"] == 88
             and value["complete_worker"]["available_source_bodies"] == 36
             and value["complete_worker"]["missing_complete_bodies"] == []
             and value["complete_worker"]["complete_error"] is None,
             "actual worker complete36 and88 original output files")
        provenance_raw, provenance_fact = full(destination / "retained-provenance.json", limit=4194304)
        provenance = json.loads(provenance_raw)
        need(provenance["status"] == "PASS_RETAINED_GIT_SOURCE88_AND_UNCHANGED_THREE_VERIFIERS_ONLY"
             and provenance["fresh_HTTP_requests"] == 0
             and provenance["unique_source_bodies"] == 36
             and provenance["physical_source_files"] == 88 and provenance["logical_pairs"] == 44
             and provenance["complete_source_bytes"] == 2627098
             and provenance["actual_native"] is False and provenance["actual_Torch"] is False
             and provenance["numerical_qualification"] is False,
             "real retained-source materialization without live HTTP or numerical claims")
        state.update(output=destination,supervision=evidence,provenance=provenance)
        report["actual_supervision"] = value
        report["complete_materialization_provenance"] = provenance
        report["materialized_original_files"] = 88
        report["complete36_supervised_materialization"] = True
        return dict(supervised_report=fact,provenance=provenance_fact,
                    original_timeout_seconds=900,exit_code=0,stdout_EOF=True,stderr_EOF=True,
                    actual_original_files=88,actual_HTTP=False,actual_native=False,actual_Torch=False)
    check(NAMES[3], actual_materialization)
    def complete_original_verify():
        targets, proofs = L.compatibility_plan(context)
        source = state["output"]
        actual = dict(reference=context["modules"]["reference"].verify(source / "original"),
                      properties=context["modules"]["properties"].verify(source),
                      object=context["modules"]["object"].verify(source))
        expected = dict(reference=proofs["original/report.json"],properties=proofs["report.json"],
                        object=proofs["object-source-report.json"])
        need(actual == expected == state["provenance"]["actual_original_verification_results"],
             "three whole original actual verifier results after supervised materialization")
        physical = []
        for name, expected_raw in targets.items():
            raw, fact = full(source / name, L.identity(expected_raw))
            need(raw == expected_raw, "all88 complete output bytes equal actual original retained bodies")
            physical.append(dict(path=name,**fact))
        need(len(physical) == 88 and sum(p["identity"]["bytes"] for p in physical) == 2627098,
             "all88 original files and physical byte total")
        for name, expected in proofs.items():
            raw, unused = full(source / name)
            need(json.loads(raw) == expected, "whole original compatible report body")
        report["complete_materialized_source_files"] = physical
        report["complete_original_verifier_results"] = actual
        state["targets"] = targets
        return dict(actual_verify_functions=3,actual_complete_original_files=88,
                    actual_complete_original_bytes=2627098,
                    original_verify_function_identities=context["verify_regions"])
    check(NAMES[4], complete_original_verify)
    def existing_output():
        evidence = output / "existing-target-evidence-must-not-exist"
        need(not evidence.exists(), "existing target evidence initially absent")
        args = types.SimpleNamespace(repository=context["root"],output=state["output"],evidence=evidence)
        error = reject(lambda:L.supervise(args),ValueError,
                       "fresh separate retained output and original supervisor evidence")
        need(not evidence.exists(), "existing target refused without creating worker evidence")
        return dict(error=error,existing_output_overwritten=False,new_evidence_created=False)
    check(NAMES[5], existing_output)
    def verify_refusals(copied):
        return [dict(kind=kind,error=reject(
            lambda kind=kind:context["modules"][kind].verify(copied / "original" if kind=="reference" else copied),
            (AssertionError,ValueError,FileNotFoundError)))
                for kind in ("reference","properties","object")]
    def copied_mutation():
        copied = output / "same-length-source-mutation"
        shutil.copytree(state["output"],copied,copy_function=shutil.copyfile)
        name = next(iter(state["targets"]))
        original, unused = full(copied / name)
        need(len(original)>0, "nonempty original source")
        changed = bytes([original[0]^1])+original[1:]
        with (copied / name).open("wb") as stream:
            need(stream.write(changed)==len(changed),"whole controlled same-length write")
        need(len(changed)==len(original) and identity(changed)!=identity(original),
             "complete source byte mutation preserves length")
        errors = verify_refusals(copied)
        return dict(copied_original_path=name,original_identity=identity(original),
                    changed_identity=identity(changed),original_verifier_rejections=errors,
                    original_outputs_modified=False)
    check(NAMES[6], copied_mutation)
    def copied_missing():
        copied = output / "missing-source-output"
        shutil.copytree(state["output"],copied,copy_function=shutil.copyfile)
        name = next(iter(state["targets"]))
        (copied / name).unlink()
        errors = verify_refusals(copied)
        return dict(copied_original_path=name,original_verifier_rejections=errors,
                    original_outputs_modified=False)
    check(NAMES[7], copied_missing)
    need(len(rows)==len(NAMES)==8 and all(r["status"]=="PASS" for r in rows),
         "all eight complete36 source controls")
    for row in report["complete_materialized_source_files"]:
        raw, fact = full(state["output"] / row["path"],row["identity"])
        need(raw == state["targets"][row["path"]] and fact ==
             {k:row[k] for k in ("identity","physical","complete_EOF")},
             "original successful88 outputs remain unchanged through rejection controls")
    need(L.recheck(context)==len(context["pins"]), "whole loader custody after all source controls")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--original-control-report",type=Path,required=True)
    parser.add_argument("--blocked-control-report",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    root, output = args.repository.resolve(strict=True), args.output.absolute()
    need(output.resolve(strict=False)==output and not output.exists() and root not in output.parents,
         "fresh independent complete36 SOURCE output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.fixed-upstream.complete36-source.v1",status="FAIL",
        actual_CPython=True,actual_HTTP=False,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,numerical_qualification=False,production_activation=False,
        production_materialization_admitted=False,materialized_original_files=0,
        complete36_supervised_materialization=False,original35_passed=False,blocked13_passed=False,
        checks=[],complete_inputs={},compiled_python=[],compiled_workflow_python=[],
        complete_primary=None,retention_errors=[])
    primary = None
    try:
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
             and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "fixed isolated unoptimized actual CPython3.12")
        input_path = args.input.absolute()
        input_raw, input_fact = full(input_path)
        need(hashlib.sha256(input_raw).hexdigest()==args.input_sha256,
             "complete caller-bound SOURCE input")
        declared = json.loads(input_raw)
        need(declared["schema"]=="heptatorch.fixed-upstream.complete36-source-input.v1"
             and input_path==root/declared["input_path"]
             and declared["loader"]==LOADER
             and Path(__file__).resolve()==root/declared["program"]["path"]
             and declared["expected_original_controls"]==35
             and declared["expected_blocked_controls"]==13
             and declared["expected_complete36_controls"]==NAMES,
             "one exact current source checker loader and complete control population")
        report["complete_source_input"] = input_fact
        report["current_loader"] = LOADER
        pins = declared["files"]
        need(len(pins)==len({p["path"] for p in pins})==declared["file_count"]
             and declared["program"] in pins and LOADER in pins,
             "complete unique fixed source dependency closure")
        complete = {}
        for pin in pins:
            path = root/pin["path"]
            data, fact = full(path,pin)
            complete[pin["path"]] = data
            report["complete_inputs"][pin["path"]] = fact
            if pin["path"].endswith(".py"):
                compile(data,str(path),"exec",dont_inherit=True,optimize=0)
                report["compiled_python"].append(pin)
        need(len(report["compiled_python"])==declared["compiled_python_count"],
             "all complete fixed Python sources compiled")
        workflow_path = root/declared["workflow_path"]
        workflow_raw, workflow_fact = full(workflow_path)
        workflow_lines = workflow_raw.decode("utf-8").splitlines(keepends=True)
        opening = "          python3.12 -I -S -B - <<'PY'\n"
        workflow_bodies = []
        for i,line in enumerate(workflow_lines):
            if line==opening:
                j, body = i+1, []
                while j<len(workflow_lines) and workflow_lines[j]!="          PY\n":
                    need(workflow_lines[j]=="\n" or workflow_lines[j].startswith("          "),
                         "complete current embedded Python indentation")
                    body.append(workflow_lines[j][10:] if workflow_lines[j].startswith("          ") else workflow_lines[j])
                    j += 1
                need(j<len(workflow_lines),"closed complete current Python body")
                raw = "".join(body).encode("utf-8")
                ordinal = len(workflow_bodies)
                need(ordinal<len(declared["workflow_python"])
                     and identity(raw)==declared["workflow_python"][ordinal]["identity"],
                     "exact current embedded workflow Python identity")
                compile(raw,"current-workflow-program-"+str(ordinal),"exec",dont_inherit=True,optimize=0)
                workflow_bodies.append(raw)
                report["compiled_workflow_python"].append(identity(raw))
        need(len(workflow_bodies)==len(declared["workflow_python"])==2,
             "both whole current workflow Python programs compiled")
        report["complete_current_workflow"] = workflow_fact
        blocked_input = json.loads(complete[declared["blocked_controls_input"]["path"]])
        need(blocked_input["loader"]==declared["blocked_loader"]
             and blocked_input["program"]==declared["blocked_controls_program"]
             and blocked_input["expected_original_controls"]==35
             and blocked_input["expected_retained_controls"]==13
             and blocked_input["production_materialization_admitted"] is False,
             "unchanged blocked33 baseline remains independently blocked")
        old_loader = complete[declared["blocked_loader"]["path"]].decode("utf-8")
        new_loader = complete[LOADER["path"]].decode("utf-8")
        derivation = json.loads(complete[declared["loader_derivation"]["path"]])
        need(derivation["before"]==declared["blocked_loader"] and derivation["after"]==LOADER
             and len(derivation["edits"])==2,"exact complete loader derivation endpoints")
        forward, inverse = old_loader, new_loader
        for edit in derivation["edits"]:
            need(forward.count(edit["old"])==1,"unique whole loader forward literal")
            forward = forward.replace(edit["old"],edit["new"],1)
        for edit in reversed(derivation["edits"]):
            need(inverse.count(edit["new"])==1,"unique whole loader inverse literal")
            inverse = inverse.replace(edit["new"],edit["old"],1)
        need(forward==new_loader and inverse==old_loader,"complete forward and inverse loader bytes")
        old_tail = old_loader[old_loader.index("\ndef need("):]
        new_tail = new_loader[new_loader.index("\ndef need("):]
        need(old_tail==new_tail and identity(new_tail.encode("utf-8"))==derivation["unchanged_function_tail"],
             "all original21 loader functions and entry point unchanged")
        report["complete_loader_literal_replay"] = dict(
            before=declared["blocked_loader"],after=LOADER,complete_literal_edits=2,
            whole_forward=True,whole_inverse=True,unchanged_function_tail=identity(new_tail.encode("utf-8")))
        module_spec = importlib.util.spec_from_file_location("actual_complete36_retained_loader",root/LOADER["path"])
        L = importlib.util.module_from_spec(module_spec)
        exec(compile(complete[LOADER["path"]],str(root/LOADER["path"]),"exec",
                     dont_inherit=True,optimize=0),L.__dict__)
        context = L.load_context(root)
        fixed = {p["path"]:p for p in pins}
        closure = json.loads(complete[declared["complete_closure"]["path"]])
        need(closure["loader"]==LOADER and len(closure["files"])==39
             and closure["physical_files_including_this_input"]==40
             and closure["unique_source_files"]==36 and closure["logical_pairs"]==44
             and closure["original_physical_source_files"]==88
             and closure["supervisor_seconds"]==900 and closure["maximum_output_bytes"]==4194304
             and all(fixed.get(p["path"])==p for p in closure["files"]),
             "complete39 plus closure and original900s4MiB source boundary")
        need(len(context["pins"])==38
             and all(fixed.get(path)==pin for path,pin in context["pins"].items()),
             "all38 actual complete loader context reads belong to fixed closure")
        old_raw, old_fact = full(args.original_control_report.absolute(),limit=16777216)
        blocked_raw, blocked_fact = full(args.blocked_control_report.absolute(),limit=16777216)
        old, blocked = json.loads(old_raw), json.loads(blocked_raw)
        old_input = json.loads(complete[declared["original_controls_input"]["path"]])
        need(old["schema"]=="heptatorch.fixed-upstream.transport-source-controls.v1"
             and old["status"]=="PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS"
             and [r["name"] for r in old["checks"]]==old_input["expected_case_names"]
             and len(old["checks"])==old["complete_checks"]==old["passed_checks"]==35
             and all(r["status"]=="PASS" for r in old["checks"])
             and old["complete_primary_error"] is None and old["process_globals_restored"] is True
             and old["actual_CPython"] is True and old["controlled_HTTP_opener"] is True
             and old["actual_network"] is False and old["native_executed"] is False
             and old["Torch_executed"] is False and old["HIA_compiler_executed"] is False
             and old["numerical_tensor_math_performed"] is False
             and old["complete_inputs_after"]==old["complete_inputs"],
             "all35 unchanged original actual bounded transport SOURCE controls")
        old_names = [node.value for node in ast.parse(complete[declared["blocked_controls_program"]["path"]]).body
                     if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="NAMES" for t in node.targets)]
        need(len(old_names)==1,"one complete original blocked control name list")
        blocked_names = list(ast.literal_eval(old_names[0]))
        need(blocked["schema"]=="heptatorch.fixed-upstream.retained-loader-blocked-source.v1"
             and blocked["status"]=="PASS_BLOCKED_RETAINED_SOURCE33_AND_MISSING_BODY_CONTROLS_ONLY"
             and [r["name"] for r in blocked["checks"]]==blocked_names
             and len(blocked["checks"])==len(blocked_names)==13
             and all(r["status"]=="PASS" for r in blocked["checks"])
             and blocked["materialization_admitted"] is False and blocked["materialized_original_files"]==0
             and blocked["actual_CPython"] is True and blocked["actual_HTTP"] is False
             and blocked["actual_native"] is False and blocked["actual_Torch"] is False
             and blocked["actual_HIA_compiler"] is False and blocked["numerical_qualification"] is False
             and blocked["complete_primary"] is None and blocked["retention_errors"]==[]
             and len(blocked["all33_complete_source_bodies"])==33
             and blocked["missing_complete_bodies"]==blocked_input["missing_complete_bodies"]
             and blocked["original_control_report"]["fact"]["identity"]==identity(old_raw),
             "all13 unchanged original blocked33 controls and actual original35 body")
        for pin in [declared["original_controls_program"],declared["original_controls_input"]]+L.ORIGINAL:
            need(old["complete_inputs"][pin["path"]]["identity"]==
                 {k:pin[k] for k in ("blob_sha","bytes","sha256")},"complete original35 input identities")
        for pin in blocked_input["files"]:
            need(blocked["complete_inputs"][pin["path"]]["identity"]==
                 {k:pin[k] for k in ("blob_sha","bytes","sha256")},"complete original13 input identities")
        report["original35_passed"] = report["blocked13_passed"] = True
        report["complete_original35_controls"] = old["checks"]
        report["complete_original13_controls"] = blocked["checks"]
        report["original_reports"] = dict(transport=old_fact,blocked=blocked_fact)
        save(output/"unchanged-original35-source-report.json",old_raw)
        save(output/"unchanged-blocked13-source-report.json",blocked_raw)
        controls(L,context,output,report)
        report["all36_complete_source_bodies"] = {path:L.identity(raw) for path,raw in context["bodies"].items()}
        report["unchanged_loader_input_count"] = L.recheck(context)
        report["original_verify_functions"] = context["verify_regions"]
        report["original_HTTP_policy_unchanged"] = L.POLICY
        report["complete_input_count"] = len(pins)
        after = {}
        for pin in pins:
            raw, fact = full(root/pin["path"],pin)
            need(raw==complete[pin["path"]] and fact==report["complete_inputs"][pin["path"]],
                 "every complete original input unchanged through controls")
            after[pin["path"]] = fact
        report["complete_inputs_after"] = after
        need(full(input_path)[0]==input_raw and full(workflow_path)[0]==workflow_raw
             and full(args.original_control_report.absolute(),limit=16777216)[0]==old_raw
             and full(args.blocked_control_report.absolute(),limit=16777216)[0]==blocked_raw,
             "current input workflow and both original full reports unchanged")
        report["status"] = "PASS_ACTUAL_COMPLETE36_SOURCE88_AND_ORIGINAL48_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["complete_primary"] = record_error(error)
        for row in report["checks"]:
            if row["status"]=="ENTERED":
                row["status"]="FAIL"
    saved = save(output/"source-report.json",report)
    saved_raw, unused = full(output/"source-report.json",limit=16777216)
    need(identity(saved_raw)==saved and json.loads(saved_raw)==report,
         "complete report JSON roundtrip and original strict writer readback")
    print(json.dumps(dict(status=report["status"],complete36_controls=len(report["checks"]),
                          original35=report["original35_passed"],blocked13=report["blocked13_passed"],
                          materialized_original_files=report["materialized_original_files"],
                          production_activation=False,actual_HTTP=False,actual_native=False,
                          actual_Torch=False),sort_keys=True),flush=True)
    if primary is not None:
        raise primary
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
