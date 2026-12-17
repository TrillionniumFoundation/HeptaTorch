#!/usr/bin/env python3
"""Execute only the exact original16 cold/source prerequisites; retain all23 in the plan."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys,traceback
N=Path(__file__).resolve().parent;R=N/'HeptaTorch';E=N/'execution'
P=R/'tools/ci/common2764_f64_boundaries_v1/run.py'
PIN='7c6764e957f09d4dbf17c10d956fdbb77c0320c1df74ab76c52e6197354cabc0'
EXPECTED=['restore-parent2662','restore-inputs2671','restore-inputs2699','source-donor2553','cold-common2671','cold-common2678','cold-common2699','cold-common2711','observe-entire-cold2711','cold-common2712','cold-common2713','observe-entire-cold2713','cold-common2764','observe-entire-cold2764','check-entire2712-source','check-entire-boundary-source']
raw=P.read_bytes();assert hashlib.sha256(raw).hexdigest()==PIN
spec=importlib.util.spec_from_file_location('common2764_frozen_core_for_native_only',P)
ci=importlib.util.module_from_spec(spec);spec.loader.exec_module(ci)
def selected_stages(plan):
    result=[row for i,row in enumerate(plan['stages']) if i in [0,1,2,*range(5,18)]]
    ci.need([row['name'] for row in result]==EXPECTED and len(plan['stages'])==23,
            'only the explicitly selected unchanged16 cold/source stages')
    return result
def native_only_results(output):
    joint=json.loads((output/'joint-cold-observation/report.json').read_bytes())
    layout=json.loads((output/'layout-cold-observation/report.json').read_bytes())
    base=json.loads((output/'cold-observation/report.json').read_bytes())
    ci.need(joint['status']=='PASS_OBSERVED_COMPLETE_COLD2764_AND_ALL_SIX_BASE_BUILDS'
      and layout['status']=='PASS_OBSERVED_COMPLETE_COLD2713_AND_ALL_FIVE_BASE_BUILDS'
      and base['status']=='PASS_OBSERVED_COMPLETE_COLD2711_AND_ALL_THREE_BASE_BUILDS',
      'all original complete cold observation predicates actually passed')
    actual=ci.gate_binding().execution()
    ci.need(joint['observed_execution']==actual and actual['functions']==2764
      and actual['source_sha256']==ci.SOURCE,'same actual final image, never predicted ELF')
    before=(output/'joint-cold-observation/complete-build-before.json').read_bytes()
    after=(output/'joint-cold-observation/complete-build-after.json').read_bytes()
    ci.need(before==after and json.loads(before)==joint['complete_seven_build_admission'],
      'entire actual seven-build admission reread twice by original observer')
    ci.need(json.loads((output/'cold-observation/complete-original2699-before.json').read_bytes())
      ==base['complete_binding']['complete_original_common2699_admission'],
      'actual original2711 observer retains its complete original2699 admission')
    for directory in ('layout-cold-observation',):
        ci.need((output/directory/'complete-build-before.json').read_bytes()
            ==(output/directory/'complete-build-after.json').read_bytes(),
            'complete original ancestor observation before/after unchanged')
    source=json.loads((output/'complete2712-source-check/report.json').read_bytes())
    boundary=json.loads((output/'complete-boundary-source.json').read_bytes())
    ci.need(source['status']=='PASS_WHOLE_SOURCE_INVERSES_AND_UNCHANGED_ORIGINAL_F64_MODEL_ONLY'
      and boundary['status']=='PASS_COMPLETE_CAPACITY_MODEL_INVERSES_FIXED24_ALL10_AND38_CORRUPTIONS',
      'both complete original source/Owner-model/corruption gates passed')
    images=[]
    for count in [2671,2678,2699,2711,2712,2713,2764]:
        build=output/('common%d-build'%count)
        images.append(dict(functions=count,source=ci.identity(build/'aggregate.hepta'),
          native_image=ci.identity(build/'native/heptatorch'),native_report=ci.identity(build/'native/build.json'),
          outer_report=ci.identity(build/'build.json')))
    return dict(status='PASS_SEVEN_ACTUAL_COLD_BUILDS_COMPLETE_ANCESTOR_ADMISSION_AND_SOURCE_ONLY_GATES',
      observed_final_execution=actual,images=images,
      complete_seven_build_admission=dict(bytes=len(before),sha256=hashlib.sha256(before).hexdigest()),
      complete_joint_observation=ci.identity(output/'joint-cold-observation/report.json'),
      complete_layout_observation=ci.identity(output/'layout-cold-observation/report.json'),
      complete2711_observation=ci.identity(output/'cold-observation/report.json'),
      complete2712_source=ci.identity(output/'complete2712-source-check/report.json'),
      complete_boundary_source=ci.identity(output/'complete-boundary-source.json'),
      runtime_native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='execute')
original=''.join(raw.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno])
start=original.index('        report = dict(schema="heptatorch.common2764.f64-boundary-fresh-result.v1"')
end=original.index('\n    except BaseException:',start)
old_tail=original[start:end]
new_tail="""        report = dict(schema="heptatorch.common2764.partial-native-only-result.v1",
            status="PASS_PARTIAL_NATIVE_ONLY_SEVEN_COLD_BUILDS_AND_COMPLETE_SOURCE_ADMISSION",
            source_sha256=SOURCE,native_sha256=result["observed_final_execution"]["native_sha256"],
            functions=2764,complete_cold_builds=[2671,2678,2699,2711,2712,2713,2764],
            all_current_objects_cold_compiled=True,
            complete_original23_plan_retained=True,
            selected_original_stage_indices_1based=[1,2,3,*range(6,19)],
            executed_original_stages=[row["name"] for row in selected_stages(plan)],
            not_executed_original_stages=[row["name"] for row in plan["stages"] if row["name"] not in EXPECTED],
            full_original23_success_claimed=False,actual_fresh_Torch_executed=False,
            runtime_native_executed=False,direct_native_cases=0,numerical_qualification_granted=False,
            processes=processes,source_inputs=before,all_inputs_unchanged=True,
            generated_observed_input=identity(GENERATED),
            new_generated_layout_input=identity(GENERATED_LAYOUT),
            new_generated_joint_input=identity(GENERATED_JOINT),
            hosted_resource_profile=profile,hosted_resource_observations=observations,
            original_process_source_resource_and_complete_build_predicates_modified=False,
            original_historical_failures_reclassified=False,complete_results=result,
            full_original35_qualified=False,full_pytorch_rewrite_complete=False)
        save(output/"report.json",report)
        print(json.dumps(dict(status=report["status"],processes=len(processes),cold_builds=7,
            native_sha256=report["native_sha256"],numerical_qualification_granted=False)),flush=True)
