#!/usr/bin/env python3
"""Actual matched-control resource boundary for the new first-gradient clone."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('clone_resource_frozen_v4_reader',HERE.parent/'rankn_strided_autograd_resources_v4/read.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
legacy=old.execution
cases,native,s,need=old.cases,old.native,old.s,old.need
admission,Runner=legacy.admission,legacy.Runner
layout=cases.load(HERE.parent/'rankn_strided_leaf_layout_v1/cases.py','clone_resource_fixed_layout_recipes')
reader=cases.load(HERE.parent/'rankn_strided_leaf_layout_v1/reference_rows.py','clone_resource_actual_layout_reader')
contract=cases.load(HERE/'contract.py','clone_resource_complete_source_contract')
POPULATION='6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41'
PLAN=(('canonical-control','leaf-layout-rank05-canonical-outside-leaf-logical-span-v0'),
      ('singleton-clone','leaf-layout-rank05-first-singleton-zero-outside-leaf-logical-span-v0'))


def population(reference):
    recipes=layout.cases()
    need(len(recipes)==112 and layout.digest(recipes)==POPULATION,'entire frozen112 layout population')
    observed,proof=reader.read(reference,recipes)
    need(len(observed)==112,'all112 retained actual observations')
    indexed={row['id']:(row,actual) for row,actual in zip(recipes,observed)}
    selected=[indexed[identifier] for _,identifier in PLAN]
    for row,actual in selected:
        need(row['id']==actual['id'] and actual['outcome']['status']=='success','literal actual successful reference')
    left,right=(json.loads(json.dumps(row)) for row,_ in selected)
    need(left.pop('leaf_layout')=='canonical' and right.pop('leaf_layout')=='first-singleton-zero','fixed distinct singleton layouts')
    left.pop('id');right.pop('id')
    need(left['leaf']['shape'][0]==right['leaf']['shape'][0]==1 and right['leaf']['strides'][0]==0
         and left['leaf']['strides'][0]>0,'exact first singleton stride contrast')
    right['leaf']['strides'][0]=left['leaf']['strides'][0]
    need(left==right,'all other recipe bytes, geometry, physical values, offsets and seeds equal')
    return recipes,selected,proof


def capacity_control(run,row,actual):
    label='canonical-backward-storage-free-3'
    leaf,seed,_=cases.create_leaf_seed(run,row,label)
    view=run.call([native.view_command(leaf,row['view'])],label+':view')[0]['value']
    run.memory(label+':before-pressure-owner').population([leaf,view,seed],[leaf,view,seed])
    crowded=cases.pressure(run,3,label+':pressure')
    limit=run.limit_address_space(label)
    run.call([native.command(5,leaf)],label+':bounded-query-preflight')
    _,before=cases.table_state(run,label+':bounded-before-success')
    need(before['free']['2']==3,'control begins with the same three free Storage rows')
    command=native.command(2,view,seed,1)
    reply=run.call([command],label+':actual-bounded-backward')
    need(reply[0]['value']==1,'canonical backward succeeds under the actual bound')
    _,after=cases.table_state(run,label+':bounded-after-success')
    need(after['free']['2']==1,'complete bounded canonical gradient retains two Storage rows without table growth')
    restored=run.restore_address_space(label)
    cases.release_pressure(run,crowded,label)
    state=cases.gradient_matches(run,leaf,view,seed,row,actual,label)
    cases.clear_all(run,leaf,view,seed,label)
    return dict(id=label,status='PASS_MATCHED_CANONICAL_BACKWARD_WITH_THREE_FREE_STORAGE_ROWS',
        free_storage_before=3,actual_error=0,address_space_limit=limit,restored_address_space_limit=restored,
        bounded_owner_before=before,bounded_owner_after=after,pressure=crowded,
        request_sha256=s.sha(s.wire.packet([command])),actual_state=state,
        retained_actual_reference_case=actual['id'],all_owners_reclaimed=True,
        intermediate_allocation_failure_site_instrumented=False)


def execute(kind,run,row,actual):
    if kind=='canonical-control':return capacity_control(run,row,actual)
    need(kind=='singleton-clone','predeclared clone-sensitive resource contrast')
    return cases.resource_case(run,row,actual,'backward',3)


def producer_paths():
    paths=set(legacy.producer_paths())|{ROOT/name for name in reader.SOURCE_NAMES}
    paths.update((HERE/name for name in ('run.py','read.py','supervise.py','contract.py','contract.json')))
    paths.add(old.ORIGINAL)
    return sorted(paths)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('runtime','build-report','reference','output'):parser.add_argument('--'+name,type=Path,required=True)
    admission.arguments(parser);options=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertion-enabled actual resource gate')
    admission.configure(options);build=admission.bind(options.runtime,options.build_report)
    binding=contract.verify(options.build_report)
    recipes,selected,reference=population(options.reference)
    options.output.mkdir(parents=True,exist_ok=False)
    sources={path.relative_to(ROOT).as_posix():native.reader.identity(path) for path in producer_paths()}
    for name in sources:
        destination=options.output/'producers'/name;destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((ROOT/name).read_bytes())
    results,sessions,failures=[],[],[]
    for (kind,identifier),(row,actual) in zip(PLAN,selected):
        directory=options.output/kind;directory.mkdir()
        active=Runner(options.runtime,directory,owner_cas=True)
        try:
            result=execute(kind,active,row,actual)
            results.append(result)
        except BaseException as error:
            active.owner('unexpected-failure-complete-owner')
            failure=dict(directory=kind,id=identifier,error=repr(error),traceback=traceback.format_exc())
            failures.append(failure);results.append(dict(status='FAIL_PREDECLARED_RESOURCE_CONTRAST',**failure))
        finally:
            active.finish()
        sessions.append(dict(directory=kind,frames=active.calls,owner_observations=active.owners,
            rollback_frames=active.rollbacks,exit_code=active.session.exit_code,stdout_EOF=True,stderr_EOF=True,
            owner_storage=active.cas.report(),address_space_events=active.limit_events))
        print(json.dumps(dict(completed=identifier,status=results[-1]['status'])),flush=True)
    post=admission.bind(options.runtime,options.build_report)
    need(post==build,'all complete admitted source and build records unchanged')
    need(contract.verify(options.build_report)==binding,'all complete resource and compiled clone sources unchanged')
    need(population(options.reference)[2]==reference,'entire actual112 reference unchanged')
    need(all(native.reader.identity(ROOT/name)==pin for name,pin in sources.items()),'every complete original producer remains unchanged')
    success=not failures and len(results)==2 and all(x['exit_code']==0 for x in sessions)
    report=dict(schema='heptatorch.strided-autograd2398.clone-resources.v5',
        status='PASS_NATIVE2398_MATCHED_CLONE_RESOURCE_CONTRAST' if success else 'FAIL_NATIVE2398_MATCHED_CLONE_RESOURCE_CONTRAST',
        build=build,post_execution_build=post,source_contract=binding,reference=reference,
        reference_cases=[dict(id=row['id'],recipe_sha256=layout.digest(row),actual_sha256=layout.digest(actual)) for row,actual in selected],
        sources=sources,cases=results,sessions=sessions,failures=failures,
        frames=sum(x['frames'] for x in sessions),owner_observations=sum(x['owner_observations'] for x in sessions),
        rollback_frames=sum(x['rollback_frames'] for x in sessions),
        native_executed=True,fresh_Torch_executed=False,host_tensor_arithmetic=False,
        same_geometry_and_values_except_first_singleton_stride=True,
        original_resource_failure_and_recovery_function_unchanged=True,
        exact_intermediate_allocation_site_instrumented=False,
        general_allocator_failure_coverage_claimed=False,full_pytorch_rewrite_complete=False)
    name='report.json' if success else 'failure.json'
    with (options.output/name).open('x') as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps({key:report[key] for key in ('status','frames','owner_observations','rollback_frames')}))
    if not success:raise SystemExit(1)


if __name__=='__main__':main()
