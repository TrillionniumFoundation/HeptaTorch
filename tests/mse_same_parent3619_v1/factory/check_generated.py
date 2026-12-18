#!/usr/bin/env python3
"""Check every generated same-parent3619 source against both complete bases."""
from pathlib import Path
import argparse,ast,hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def namespace(raw,path,name):
    ns={'__name__':name,'__file__':str(path)};exec(compile(raw,str(path),'exec'),ns);return ns
def subset(files,prefix):return {p[len(prefix):]:b for p,b in files.items() if p.startswith(prefix)}
def index(files,name):
    manifest=json.loads(files[name]);need(set(files)==set(manifest['files'])|{name},'entire declared file population')
    for p,w in manifest['files'].items():need(pin(files[p])==w,'entire source identity '+p)
    return manifest
def check(files,pure):
    manifest=index(files,'native-source-manifest.json');pmanifest=index(pure,'source-lock.json')
    own=subset(files,'basis-binding/')
    C=namespace(own['check_source.py'],HERE/'basis-binding/check_source.py','whole_binding_source')
    producer=C['check'](own)
    F=namespace(own['factory.py'],HERE/'basis-binding/factory.py','same_parent3619_expected_source')
    old=subset(own,'basis-supplement/')
    current=subset(files,'basis-current3619/');need(len(current)==31,'complete original current31 package')
    cm=index(current,'native-source-manifest.json')
    need(pin(current['source_check.py'])==F['CHECKER_PIN'],'whole current source reader')
    original=subset(current,'basis-mse3608/')
    need(original==subset(old,'basis/native/'),'whole original21 current ancestry')
    need(cm['source']==F['SOURCE'] and cm['native']['sha256']==F['IMAGE_SHA'],'whole current3619 identity')
    need(F['literal'](current['native.py'],'SOURCE')==cm['source'] and F['literal'](current['native.py'],'NATIVE')==cm['native'],'actual current native declaration')
    cold=json.loads(current['actual-cold-admission.json'])
    need(cold['source']==cm['source'] and cold['native']==cm['native'] and cold['units']==32 and cold['products']==103 and
         cold['both_full_images_read'] and cold['all_complete_cold_reports_read'] and cold['all_206_product_bytes_and_modes_read'] and
         cold['all_complete_cold_source_inputs_read'] and len(cold['inputs'])>206 and cold['native_executed'] is False,'complete current cold admission scope')
    wanted_native,ni=F['expected_native'](old['native/native.py'],current['native.py'])
    wanted_run,ri=F['expected_run'](old['native/run_native.py'])
    need(files['native.py']==wanted_native and files['run_native.py']==wanted_run,'whole exact63 current candidate derivation')
    for name in ('cases.json','public_wire.py','basis-resource.py'):
        need(files[name]==old['native/'+name],'whole original63 input '+name)
    need(files['source_check.py']==own['check_generated.py'],'whole generated source reader')
    inv=json.loads(files['candidate-inverses.json'])
    need(inv['native']==ni and inv['run_native']==ri and inv['entire_admission_block_from_current'] and
         inv['whole_original_supplement_lock']==F['SUPPLEMENT_LOCK'] and inv['current_manifest']==pin(current['native-source-manifest.json']) and
         inv['actual_cold_admission']==pin(current['actual-cold-admission.json']) and inv['original63_observe_and_public_wire_unchanged'] and
         inv['original_resources_unchanged'],'all complete candidate inverses')
    need(manifest['source']==cm['source'] and manifest['native']==cm['native'] and manifest['candidate_ready'] is True and
         manifest['complete_original3619_factory_executed'] and manifest['cases']==63 and manifest['cycles']==126 and manifest['snapshots']==756 and
         manifest['frames']==2646 and manifest['original_fixed_reference_index']==pin(old['reference/source-index.json']) and
         manifest['numerical_qualification'] is False,'exact complete new source scope')
    expected,ci=F['expected_compare'](old['pure/compare.py'],current['native.py'],files['native-source-manifest.json'])
    need(pure['compare.py']==expected and pure['basis-compare.py']==old['pure/compare.py'] and
         json.loads(pure['comparator-inverse.json'])==ci,'whole original strict comparator inverse')
    need(pmanifest['native_manifest']==pin(files['native-source-manifest.json']) and pmanifest['original_numerical_policy_and_actual_same_parent_assertions_unchanged'],'complete paired native/comparator binding')
    need(F['literal'](pure['compare.py'],'REF_MANIFEST')==pin(old['reference/source-index.json']),'unchanged fixed63 reference source')
    for name,raw in list(files.items())+list(pure.items()):
        if name.endswith('.py'):ast.parse(raw,filename=name)
    return dict(source=cm['source'],native=cm['native'],files=len(files),pure_files=len(pure),whole_current_source_files=31,
        whole_supplement_source_files=110,whole_new_native_file_inverses=2,whole_new_comparator_inverse=True,
        original63_observation_and_comparison_bodies_preserved=True,original_limits_and_public_wire_preserved=True,
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,producer=producer,
        native_executed=False,Torch_executed=False,numerical_qualification=False)