"""
edits=[
 ('def execute(output, lock, before, plan):','def execute_native_only(output, lock, before, plan):'),
 ('    save(output / "plan.json", plan)','    save(output / "plan.json", plan)\n    save(output / "native-only-selection.json", dict(original_stage_count=23, selected_original_stage_indices_1based=[1,2,3,*range(6,19)], selected_original_stage_names=EXPECTED, fullcore_numerical_qualification_claimed=False))'),
 ('        for stage in plan["stages"]:','        for stage in selected_stages(plan):'),
 ('        result = check_results(output)','        result = native_only_results(output)'),
 ('            # Only the complete direct10 native and pure populations are executed here.',
  '            print(json.dumps(dict(completed_original_stage=stage["name"],exit_code=receipt["exit_code"])),flush=True)\n            # No reference/native/pure numerical stage is executed in this partial run.'),
 (old_tail,new_tail),
 ('FAIL_COMPLETE_FRESH_F64_BOUNDARY_ATTEMPT_PRESERVED','FAIL_PARTIAL_NATIVE_ONLY_ATTEMPT_PRESERVED'),
]
body=original
for a,b in edits:
    assert body.count(a)==1 and b not in body
    body=body.replace(a,b)
inverse=body
for a,b in reversed(edits):
    assert inverse.count(b)==1
    inverse=inverse.replace(b,a)
assert inverse==original
whole=raw.decode().replace(original,body)
assert whole.replace(body,original).encode()==raw
proof=dict(status='PASS_COMPLETE_ORIGINAL_EXECUTE_AND_WHOLE_MODULE_BYTE_INVERSE',
 source=dict(path=str(P),bytes=len(raw),sha256=PIN),
 original_execute_sha256=hashlib.sha256(original.encode()).hexdigest(),
 derived_execute_sha256=hashlib.sha256(body.encode()).hexdigest(),
 edits=[dict(before=a,after=b,occurrences=1) for a,b in edits],
 entire_original_module_restores=True,all_process_and_resource_code_retained=True,
 only_explicit_stage_selection_and_partial_terminal_scope_changed=True)
if __name__=='__main__':
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    ci.save(N/'native-only-execute-inverse.json',proof)
    (N/'native-only-execute.py').write_text(body)
    (N/'original-execute.py').write_text(original)
    lock,before=ci.fixed_inputs()
    copied=json.loads((N/'copy-and-plan.json').read_bytes())
    ci.need(before==copied['source_inputs'],'all579 verified frozen inputs unchanged before execution')
    plan=ci.make_plan(E,lock,before)
    ci.need(plan==copied['full_plan'],'same entire original23 plan and every argument')
    selected_stages(plan)
    ci.need(not E.exists() and not ci.GENERATED.exists() and not ci.GENERATED_LAYOUT.exists()
      and not ci.GENERATED_JOINT.exists(),'fresh actual native-only root and observed identities')
    scope=dict(ci.__dict__,selected_stages=selected_stages,native_only_results=native_only_results,EXPECTED=EXPECTED)
    exec(compile(body,str(N/'native-only-execute.py'),'exec',dont_inherit=True),scope)
    scope['execute_native_only'](E,lock,before,plan)
