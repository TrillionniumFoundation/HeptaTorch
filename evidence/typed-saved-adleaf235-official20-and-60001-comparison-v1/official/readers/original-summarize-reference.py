#!/usr/bin/env python3
"""Read full20 reference records and preserve every original line plus actual Saved/alias facts."""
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
    original_lines=inputs.read(a.reference/'reference/observations.jsonl').splitlines(keepends=True)
    need(len(original_lines)==len(rows)==20,'all original20 lines retained')
    printed=[]
    for row,raw in zip(rows,original_lines):
        checkpoints=[dict(label=item['label'],actual_roles={
            name:{k:value[k]for k in ('version','shape','strides','numel','storage_offset',
                'storage_bytes','logical_hex','requires_grad','is_leaf','grad_fn','is_view','base_is_none')}
            for name,value in item['snapshots'].items()})for item in row['timeline']]
        result=dict(case_id=row['case_id'],dtype=row['dtype'],status=row['status'],
             actual_error=row.get('error'),actual_checkpoints=checkpoints,
             actual_saved_events=row['saved_events'],release_order=row['release_order'],
             actual_public_accesses=row['public_accesses'],original_identity=row.get('original_identity'),
             actual_backward_calls=row['backward_calls'],actual_gradient_accesses=row['gradient_accesses'],
             actual_identity_checkpoints=[{k:item[k]for k in ('label','identities','saved_owners',
                 'known_public_weak_liveness','storage_expired','gradient_bindings','known_holder_weak_liveness')}for item in row['timeline']],
             final_tensor_weak_liveness=row['final_tensor_weak_liveness'],
             final_holder_weak_liveness=row['final_holder_weak_liveness'],
             final_storage_expired=row['final_storage_expired'])
        printed.append(result)
        # This transport field contains every byte of the original JSONL row.
        # It is separate from the readable projection and is never regenerated from row.
        print(json.dumps(dict(schema='heptatorch.saved-adleaf228.original-line.v1',
            case_id=row['case_id'],bytes=len(raw),sha256=reference_records.sha(raw),
            original_line_utf8=raw.decode('utf-8'),readable_actual=result),
            sort_keys=True,allow_nan=False),flush=True)
    lifetime_failures=[r['case_id']for r in rows if r['final_storage_expired']is not True or any(r['final_tensor_weak_liveness'].values())or any(r['final_holder_weak_liveness'].values())]
    failures=[r['case_id']for r in rows if r['status']!='ok' or r['case_id']in lifetime_failures]
    report=dict(schema='heptatorch.typed-saved-adleaf228.reference-summary.v1',
        status='PASS_COMPLETE_REFERENCE_OBSERVATIONS'if not failures else'FAIL_REFERENCE_OBSERVATIONS',
        rows=printed,complete_reference_proof=proof,complete_inputs=inputs.recheck(),
        observation_errors=failures,terminal_release_failures=lifetime_failures,Version_normalized=False,fields_normalized=False,
        HIA_executed=False,native_qualification=False,full_SavedVariable_qualification=False)
    need(not a.output.exists(),'new summary directory');a.output.mkdir(parents=True)
    dump(a.output/'report.json',report)
    print(json.dumps(dict(status=report['status'],counts=proof['counts'],observation_errors=failures),sort_keys=True))
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
