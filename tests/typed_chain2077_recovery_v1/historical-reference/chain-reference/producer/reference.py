#!/usr/bin/env python3
"""Capture twenty-six finite chains and four independent domain observations under private Torch custody."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import reference_support as support

SUPPORT_SHA='5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f'
OBSERVER_SHA='c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94'
PLAN_SHA='393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6'
SOURCES=('reference_support.py','reference-observer.py','reference.py','collect.py',
         'fixed-inputs.json')

def inventory():
    return {name:support.identity(HERE/name) for name in SOURCES}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
                 and not sys.flags.no_site and sys.version_info[:2]==(3,12),
                 'fresh isolated dedicated CPython3.12')
    before=inventory()
    for name,pin in (('reference_support.py',SUPPORT_SHA),('reference-observer.py',OBSERVER_SHA),
                     ('fixed-inputs.json',PLAN_SHA)):
        support.need(before[name]['sha256']==pin,('whole frozen reference source',name))
    observer=support.load(HERE/'reference-observer.py','typed_chain218_independent_observer')
    specs=observer.recipes()
    support.need(len(specs)==30 and sum(r['domain']=='candidate-supported-finite'for r in specs)==26 and sum(r['domain']=='candidate-domain-refusal'for r in specs)==4,'all twenty-six supported and four independent domain inputs')
    import torch
    support.need(torch.__version__=='2.15.0+cpu' and torch.version.cuda is None,
                 'fixed official CPU reference')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    output=args.output.resolve()
    support.need(not output.exists(),'new complete reference record directory')
    try:
        observed=observer.observe_all(torch,output)
        raw=(output/'observations.jsonl').read_bytes()
        lines=raw.splitlines(keepends=True)
        support.need(len(lines)==len(observed['rows'])==30,'all thirty original lines')
        counts=dict(cases=30,lifetimes=30,supported_inputs=26,domain_observations=4,success=0,errors=0,checkpoints=0,snapshots=0,fields=0,successful_backward_calls=0)
        for index,(line,row) in enumerate(zip(lines,observed['rows'])):
            value=json.loads(line)
            expected=specs[index]
            support.need(line.endswith(b'\n') and len(line)==row['bytes']
                         and hashlib.sha256(line).hexdigest()==row['sha256'],
                         'entire original observation line and ledger')
            support.need(value['case_id']==row['case_id']==expected['case_id']
                         and value['domain']==row['domain']==expected['domain']
                         and value['recipe']==expected and value['status']==row['status']
                         and value['snapshots']==row['snapshots']
                         and value['successful_backward_calls']==row['successful_backward_calls'],
                         'complete unchanged recipe, order and actual observation')
            support.need(value['status'] in ('ok','error'),'an actual outcome for every fixed input')
            counts['success' if value['status']=='ok' else 'errors']+=1
            counts['snapshots']+=row['snapshots']
            counts['checkpoints']+=row['checkpoints']
            counts['successful_backward_calls']+=row['successful_backward_calls']
        counts['fields']=17*counts['snapshots']
        support.need(inventory()==before,'all original executed producer sources unchanged')
        result=dict(schema='heptatorch.typed-chain218.reference-capture.v1',
            status='PASS_REFERENCE_CAPTURE_COMPLETE30',counts=counts,source_inventory=before,
            observations=support.identity(output/'observations.jsonl'),
            observer_report=support.identity(output/'observer-report.json'),
            torch_version=torch.__version__,python=str(Path(sys.executable).resolve()),
            no_candidate_executed=True,integer_model_not_used_as_reference=True,
            all_errors_preserved=True,observation_equality_not_yet_established=True,
            original_denominator_preserved=True,current_private_custody_provided_by_collector=True)
        support.dump(output/'report.json',result)
        print(json.dumps(dict(status=result['status'],counts=counts),sort_keys=True))
    except BaseException as error:
        output.mkdir(parents=True,exist_ok=True)
        support.dump(output/'failure.json',dict(status='FAIL',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),automatic_retry=False,
            all_partial_observations_preserved=True))
        raise

if __name__=='__main__':main()
