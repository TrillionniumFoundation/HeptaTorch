from pathlib import Path
import argparse, copy, hashlib, json, os, shutil, sys, types

def main():
    p=argparse.ArgumentParser();p.add_argument('--producer',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--original-repository',type=Path,required=True);p.add_argument('--materializer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    def guard(event,args):
        if event in ('subprocess.Popen','os.fork','os.forkpty','os.exec','os.posix_spawn','ctypes.dlopen'):raise AssertionError('native/process execution prohibited')
    sys.addaudithook(guard)
    def load(path,name):
        m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
    producer=load(a.producer,'joint_source_control_producer');a.output.mkdir(exist_ok=False,parents=True)
    rows=[]
    def positive(name,fn):
        value=fn();rows.append({'name':name,'expected':'accept','accepted':True});return value
    def negative(name,fn):
        try:fn()
        except (ValueError,AssertionError,FileNotFoundError) as e:rows.append({'name':name,'expected':'reject','rejected':True,'error':str(e),'exception':type(e).__name__})
        else:raise AssertionError('negative accepted: '+name)
    root=a.output/'candidate';root.mkdir();extra=producer.EXTRA;prefix=producer.PREFIX
    for name,pin in producer.HELPERS.items():
        path=root/extra/name;path.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a.producer.parent/name,path);assert producer.sha(path.read_bytes())==pin
    selected=['tests/half_logical/native.py','tests/logical_reductions/native.py','tests/public_f64_logical/native.py']
    names=selected+[prefix+x for x in ('run-config.json','derivations.json','actual-profile.json','original-inputs.json')]+['tools/current_runtime/canonical972_admission/metadata/rewrite.py']
    for name in names:
        dst=root/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a.candidate/name,dst)
    base=load(a.producer.parent/'prepare_f64_process_identity.py','joint_source_controls_base')
    domains=load(root/extra/'joint_capture_domains.py','joint_source_controls_domains')
    adapter=load(root/extra/'joint_standard_process_sources.py','joint_source_controls_adapter')
    policy=domains.make_policy(root,f64_transport=a.output/'f64/native',f64_capture=a.output/'captures/f64',full35_transport=a.output/'full35/native',full35_capture=a.output/'captures/full35')
    policy_path=root/extra/'joint-capture-policy.json';policy_raw=producer.encoded(policy);policy_path.write_bytes(policy_raw);policy_sha=producer.sha(policy_raw)
    config=base.strict_json((root/prefix/'run-config.json').read_bytes());config['original_repository']=str(a.original_repository)
    config_raw=producer.encoded(config);(root/prefix/'run-config.json').write_bytes(config_raw)
    records_raw=(root/prefix/'derivations.json').read_bytes();profile_raw=(root/prefix/'actual-profile.json').read_bytes();inventory_raw=(root/prefix/'original-inputs.json').read_bytes()
    originals={name:(root/name).read_bytes() for name in selected}
    rewrite=load(root/'tools/current_runtime/canonical972_admission/metadata/rewrite.py','joint_source_controls_rewrite')
    changed,proof=positive('all-three-complete-original-constructor-plans',lambda:producer.plan(root,policy_path,policy_sha,config_raw,records_raw,profile_raw,inventory_raw,originals,rewrite))
    for name,data in changed.items():(root/name).write_bytes(data)
    bind=lambda path,expected=None:base.physical(path,expected)[0]
    source_proof=positive('all-three-whole-source-readbacks',lambda:adapter.verify_sources(root,bind))
    assert source_proof['status']=='PASS_ALL_THREE_JOINT_STANDARD_SOURCE_INVERSES_ONLY'
    materializer=load(a.materializer,'joint_source_controls_full206');lock=json.loads(a.materializer.with_name('inputs.json').read_bytes())
    current={path.relative_to(a.candidate).as_posix():path for path in a.candidate.rglob('*') if path.is_file()}
    current.update({name:root/name for name in changed})
    historical={path.relative_to(a.original_repository).as_posix():path for path in a.original_repository.rglob('*') if path.is_file()}
    full=positive('all206-original-source-inverses-with-the-new-three-stages',lambda:materializer.restore_observers(current,historical,materializer.Inputs(),lock))
    assert len(full[-1])==206
    for role in domains.ROLES:
        for field in ('transport_root','capture_root'):Path(policy['domains'][role][field]).mkdir(parents=True)
        transport=Path(policy['domains'][role]['transport_root'])/'case-0/raw';transport.parent.mkdir()
        target=positive(role+'-actual-root-selection',lambda t=transport:domains.capture_path(policy_path,policy_sha,t,bind))
        assert target.parent==Path(policy['domains'][role]['capture_root'])
        assert target.name==producer.sha(str(transport).encode())
    negative('unregistered-original-output',lambda:domains.selection(policy,a.output/'elsewhere/raw'))
    negative('prefix-sibling-is-not-a-descendant',lambda:domains.selection(policy,a.output/'f64/native-other/raw'))
    negative('domain-root-itself-is-not-a-session',lambda:domains.selection(policy,Path(policy['domains']['f64']['transport_root'])))
    def bad_policy(label,edit):
        value=copy.deepcopy(policy);edit(value);negative(label,lambda:domains.validate(value))
    bad_policy('overlapping-transport-roots',lambda x:x['domains']['full35'].update(transport_root=x['domains']['f64']['transport_root']+'/nested'))
    bad_policy('capture-overlaps-source',lambda x:x['domains']['f64'].update(capture_root=str(root/'mutable')))
    bad_policy('capture-overlaps-other-capture',lambda x:x['domains']['full35'].update(capture_root=x['domains']['f64']['capture_root']))
    bad_policy('missing-domain',lambda x:x['domains'].pop('f64'))
    bad_policy('unregistered-domain',lambda x:x['domains'].update(other=x['domains']['f64']))
    bad_policy('changed-original-denominator',lambda x:x.update(original_cases=16364))
    bad_policy('boolean-session-count',lambda x:x.update(mandatory_f64_sessions=True))
    bad_policy('changed-image',lambda x:x.update(native_sha256='0'*64))
    bad_policy('lexical-parent-path',lambda x:x['domains']['f64'].update(capture_root=str(a.output)+'/x/../y'))
    bad_policy('relative-root',lambda x:x['domains']['f64'].update(transport_root='relative'))
    negative('duplicate-json-policy',lambda:domains.strict(b'{"x":1,"x":2}'))
    negative('nonfinite-json-policy',lambda:domains.strict(b'{"x":NaN}'))
    saved={name:(root/name).read_bytes() for name in changed}
    def reset():
        for name,data in saved.items():(root/name).write_bytes(data)
        policy_path.write_bytes(policy_raw)
    def ledger_mutation(label,fn):
        reset();records=base.strict_json(saved[prefix+'derivations.json']);cfg=base.strict_json(saved[prefix+'run-config.json']);fn(records,cfg)
        raw=producer.encoded(records);(root/prefix/'derivations.json').write_bytes(raw);cfg['derivations_sha256']=producer.sha(raw);(root/prefix/'run-config.json').write_bytes(producer.encoded(cfg))
        negative(label,lambda:adapter.verify_sources(root,bind));reset()
    subject=selected[0]
    ledger_mutation('actual-stage-boolean-count',lambda r,c:r['files'][subject]['stages'][-1]['replacements'][0].update(count=True))
    ledger_mutation('drop-joint-constructor-stage',lambda r,c:r['files'][subject]['stages'].pop())
    ledger_mutation('false-full-inverse-flag',lambda r,c:r['files'][subject]['stages'][-1].update(whole_file_inverse_exact=False))
    ledger_mutation('changed-full-policy-proof-field',lambda r,c:r['files'][subject]['stages'][-1]['complete_joint_policy'].update(original_cases=16364))
    ledger_mutation('changed-helper-identity',lambda r,c:c['helper_inputs'].update({extra+'joint_capture_domains.py':'0'*64}))
    for relative in selected:
        reset();path=root/relative;path.write_bytes(saved[relative]+b'\n# changed complete source\n')
        negative('complete-source-tamper:'+relative,lambda:adapter.verify_sources(root,bind))
    reset();changed_policy=copy.deepcopy(policy);changed_policy['domains']['f64']['capture_root']=str(a.output/'new-capture');policy_path.write_bytes(producer.encoded(changed_policy))
    negative('changed-entire-policy-bytes',lambda:adapter.verify_sources(root,bind));reset()
    link=a.output/'aliased-policy.json';link.symlink_to(policy_path)
    negative('symbolic-policy-alias',lambda:domains.read_policy(link,policy_sha));link.unlink()
    link=a.output/'hardlinked-policy.json';os.link(policy_path,link)
    negative('hardlinked-policy-alias',lambda:domains.read_policy(policy_path,policy_sha));link.unlink()
    final=adapter.verify_sources(root,bind);assert producer.encoded(final)==producer.encoded(source_proof)
    result={'schema':'heptatorch.joint-standard-source-controls.v1','status':'PASS_JOINT_SOURCE_AND_DOMAIN_CONTROLS_ONLY','positive':sum(x['expected']=='accept' for x in rows),'rejected':sum(x['expected']=='reject' for x in rows),'controls':rows,'complete_source_plan':proof,'complete_source_readback':source_proof,'full_original206_inverses':full[-1],'thin_source_projection_only':True,'complete3483_materializer_not_rerun':True,'native_executed':False,'Torch_executed':False,'source33_executed':False,'F64_executed':False,'original35_qualified':False}
    (a.output/'report.json').write_bytes(producer.encoded(result));print(json.dumps({k:result[k] for k in ['status','positive','rejected']}),flush=True)

if __name__=='__main__':main()
