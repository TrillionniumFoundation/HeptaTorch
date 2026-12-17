#!/usr/bin/env python3
"""Execute all frozen rank-N F64 math cases, legacy actions, physical rollback and exact old-image controls."""
import argparse
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import engine
import evidence
import population
BASELINE_IMAGE='43770d3b1df4b9a6a4d652019cf11d729fca4443ad5fb300fec74df67bf55fe0'

def baseline_samples(reference):
    rows=[x['observation']['input'] for x in reference['report']['rows']]
    selected=[next(x for x in rows if x['id']=='f64-r%02d-c'%rank) for rank in range(65)]
    binding.need([len(x['input']['shape']) for x in selected]==list(range(65)),'all65 unchanged baseline ranks')
    return selected

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','build-report','source-package','reference-suite','baseline-binary','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'all isolated original native predicates')
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    inputs=binding.Inputs();result=dict(schema='heptatorch.rankn-f64-math-combined2504.native.v1',status='FAIL_INCOMPLETE',
        results=[],baseline_results=[],controls=None,failures=[],native_executed=False,Torch_executed=False,
        comparison_contract=engine.CONTRACT,source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,
        baseline_sha256=BASELINE_IMAGE,repository=str(args.repository.resolve()),build_report=str(args.build_report.resolve()),
        source_package=str(args.source_package.resolve()),reference_suite=str(args.reference_suite.resolve()),
        baseline_binary=str(args.baseline_binary.resolve()),full_pytorch_rewrite_complete=False)
    cas=None
    try:
        build,before=binding.admit(args.repository,args.build_report,args.source_package,inputs)
        binding.save(output/'complete-build-before.json',before);inputs.bind(output/'complete-build-before.json')
        inputs.bind(args.baseline_binary,BASELINE_IMAGE)
        reference=evidence.read_reference(args.reference_suite,args.repository,inputs)
        result.update(reference_report=reference['report_identity'],population=reference['report']['population'],
            actual_Torch_reference_admitted=True)
        s,observer,storage,wire,replay,unary=binding.helpers(args.repository,inputs)
        Live=engine.live_class(s);cas=storage.Writer(output/'owner-cas')
        def run(name,binary,function):
            session=None;record=dict(name=name,status='FAIL_INCOMPLETE')
            try:
                session=Live(binary,output/name,cas,wire,observer);result['native_executed']=True
                record['result']=function(session);record['status']=record['result']['status']
            except BaseException as error:
                record.update(status='FAIL_STRUCTURAL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
            finally:
                if session is not None:
                    try:
                        record['finish']=dict(session.finish(),name=name);record['frame_endpoints']=session.endpoints
                        binding.need(len(session.endpoints)==record['finish']['frames'],'both complete endpoints on every frame')
                    except BaseException as error:
                        record.update(status='FAIL_STRUCTURAL',finish_error=dict(type=type(error).__name__,message=str(error)))
                binding.save(output/name/'observation.json',record)
            return record
        for rank,sample in enumerate(baseline_samples(reference)):
            record=run('baseline-r%02d'%rank,args.baseline_binary.resolve(),lambda session:engine.baseline(session,s,sample))
            result['baseline_results'].append(record)
            if record['status']!='PASS_ORIGINAL2448_REFUSAL_OBSERVED':result['failures'].append(record['name'])
        for row in reference['report']['rows']:
            record=run('case-%04d'%row['index'],build/'heptatorch',lambda session:engine.execute(session,row,s,unary))
            result['results'].append(record)
            if record['status'] not in ('PASS','OPEN_INHERITED_CONSTRUCTOR_BOUNDARY'):result['failures'].append(record['name'])
            if row['index']%16==0 or record['status'].startswith('FAIL'):
                print(json.dumps(dict(index=row['index'],id=row['id'],status=record['status'],error=record.get('error'))),flush=True)
        fixture=baseline_samples(reference)[5]
        control=run('controls',build/'heptatorch',lambda session:engine.controls(session,s,unary,fixture))
        result['controls']=control
        if control['status']!='PASS':result['failures'].append('controls')
        _,after=binding.admit(args.repository,args.build_report,args.source_package,inputs)
        binding.save(output/'complete-build-after.json',after);inputs.bind(output/'complete-build-after.json')
        binding.need(before==after,'entire complete cold build unchanged')
        sessions=[*result['baseline_results'],*result['results'],control]
        result['counts']={key:sum(row.get('finish',{}).get(key,0) for row in sessions)
            for key in ('frames','owner_observations','rollback_bytes','readonly_bytes')}
        admitted=[row for row in result['results'] if row.get('result',{}).get('math_executed')]
        boundaries=[row['result']['id'] for row in result['results'] if row['status']=='OPEN_INHERITED_CONSTRUCTOR_BOUNDARY']
        binding.need(len(admitted)==285 and boundaries==list(population.BOUNDARIES),'all285 admitted cases and no excluded constructor recipe')
        inputs.recheck();result.update(cases=285,admitted_cases=285,operations=2850,new_math_calls=1140,rounding_calls=855,
            legacy_calls=855,baseline_ranks=65,baseline_refusals=455,original_math_baseline_refusals=260,rounding_baseline_refusals=195,constructor_boundaries=boundaries,
            all_inputs_unchanged=True,complete_build_before=binding.identity(inputs.bind(output/'complete-build-before.json')),
            complete_build_after=binding.identity(inputs.bind(output/'complete-build-after.json')))
        result['status']='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR' if not result['failures'] else 'FAIL'
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    if cas is not None:result['owner_cas']=cas.report()
    result['inputs']=inputs.records;binding.save(output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','admitted_cases','counts','failures','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR' else 1

if __name__=='__main__':raise SystemExit(main())
