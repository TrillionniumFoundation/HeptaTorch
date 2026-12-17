#!/usr/bin/env python3
"""Execute the unchanged four resource recoveries on separately admitted native2398."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('strided_resource_cases',HERE/'cases.py')
cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
native,admission,s,need=cases.native,cases.admission,cases.s,cases.need
limits=cases.load(HERE/'limits.py','strided_resource_live_limits')
derivation=cases.load(HERE/'derivation.py','strided_resource_whole_inverse')
DERIVATION=derivation.verify()
PREVIOUS_DERIVATION=cases.load(HERE.parent/'rankn_strided_autograd_resources_v3/derivation.py','original_resource_v3_inverse').verify()
error_contract=cases.load(HERE/'error_contract.py','original_native_allocation_error_contract')
Runner=limits.make_runner(native)
PLAN=[('forward',0),('backward',0),('backward',1),('backward',2)]


def producer_paths():
    paths=set(native.producer_paths())|set(admission.producer_paths())
    paths.update([Path(__file__).resolve(),HERE/'cases.py',ROOT/'tests/differentiable_view_native_review/owner_client.py'])
    paths.update([HERE/'limits.py',HERE/'derivation.py',HERE/'edits.json',
        HERE.parent/'rankn_strided_autograd_resources_v1/cases.py',
        HERE.parent/'rankn_strided_autograd_resources_v1/run.py'])
    paths.update([HERE/'error_contract.py',*[HERE.parent/'rankn_strided_autograd_resources_v2'/name
        for name in ('cases.py','run.py','limits.py','derivation.py','edits.json')]])
    paths.update(HERE/name for name in ('read.py','supervise.py'))
    paths.update(HERE.parent/'rankn_strided_autograd_resources_v3'/name
        for name in ('cases.py','run.py','limits.py','derivation.py','edits.json','error_contract.py','read.py','supervise.py'))
    return sorted(paths)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('runtime','build-report','reference','output'):parser.add_argument('--'+name,type=Path,required=True)
    admission.arguments(parser);options=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertion-enabled native harness')
    admission.configure(options);build=admission.bind(options.runtime,options.build_report)
    allocation_contract=error_contract.verify(options.build_report)
    recipes=native.cases.cases();observed,reference=native.reader.read(options.reference,recipes)
    row,actual=recipes[0],observed[0]
    need(actual['id']==row['id'] and actual['outcome']['status']=='success','unchanged first actual-reference recipe')
    options.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        rel=path.relative_to(ROOT).as_posix();raw=path.read_bytes();sources[rel]=dict(bytes=len(raw),sha256=s.sha(raw))
        target=options.output/'producers'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    results,sessions,active=[],[],None
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name,frames=active.calls,owner_observations=active.owners,
            rollback_frames=active.rollbacks,exit_code=active.session.exit_code,stdout_EOF=True,stderr_EOF=True,
            owner_storage=active.cas.report(),address_space_events=active.limit_events))
        active=None
    try:
        for kind,free in PLAN:
            directory=options.output/(kind+'-free-'+str(free));directory.mkdir()
            active=Runner(options.runtime,directory,owner_cas=True)
            result=cases.resource_case(active,row,actual,kind,free);results.append(result);finish()
            print(json.dumps(dict(completed=result['id'],status=result['status'])),flush=True)
        # The changed-Version numerical population is separately executed on native2398.
        post=admission.bind(options.runtime,options.build_report);need(post==build,'all complete build and admission inputs unchanged')
        for rel,pin in sources.items():need(native.reader.identity(ROOT/rel)==pin,'every full frozen producer unchanged')
        need(native.reader.read(options.reference,recipes)[1]==reference,'entire actual reference remains unchanged')
        report=dict(schema='heptatorch.strided-autograd2398.resources.v4',resource_derivation=DERIVATION,
            previous_derivation=PREVIOUS_DERIVATION,allocation_contract=allocation_contract,
            status='PASS_NATIVE_STRIDED_AD2398_FOUR_RESOURCE_RECOVERIES',build=build,post_execution_build=post,
            reference=reference,reference_case_id=row['id'],reference_case_sha256=native.cases.digest(actual),
            sources=sources,cases=results,sessions=sessions,actual_oom_refusals=4,identical_request_recoveries=4,
            native_version_refusals=0,version_reconstruction_recoveries=0,version_population_executed=False,native_executed=True,
            fresh_Torch_executed=False,upstream_mutation_refusal_equivalence_claimed=False,
            noncanonical_contiguous_leaf_qualified=False,full_pytorch_rewrite_complete=False,
            frames=sum(x['frames'] for x in sessions),owner_observations=sum(x['owner_observations'] for x in sessions),
            rollback_frames=sum(x['rollback_frames'] for x in sessions))
        (options.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
        print(json.dumps({k:report[k] for k in ('status','actual_oom_refusals','frames','owner_observations','rollback_frames')}))
    except BaseException as error:
        cleanup=None
        if active is not None:
            try:active.owner('unexpected-failure-owner');finish()
            except BaseException as failure:cleanup=repr(failure)
        (options.output/'failure.json').write_text(json.dumps(dict(status='FAIL_NATIVE_STRIDED_AD_RESOURCES',
            error=repr(error),traceback=traceback.format_exc(),cleanup_error=cleanup,build=build,
            sources=sources,completed=results,sessions=sessions),sort_keys=True,indent=2)+'\n')
        raise


if __name__=='__main__':main()
