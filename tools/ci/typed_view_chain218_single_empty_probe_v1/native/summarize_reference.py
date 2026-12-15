#!/usr/bin/env python3
"""Read all original reference records and display actual grad Versions without rewriting."""
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,dump
import reference_records

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('reference','repository','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete reference reader')
    inputs=Inputs();rows,proof=reference_records.read_all(a.reference,a.repository,inputs)
    printed=[]
    for row in rows:
        checkpoints=[]
        for item in row['timeline']:
            roles={name:{k:value[k]for k in ('version','shape','strides','numel','storage_offset',
                'storage_bytes','logical_hex','requires_grad','is_leaf','grad_fn','is_view','base_is_none')}
                for name,value in item['snapshots'].items()
                if name in ('bound_gradient','oldgrad','newgrad','retained_parent_gradient')}
            if roles:checkpoints.append(dict(label=item['label'],actual_gradient_roles=roles))
        result=dict(case_id=row['case_id'],domain=row['domain'],dtype=row['dtype'],status=row['status'],
             actual_error=row.get('error'),successful_backward_calls=row['successful_backward_calls'],
             gradient_checkpoints=checkpoints)
        printed.append(result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
    failures=[r['case_id']for r in rows if r['domain']=='candidate-supported-finite'and r['status']!='ok']
    report=dict(schema='heptatorch.typed-chain218.single-empty-probe.reference-summary.v1',
        status='PASS_COMPLETE_REFERENCE_OBSERVATIONS'if not failures else'FAIL_SUPPORTED_REFERENCE_OBSERVATIONS',
        rows=printed,complete_reference_proof=proof,complete_inputs=inputs.recheck(),
        supported_errors=failures,Version_normalized=False,fields_normalized=False,
        HIA_executed=False,native_qualification=False)
    need(not a.output.exists(),'new summary directory');a.output.mkdir(parents=True)
    dump(a.output/'report.json',report)
    print(json.dumps(dict(status=report['status'],counts=proof['counts'],supported_errors=failures),sort_keys=True))
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
