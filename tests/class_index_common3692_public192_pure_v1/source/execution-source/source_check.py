"""Admit all original public source gates and the complete frozen spatial192 extension."""
import argparse,ast,hashlib,importlib.util,json,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=dict(bytes=137221,sha256='0abb207a0a6ef0f9556850483f1bb10e9acb63808d27d379f1a51e716ba39227')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole source')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable entire source');return b
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,row):
    need(pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse'] is True,'complete original identities')
    text=old.decode()
    for e in row['edits']:
        need(text.count(e['before'])==e['count'],'complete forward count');text=text.replace(e['before'],e['after'])
    need(text.encode()==new,'entire forward source')
    for e in reversed(row['edits']):
        need(text.count(e['after'])==e['count'],'complete inverse count');text=text.replace(e['after'],e['before'])
    need(text.encode()==old,'all original bytes recovered')
def function(raw,name):
    text=raw.decode();items=[n for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(items)==1,'one complete original function');return ast.get_source_segment(text,items[0])
def verify(root,baseline_output):
    root=Path(root);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated public source gate')
    files={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'no indirect source')
        if p.is_dir():continue
        files[p.relative_to(root).as_posix()]=read(p)
    manifest=json.loads(files['source-manifest.json'])
    need(manifest['schema']=='heptatorch.class-index-spatial.public192-source-manifest.v1','independent spatial public scope')
    def locked(candidate):
        need(set(candidate)==set(manifest['files'])|{'source-manifest.json'},'all current source membership')
        for name,want in manifest['files'].items():need(pin(candidate[name])==want,'whole current source '+name)
        for name,b in candidate.items():
            if name.endswith('.py'):ast.parse(b,filename=name)
    locked(files)
    prior=module(root/'basis-public96/source_check.py','spatial192_complete_original_public96_source_gate')
    oldproof=prior.verify(root/'basis-public96',baseline_output)
    need(oldproof['status']=='PASS_COMPLETE_PUBLIC96_SOURCE_AND_ORIGINAL_LITERAL_PLAN' and oldproof['cases']==96 and
         oldproof['cycles']==192 and oldproof['snapshots']==1602 and oldproof['normal_commands_and_plan_unchanged'] and
         oldproof['complete_original_public48_source_gate']['complete_thirty_file_predecessor_inverse'],
         'entire original public96 and public48 gates reexecuted')
    derived=json.loads(files['whole-public-inverses.json'])
    need(set(derived)=={'driver.py','native.py','run_native.py','compare.py','image_admission.py','public_image_prefix.py','fixed_reference_admission.py'},'all seven whole source adaptations')
    for name,row in derived.items():
        original_target=files['basis-spatial192/'+name] if name in ('image_admission.py','public_image_prefix.py') else files[name]
        inverse(files['basis-public96/'+name],original_target,row)
    successor=json.loads(files['logmath-public-inverses.json'])
    need(set(successor)=={'image_admission.py','public_image_prefix.py','source_check.py'},'three whole image/source admission adaptations only')
    for name,row in successor.items():inverse(files['basis-spatial192/'+name],files['basis-logmath3618/'+name],row)
    common=json.loads(files['common-core-inverses.json'])
    need(set(common)=={'image_admission.py','public_image_prefix.py','source_check.py'},'only three complete source/image adaptations')
    for name,row in common.items():inverse(files['basis-logmath3618/'+name],files['basis-common3675/'+name],row)
    successor3692=json.loads(files['common3692-source-inverses.json'])
    need(set(successor3692)=={'image_admission.py','public_image_prefix.py','source_check.py'},'only three whole new common source/image adaptations')
    for name,row in successor3692.items():inverse(files['basis-common3675/'+name],files[name],row)
    helper_pin={'bytes':17601,'sha256':'faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852'}
    need(pin(files['common_source_admission.py'])==helper_pin,'unchanged entire common3692 source admission helper')
    S=module(root/'common_source_admission.py','spatial192_complete_current3692_source_helper')
    fresh_proof_raw=files['current-source-proof.json'];need(pin(fresh_proof_raw)==S.PROOF,'full frozen current691935 source fixture')
    fresh_proof=json.loads(fresh_proof_raw);legacy_proof=S.validate(fresh_proof)
    current_manifest_raw=files['current-cold-source-manifest.json']
    need(pin(current_manifest_raw)=={'bytes':73023,'sha256':'52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10'},'whole actual current cold manifest')
    current_manifest=json.loads(current_manifest_raw)
    need(current_manifest['source']==S.SOURCE and current_manifest['functions']==3692 and len(current_manifest['files'])==363 and
         {n[len('source-package/'):]:p for n,p in current_manifest['files'].items() if n.startswith('source-package/')}==fresh_proof['source_inputs'],
         'all353 whole source inputs exactly bound to current364 cold manifest')
    source_proof_controls=[]
    for label,path,value in (
        ('changed-current-source',('source','sha256'),'0'*64),
        ('omitted-ND-preservation',('all_corrected_ND_math_bodies_unchanged',),False),
        ('changed-rank-predicate',('rank_guard','comparison'),'parent_rank != count_rank'),
        ('omitted-original-common-control',('complete_previous_core_source_proof','complete_common_source_proof','negative_controls'),[])):
        damaged=json.loads(fresh_proof_raw);cursor=damaged
        for part in path[:-1]:cursor=cursor[part]
        cursor[path[-1]]=value
        try:S.validate(damaged)
        except (ValueError,KeyError,TypeError):source_proof_controls.append(dict(name=label,status='REJECTED'))
        else:raise ValueError('damaged complete current source proof admitted')

    for name in ('public_wire.py','current_runtime_process.py','basis-resource.py'):
        need(files[name]==files['basis-public96/'+name],'unchanged full public transport and process/resource '+name)
    for name in ('eq','group'):need(function(files['compare.py'],name)==function(files['basis-public96/compare.py'],name),'whole original strict comparison helper '+name)
    for name in ('gradients','drop','full_inputs','failure'):
        need(function(files['driver.py'],name)==function(files['basis-public96/driver.py'],name),'whole original normal public helper '+name)
    need(files['driver.py'].count(b'for name in sorted(watched):')==3 and b'op=57 if cycle==0 else 58' in files['driver.py'],'unchanged deterministic normal command order')
    for name in ('driver.py','public_wire.py','native.py','image_admission.py','public_image_prefix.py'):
        need(not any(t in files[name] for t in (b'/proc/',b'process_vm_',b'ptrace',b'ctypes',b'module("memory")',b'module("lifetime")',b'module("owner_client")')),'ordinary public execution only '+name)
    R=module(root/'reference-source/source_check.py','spatial192_frozen_reference_source')
    reference={n[len('reference-source/'):]:b for n,b in files.items() if n.startswith('reference-source/') and n!='reference-source/source-index.json'}
    ri=json.loads(files['reference-source/source-index.json'])
    need(ri['files']=={n:pin(b) for n,b in reference.items()} and len(reference)==31,'all complete new32 reference sources')
    plan=R.validate(reference);need(files['cases.json']==reference['cases.json'] and files['make_cases.py']==reference['make_cases.py'] and pin(files['cases.json'])==PLAN,'frozen original192 plan byte equality')
    need(plan['expected_case_count']==len(plan['cases'])==192 and plan['expected_cycle_count']==384 and plan['expected_snapshot_count']==2850 and
         sum(s['expected_snapshot_count'] for s in plan['cases'])==2850 and plan['expected_outputs_computed'] is False,'all predeclared actual population')
    cfg=json.loads(files['config.json']);I=module(root/'image_admission.py','spatial192_source_current_image')
    need(cfg['source']==I.SOURCE and cfg['native']==I.NATIVE and cfg['pair']==I.PAIR and cfg['cases']==192 and cfg['cycles']==384 and cfg['snapshots']==2850 and
         cfg['public_fields']==12 and not cfg['original_fourteen_field_qualification'] and not cfg['process_memory_access_permitted'] and not cfg['new_reference_collection_permitted'],
         'exact current image and separate normal public qualification')
    sdk_original={}
    exec(compile(function(files['basis-logmath3618/image_admission.py'],'sdk'),'<whole-original-sdk-reader>','exec'),dict(need=need,json=json),sdk_original)
    sdk_controls=[]
    for name in ('image-authority-sdk.json','image-complete-streams-sdk.json','image-stream-tail-sdk.json'):
        envelope=json.loads(files[name])
        need(set(envelope)=={'status','value'} and envelope['status']=='fulfilled','complete actual fulfilled transport envelope')
        expected=sdk_original['sdk'](envelope['value'])
        need(I.sdk(envelope)==I.sdk(envelope['value'])==expected,'whole original SDK decoded identically with or without one transport envelope')
        sdk_controls.append(dict(file=name,status='PASS_ENTIRE_ORIGINAL_SDK_VALUE_UNCHANGED'))
        for label,bad in (
            ('rejected',dict(envelope,status='rejected')),
            ('extra-field',dict(envelope,extra=True)),
            ('nonobject-value',dict(envelope,value=None)),
            ('inner-SDK-error',dict(envelope,value=dict(envelope['value'],isError=True)))):
            try:I.sdk(bad)
            except (ValueError,KeyError,TypeError):sdk_controls.append(dict(file=name,control=label,status='REJECTED'))
            else:raise ValueError('damaged SDK envelope admitted')
    G=module(root/'joint-source/compose.py','spatial192_complete_current_composer_sources');need(len(G.source_inputs())==22,'whole current source producer inputs')
    V=module(root/'joint-source/verify_build.py','spatial192_complete_original_builder_inverses');V.main()
    G2=module(root/'common-core3675/compose.py','public192_complete_common_composer_sources')
    need(len(G2.source_inputs())==78,'all complete common composition inputs')
    V2=module(root/'common-core3675/verify_build.py','public192_complete_common_builder_inverses');V2.main()
    D=module(root/'driver.py','spatial192_actual_public_driver');W=D.WIRE
    oldcreate=function(files['basis-public96/basis-normal96-observer.py'],'create');namespace=dict(struct=struct,need=need)
    exec(compile(oldcreate,'<unchanged-original-public-constructor>','exec'),namespace)
    class Capture:
        def __init__(self):self.frames=[];self.wire=W;self.next=1
        def issue(self,body,label):
            self.frames.append(body);value=self.next;self.next+=1;return 0,[dict(opcode=97,value=value,payload=b'')]
        def one(self,command):
            self.frames.append(W.packet([command]));value=self.next;self.next+=1;return dict(opcode=command[0],value=value,payload=b'')
    descriptions=[(name+'/'+role,f[role]) for name,f in plan['fixtures'].items() for role in ('input','target','weight')]
    descriptions +=[(s['name']+'/seed',s['seed']) for s in plan['cases']]
    factory=[]
    for name,description in descriptions:
        a,b=Capture(),Capture();x=namespace['create'](a,description);y=D.NormalSession.create(b,description)
        need(x==y and a.frames==b.frames,'all original public literal/view bytes '+name)
        factory.append(dict(name=name,frames=len(a.frames),all_original_command_bytes_equal=True))
    commands=[]
    for spec in plan['cases']:
        f=plan['fixtures'][spec['fixture']];weight=103 if spec['weighted'] else 0
        cmd=D.command(spec,f,101,102,weight)
        need(cmd==(63270 if spec['kernel']=='nll' else 63271,2 if spec['weighted'] else 1,101,102,spec['reduction'],f['ignore_index']&((1<<64)-1),weight,0),
             'all eight public ABI words fixed before execution')
        commands.append(dict(name=spec['name'],command=list(cmd)))
    negatives=[]
    for name in ('driver.py','public_wire.py','compare.py','native.py','run_native.py','image_admission.py','public_image_prefix.py','cases.json','config.json','fixed_reference_admission.py','reference-lock.json','joint-source/compose.py','basis-public96/source_check.py','reference-source/source_check.py','whole-public-inverses.json','logmath-public-inverses.json','joint-source/graft.py','basis-spatial192/source_check.py','common-core-inverses.json','common-core3675/compose.py','common-core3675/basis-core3670/partition.py','common3692-source-inverses.json','common_source_admission.py','current-cold-source-manifest.json','current-source-proof.json','image-stream-tail-sdk.json'):
        damaged=dict(files);damaged[name]+=b'\n'
        try:locked(damaged)
        except ValueError:negatives.append(dict(file=name,status='REJECTED'))
        else:raise ValueError('complete source corruption admitted')
    for name,raw in files.items():need(read(root/name)==raw,'all whole source rereads')
    return dict(schema='heptatorch.class-index-spatial.public192-source-admission.v1',status='PASS_COMPLETE_SPATIAL192_SOURCE_AND_ORIGINAL_PUBLIC_GATES',
        source_inputs={n:pin(b) for n,b in files.items()},cases=192,cycles=384,snapshots=2850,public_fields=12,
        complete_original_public96_gate=oldproof,whole_current_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in derived.items()},
        whole_successor_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in successor.items()},
        whole_common_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in common.items()},
        whole_common3692_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in successor3692.items()},complete_new_source_proof=pin(fresh_proof_raw),new_source_proof_controls=source_proof_controls,
        all_original_factory_controls=factory,all192_public_command_controls=commands,source_corruption_controls=negatives,whole_transport_envelope_controls=sdk_controls,
        normal_public_commands_only=True,whole_reference_cases_preserved=True,numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification=False,
        original_fourteen_field_qualification=False,original96_numerical_qualification_transferred=False,full_PyTorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=verify(HERE,Path(str(a.report)+'.original-public48.json'))
    with a.report.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','cases','cycles','snapshots','public_fields')}),flush=True)
if __name__=='__main__':raise SystemExit(main())
