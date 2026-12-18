"""Compose only frozen source-proof repairs; keep every original33 predicate."""
import base64
import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
S='tools/current_runtime/successor_admission'
D='tools/current_runtime/original35_a38_dispatch_r151_v1'
F='tools/current_runtime/resource_frame_domain_r151_v1'
TARGET='/data/heptatorch-original35-a38-source33-r151-v2/candidate'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()


def load(path,raw,name):
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module


def one(raw,before,after):
    if isinstance(before,str):before=before.encode()
    if isinstance(after,str):after=after.encode()
    assert raw.count(before)==1 and before!=after
    changed=raw.replace(before,after,1)
    assert changed.count(after)==1 and changed.replace(after,before,1)==raw
    return changed,dict(original_sha256=sha(raw),derived_sha256=sha(changed),
        replacements=[dict(before=before.decode(),after=after.decode(),count=1)],
        whole_file_inverse_exact=True,original_case_or_numeric_predicates_modified=False)


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
    request_raw=(HERE/'request.json').read_bytes();request=json.loads(request_raw)
    before={}
    data={}
    for name,row in request['inputs'].items():
        raw=Path(row['path']).read_bytes();assert pin(raw)==row['pin'],name
        before[name]=pin(raw);data[name]=raw
    prior=json.loads(data['prior-package'])
    assert pin(data['prior-package'])==dict(bytes=6185408,sha256='afd7477a351f7daac8f5fda6060721f31cef3519fba1c0db3093aed15f631c97')
    overlay={rel:base64.b64decode(value,validate=True) for rel,value in prior['files'].items()}
    assert all(pin(raw)==prior['pins'][rel] for rel,raw in overlay.items())
    assert len(prior['pins'])==137 and len(overlay)==136
    config=json.loads(overlay[S+'/run-config.json'])
    original_config=copy.deepcopy(config)
    ledger=json.loads(overlay[S+'/derivations.json'])
    assert sha(overlay[S+'/derivations.json'])==config['derivations_sha256']
    helpers=config['helper_inputs'];previous_helpers=copy.deepcopy(helpers)
    helper_proofs={}
    changed_paths=set()
    def helper(relative,raw):
        overlay[relative]=raw;helpers[relative]=sha(raw);changed_paths.add(relative)
    def derived_helper(relative,after,proof,label):
        before_raw=overlay[relative]
        assert sha(before_raw)==proof['original_sha256'] and sha(after)==proof['derived_sha256']
        restored=after
        for row in reversed(proof['replacements']):
            old,new=row['before'].encode(),row['after'].encode()
            assert row['count']==1 and restored.count(new)==1
            restored=restored.replace(new,old,1)
        assert restored==before_raw
        helper(relative,after)
        helper_proofs[relative]=dict(proof,label=label)
    # The entire first failed a38 audit and its original historical inverse stay available.
    assert overlay[D+'/resource_audit_domain.py']==data['resource-basis']
    resource_inverse=json.loads(data['resource-inverse'])
    resource_inverse['replacements']=[dict(row,count=1) for row in resource_inverse['replacements']]
    derived_helper(D+'/resource_audit_domain.py',data['resource-audit'],resource_inverse,
                   'complete Half successor proof with unchanged original audit predicates')
    helper(D+'/resource_audit_successor.py',data['resource-successor'])
    helper(D+'/basis-resource-audit-a38-r151-v1.py',data['resource-basis'])
    helper(D+'/resource-audit-successor-inverse.json',data['resource-inverse'])
    before_audit=resource_inverse['original_sha256'];after_audit=resource_inverse['derived_sha256']
    route_name=D+'/command_route_domain.py'
    old_route=overlay[route_name]
    new_route,route_inverse=one(old_route,before_audit,after_audit)
    derived_helper(route_name,new_route,route_inverse,'same complete original37 resource obligations and new whole audit dependency')
    helper(D+'/basis-command-route-domain-a38-r151-v1.py',old_route)
    helper(D+'/command-route-audit-successor-inverse.json',encoded(route_inverse))
    # The root's exact completed FE proofs and all original whole-source inverse edits.
    for name in ('fe_domain.py','fe-domain-inverse.json','fe_routes.py','fe-routes-inverse.json'):
        helper(S+'/'+name,data[name])
    fe_inverse_proofs={}
    for stem,source_name,inverse_name in (
            ('domain','fe_domain.py','fe-domain-inverse.json'),
            ('routes','fe_routes.py','fe-routes-inverse.json')):
        inv=json.loads(data[inverse_name]);restored=data[source_name]
        assert pin(restored)==inv['derived']
        for edit in reversed(inv['edits']):
            after,before_text=edit['after'].encode(),edit['before'].encode()
            assert restored.count(after)==1
            restored=restored.replace(after,before_text,1)
        assert pin(restored)==inv['original']
        fe_inverse_proofs[stem]=dict(original=pin(restored),derived=pin(data[source_name]),edits=len(inv['edits']))
        helper(S+'/basis-fe-'+stem+'-restored-r151-v2.py',restored)
    # Append the original three consumers' mandatory frame capture and independent final reader.
    for name in ('frame_binding.py','source_derivation.py'):
        helper(F+'/'+name,data[name])
    rewrite=load(Path(request['inputs']['rewrite']['path']),data['rewrite'],'source33_v2_frozen_rewrite')
    frame=load(Path(request['inputs']['source_derivation.py']['path']),data['source_derivation.py'],'source33_v2_frame_source_derivation')
    derived={p:overlay[p] for p in ledger['files']}
    frame_proof=frame.apply(derived,ledger,rewrite)
    assert frame_proof['original_cases']==7 and frame_proof['original_suites']==3
    assert frame_proof['original_request_response_numeric_refusal_resource_owner_assertions_modified'] is False
    assert frame_proof['conditional_false_source_field_preserved'] is True
    for path,row in frame_proof['source_derivations'].items():
        overlay[path]=derived[path];changed_paths.add(path)
    helper(S+'/resource-frame-source-r151-v2-inverse.json',encoded(frame_proof))
    # Keep a complete inventory of every live domain helper and its exact bytes.
    index_name=D+'/runtime-inputs.json';old_index=overlay[index_name];index=json.loads(old_index)
    assert index['source_sha256']=='a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
    for path in sorted(changed_paths):
        if path.startswith(D+'/') and path!=index_name:
            index['files'][path[len(D)+1:]]=pin(overlay[path])
    for name,row in index['files'].items():
        assert pin(overlay[D+'/'+name])==row,name
    new_index=encoded(index);helper(index_name,new_index)
    commands_name=S+'/command_routes.py';old_commands=overlay[commands_name]
    new_commands,commands_inverse=one(old_commands,sha(old_index),sha(new_index))
    old_resource='def resource_original_domain(bind):\n    rt=runtime(bind)\n    return _a38_route_domain(bind).resource_original_domain(rt,bind)'
    new_resource='''def resource_original_domain(bind):
    rt=runtime(bind)
    result=_a38_route_domain(bind).resource_original_domain(rt,bind)
    frame_path=HERE.parent / "resource_frame_domain_r151_v1/frame_binding.py"
    frame_raw=bind(frame_path, FRAME_SHA)
    frame=types.ModuleType("original_resource_required_family_source_boundary")
    frame.__file__=str(frame_path)
    exec(compile(frame_raw,str(frame_path),"exec",dont_inherit=True,optimize=0),frame.__dict__)
    result["required_complete_family_source_contract"]=frame.source_contract(
        HERE.parents[2],Path(rt.profile(bind)["build_directory"]),bind)
    return result'''.replace('FRAME_SHA',repr(sha(data['frame_binding.py'])))
    new_commands,family_inverse=one(new_commands,old_resource,new_resource)
    commands_inverse['derived_sha256']=sha(new_commands)
    commands_inverse['replacements']+=family_inverse['replacements']
    derived_helper(commands_name,new_commands,commands_inverse,
                   'same complete source proofs plus mandatory real frame-family source contract; missing premise remains FAIL')
    helper(S+'/basis-command-routes-a38-r151-v1.py',old_commands)
    helper(S+'/command-routes-resource-r151-v2-inverse.json',encoded(commands_inverse))
    helper(S+'/resource-audit-helper-derivations-r151-v2.json',encoded(helper_proofs))
    # Restore every complete original observer, including all earlier stages.
    inventory=json.loads(data['original-inventory'])
    registered={**inventory['original_files'],**config['additional_original_inputs']}
    assert len(registered)==206 and len(ledger['files'])==52
    inverses={}
    for relative,row in ledger['files'].items():
        restored=overlay[relative]
        assert sha(restored)==row['derived_sha256']
        for stage in reversed(row['stages']):
            assert sha(restored)==stage['derived_sha256']
            for edit in reversed(stage['replacements']):
                before_text,after=edit['before'].encode(),edit['after'].encode()
                assert edit['count']==1 and restored.count(after)==1
                restored=restored.replace(after,before_text,1)
            assert sha(restored)==stage['original_sha256']
        assert sha(restored)==row['original_sha256']==registered[relative]
        inverses[relative]=dict(original_sha256=sha(restored),derived_sha256=row['derived_sha256'],stages=len(row['stages']))
    for relative in (set(overlay)&set(registered))-set(ledger['files']):
        assert sha(overlay[relative])==registered[relative]
    assert set(previous_helpers)<=set(helpers)
    config['derivations_sha256']=sha(encoded(ledger))
    assert {k:v for k,v in config.items() if k not in ('helper_inputs','derivations_sha256')}=={
        k:v for k,v in original_config.items() if k not in ('helper_inputs','derivations_sha256')}
    overlay[S+'/derivations.json']=encoded(ledger)
    overlay[S+'/run-config.json']=encoded(config)
    delta_key=S+'/delta.hepta'
    pins={relative:pin(raw) for relative,raw in overlay.items()}
    pins[delta_key]=prior['pins'][delta_key]
    report=dict(schema='heptatorch.original35.actual-a38-source33-preparation.r151.v2',
        status='PASS_COMPLETE_SOURCE33_V2_OVERLAY_PREPARATION_ONLY',candidate=TARGET,
        predecessor_candidate=prior['predecessor'],immutable_first_a38_package=pin(data['prior-package']),
        source_sha256=request['source_sha256'],native_sha256=request['native_sha256'],
        original_registered_inputs=206,original_observer_derivations=52,
        complete_original_observer_inverses=inverses,helper_derivations=helper_proofs,
        full_FE_original_source_inverses=fe_inverse_proofs,frame_consumer_source_derivations=frame_proof,
        helper_inputs=len(helpers),preserved_prior_helper_inputs=len(previous_helpers),files=pins,
        original_33_stages_executed=False,native_executed=False,Torch_executed=False,
        source_numerical_qualification_transferred=False,original35_qualified=False,
        frame_family_source_proof_pending=True,conditional_false_family_field_preserved=True)
    out=HERE/'out';out.mkdir(exist_ok=False)
    for relative,raw in overlay.items():
        path=out/'overlay'/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    package=dict(schema=prior['schema'],predecessor=prior['predecessor'],candidate=TARGET,
                 files={rel:base64.b64encode(raw).decode() for rel,raw in overlay.items()},
                 pins=pins,complete_preparation_report=report)
    raw=encoded(package);compressed=gzip.compress(raw,compresslevel=9,mtime=0)
    (out/'overlay-package.json').write_bytes(raw)
    (out/'overlay-package.json.gz').write_bytes(compressed)
    (out/'overlay-package.json.gz.base64').write_bytes(base64.b64encode(compressed)+b'\n')
    (out/'report.json').write_bytes(encoded(report))
    after={name:pin(Path(row['path']).read_bytes()) for name,row in request['inputs'].items()}
    assert before==after
    execution=dict(status=report['status'],inputs_before=before,inputs_after=after,all_inputs_unchanged=True,
        request=pin(request_raw),package=pin(raw),gzip=pin(compressed),overlay_files=len(pins),
        original_complete_observer_inverses=52,original_registered_population=206,
        report=pin(encoded(report)),native_executed=False,Torch_executed=False,
        original_source33_executed=False,frame_family_source_proof_pending=True)
    (out/'execution.json').write_bytes(encoded(execution))
    print(json.dumps({k:execution[k] for k in ('status','package','gzip','overlay_files')},sort_keys=True),flush=True)


if __name__=='__main__':
    main()
