#!/usr/bin/env python3
"""Propose activation and intent from complete actual SOURCE; never launch."""
from pathlib import Path
import argparse, copy, hashlib, importlib.util, json, sys

def admission(root):
    root=Path(root).absolute();contract_raw=(root/'reference-contract.json').read_bytes()
    c=json.loads(contract_raw);p=root/'admission.py';b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=c['local_inputs']['admission.py']['sha256']:
        raise ValueError('exact admission source')
    spec=importlib.util.spec_from_file_location('overlap_vjp167_admission',p)
    ad=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ad
    exec(compile(b,str(p),'exec',dont_inherit=True,optimize=0),ad.__dict__)
    return ad,contract_raw,ad.contract(c)

def propose(root, source_H, source_H_sha256, root_review, root_review_sha256, output):
    ad,contract_raw,c=admission(root);root=Path(root).absolute();out=Path(output).absolute()
    before=ad.source_manifest(root,c)
    ad.need(not out.exists() and not out.is_symlink(),'new proposal directory only')
    source=Path(c['paths']['source_output'])
    fields={'source_report':source/'report.json','source_proof':source/'source-input-proof.json',
        'source_manifest':source/'source-input-manifest.json','source_controls':source/'source-controls.json',
        'source_H':Path(source_H).absolute(),
        'root_SOURCE_review':Path(root_review).absolute()}
    pins={}
    for name,path in fields.items():
        expected=({'sha256':source_H_sha256} if name=='source_H' else
                  {'sha256':root_review_sha256} if name=='root_SOURCE_review' else None)
        _,pins[name]=ad.stable(path,expected)
    active=dict(schema=ad.ACTIVATION,status='BOUND_ACTUAL_SOURCE_ROOT_REVIEWED',
        source_contract=ad.identity(contract_raw),source_pass_verified_by_root=True,
        native_qualification=None,reference_result=None,**pins)
    active_raw=ad.encode(active)
    admitted=ad.bind_actual_source(root,c,contract_raw,active_raw)
    original=json.loads((root/'history/oracle151e2-original-H.json').read_bytes())['request']
    request=copy.deepcopy(original)
    request['args']=['-I','-B',str(root/'reference.py'),
        '--contract',str(root/'reference-contract.json'),
        '--expected-contract-sha256',ad.identity(contract_raw)['sha256'],
        '--expected-script-sha256',c['local_inputs']['reference.py']['sha256'],
        '--activation',c['paths']['activation'],
        '--expected-activation-sha256',ad.identity(active_raw)['sha256'],
        '--output',c['paths']['oracle_output'],'--oracle-lock',c['paths']['oracle_lock']]
    request['idempotency_key']='scope-overlap-view-vjp167-fixed48-reference-v1'
    ad.need({k:v for k,v in request.items() if k not in ('args','idempotency_key')}==
            {k:v for k,v in original.items() if k not in ('args','idempotency_key')},
            'unchanged original interpreter/environment/resources')
    derivation=dict(schema='heptatorch.overlap-vjp167.oracle-request-derivation.v1',
        original_actual_request=original,request=request,
        edits=[dict(field=key,before=original[key],after=request[key])
               for key in ('args','idempotency_key')],whole_forward_inverse=True,
        parent_numerical_credit_transferred=False)
    intent=dict(schema='heptatorch.overlap-vjp167.fixed48-oracle-intent.v1',
        status='DRAFT_EXACT_REQUEST_REQUIRES_ROOT_APPROVAL',launch_state='NOT_LAUNCHED',
        request=request,request_canonical_sha256=hashlib.sha256(
            json.dumps(request,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest(),
        Session_timeout_seconds=120,activation=dict(path=c['paths']['activation'],
            mode=0o600,nlink=1,**ad.identity(active_raw)),source_admission=admitted,
        root_SOURCE_review=pins['root_SOURCE_review'],
        original_actual_H=ad.identity((root/'history/oracle151e2-original-H.json').read_bytes()),
        fixed48_original=ad.identity((root/'recipes48.jsonl').read_bytes()),
        root_request_approval_is_external=True,no_future_report_hash_in_static_source=True,
        expected_reference_result=None,expected_native_result=None,
        native_executed=False,HIA_executed=False,compiler_executed=False)
    ad.recheck(before)
    for pin in pins.values():
        ad.need(ad.stable(pin['path'],pin)[1]==pin,'all actual SOURCE proposal inputs stable')
    out.mkdir(parents=True,exist_ok=False)
    ad.write(out/'activation.json',active_raw)
    ad.write(out/'oracle-intent.json',ad.encode(intent))
    ad.write(out/'request-derivation.json',ad.encode(derivation))
    ad.need('torch' not in sys.modules,'metadata proposal never imported Torch')
    return dict(status='PROPOSAL_ONLY_NOT_LAUNCHED',activation=ad.identity(active_raw),
        intent=ad.identity(ad.encode(intent)),derivation=ad.identity(ad.encode(derivation)))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('package','source-H','source-H-sha256','root-review','root-review-sha256','output'):
        p.add_argument('--'+name,required=True)
    a=p.parse_args()
    print(json.dumps(propose(a.package,a.source_H,a.source_H_sha256,a.root_review,
                            a.root_review_sha256,a.output),sort_keys=True))
