"""Original complete direct10 predicates under an explicit existing-eight-cold profile."""
import hashlib,json,os,shutil,sys,traceback
from pathlib import Path
SOURCE="c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
STATUS="PASS_EXISTING_EIGHT_COLD_INPUTS_COMPLETE24_FRESH_REFERENCE_AND_ALL_DIRECT10_NATIVE_PURE"
NATIVE=_CONTEXT.binding.execution()["native_sha256"]
REFERENCE=_CONTEXT.baseline_root/"tests/common2712_f64_seed_reference_v3"
LAYOUT_BOUNDARY=_CONTEXT.baseline_root/"tests/common2713_f64_seed_boundaries_v1"
BOUNDARY=_CONTEXT.baseline_root/"tests/common2764_f64_seed_boundaries_v1"
need,load,identity,save=(_CONTEXT.original_core.need,_CONTEXT.original_core.load,
                         _CONTEXT.original_core.identity,_CONTEXT.original_core.save)
verify_coordinator_inverse=_CONTEXT.original_core.verify_coordinator_inverse

def gate_binding():
    return _CONTEXT.binding

def reference_reader():
    return _CONTEXT.original_core.reference_reader()

_process_source,_qualifier_source,_qualifier_proof=_CONTEXT.derivation.derive_core_qualifiers()
_check_source,_check_proof=_CONTEXT.derivation.derive_core_check()
exec(compile(_process_source+"\n"+_qualifier_source+"\n"+_check_source,
             __file__+":entire-original-terminals","exec",dont_inherit=True,optimize=0),globals())

def plan():
    context=_CONTEXT;F=context.output;E=context.baseline_execution;R=context.baseline_root
    flags=[sys.executable,"-I","-S","-B"];stages=[]
    def stage(name,argv,timeout=1200):
        stages.append(dict(name=name,argv=argv,timeout_seconds=timeout,expected_exit=0))
    stage("read-official-wheel-completely",[*flags,
        str(R/"tools/ci/common2699_full_gates_v1/wheel_readback.py"),
        "--wheel",str(context.wheel),"--reference-inputs",str(E/"gate-inputs2699"),
        "--output",str(F/"complete-wheel-readback.json")],600)
    stage("check-entire2712-source",[*flags,
        str(R/"tests/common2712_f64_factory_successor_v1/check.py"),
        "--source",str(E/"common2712-build/aggregate.hepta"),
        "--ancestor-source",str(E/"common2699-build/aggregate.hepta"),
        "--output",str(F/"complete2712-source-check")])
    stage("check-entire-boundary-source",[*flags,str(BOUNDARY/"check.py"),
        "--output",str(F/"complete-boundary-source.json")])
    stage("check-successor-source",[*flags,
        str(context.current_root/"tests/common2778_f64_seed_boundaries_v1/check.py"),
        "--output",str(F/"direct10-source-preflight")],300)
    reference=F/"fresh-f64-reference"
    stage("fresh-f64-reference",[*flags,str(REFERENCE/"collect_reference.py"),
        "--python",str(context.oracle_python),"--output",str(reference),"--timeout","600"],900)
    common=context.build_arguments()+["--reference",str(reference),"--temporary-root",str(F/"temporary")]
    for mode in ("native","replay"):
        argv=[*flags,str(context.current_root/"tests/common2778_f64_seed_boundaries_v1/run.py"),
              "--mode",mode,*common,"--output",str(F/("f64-"+mode))]
        if mode=="replay":argv+=["--evidence",str(F/"f64-native")]
        stage("f64-"+mode,argv)
    need(len(stages)==7,"full wheel, both original source gates, source successor, fresh24 and complete native10/pure")
    return dict(schema="heptatorch.common2778.existing-eight-core.plan.v1",stages=stages,
        source_sha256=SOURCE,native_sha256=NATIVE,new_cold_builds=0,
        complete_existing_cold_builds=[2671,2678,2699,2711,2712,2713,2764,2778],
        original_fresh23_execution_claimed=False,new_installation_claimed=False,
        actual_fresh_reference_cases=24,actual_fresh_reference_events=96,
        direct_native_cases=10,direct_native_backward_calls=30,
        remaining14_observations_are_diagnostic=True,
        original_native_and_pure_predicates_modified=False,
        profile=context.profile,full_pytorch_rewrite_complete=False)

