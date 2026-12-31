#!/usr/bin/env python3
"""Exercise original refusal mutations through the real complete checker."""
import argparse,copy,hashlib,importlib.util,json,os,shutil,sys,time
from pathlib import Path
NAMES=('can_cast(ScalarType from_, ScalarType to) -> bool','promote_types(ScalarType type1, ScalarType type2) -> ScalarType')
OLD=Path('/dev/shm/heptatorch-scalartype-original-r53-evidence')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('wb') as stream:need(stream.write(raw)==len(raw),'whole mutation/result write');stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'whole mutation/result readback')
class Transaction:
    def __init__(self,root):self.root=root;self.before={};self.journal=[]
    def write(self,name,raw):
        path=self.root/name
        if name not in self.before:self.before[name]=path.read_bytes() if path.exists() else None
        before=path.read_bytes() if path.exists() else None;put(path,raw)
        self.journal.append({'path':name,'before':pin(before) if before is not None else None,'after':pin(raw)})
    def restore(self):
        for name,raw in self.before.items():
            if raw is None:(self.root/name).unlink()
            else:put(self.root/name,raw)
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    root=args.root.resolve(strict=True);out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);work=out/'actual-variant-root'
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'Python -I -S -B')
    spec=importlib.util.spec_from_file_location('_actual_full_profile_regression',root/'tools/check_acceptance.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);C=A.contracts
    need(A.select_registry() is C.VERIFIERS and A.select_registry('r53') is C.VERIFIERS,'exact original R53 registry object and default semantics')
    registry=A.select_registry('current110-scalartype');need(set(registry)=={('native',name) for name in NAMES},'exact two current110 source-owned declarations')
    try:registry['native','unreviewed']=next(iter(registry.values()))
    except TypeError:immutable_registry=True
    else:raise ValueError('mutable selected registry')
    initial={str(p.relative_to(root)):pin(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
    shutil.copytree(root,work)
    inventory=json.loads((work/'compatibility/upstream-schemas.json').read_bytes())
    descriptors={row['schema']:row['qualification'] for row in inventory['schemas'] if row['schema'] in NAMES}
    need(set(descriptors)==set(NAMES),'both complete real claim descriptors')
    originals={name:json.loads((work/row['path']).read_bytes()) for name,row in descriptors.items()}
    rows=[];started=time.monotonic()
    def summary(actual):
        need(actual['native_schema_inventory_count']==2590 and actual['derivative_declaration_inventory_count']==688 and actual['open_full_subsystem_gates']==17 and actual['whole_project_status']=='HOLD' and actual['whole_pytorch_rewrite_complete'] is False,'all original denominators and HOLD retained')
    def run(label,action=None,profile='current110-scalartype',positive=False):
        tx=Transaction(work);envelopes=copy.deepcopy(originals);now=time.monotonic()
        try:
            if action:action(tx,envelopes)
            updated=copy.deepcopy(inventory)
            for row in updated['schemas']:
                if row['schema'] in envelopes:
                    descriptor=descriptors[row['schema']];raw=enc(envelopes[row['schema']]);tx.write(descriptor['path'],raw);row['qualification']={'path':descriptor['path'],**pin(raw)}
            tx.write('compatibility/upstream-schemas.json',(json.dumps(updated,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())
            actual=A.check(work,profile=profile) if profile is not None else A.check(work)
            summary(actual)
            if positive:need(actual['accounting_status']=='PASS' and actual['full_upstream_schema_parity_count']==2 and actual['qualification_errors']==[] and all(actual['checks'].values()),'same whole checker must accept both real complete contracts: '+label)
            else:need(actual['accounting_status']=='FAIL' and actual['full_upstream_schema_parity_count']==0 and len(actual['qualification_errors'])==2 and actual['qualified_contracts']['native']==[],'same whole checker must reject both declarations: '+label)
            raw=enc(actual);put(out/(label+'.ACCEPTANCE.json'),raw)
            result={'case':label,'expected':'ACCEPT_TWO' if positive else 'REJECT_TWO','profile':'default-r53' if profile is None else profile,'elapsed_seconds':time.monotonic()-now,'actual':pin(raw),'all_original_denominators_retained':True,'errors':actual['qualification_errors'],'mutations':tx.journal}
            rows.append(result);put(out/'IN_PROGRESS.json',enc({'completed':rows}));print(json.dumps({'case':label,'result':result['expected'],'elapsed_seconds':result['elapsed_seconds']},sort_keys=True),flush=True)
        finally:tx.restore()
    def change_role(role,make):
        def action(tx,envelopes):
            first=next(iter(envelopes.values()));path=first['files'][role]['path'];before=(work/path).read_bytes();after=make(before);tx.write(path,after)
            for envelope in envelopes.values():envelope['files'][role]={'path':path,**pin(after)}
        return action
    def wrong_kind(tx,envelopes):
        for envelope in envelopes.values():envelope['contract']['kind']='subsystem'
    def another_name(tx,envelopes):
        for envelope in envelopes.values():envelope['contract']['name']='result_type(Tensor tensor, Tensor other) -> ScalarType'
    def missing_reference(tx,envelopes):
        for envelope in envelopes.values():del envelope['files']['reference']
    run('baseline_complete_current110',positive=True)
    original_eight=[('wrong_kind',wrong_kind),('another_declaration',another_name),('another_native_image',change_role('native_image',lambda b:b[:-1]+bytes([b[-1]^1]))),('missing_reference',missing_reference),('execution_byte_change',change_role('execution',lambda b:b+b'\n')),('truncated_build_archive',change_role('build',lambda b:b[:-1])),('truncated_reference_archive',change_role('reference',lambda b:b[:-1])),('truncated_raw_Owner_archive',change_role('readback',lambda b:b[:-1]))]
    for label,action in original_eight:run(label,action)
    run('current110_claims_under_default_R53',profile=None)
    run('current110_claims_under_explicit_R53',profile='r53')
    def wrong_verifier(tx,envelopes):
        for envelope in envelopes.values():envelope['verifier_source_sha256']='9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6'
    run('R53_verifier_source_in_current110_envelope',wrong_verifier)
    def evidence_selected_profile(tx,envelopes):
        for envelope in envelopes.values():envelope['profile']='current110-scalartype'
    run('evidence_cannot_add_a_profile_selector',evidence_selected_profile)
    def changed_source(tx,envelopes):
        manifest=json.loads((work/C.MANIFEST).read_bytes());name='tools/current_runtime/source/'+manifest['runtime']['path'];tx.write(name,(work/name).read_bytes()+b'\n')
    run('changed_complete_canonical_source',changed_source)
    def forged_native(tx,envelopes):
        change_role('native_image',lambda b:b[:-1]+bytes([b[-1]^1]))(tx,envelopes)
        manifest=json.loads((work/C.MANIFEST).read_bytes());manifest['expected_native_sha256']=next(iter(envelopes.values()))['files']['native_image']['sha256'];raw=enc(manifest);tx.write(C.MANIFEST,raw)
        for envelope in envelopes.values():envelope['runtime_manifest_sha256']=pin(raw)['sha256']
    run('self_consistent_foreign_native_and_manifest',forged_native)
    old_execution=(OLD/'execution.json').read_bytes();need(pin(old_execution)=={'bytes':3001806,'sha256':'2c2eddcaa7806d3b4fbd0e4f0212a5404cd076c884e6605501bf1fcad74b1a85'},'entire actual original R53 execution role')
    old_readback=(OLD/'readback.zip').read_bytes();need(pin(old_readback)=={'bytes':658903,'sha256':'dc5f7f5a48f06bd2ce73a61c97e9ad8fd413719d8ff8df4421aa1775d93144ac'},'entire actual original R53 raw Owner archive')
    run('actual_R53_execution_in_current110',change_role('execution',lambda b:old_execution))
    run('actual_foreign_Owner_archive_as_reference',change_role('reference',lambda b:old_readback))
    run('reference_byte_change',change_role('reference',lambda b:b[:-1]+bytes([b[-1]^1])))
    shared=(OLD/'reference.zip').read_bytes();need(pin(shared)=={'bytes':11629329,'sha256':'6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0'},'entire shared original reference')
    need(shared==(work/next(iter(originals.values()))['files']['reference']['path']).read_bytes(),'physically distinct old/current reference copies are byte-identical')
    run('identical_shared_R53_reference_remains_legal',change_role('reference',lambda b:shared),positive=True)
    unknown=[]
    for value in ('','current110','../current110-scalartype','R53','current110-scalartype-extra',None,False,1,[]):
        try:A.check(work,profile=value)
        except ValueError as error:
            need(str(error)=='unknown qualification profile','exact fixed selector refusal');unknown.append({'profile':value,'error_type':type(error).__name__,'error':str(error)})
        else:raise ValueError('unknown profile accepted')
    final={str(p.relative_to(root)):pin(p.read_bytes()) for p in root.rglob('*') if p.is_file()};need(final==initial,'all original current110 source/evidence files unchanged')
    clone={str(p.relative_to(work)):pin(p.read_bytes()) for p in work.rglob('*') if p.is_file()};need(clone==initial,'entire mutation variant restored byte for byte')
    report={'schema':'heptatorch.current110.scalartype.real-profile-refusals.actual.v1','status':'PASS_CURRENT110_REAL_CHECKER_ORIGINAL8_AND_PROFILE_GUARDS','entry':'check(root, profile=...)','elapsed_seconds':time.monotonic()-started,'original_eight_cases':[name for name,_ in original_eight],'cases':rows,'unknown_profiles':unknown,'unknown_profile_count':len(unknown),'selected_registry_immutable':immutable_registry,'default_registry_same_original_object':True,'actual_reference_is_shared_identical_bytes':True,'actual_R53_execution_and_Owner_captures_used':True,'all_original_source_evidence_unchanged':True,'all_variant_bytes_restored':True,'original_R53_complete_positive_and_cross_source_image_checks_in_separate_required_gate':True,'new_native_execution':False,'new_reference_execution':False,'main_default_counts_changed':False,'whole_pytorch_rewrite_complete':False}
    put(out/'REPORT.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k not in ('cases','unknown_profiles')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
