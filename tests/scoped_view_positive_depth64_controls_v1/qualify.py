"""Pure final qualification of every parent88, successor16 and paired-parent16 recorded obligation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COMMON_SHA="76d72a42088563de487deeb534a96ffefd115433eaf53b967960b34640dbc0d8"
CONSTRUCT_SHA="1d849dd992301b5a580aca6e8b07d14886e0938713c0d3e1f8e8c60a405e398f"
RUN_SHA="4d203b6e9bcb576e75551bd6f0a042577be0836d73064db4287a7d13f66447db"
PARENT_SHA="a321f1c5ed631cc6b5897cbec15f8c53586c5eb23e57e613280416dd49a9096d"
REFERENCE_SHA="ed383decd37ca612dce642dacd91c37299c429af275d9d4817874d886edf3e03"
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!=COMMON_SHA:raise AssertionError("whole final controls common")
_spec=importlib.util.spec_from_file_location("scope_boundary_final_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
need=common.need
construct=common.load(HERE/"construct.py","scope_boundary_final_constructor",CONSTRUCT_SHA)
driver=common.load(HERE/"run.py","scope_boundary_final_driver",RUN_SHA)
parent=common.load(HERE/"parent_boundaries.py","scope_boundary_final_parent",PARENT_SHA)
reference_reader=common.load(HERE/"reference_custody.py","scope_boundary_final_reference",REFERENCE_SHA)


def invoke(argv, callback):
    before=sys.argv[:]
    try:
        sys.argv[:]=argv
        callback()
    finally:
        sys.argv[:]=before


def receipt(inputs,folder,argv,deadline):
    actual=inputs.json(folder/"runner.json")
    common.completed(actual,folder,inputs)
    need(actual["argv"]==argv and actual["timeout_seconds"]==deadline,
         "entire actual host command, current source and unchanged original inner process deadline")
    return actual


def original_family(inputs,root,profile,build,reference,generated,output):
    total=88 if profile=="parent88" else 16
    expected_backwards=500 if profile=="parent88" else 96
    supervised=inputs.json(root/"report.json")
    native=inputs.json(root/"native/report.json")
    replay=inputs.json(root/"replay.json")
    source=construct.validate(generated)
    copied_source=construct.validate(root/"producer")
    need(source==copied_source and source["profile"]==profile,
         "all twenty-nine original/current numerical producer files and exact whole source inverses")
    expected={
        "supervised":"PASS_SUPERVISED_TYPED_BACKWARD"+str(total)+"_WITH_COMPLETE_RAW_REPLAY",
        "native":"PASS_COMPLETE_TYPED_BACKWARD"+str(total)+"_NATIVE",
        "replay":"PASS_COMPLETE_TYPED_BACKWARD"+str(total)+"_RAW_REPLAY"}
    need(supervised["schema"]=="heptatorch.scope-positive64-"+profile+"-2440.supervised"+str(total)+".v1"
         and supervised["status"]==expected["supervised"] and native["status"]==expected["native"]
         and replay["status"]==expected["replay"] and supervised["original_reference_cases"]==total
         and len(native["children"])==replay["children"]==total
         and native["source_sha256"]==build["source"]["sha256"]
         and native["native_sha256"]==build["native"]["sha256"]
         and supervised["native_report"]==replay["native_record"]==common.identity(root/"native/report.json")
         and supervised["replay_report"]==common.identity(root/"replay.json")
         and supervised["actual_counts"]==native["actual_counts"]==replay["actual_counts"]
         and native["actual_counts"]["backwards"]==expected_backwards,
         "full exact original/current native and raw-reader report contract")
    for name in ("frames","owner_observations","ordered_events","fields"):
        need(supervised[name]==native[name]==replay[name],"complete actual numerical and custody denominator")
    with parent.package(root/"producer",("support","reference_binding","execution_adapter","execution_support")) as package:
        fresh=package.reference_binding.bind(reference)
        need(native["reference"]==fresh,"whole actual private reference including every byte/mode/Owner-independent observation")
        stage_names=("native"+str(total),"raw-replay"+str(total))
        need([row["stage"]for row in supervised["processes"]]==list(stage_names),
             "both complete original numeric/pure child receipts")
        python=None
        for stage,row in zip(stage_names,supervised["processes"],strict=True):
            folder=root/"processes"/stage
            actual=inputs.json(folder/"runner.json")
            python=actual["argv"][0] if python is None else python
            if stage.startswith("native"):
                argv=[python,"-I","-S","-B",str(root/"producer/qualify.py"),
                    "--binary",str(Path(build["root"])/"cold-a/heptatorch"),
                    "--build-report",str(Path(build["root"])/"candidate.json"),
                    "--reference",str(reference),"--original-package",str(driver.ORIGINAL_PACKAGE),
                    "--output",str(root/"native")]
            else:
                argv=[python,"-I","-S","-B",str(root/"producer/read_record.py"),
                    "--record",str(root/"native"),"--original-package",str(driver.ORIGINAL_PACKAGE),
                    "--output",str(root/"replay.json")]
            receipt(inputs,folder,argv,3600)
            need(row==dict(stage=stage,receipt=str(folder/"runner.json"),
                 receipt_identity=common.identity(folder/"runner.json")),"whole original actual process authority")
        invoke([str(root/"producer/read_record.py"),"--record",str(root/"native"),
                "--original-package",str(driver.ORIGINAL_PACKAGE),"--output",str(output)],
               lambda:package.execution_adapter.run("read_record"))
        final=inputs.json(output)
        need(final==replay and package.reference_binding.bind(reference)==fresh,
             "complete whole original raw reader independently repeated with fresh output and unchanged custody")
    expected_files={"report.json","replay.json",*("producer/"+name for name in source["current_files"])}
    expected_files.update("native/"+name for name in native["files"])
    expected_files.add("native/report.json")
    for stage in stage_names:
        expected_files.update("processes/"+stage+"/runner."+suffix for suffix in ("json","stdout","stderr"))
    need(set(reference_reader.custody_module().census(root))==expected_files,
         "every numerical producer/process/native/CAS/replay artifact accounted for")
    return dict(source=source,supervised=supervised,native_report=common.identity(root/"native/report.json"),
                reference=fresh,original_replay=replay,complete_fresh_final_replay=final,
                actual_files=expected_files)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("execution","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled pure final complete boundary reader")
    root=args.execution.resolve(strict=True)
    preflight_path=args.preflight.resolve(strict=True)
    output=args.output.absolute()
    need(output==output.resolve() and not output.is_relative_to(root),"separate canonical fresh final result directory")
    output.mkdir(parents=True,exist_ok=False)
    inputs=common.Inputs()
    raw_report=inputs.read(root/"report.json")
    execution=json.loads(raw_report)
    preflight=inputs.json(preflight_path)
    need(execution["schema"]=="heptatorch.scoped-positive64.boundary-execution.v1"
         and execution["status"]=="PASS_COMPLETE_PARENT88_SUCCESSOR16_AND_PAIRED_PARENT16_EXECUTION"
         and execution["preflight"]==preflight and execution["preflight_path"]==str(preflight_path)
         and execution["preflight_identity"]==common.identity(preflight_path)
         and execution["original_parent_cases"]==88 and execution["original_parent_supported"]==80
         and execution["original_parent_refusals"]==8 and execution["successor_cases"]==16
         and execution["paired_parent_boundary_cases"]==16 and execution["actual_native_children"]==120
         and execution["complete_actual_fresh_reference_cases"]==104
         and execution["parent_actual_backwards"]==500 and execution["successor_actual_backwards"]==96
         and execution["old_runtime_qualification_transferred"] is False,
         "whole completed source-distinct runtime population; no partial result accepted")
    check=common.load(HERE/"check.py","scope_boundary_actual_final_source_check",
        preflight["current_sources"]["check.py"]["sha256"])
    need(check.check()==preflight,"entire current source guard and all original source controls independently rerun")
    expected_source_paths={str(path)for path in common.producer_paths()}|{str(preflight_path)}
    need(set(execution["source_producers"])==expected_source_paths,"all current and original execution inputs")
    for path,fact in execution["source_producers"].items():
        inputs.read(path,fact)
    custody=reference_reader.custody_module()
    evidence_before=custody.census(root)
    build_path=ROOT/"tests/scoped_view_positive_depth64_v1/admission.py"
    binding=common.load(build_path,"scope_boundary_final_four_cold",
        common.ORIGINAL_PINS[build_path.relative_to(ROOT).as_posix()])
    parent_build=Path(execution["parent_build"]).resolve(strict=True)
    candidate_build=Path(execution["candidate_build"]).resolve(strict=True)
    complete_build=binding.admit(parent_build,candidate_build)
    need(complete_build==execution["before_build"]==execution["after_build"],
         "entire canonical parent, explicit successor and four actual cold images")
    stages=driver.stage_plan(root,parent_build,candidate_build,Path(execution["prefix"]),
        Path(execution["copied_manifest"]),sys.executable)
    need([row["stage"]for row in execution["processes"]]==list(driver.STAGES),
         "all eight actual outer processes retained")
    expected_files={"report.json"}
    for row,(stage,argv,deadline)in zip(execution["processes"],stages,strict=True):
        folder=root/"processes"/stage
        receipt(inputs,folder,argv,deadline)
        need(row==dict(stage=stage,receipt=str(folder/"runner.json"),
             receipt_identity=common.identity(folder/"runner.json")),"whole exact current outer process receipt")
        expected_files.update("processes/"+stage+"/runner."+suffix for suffix in ("json","stdout","stderr"))
    families={}
    for profile,side in (("parent88","parent"),("candidate16","candidate")):
        generated=root/"generated"/profile/"producer"
        source=construct.validate(generated)
        need(inputs.json(generated.parent/"source-admission.json")==source,
             "complete actually materialized source proof")
        expected_files.add("generated/"+profile+"/source-admission.json")
        expected_files.update("generated/"+profile+"/producer/"+name for name in source["current_files"])
        selected=dict(complete_build["sides"][side])
        selected["root"]=str(parent_build if side=="parent"else candidate_build)
        family=original_family(inputs,root/"populations"/profile,profile,selected,
            root/"references"/profile,generated,output/(profile+"-complete-final-replay.json"))
        expected_files.update("populations/"+profile+"/"+name for name in family.pop("actual_files"))
        expected_files.update("references/"+profile+"/"+name for name in family["reference"]["physical_files"])
        need(execution["populations"][profile]==dict(supervised=family["supervised"],
             native=family["native_report"],replay=family["original_replay"],
             reference=common.identity(root/"references"/profile/"report.json")),
             "entire outer family result binds every actual complete internal report")
        families[profile]=family
    parent_record=root/"populations/parent-boundaries16"
    old_parent_replay=inputs.json(root/"populations/parent-boundaries16-replay.json")
    parent_native=inputs.json(parent_record/"report.json")
    parent_out=output/"parent-boundaries16-complete-final-replay.json"
    argv=[str(HERE/"parent_boundaries.py"),"--mode","replay",
        "--parent-producer",str(root/"generated/parent88/producer"),
        "--candidate-producer",str(root/"generated/candidate16/producer"),
        "--parent-build",str(parent_build),"--reference",str(root/"references/candidate16"),
        "--original-package",str(driver.ORIGINAL_PACKAGE),"--record",str(parent_record),"--output",str(parent_out)]
    invoke(argv,parent.main)
    parent_final=inputs.json(parent_out)
    need(parent_final==old_parent_replay==execution["paired_parent_boundary_replay"]
         and execution["paired_parent_boundary_native"]==common.identity(parent_record/"report.json")
         and parent_native["source_sha256"]==complete_build["sides"]["parent"]["source"]["sha256"]
         and parent_native["native_sha256"]==complete_build["sides"]["parent"]["native"]["sha256"],
         "all parent16 actual refusals and every full raw/Owner predicate independently repeated")
    expected_files.update("populations/parent-boundaries16/"+name for name in parent_native["files"])
    expected_files.update(("populations/parent-boundaries16/report.json","populations/parent-boundaries16-replay.json"))
    need(set(evidence_before)==expected_files and custody.census(root)==evidence_before,
         "entire native/source/process/reference/CAS evidence census; no unexplained or omitted member")
    need(inputs.read(root/"report.json")==raw_report and check.check()==preflight
         and binding.admit(parent_build,candidate_build)==complete_build,
         "all original/current sources, four cold images and complete evidence remain unchanged")
    inputs.recheck()
    numerical={name:families[name]["complete_fresh_final_replay"]["actual_counts"]
               for name in ("parent88","candidate16")}
    result=dict(schema="heptatorch.scoped-positive64.boundaries-final.v1",
        status="PASS_COMPLETE_PARENT88_AND_SUCCESSOR16_WITH_PAIRED_PARENT16_BOUNDARIES",
        complete_source_preflight=preflight,complete_four_cold_admission=complete_build,
        complete_execution=common.byte_identity(raw_report),complete_original_and_successor_families=families,
        complete_paired_parent_boundaries=parent_final,complete_evidence_files=evidence_before,
        parent_cases=88,parent_supported=80,parent_refusals=8,successor_cases=16,
        paired_parent_boundary_cases=16,actual_native_children=120,actual_fresh_reference_cases=104,
        parent_actual_backwards=500,successor_actual_backwards=96,
        original_parent_depth9_refusals_in_original88=40,
        extra_parent_depth9_refusals=16,extra_parent_singleton_refusals=16,
        successor_actual_depth64_cases=16,successor_depth65_refusals=32,successor_singleton_cases=8,
        original_private_reference_full_records_retained=True,
        original_empty0_and_legacy218_refusals_not_relaxed=True,
        actual_counts=numerical,full_raw_replays_reexecuted=120,
        reader_native_or_Torch_executed=False,old_runtime_qualification_transferred=False,
        qualification_scope="explicit scoped2300 positive-count depth64 and retained original parent88 only",
        typed3104_qualification_transferred=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    common.dump(output/"report.json",result)
    print(common.canonical(result),flush=True)


if __name__=="__main__":
    main()
