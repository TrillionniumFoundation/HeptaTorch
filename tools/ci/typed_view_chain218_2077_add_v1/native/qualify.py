#!/usr/bin/env python3
"""Execute the frozen2077 Add-layout finite matrix against independently captured locked-Torch rows."""
from pathlib import Path
import argparse,json,resource,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump
import admit

def expected_cases(plan,controls):
    supported=[r for r in plan['cases']if r['domain']=='candidate-supported-finite']
    domain=[r for r in plan['cases']if r['domain']=='candidate-domain-refusal']
    need(len(supported)==26 and len(domain)==4,'complete26+4 independent input population')
    native_controls=controls.plans()
    need(len(native_controls)==14,'exact finite refusal and rollback controls')
    return [(r,'supported')for r in supported]+[(r,'domain')for r in domain]+[(r,'control')for r in native_controls]

def execute_case(core,controls,parts,binary,folder,row,kind,reference,session=None,persist=True):
    case=core.ChainRun(parts,binary,folder,row,reference=reference if kind=='supported'else None,
                       session=session,persist=persist)
    try:
        value=case.execute()if kind=='supported'else controls.execute_domain(case)if kind=='domain'else controls.execute(case)
        need(value['child_exit']==0,'original child cleanly completed')
        return case,value
    except BaseException:
        if persist:case.failure()
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('binding','build','reference','repository','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unchanged native coordinator')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    inputs=Inputs();binding,manifest,binary=admit.bind(a.binding,a.build,HERE.parent/'source-manifest.json',a.repository,inputs)
    for name in ('reference_actual','reference_root'):admit.whole(inputs,binding[name])
    import native_core as core
    import native_controls as controls
    import reference_records
    original,reference_proof=reference_records.read_all(a.reference,a.repository,inputs)
    plan=inputs.json(HERE.parent/'reference/fixed-inputs.json')
    refs={r['case_id']:r for r in original}
    selected=expected_cases(plan,controls)
    need(len(refs)==30 and all(refs[r['case_id']]['status']=='ok'for r,k in selected if k=='supported'),
         'all26 independently observed supported lifetimes must actually complete')
    parts=core.framework();output=a.output.resolve()
    need(not output.exists(),'new exclusive native evidence directory')
    output.mkdir(parents=True,exist_ok=False);results=[];current=None
    try:
        for row,kind in selected:
            current=dict(case_id=row['case_id'],kind=kind)
            case,value=execute_case(core,controls,parts,binary,output/row['case_id'],row,kind,refs.get(row['case_id']))
            dump(case.run.path/'case-report.json',value)
            results.append(dict(case_id=row['case_id'],kind=kind,recipe=row,result=value))
            print(json.dumps(dict(case_id=row['case_id'],kind=kind,status=value['status'],
                frames=value['frames'],owners=value['owners'],child_exit=value['child_exit']),sort_keys=True),flush=True)
        final=dict(schema='heptatorch.typed-chain218.native-qualification.v1',status='PASS_FINITE_STRICT_ORACLE_AND_OWNER',
            source=admit.SOURCE,elf=binding['elf'],functions=2077,objects=38,artifacts=120,
            supported_lifetimes=26,independent_domain_observations=4,native_control_children=14,
            native_domain_refusal_children=4,domain_refusals_are_not_Torch_rejections=True,
            child_count=44,cases=results,reference_proof=reference_proof,
            snapshots=sum(len(r['result']['snapshots'])for r in results),
            frames=sum(r['result']['frames']for r in results),
            owners=sum(r['result']['owners']for r in results),
            native_only_rollback_conditions=sum(len(r['result'].get('controls',r['result'].get('native_controls',[])))for r in results),
            general_autograd_qualified=False,Torch_executed=False,H_executed=False,
            source_manifest=admit.identity(inputs.read(HERE.parent/'source-manifest.json')),
            actual_binding=admit.identity(inputs.read(a.binding)),
            complete_inputs=inputs.recheck())
        need(len(results)==44 and all(r['result']['child_exit']==0 for r in results),'all fixed actual children')
        dump(output/'report.json',final)
        print(json.dumps({k:final[k]for k in ('status','child_count','supported_lifetimes','independent_domain_observations',
                        'native_control_children','frames','owners','snapshots')},sort_keys=True))
    except BaseException:
        dump(output/'failure.json',dict(schema='heptatorch.typed-chain218.native-failure.v1',
             current=current,completed_cases=len(results),traceback=traceback.format_exc(),
             partial_captures_preserved=True,automatic_retry=False,source=admit.SOURCE,elf=binding['elf']))
        raise

if __name__=='__main__':main()
