#!/usr/bin/env python3
"""Supervise the complete original16-case first session and full physical replay with unchanged7200 budgets."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "87086da566a5f2af97c79d8b191a179252bddc94b50b5a5b89c09dbf049dbee1":
    raise AssertionError("whole auxiliary common source")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_launcher_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during launcher import")
admission = common.load(HERE/"native_admission.py","typed2877_launcher_actual_admission","fe1822f7ddc25f0104a222a016866c05ce9534d5df79da24150cdeff5ee0a96b")
binding = common.load(HERE/"binding.py","typed2877_launcher_full_physical_binding","103fd4bcb3b9986a846af2c4450fd16608aa628ce9b7e43fc89c4d8c8d19cb0c")
need = common.need
STATUSES = {
    "native": "PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_NATIVE",
    "replay": "PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_PHYSICAL_READBACK",
}


def stages(binary, candidate, reference, output):
    shared = ["--binary",str(binary),"--candidate",str(candidate),"--reference",str(reference)]
    return (
        ("native",HERE/"native.py",
         [*shared,"--output",str(output/"native"),"--session-index","0"],7200),
        ("replay",HERE/"replay.py",
         [*shared,"--native",str(output/"native"),
          "--output",str(output/"replay"),"--session-index","0"],7200),
    )



def reference_custody(evidence, reference, inputs, name="typed-reference-custody.json"):
    evidence, reference = Path(evidence).resolve(strict=True), Path(reference).resolve(strict=True)
    need(reference == evidence/"typed-reference/observed",
         "complete same-job fresh3104 reference in its declared original output")
    contract = inputs.json(HERE/"contract.json")
    reader = common.load(HERE/"reference.py","typed2877_case12_complete_private_reader",
                         contract["local_inputs"]["reference.py"])
    actual = reader.read(evidence,reference)
    report = inputs.json(evidence/name)
    need(report == actual and report["cases"] == 3104
         and report["counts"] == dict(success=3104,error=0,backward_success=24832,backward_error=0)
         and report["lifecycle"]["actual_lifetime_phases"] == 49664
         and report["native_lifecycle_qualified"] is False
         and report["actual_torch_executed_by_reader"] is False
         and report["native_executed_by_reader"] is False,
         "reproduce every original actual3104 row and the entire unchanged private custody proof")
    budget_path = ROOT/"tests/typed_triangle_reference_budget_v1/verify.py"
    budget = common.load(budget_path,"typed2877_case12_complete7200_reference_budget",
                         contract["fixed_inputs"][budget_path.relative_to(ROOT).as_posix()])
    proof = budget.bind(reference.parent,evidence/"typed-reference-custody.json")
    need(proof == inputs.json(evidence/"typed-reference-budget.json")
         and proof["status"] == "PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200_READBACK"
         and proof["actual_timeout_seconds"] == 7200 and proof["original_timeout_seconds"] == 3600
         and proof["cases"] == 3104 and proof["counts"] == report["counts"]
         and proof["reference"] == report["reference"]
         and proof["native_executed"] is False and proof["Torch_executed"] is False,
         "the entire existing7200 collector inverse, actual receipt and pure verification route")
    for table in (report["inputs"],proof["complete_inputs"]):
        for path,fact in table.items():
            inputs.read(Path(path),fact)
    return dict(complete_original_private_custody=report,
                complete_original_reference_budget=proof)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cold-root","evidence","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    cold_root = args.cold_root.resolve(strict=True)
    evidence = args.evidence.resolve(strict=True)
    output = args.output.resolve()
    need(output != cold_root and cold_root not in output.parents
         and output != evidence and evidence not in output.parents,
         "new application evidence is outside the immutable full cold and reference roots")
    output.mkdir(parents=True,exist_ok=False)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.case12-supervised.v1",
        status="RUNNING",cold_root=str(cold_root),evidence_root=str(evidence),stages=[],
        native_executed=False,native_executed_by_launcher=False,Torch_executed_by_launcher=False,
        actual_reference_admitted=False,explicit_activation_frames=1,
        complete_original_session0_preserved=True, target_case_index=12,
        original2492_failed_run=49995519702,original2492_failed_job=154109114802,
        original2492_failure_reclassified=False,old_native_qualification_transferred=False,
        complete_3104_qualified=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    inputs = admission.reference.Inputs()
    try:
        contract = inputs.json(HERE/"contract.json")
        checker = common.load(HERE/"check.py","typed2877_launcher_complete_source_guard",
            contract["local_inputs"]["check.py"])
        source_proof = checker.source_check(checker)
        report["complete_source_preflight"] = source_proof
        binary = cold_root/"native-pair/a/native/heptatorch"
        candidate = cold_root/"native-pair/result.json"
        reference = evidence/"typed-reference/observed"
        build = admission.bind(binary,candidate)
        report["build"] = build
        report["complete_original_reference_custody"] = reference_custody(evidence,reference,inputs)
        report["actual_reference_admitted"] = True
        supervisor = common.load(ROOT/"tests/current_runtime_process.py",
            "typed2877_original_case12_process_supervisor",
            contract["fixed_inputs"]["tests/current_runtime_process.py"])
        current_code = common.actual_code(sys.modules[__name__],Path(__file__).resolve(),
                                         (HERE/"launch.py").read_bytes())
        report["actual_launcher_code"] = current_code
        planned = stages(binary,candidate,reference,output)
        report["planned_stages"] = len(planned)
        for name,path,argv,timeout in planned:
            command = [sys.executable,"-I","-S","-B",str(path),*argv]
            directory = output/"processes"/name
            directory.mkdir(parents=True,exist_ok=False)
            stage = dict(name=name,argv=command,timeout_seconds=timeout,status="RUNNING")
            report["stages"].append(stage)
            result_path = output/name/"report.json"
            try:
                receipt = supervisor.execute(command,directory,timeout,cwd=ROOT)
            except BaseException as exc:
                stage["supervisor_exception"] = dict(type=type(exc).__name__,message=str(exc))
                raise
            finally:
                for key,file in (("actual_runner",directory/"runner.json"),("actual_result",result_path)):
                    if file.is_file():
                        stage[key+"_identity"] = admission.reference.identity(file)
                        try:
                            value = json.loads(file.read_bytes())
                            stage[key] = value
                            if key == "actual_result" and value.get("native_executed") is True:
                                report["native_executed"] = True
                        except BaseException as exc:
                            stage[key+"_read_error"] = dict(type=type(exc).__name__,message=str(exc))
            complete = admission.reference.completed(receipt,directory,inputs)
            result = inputs.json(result_path)
            need(receipt["argv"] == command and receipt["timeout_seconds"] == timeout == 7200
                 and result["status"] == STATUSES[name]
                 and result["cases"] == 16 and result["explicit_activation_frames"] == 1
                 and result["original_complete_session0_preserved"] is True
                 and result["production_functions"] == 2877
                 and result["production_source_sha256"] == admission.SOURCE["sha256"]
                 and result["session_index"] == 0 and result["target_case_index"] == 12
                 and result["all3104_reference_rows_read_in_original_order_through_EOF"] is True
                 and result["complete3104_native_qualification"] is False
                 and result["actual_Torch_compared"] is True,
                 "the exact actual original sixteen-case first session, unchanged7200 deadline and complete result")
            binding.require_local(result["build"],result[
                "post_execution_build" if name == "native" else "post_readback_build"])
            binding.require_same_content(build,result["build"])
            stage.update(status="PASS",receipt=complete,result=admission.reference.identity(result_path),
                         actual_status=result["status"],actual_pid=receipt["pid"])
            print(common.canonical(dict(stage=name,status=result["status"],completed=len(report["stages"]))),flush=True)
        post = admission.bind(binary,candidate)
        binding.require_local(build,post)
        repeated = checker.source_check(checker)
        need(repeated == source_proof
             and reference_custody(evidence,reference,inputs) == report["complete_original_reference_custody"]
             and common.actual_code(sys.modules[__name__],Path(__file__).resolve(),
                                     (HERE/"launch.py").read_bytes()) == current_code,
             "all whole source proofs, actual code, cold bytes and reference custody remain unchanged")
        report.update(status="PASS_SUPERVISED_TYPED2877_ORIGINAL_SESSION0",
            post_execution_build=post,complete_source_postflight=repeated,
            all_inputs_unchanged=True,complete_inputs=inputs.recheck(),
            separate_final_qualification_required=True)
    except BaseException as exc:
        report.update(status="FAIL_SUPERVISED_TYPED2877_ORIGINAL_SESSION0",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        with (output/"report.json").open("x") as stream:
            stream.write(common.canonical(report)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","native_executed","explicit_activation_frames","public_qualification")}))


if __name__ == "__main__":
    main()
