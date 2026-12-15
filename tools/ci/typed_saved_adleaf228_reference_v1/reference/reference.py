#!/usr/bin/env python3
"""Capture all20 original typed Saved lifetimes under private official Torch custody."""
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
OBSERVER_SHA='505f1b11197a75e2f14894dda873989c65d49231dc1fb7054d70a6ada8357143'
PLAN_SHA='77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30'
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
    observer=support.load(HERE/'reference-observer.py','typed_saved_adleaf228_independent_observer')
    specs=observer.recipes()
    support.need(len(specs)==20,'all20 unchanged typed Saved recipes')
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
        support.need(len(lines)==len(observed['rows'])==20,'all20 original lines')
        counts=dict(cases=20,lifetimes=20,success=0,errors=0,checkpoints=0,snapshots=0,fields=0,saved_events=0,public_accesses=0,backward_calls=0,gradient_accesses=0)
        for index,(line,row) in enumerate(zip(lines,observed['rows'])):
            value=json.loads(line)
            expected=specs[index]
            support.need(line.endswith(b'\n') and len(line)==row['bytes']
                         and hashlib.sha256(line).hexdigest()==row['sha256'],
                         'entire original observation line and ledger')
            support.need(value['case_id']==row['case_id']==expected['case_id']
                          and value['recipe']==expected and value['status']==row['status']
                         and value['snapshots']==row['snapshots']
                         and len(value['saved_events'])==row['saved_events']
                         and len(value['public_accesses'])==row['public_accesses']
                         and len(value['backward_calls'])==row['backward_calls']
                         and len(value['gradient_accesses'])==row['gradient_accesses'],
                         'complete unchanged recipe, order and actual observation')
            support.need(value['status'] in ('ok','error'),'an actual outcome for every fixed input')
            counts['success' if value['status']=='ok' else 'errors']+=1
            counts['snapshots']+=row['snapshots']
            counts['checkpoints']+=row['checkpoints']
            counts['saved_events']+=row['saved_events']
            counts['public_accesses']+=row['public_accesses']
            counts['backward_calls']+=row['backward_calls'];counts['gradient_accesses']+=row['gradient_accesses']
        counts['fields']=17*counts['snapshots']
        support.need(inventory()==before,'all original executed producer sources unchanged')
        result=dict(schema='heptatorch.typed-saved-adleaf228.reference-capture.v1',
            status='PASS_REFERENCE_CAPTURE_COMPLETE20',counts=counts,source_inventory=before,
            observations=support.identity(output/'observations.jsonl'),
            observer_report=support.identity(output/'observer-report.json'),
            torch_version=torch.__version__,torch_git_version=torch.version.git_version,python=str(Path(sys.executable).resolve()),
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
