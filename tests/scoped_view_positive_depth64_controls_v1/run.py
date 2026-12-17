"""Supervise complete parent88, successor16 and paired parent16 controls with fresh references."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "76d72a42088563de487deeb534a96ffefd115433eaf53b967960b34640dbc0d8"
CONSTRUCT_SHA = "1d849dd992301b5a580aca6e8b07d14886e0938713c0d3e1f8e8c60a405e398f"
PARENT_BOUNDARIES_SHA = "a321f1c5ed631cc6b5897cbec15f8c53586c5eb23e57e613280416dd49a9096d"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("whole boundary coordinator common source")
_spec = importlib.util.spec_from_file_location("scope_boundary_run_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
need = common.need
construct = common.load(HERE/"construct.py","scope_boundary_run_constructor",CONSTRUCT_SHA)
STAGES = ("construct-parent88","construct-candidate16","reference-parent88","reference-candidate16",
          "parent88","candidate16","paired-parent16-native","paired-parent16-replay")
DEADLINES = (600,600,5400,5400,7800,7800,3600,3600)
ORIGINAL_PACKAGE = ROOT/"tests/typed_view_vjp_common_v1"
SUPERVISOR = ROOT/"tests/current_runtime_process.py"


def stage_plan(output, parent_build, candidate_build, prefix, manifest, python):
    output,parent_build,candidate_build,prefix,manifest = map(Path,(output,parent_build,candidate_build,prefix,manifest))
    generated = output/"generated"
    reference = output/"references"
    populations = output/"populations"
    shared = ["--original-package",str(ORIGINAL_PACKAGE)]
    rows = []
    for profile in ("parent88","candidate16"):
        rows.append((STAGES[len(rows)],[str(python),"-I","-S","-B",str(HERE/"construct.py"),
                     "--profile",profile,"--output",str(generated/profile)],DEADLINES[len(rows)]))
    for profile in ("parent88","candidate16"):
        rows.append((STAGES[len(rows)],[str(python),"-I","-S","-B",str(HERE/"collect.py"),
                     "--producer",str(generated/profile/"producer"),"--prefix",str(prefix),
                     "--copied-manifest",str(manifest),"--output",str(reference/profile)],DEADLINES[len(rows)]))
    for profile,build in (("parent88",parent_build),("candidate16",candidate_build)):
        rows.append((STAGES[len(rows)],[str(python),"-I","-S","-B",str(generated/profile/"producer/run.py"),
                     "--binary",str(build/"cold-a/heptatorch"),"--build-report",str(build/"candidate.json"),
                     "--reference",str(reference/profile),*shared,"--supervisor",str(SUPERVISOR),
                     "--output",str(populations/profile)],DEADLINES[len(rows)]))
    base = [str(python),"-I","-S","-B",str(HERE/"parent_boundaries.py"),
            "--parent-producer",str(generated/"parent88/producer"),
            "--candidate-producer",str(generated/"candidate16/producer"),
            "--parent-build",str(parent_build),"--reference",str(reference/"candidate16"),*shared]
    rows.append((STAGES[len(rows)],[*base,"--mode","native","--output",str(populations/"parent-boundaries16")],
                 DEADLINES[len(rows)]))
    rows.append((STAGES[len(rows)],[*base,"--mode","replay","--record",str(populations/"parent-boundaries16"),
                 "--output",str(populations/"parent-boundaries16-replay.json")],DEADLINES[len(rows)]))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","prefix","copied-manifest","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled complete controls coordinator")
    for name in ("parent_build","candidate_build","prefix","copied_manifest","preflight"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    output=args.output.absolute()
    need(output==output.resolve(),"canonical fresh complete controls directory")
    inputs=common.Inputs()
    for path in common.producer_paths():
        key=path.relative_to(ROOT).as_posix()
        inputs.read(path,dict(sha256=common.ORIGINAL_PINS[key]) if key in common.ORIGINAL_PINS else None)
    inputs.read(HERE/"construct.py",dict(sha256=CONSTRUCT_SHA))
    inputs.read(HERE/"parent_boundaries.py",dict(sha256=PARENT_BOUNDARIES_SHA))
    preflight=inputs.json(args.preflight)
    need(preflight["schema"]=="heptatorch.scoped-positive64.boundary-source.v1"
         and preflight["status"]=="PASS_COMPLETE_PARENT88_SUCCESSOR16_BOUNDARY_SOURCE"
         and preflight["parent_cases"]==88 and preflight["successor_cases"]==16
         and preflight["paired_parent_boundary_cases"]==16 and preflight["native_executed"] is False,
         "complete source gate before every actual boundary population")
    proof_path=ROOT/"tests/scoped_view_positive_depth64_v1/admission.py"
    paired=common.load(proof_path,"scope_control_outer_four_cold",
        common.ORIGINAL_PINS[proof_path.relative_to(ROOT).as_posix()])
    before_build=paired.admit(args.parent_build,args.candidate_build)
    process=common.load(SUPERVISOR,"scope_control_original_supervisor",
        common.ORIGINAL_PINS[SUPERVISOR.relative_to(ROOT).as_posix()])
    output.mkdir(parents=True,exist_ok=False)
    plan=stage_plan(output,args.parent_build,args.candidate_build,args.prefix,args.copied_manifest,sys.executable)
    need(tuple(row[0] for row in plan)==STAGES and tuple(row[2] for row in plan)==DEADLINES,
         "all original inner budgets and explicit host composition budgets")
    report=dict(schema="heptatorch.scoped-positive64.boundary-execution.v1",status="RUNNING",
        parent_build=str(args.parent_build),candidate_build=str(args.candidate_build),
        prefix=str(args.prefix),copied_manifest=str(args.copied_manifest),preflight_path=str(args.preflight),
        preflight=preflight,preflight_identity=common.identity(args.preflight),
        before_build=before_build,processes=[],source_producers=inputs.recheck(),
        original_process_supervisor=common.identity(SUPERVISOR),
        original_numeric_and_pure_child_seconds=3600,original_private_actual_seconds=3600,
        original_private_verification_seconds=600,native_allocator_faults_executed=False,
        old_runtime_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        for label,argv,deadline in plan:
            folder=output/"processes"/label
            folder.mkdir(parents=True,exist_ok=False)
            receipt=process.execute(argv,folder,deadline,cwd=ROOT)
            report["processes"].append(dict(stage=label,receipt=str(folder/"runner.json"),
                receipt_identity=common.identity(folder/"runner.json")))
            common.completed(receipt,folder,common.Inputs())
            if label.startswith("construct-"):
                profile=label[len("construct-"):]
                proof=construct.validate(output/"generated"/profile/"producer")
                need(proof==json.loads((output/"generated"/profile/"source-admission.json").read_bytes())
                     and json.loads((folder/"runner.stdout").read_bytes())==proof,
                     "complete actually constructed original and successor source proof")
        populations={}
        for profile,cases,backs in (("parent88",88,500),("candidate16",16,96)):
            directory=output/"populations"/profile
            supervised=json.loads((directory/"report.json").read_bytes())
            native=json.loads((directory/"native/report.json").read_bytes())
            replay=json.loads((directory/"replay.json").read_bytes())
            need(supervised["schema"]=="heptatorch.scope-positive64-"+profile+"-2440.supervised"+str(cases)+".v1"
                 and supervised["status"]=="PASS_SUPERVISED_TYPED_BACKWARD"+str(cases)+"_WITH_COMPLETE_RAW_REPLAY"
                 and native["status"]=="PASS_COMPLETE_TYPED_BACKWARD"+str(cases)+"_NATIVE"
                 and replay["status"]=="PASS_COMPLETE_TYPED_BACKWARD"+str(cases)+"_RAW_REPLAY"
                 and supervised["original_reference_cases"]==cases and len(native["children"])==cases
                 and supervised["actual_counts"]==native["actual_counts"]==replay["actual_counts"]
                 and native["actual_counts"]["backwards"]==backs
                 and replay["native_record"]==common.identity(directory/"native/report.json")
                 and supervised["native_report"]==replay["native_record"]
                 and supervised["replay_report"]==common.identity(directory/"replay.json"),
                 "whole original and successor native and pure results with exact complete denominators")
            populations[profile]=dict(supervised=supervised,native=common.identity(directory/"native/report.json"),
                                      replay=replay,reference=common.identity(output/"references"/profile/"report.json"))
        parent_native=json.loads((output/"populations/parent-boundaries16/report.json").read_bytes())
        parent_replay=json.loads((output/"populations/parent-boundaries16-replay.json").read_bytes())
        need(parent_native["status"]=="PASS_COMPLETE_PARENT16_SINGLETON_AND_DEPTH9_REFUSALS_WITH_FULL_OWNER"
             and parent_replay["status"]=="PASS_COMPLETE_PARENT16_BOUNDARY_RAW_REPLAY"
             and parent_replay["native_record"]==common.identity(output/"populations/parent-boundaries16/report.json")
             and parent_native["actual_counts"]==parent_replay["actual_counts"]
             and parent_native["native_children"]==parent_replay["native_children"]==16,
             "every paired parent boundary and complete actual raw replay")
        after_build=paired.admit(args.parent_build,args.candidate_build)
        need(after_build==before_build and inputs.recheck()==report["source_producers"],
             "all full source/four-cold inputs and actual producers unchanged after every process")
        report.update(status="PASS_COMPLETE_PARENT88_SUCCESSOR16_AND_PAIRED_PARENT16_EXECUTION",
            populations=populations,paired_parent_boundary_native=common.identity(output/"populations/parent-boundaries16/report.json"),
            paired_parent_boundary_replay=parent_replay,after_build=after_build,
            original_parent_cases=88,original_parent_supported=80,original_parent_refusals=8,
            successor_cases=16,paired_parent_boundary_cases=16,actual_native_children=120,
            complete_actual_fresh_reference_cases=104,parent_actual_backwards=500,successor_actual_backwards=96,
            original_parent_singleton_refusals=16,original_parent_depth9_refusals=16,
            native_executed=True,complete_independent_final_reader_required=True)
    except BaseException:
        report.update(status="FAIL",traceback=traceback.format_exc())
        raise
    finally:
        common.dump(output/"report.json",report)
    print(common.canonical({key:report[key] for key in ("status","original_parent_cases","successor_cases",
        "paired_parent_boundary_cases","actual_native_children","parent_actual_backwards","successor_actual_backwards")}),flush=True)


if __name__=="__main__":
    main()