def reindex(files,pure):
    files=dict(files);pure=dict(pure)
    if 'basis-current3619/native-source-manifest.json' in files:
        cm=json.loads(files['basis-current3619/native-source-manifest.json'])
        for p in cm['files']:cm['files'][p]=pin(files['basis-current3619/'+p])
        files['basis-current3619/native-source-manifest.json']=(json.dumps(cm,sort_keys=True,indent=2)+'\n').encode()
    m=json.loads(files['native-source-manifest.json'])
    for p in m['files']:m['files'][p]=pin(files[p])
    files['native-source-manifest.json']=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
    pm=json.loads(pure['source-lock.json'])
    for p in pm['files']:pm['files'][p]=pin(pure[p])
    pure['source-lock.json']=(json.dumps(pm,sort_keys=True,indent=2)+'\n').encode()
    return files,pure
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only check')
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--manifest-sha256',required=True);ap.add_argument('--pure-source',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    files={str(p.relative_to(HERE)):p.read_bytes() for p in HERE.rglob('*') if p.is_file()}
    pure={str(p.relative_to(a.pure_source)):p.read_bytes() for p in a.pure_source.rglob('*') if p.is_file()}
    need(pin(files['native-source-manifest.json'])['sha256']==a.manifest_sha256,'explicit complete generated manifest')
    result=check(files,pure);rejected=[]
    controls=[
      ('second_tensor_instead_of_same_parent','native','native.py',b'target=x;',b"target=make(spec['target']);"),
      ('pending_candidate','native','native.py',b'CANDIDATE_READY=True',b'CANDIDATE_READY=False'),
      ('old_unit_census','native','native.py',b"pair['units']==32",b"pair['units']==31"),
      ('weakened_source_SSA','native','native.py',b"proof['highest_SSA_slot']<=2047",b"proof['highest_SSA_slot']<=4095"),
      ('resource_timeout_changed','native','run_native.py',b"'timeout_seconds':3600",b"'timeout_seconds':7200"),
      ('shared_recipe_changed','native','cases.json',b'"same_parent": true',b'"same_parent": false'),
      ('original_current_checker_changed','native','basis-current3619/source_check.py',b'len(files)==31',b'len(files)==30'),
      ('weakened_exact_zero','pure','compare.py',b'lv!=0 and rv!=0 and ',b''),
      ('missing_actual_handle_identity','pure','compare.py',b'native["input_handles"]["input"]==native["input_handles"]["target"]>0',b'True'),
    ]
    for label,where,name,before,after in controls:
        nf=dict(files);pf=dict(pure);selected=nf if where=='native' else pf
        need(before in selected[name],'control reaches actual generated source '+label);selected[name]=selected[name].replace(before,after,1)
        nf,pf=reindex(nf,pf)
        try:check(nf,pf)
        except (ValueError,AssertionError,KeyError):rejected.append(label)
        else:raise ValueError('accepted generated source mutation '+label)
    need(len(rejected)==len(controls),'all exact source controls reject')
    a.output.mkdir(parents=True,exist_ok=False);receipts=[]
    old=HERE/'basis-binding/basis-supplement'
    lock=namespace(files['basis-binding/factory.py'],HERE/'basis-binding/factory.py','checked_binding_factory')['SUPPLEMENT_LOCK']
    commands=[
      ('whole-original63',[sys.executable,'-I','-S','-B',str(old/'check_source.py'),'--source-lock-sha256',lock['sha256'],'--output',str(a.output/'original63')],1200),
      ('whole-current3619',[sys.executable,'-I','-S','-B',str(HERE/'basis-current3619/source_check.py')],1200),
      ('native-help',[sys.executable,'-I','-S','-B',str(HERE/'run_native.py'),'--help'],60),
      ('pure-help',[sys.executable,'-I','-S','-B',str(a.pure_source/'compare.py'),'--help'],60),
    ]
    for label,argv,timeout in commands:
        r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        for channel,raw in [('stdout',r.stdout),('stderr',r.stderr)]:
            with (a.output/(label+'.'+channel)).open('xb') as f:f.write(raw)
        receipts.append(dict(name=label,argv=argv,timeout_seconds=timeout,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr)))
        need(r.returncode==0 and r.stderr==b'','complete original source/help '+label)
    for name,raw in files.items():need((HERE/name).read_bytes()==raw,'complete native source inputs unchanged')
    for name,raw in pure.items():need((a.pure_source/name).read_bytes()==raw,'complete pure source inputs unchanged')
    result.update(status='PASS_COMPLETE_SAME_PARENT3619_GENERATED_SOURCE_ONLY',manifest=pin(files['native-source-manifest.json']),
        negative_controls_rejected=rejected,processes=receipts,all_inputs_unchanged=True)
    with (a.output/'report.json').open('x') as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
