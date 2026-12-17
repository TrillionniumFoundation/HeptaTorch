#!/usr/bin/env python3
"""All original direct10/typed4/F32 8+300/clone2 gates on restored common2778."""
import argparse,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

def arguments():
    shared=load(ROOT/"tests/common2778_native_v1/binding.py","existing2778_argument_schema")
    parser=shared.arguments(argparse.ArgumentParser(description=__doc__,allow_abbrev=False))
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan",action="store_true")
    modes.add_argument("--execute",action="store_true")
    for name in ("oracle-python","wheel","pip-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("use Python -I -S -B with assertions enabled")
    for name,value in vars(args).items():
        if isinstance(value,Path):setattr(args,name,value.absolute())
    return args

def main():
    args=arguments()
    api=load(HERE/"context.py","existing2778_explicit_physical_execution_context")
    context=api.Context(args)
    lock,core_lock,before,core=context.fixed_phase_inputs()
    phase,phase_proof=context.phase()
    core_plan=core.plan()
    phase_output=context.output/"coexistence"
    phase_plan=phase.plan(context.output,phase_output)
    whole=dict(schema="heptatorch.common2778.existing-eight-populations.plan.v1",
        source_sha256=api.SOURCE,native_sha256=context.binding.execution()["native_sha256"],
        complete_actual_existing_cold_builds=[2671,2678,2699,2711,2712,2713,2764,2778],
        new_cold_builds=0,old_fresh23_plus14_execution_claimed=False,
        existing_installed_Oracle=True,new_installation_claimed=False,
        fresh_reference_populations=[dict(cases=24,events=96,native_subset=10),
            dict(cases=8,events=40),dict(cases=300,events=1500),dict(cases=2,events=8)],
        typed4_reference_archived_and_entire_original_pure_reexecuted=True,
        actual_candidate_populations=[10,4,8,300,2],
        original_core_execution=core_plan,complete_original_phase14=phase_plan,
        execution_processes=21,whole_phase_inverse=phase_proof,
        whole_F32_coordinator_inverse=context.f32_derivation,
        source_inputs=before,physical_source_paths={k:str(v) for k,v in context._capture.items()},
        source_modes=context._source_modes,unchanged_original_resource_profile=context.profile,
        native_or_Torch_executed_by_plan=False,
        original35_groups_or_full_PyTorch_qualified=False)
    api.need(len(core_plan["stages"])==7 and len(phase_plan["stages"])==14,
             "all explicit existing-input stages and every original coexistence phase")
    if args.plan:
        print(json.dumps(whole,indent=2,sort_keys=True))
        return 0
    # Source provenance is already complete; execution still must pass every
    # original resource, frame, numerical, Owner, rollback and pure predicate.
    try:
        core_result=core.execute(lock,before,core_plan)
        api.save(context.output/"whole-existing-populations-plan.json",whole)
        api.save(context.output/"complete-phase14-derivation.json",phase_proof)
        phase.execute(context.output,phase_output,lock,core_lock,before,core,phase_plan)
        phase_result=json.loads((phase_output/"report.json").read_bytes())
        api.need(phase_result["status"]==phase.STATUS
                 and phase_result["complete_eight_build_before_after_equal"] is True,
                 "every original typed/F32/F64clone population actually completed")
        api.need(core.check_results(context.output)==core_result["complete_results"],
                 "entire prior direct10 reference/native/pure join remains unchanged after coexistence")
        after_lock,after_core,after,unused=context.fixed_phase_inputs()
        api.need((after_lock,after_core,after)==(lock,core_lock,before),"all complete physical producers unchanged")
        report=dict(schema="heptatorch.common2778.existing-eight-complete-populations.result.v1",
            status="PASS_EXISTING_EIGHT_COLD_ALL_DIRECT10_TYPED4_F32_8_300_AND_F64_CLONE2_ORIGINAL_GATES",
            source_sha256=api.SOURCE,native_sha256=context.binding.execution()["native_sha256"],
            functions=2778,new_cold_builds=0,
            complete_actual_existing_cold_builds=[2671,2678,2699,2711,2712,2713,2764,2778],
            old_fresh23_plus14_execution_claimed=False,new_installation_claimed=False,
            actual_new_processes=21,actual_candidate_populations=[10,4,8,300,2],
            actual_candidate_sessions=632,core_result=core_result,phase_result=phase_result,
            all_original_source_numeric_Owner_lifetime_rollback_EOF_pure_predicates_preserved=True,
            all_original_inputs_and_failures_retained=True,
            source_inputs=before,complete_physical_source_paths=whole["physical_source_paths"],
            full_original35_qualified=False,full_pytorch_rewrite_complete=False)
        api.save(context.output/"complete-populations-report.json",report)
        print(json.dumps(dict(status=report["status"],processes=21,candidate_sessions=632)),flush=True)
        return 0
    except BaseException:
        if context.output.is_dir():
            api.save(context.output/"complete-populations-failure.json",dict(
                status="FAIL_EXISTING_INPUTS_COMPLETE_POPULATIONS_ATTEMPT_RETAINED",
                traceback=traceback.format_exc(),whole_plan=whole,
                original_outputs_deleted=False,original_failures_reclassified=False))
        raise

if __name__=="__main__":raise SystemExit(main())
