#!/usr/bin/env python3
"""Run all eight unchanged auxiliary native sessions and their full pure replay on typed2877."""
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
if hashlib.sha256(_raw).hexdigest() != "462a42e9626f9c15dab8b1be43efbc3aaa4c211dd5e7f2882885354407504a8f":
    raise AssertionError("whole auxiliary common source")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_launcher_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during launcher import")
admission = common.load(HERE/"native_admission.py","typed2877_launcher_actual_admission","c6d89188179283e9648120a12144ec62ebf18203c86528f3c3cb162055ebca25")
binding = common.load(HERE/"binding.py","typed2877_launcher_full_physical_binding","2657071ea1c4b357a17607578e64f2efa58686017bf83e0796525d89c2f63bf0")
need = common.need
STATUSES = {
    "negative-native": "PASS_NATIVE_TYPED2877_NONCONTIGUOUS8_VALUES_AND_REFUSALS",
    "negative-replay": "PASS_COMPLETE_TYPED2877_NONCONTIGUOUS8_PHYSICAL_READBACK",
}


def stages(binary, candidate, reference, output):
    shared = ["--binary",str(binary),"--candidate",str(candidate),"--reference",str(reference)]
    return (
        ("negative-native",HERE/"negative.py",
         ["--mode","native",*shared,"--output",str(output/"negative-native")],600),
        ("negative-replay",HERE/"negative.py",
         ["--mode","replay",*shared,"--native",str(output/"negative-native"),
          "--output",str(output/"negative-replay")],600),
    )


def reference_custody(evidence, reference, inputs, name="domain-reference-custody.json"):
    evidence, reference = Path(evidence).resolve(strict=True), Path(reference).resolve(strict=True)
    need(reference == evidence/"domain-reference/observed",
         "complete same-job private auxiliary reference in its declared output")
    report = inputs.json(evidence/name)
    need(report["schema"] == "heptatorch.typed-triangle.complete2487-noncontiguous-reference-custody.v1"
         and report["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE"
         and report["cases"] == 8
         and report["counts"] == dict(success=8,error=0,backward_success=48,backward_error=0)
         and report["actual_torch_collected_by_bound_producer"] is True
         and report["all_complete_inputs_unchanged"] is True
         and report["original_reports_modified"] is False
         and report["actual_torch_executed_by_reader"] is False
         and report["native_executed_by_reader"] is False
         and report["native_lifecycle_qualified"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "whole original fresh private reference custody with bounded execution claims")
    for path, fact in report["inputs"].items():
        inputs.read(Path(path),fact)
    collection = inputs.json(reference.parent/"report.json")
    receipt = inputs.json(reference.parent/"execution/runner.json")
    complete = admission.reference.completed(receipt,reference.parent/"execution",inputs)
    need(collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE"
         and collection["actual_torch_executed_by_full_derived_producer"] is True
         and collection["process"] == complete and collection["argv"] == receipt["argv"]
         and collection["actual_process_pid"] == receipt["pid"] == report["process"]["pid"]
         and receipt["timeout_seconds"] == 3600
         and receipt["argv"] == [report["process"]["executable"],"-I","-B",
             str(ROOT/"tests/typed_triangle_scoped_complete2487_v1/domain_reference.py"),
             "--wheel",str(Path(report["process"]["prefix"])/"pytorch-reference-wheel.whl"),
             "--lock",str(Path(report["process"]["prefix"])/"strict-oracle.lock"),
             "--output",str(reference)],
         "the complete actual private reference child retains its original3600s budget and exact argv")
    for path, fact in collection["complete_inputs"].items():
        inputs.read(Path(path),fact)
    return report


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
    report = dict(schema="heptatorch.scoped-main-typed-triangle.auxiliary-supervised.v1",
        status="RUNNING",cold_root=str(cold_root),evidence_root=str(evidence),stages=[],
        native_executed=False,native_executed_by_launcher=False,Torch_executed_by_launcher=False,
        actual_reference_admitted=False,explicit_activation_frames=0,
        all_eight_original_sessions_unactivated=True,original_late_invalid_status=7,
        original2492_failed_run=50058940042,original2492_failed_job=154406548570,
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
        reference = evidence/"domain-reference/observed"
        build = admission.bind(binary,candidate)
        report["build"] = build
        report["complete_original_reference_custody"] = reference_custody(evidence,reference,inputs)
        report["actual_reference_admitted"] = True
        supervisor = common.load(ROOT/"tests/current_runtime_process.py",
            "typed2877_original_auxiliary_process_supervisor",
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
            need(receipt["argv"] == command and receipt["timeout_seconds"] == timeout == 600
                 and result["status"] == STATUSES[name]
                 and result["cases"] == 8 and result["explicit_activation_frames"] == 0
                 and result["unchanged_v2_domain_sessions_unactivated"] is True
                 and result["actual_image_functions"] == 2877
                 and result["actual_image_source"] == admission.SOURCE
                 and result["original_late_invalid_status"] == 7
                 and result["actual_Torch_compared"] is True,
                 "the exact actual original eight-session entry, unchanged deadline and complete result")
            binding.require_local(result["build"],result["post_execution_build"])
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
        report.update(status="PASS_SUPERVISED_TYPED2877_ORIGINAL_AUXILIARY8",
            post_execution_build=post,complete_source_postflight=repeated,
            all_inputs_unchanged=True,complete_inputs=inputs.recheck(),
            separate_final_qualification_required=True)
    except BaseException as exc:
        report.update(status="FAIL_SUPERVISED_TYPED2877_ORIGINAL_AUXILIARY8",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        with (output/"report.json").open("x") as stream:
            stream.write(common.canonical(report)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","native_executed","explicit_activation_frames","public_qualification")}))


if __name__ == "__main__":
    main()
