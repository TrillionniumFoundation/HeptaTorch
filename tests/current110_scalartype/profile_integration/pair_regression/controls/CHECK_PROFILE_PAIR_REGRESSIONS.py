#!/usr/bin/env python3
"""Verify both complete actual profiles and every source/image/evidence cross-binding."""
import argparse,copy,hashlib,importlib.util,json,os,shutil,sys,time
from pathlib import Path
NAMES=('can_cast(ScalarType from_, ScalarType to) -> bool','promote_types(ScalarType type1, ScalarType type2) -> ScalarType')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('wb') as stream:need(stream.write(raw)==len(raw),'whole regression write');stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'whole regression readback')
def mod(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def census(root):return {str(p.relative_to(root)):pin(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
class Transaction:
    def __init__(self,root):self.root=root;self.before={};self.journal=[]
    def remember(self,name):
        p=self.root/name
        if name not in self.before:self.before[name]=p.read_bytes() if p.exists() else None
    def write(self,name,raw):
        self.remember(name);p=self.root/name;before=p.read_bytes() if p.exists() else None;put(p,raw)
        self.journal.append({'path':name,'before':pin(before) if before is not None else None,'after':pin(raw)})
    def delete(self,name):
        self.remember(name);p=self.root/name;before=p.read_bytes();p.unlink();self.journal.append({'path':name,'before':pin(before),'after':None})
    def restore(self):
        for name,raw in self.before.items():
            if raw is None:(self.root/name).unlink()
            else:put(self.root/name,raw)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--r53-root',type=Path,required=True);p.add_argument('--current-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'Python -I -S -B')
    repo=a.repository.resolve(strict=True);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    A=mod(repo/'tools/check_acceptance.py','_both_actual_profiles_checker')
    B=mod(repo/'tools/check_acceptance_before_profile.py','_exact_original_before_selector_checker')
    C=A.contracts;need(A.select_registry() is C.VERIFIERS and A.select_registry('r53') is C.VERIFIERS,'same original default registry object')
    source_ids={str(q):pin(q.read_bytes()) for q in (repo/'tools/check_acceptance.py',repo/'tools/check_acceptance_before_profile.py',repo/'tools/acceptance_contracts.py',repo/'tools/acceptance_verifiers/puretype48_r53_v1.py',repo/'tools/acceptance_verifiers/puretype48_current110_v1.py')}
    roots={'r53':a.r53_root.resolve(strict=True),'current110-scalartype':a.current_root.resolve(strict=True)}
    baseline={};work={};inventories={};descriptors={};envelopes={};source_sets={}
    for profile,root in roots.items():
        baseline[profile]=census(root);work[profile]=out/('variant-'+profile);shutil.copytree(root,work[profile])
        inventory=json.loads((root/'compatibility/upstream-schemas.json').read_bytes());inventories[profile]=inventory
        descriptors[profile]={row['schema']:row['qualification'] for row in inventory['schemas'] if row['schema'] in NAMES}
        need(set(descriptors[profile])==set(NAMES),'both real profile claims')
        envelopes[profile]={name:json.loads((root/row['path']).read_bytes()) for name,row in descriptors[profile].items()}
        manifest=json.loads((root/C.MANIFEST).read_bytes());paths=[C.MANIFEST]+['tools/current_runtime/source/'+row['path'] for row in [manifest['runtime']]+manifest['units']]
        need(len(paths)==66 and len(set(paths))==66,'both complete64-unit source sets');source_sets[profile]={path:(root/path).read_bytes() for path in paths}
    rows=[];positive_reports={}
    def run(profile,label,action=None,selection='own',positive=False,checker=None):
        root=work[profile];tx=Transaction(root);claims=copy.deepcopy(envelopes[profile]);now=time.monotonic()
        try:
            if action:action(profile,tx,claims)
            inventory=copy.deepcopy(inventories[profile])
            for row in inventory['schemas']:
                if row['schema'] in claims:
                    name=row['schema'];path=descriptors[profile][name]['path'];raw=enc(claims[name]);tx.write(path,raw);row['qualification']={'path':path,**pin(raw)}
            tx.write('compatibility/upstream-schemas.json',(json.dumps(inventory,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())
            checker=checker or A
            selected=profile if selection=='own' else selection
            actual=checker.check(root) if selected is None else checker.check(root,profile=selected)
            need(actual['native_schema_inventory_count']==2590 and actual['derivative_declaration_inventory_count']==688 and actual['open_full_subsystem_gates']==17 and actual['whole_project_status']=='HOLD' and actual['whole_pytorch_rewrite_complete'] is False,'unchanged full scope denominators and HOLD')
            if positive:need(actual['accounting_status']=='PASS' and actual['full_upstream_schema_parity_count']==2 and actual['qualification_errors']==[] and all(actual['checks'].values()),'complete real profile positive: '+label);positive_reports[label]=actual
            else:need(actual['accounting_status']=='FAIL' and actual['full_upstream_schema_parity_count']==0 and len(actual['qualification_errors'])==2 and actual['qualified_contracts']['native']==[],'complete real profile refusal: '+label)
            raw=enc(actual);put(out/(label+'.ACCEPTANCE.json'),raw)
            result={'case':label,'root_profile':profile,'selected_profile':'default-r53' if selected is None else selected,'expected':'ACCEPT_TWO' if positive else 'REJECT_TWO','elapsed_seconds':time.monotonic()-now,'actual':pin(raw),'errors':actual['qualification_errors'],'mutations':tx.journal}
            rows.append(result);put(out/'IN_PROGRESS.json',enc({'completed':rows}));print(json.dumps({'case':label,'result':result['expected'],'elapsed_seconds':result['elapsed_seconds']},sort_keys=True),flush=True)
        finally:tx.restore()
    run('r53','original_R53_before_selector',selection=None,positive=True,checker=B)
    run('r53','original_R53_new_default',selection=None,positive=True)
    run('r53','original_R53_explicit',positive=True)
    before=dict(positive_reports['original_R53_before_selector']);after=dict(positive_reports['original_R53_new_default'])
    before.pop('acceptance_source_sha256');after.pop('acceptance_source_sha256');need(before==after,'every original default accounting result unchanged except checker source digest')
    need(positive_reports['original_R53_new_default']==positive_reports['original_R53_explicit'],'whole default and explicit R53 accounting equality')
    def change_role(role,make):
        def action(profile,tx,claims):
            path=next(iter(claims.values()))['files'][role]['path'];raw=(tx.root/path).read_bytes();changed=make(profile,raw);tx.write(path,changed)
            for claim in claims.values():claim['files'][role]={'path':path,**pin(changed)}
        return action
    def kind(profile,tx,claims):
        for claim in claims.values():claim['contract']['kind']='subsystem'
    def declaration(profile,tx,claims):
        for claim in claims.values():claim['contract']['name']='result_type(Tensor tensor, Tensor other) -> ScalarType'
    def missing(profile,tx,claims):
        for claim in claims.values():del claim['files']['reference']
    original8=[('wrong_kind',kind),('another_declaration',declaration),('another_native_image',change_role('native_image',lambda profile,b:b[:-1]+bytes([b[-1]^1]))),('missing_reference',missing),('execution_byte_change',change_role('execution',lambda profile,b:b+b'\n')),('truncated_build_archive',change_role('build',lambda profile,b:b[:-1])),('truncated_reference_archive',change_role('reference',lambda profile,b:b[:-1])),('truncated_raw_Owner_archive',change_role('readback',lambda profile,b:b[:-1]))]
    for label,action in original8:run('r53','R53_original8_'+label,action)
    def peer(profile):return 'current110-scalartype' if profile=='r53' else 'r53'
    def peer_role(profile,role):
        other=peer(profile);path=next(iter(envelopes[other].values()))['files'][role]['path'];return (roots[other]/path).read_bytes()
    def source_swap(profile,tx,claims):
        other=source_sets[peer(profile)]
        for name in set(source_sets[profile])-set(other):tx.delete(name)
        for name,raw in other.items():tx.write(name,raw)
        for claim in claims.values():claim['runtime_manifest_sha256']=pin(other[C.MANIFEST])['sha256']
    def source_image_swap(profile,tx,claims):
        source_swap(profile,tx,claims);change_role('native_image',lambda p,b:peer_role(p,'native_image'))(profile,tx,claims)
    def envelope_swap(profile,tx,claims):
        claims.clear();claims.update(copy.deepcopy(envelopes[peer(profile)]))
    for profile in roots:
        label='R53' if profile=='r53' else 'current110'
        run(profile,label+'_selected_as_other_profile',selection=peer(profile))
        run(profile,label+'_other_complete_source',source_swap)
        run(profile,label+'_other_actual_native_image',change_role('native_image',lambda p,b:peer_role(p,'native_image')))
        run(profile,label+'_other_self_consistent_source_and_image',source_image_swap)
        run(profile,label+'_other_entire_claim_envelopes',envelope_swap)
        for role in ('execution','build','readback'):
            run(profile,label+'_other_actual_'+role,change_role(role,lambda p,b,role=role:peer_role(p,role)))
        original_reference=(roots[profile]/next(iter(envelopes[profile].values()))['files']['reference']['path']).read_bytes()
        other_reference=peer_role(profile,'reference')
        need(original_reference==other_reference and pin(original_reference)=={'bytes':11629329,'sha256':'6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0'},'same fixed original reference must remain valid under both profiles')
        run(profile,label+'_identical_shared_reference_legal',change_role('reference',lambda p,b:peer_role(p,'reference')),positive=True)
    unknown=[]
    for value in ('','current110','../current110-scalartype','R53','current110-scalartype-extra',None,False,1,[]):
        try:A.check(work['r53'],profile=value)
        except ValueError as error:need(str(error)=='unknown qualification profile','same exact unknown profile guard');unknown.append({'profile':value,'error_type':type(error).__name__,'error':str(error)})
        else:raise ValueError('unknown profile admitted under complete R53 root')
    for profile,root in roots.items():
        need(census(root)==baseline[profile] and census(work[profile])==baseline[profile],'both full original inputs unchanged and every mutation byte restored')
    for path,wanted in source_ids.items():need(pin(Path(path).read_bytes())==wanted,'whole final authoritative source custody')
    report={'schema':'heptatorch.scalartype.both-complete-profile-regressions.actual.v1','status':'PASS_BOTH_FULL_PROFILES_DEFAULT_INVERSE_ORIGINAL8_AND_ALL_CROSS_BINDINGS','entry':'same real check(root, profile=...) and unchanged admit/Snapshot','elapsed_seconds':time.monotonic()-started,'source_inputs':source_ids,'original_default_before_after_full_result_equal_except_source_digest':True,'default_R53_equals_explicit_R53_entire_result':True,'original_R53_eight_cases':[label for label,_ in original8],'cases':rows,'unknown_profiles':unknown,'both_full66_source_sets_used':True,'both_actual_original_native_images_used':True,'both_original_actual_capture_archives_used':True,'shared_reference_accepted_in_both_directions':True,'all_original_and_variant_bytes_unchanged':True,'no_simplified_snapshot_or_mock':True,'new_native_execution':False,'new_reference_execution':False,'main_default_counts_changed':False,'whole_pytorch_rewrite_complete':False}
    put(out/'REPORT.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k not in ('cases','source_inputs','unknown_profiles')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