def execute(lock,before,planned):
    context=_CONTEXT;F=context.output
    need(not F.exists() and F.parent.is_dir(),"fresh explicit existing-input execution output")
    F.mkdir()
    save(F/"plan.json",planned)
    startup=context.resources.observation(F,F)
    save(F/"resource-startup.json",dict(profile=context.profile,observation=startup))
    need(context.resources.violation(startup,context.profile,startup=True) is None,
         "unchanged original8GiB disk/3GiB memory startup and complete4GiB output cap")
    (F/"temporary").mkdir();(F/"requests").mkdir()
    (context.current_root/"build").mkdir(exist_ok=True)
    (context.baseline_root/"build").mkdir(exist_ok=True)
    save(F/"explicit-existing-profile.json",dict(
        complete_original_cold_outputs_rechecked=True,new_cold_builds=0,
        new_installation_claimed=False,original_fresh23_execution_claimed=False,
        source_and_Oracle_path_mapping_is_explicit=True,
        unchanged_resource_profile=context.profile,
        resource_output_accounting="all new execution artifacts under this output; immutable restored build inputs are read-only"))
    captures=F/"coordinator-producers"
    for name,pin in before.items():
        src=context.source_path(name);dst=captures/name;dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst)
        need(identity(dst)==pin and src.stat().st_mode==dst.stat().st_mode,"complete source capture bytes and modes")
    save(F/"producer-manifest.json",before)
    save(F/"physical-source-paths.json",{name:str(path) for name,path in context._capture.items()})
    save(F/"whole-original-derivations.json",dict(F32=context.f32_derivation,
        core_qualifier=_qualifier_proof,core_complete_result_reader=_check_proof))
    processes=[];observations=[]
    try:
        oracle_before=context.oracle_inputs();save(F/"existing-oracle-inputs-before.json",oracle_before)
        initial=context.complete_binding(F);save(F/"complete-eight-build-before.json",initial)
        for stage in planned["stages"]:
            observation=context.resources.observation(F,F)
            need(context.resources.violation(observation,context.profile) is None,"original continuous reserve")
            observations.append(dict(stage=stage["name"],before=observation))
            save(F/"resource-observations.json",observations)
            directory=F/"processes"/stage["name"]
            save(F/"requests"/(stage["name"]+".json"),stage)
            print(json.dumps(dict(stage=stage["name"],state="started")),flush=True)
            with context.oracle_guard(stage) as oracle_guard:
                receipt=context.resources.execute(stage["argv"],directory,stage["timeout_seconds"],
                    F,F,context.profile)
                save(directory/"shared-oracle-lock.json",oracle_guard)
            save(directory/"process.json",receipt)
            processes.append(dict(name=stage["name"],receipt=receipt,expected_exit=stage["expected_exit"]))
            save(F/"completed-processes.json",processes)
            complete_process(receipt,directory,stage["expected_exit"])
            report=json.loads((directory/"resource-report.json").read_bytes())
            need(receipt.get("resource_violation") is None and report["actual_process_resource_violation"] is None
                 and report["final_resource_violation"] is None and report["profile"]==context.profile,
                 "every complete original process/resource predicate retained")
            observations[-1]["after"]=context.resources.observation(F,F)
            need(context.resources.violation(observations[-1]["after"],context.profile) is None,
                 "unchanged final stage reserve")
            save(F/"resource-observations.json",observations)
        result=check_results(F)
        successor=json.loads((F/"direct10-source-preflight/report.json").read_bytes())
        need(successor["status"]=="PASS_COMPLETE_DRIVER_INVERSE_FROZEN_PROTOTYPES_AND_REAL_HELP"
             and len(successor["controls"])==3
             and successor["actual_full_eight_build_binding_executed_here"] is False,
             "honest separate source-only successor proof plus actual full runtime gate")
        final=context.complete_binding(F);save(F/"complete-eight-build-after.json",final)
        need(final==initial,"every complete existing cold source/object/stream/report/native proof unchanged")
        oracle_after=context.oracle_inputs();save(F/"existing-oracle-inputs-after.json",oracle_after)
        need(oracle_after==oracle_before,"whole actual interpreter entry/wheel/original pip bytes unchanged")
        current_lock,unused,current,unused_core=context.fixed_phase_inputs()
        need(current_lock==lock and current==before,"all actual physical source bytes and paths unchanged")
        for name,pin in before.items():
            need(identity(captures/name)==pin and context.source_path(name).stat().st_mode==(captures/name).stat().st_mode,
                 "all complete captured producer bytes and modes unchanged")
        report=dict(schema="heptatorch.common2778.existing-eight-core.result.v1",status=STATUS,
            source_sha256=SOURCE,native_sha256=NATIVE,functions=2778,
            complete_existing_cold_builds=[2671,2678,2699,2711,2712,2713,2764,2778],
            new_cold_builds=0,original_fresh23_execution_claimed=False,
            actual_fresh_Torch_executed=True,new_installation_claimed=False,
            actual_reference_cases=24,actual_reference_events=96,
            direct_native_cases=10,direct_native_backward_calls=30,
            remaining14_native_qualification_claimed=False,
            original_numeric_Owner_lifetime_rollback_and_full_pure_predicates_modified=False,
            complete_existing_build_before_after_equal=True,complete_results=result,
            source_inputs=before,all_inputs_unchanged=True,processes=processes,
            hosted_resource_profile=context.profile,hosted_resource_observations=observations,
            original_source_gates_and38_corruptions_executed=True,successor_source_preflight=successor,
            all_original35_groups_qualified=False,full_pytorch_rewrite_complete=False)
        save(F/"report.json",report)
        print(json.dumps(dict(status=STATUS,processes=len(processes),cases=10,reference_cases=24)),flush=True)
        return report
    except BaseException:
        save(F/"failure.json",dict(status="FAIL_EXISTING_EIGHT_BUILD_REGRESSION_ATTEMPT_RETAINED",
            traceback=traceback.format_exc(),processes=processes,source_inputs=before,
            original_outputs_deleted=False,numerical_qualification_transferred=False))
        raise
