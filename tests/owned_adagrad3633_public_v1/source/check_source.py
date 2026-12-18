#!/usr/bin/env python3
"""Admit the whole frozen public source; source and saved fixtures only."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

SOURCE=dict(bytes=11718419,sha256='de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577')
NATIVE=dict(bytes=13275136,sha256='07c9d2edc32331c14549c4ec4c5c02b44c71a826d46455b19319148bc50c6c3a')
CASES=dict(bytes=81709,sha256='1b32514028b7b22f19063b03670c369d013edc878ab2562e85ce57db151af798')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def constants(raw):
    result={}
    for node in ast.parse(raw).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try:result[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError):pass
    return result
def inverse(before,after,proof):
    need(pin(before)==proof['before'] and pin(after)==proof['after'] and proof['complete_original_file_inverse'],'whole source inverse endpoints')
    value=before.decode()
    for edit in proof['edits']:
        at=[];cursor=0
        while True:
            found=value.find(edit['before'],cursor)
            if found<0:break
            at.append(found);cursor=found+len(edit['before'])
        need(at==edit['offsets_before'] and len(at)==edit['occurrences'],'all exact original edit occurrences')
        for offset in reversed(at):value=value[:offset]+edit['after']+value[offset+len(edit['before']):]
    need(value.encode()==after,'whole forward source reproduction')
    for edit in reversed(proof['edits']):
        for offset in reversed(edit['offsets_after']):
            need(value[offset:offset+len(edit['after'])]==edit['after'],'every complete inverse splice')
            value=value[:offset]+edit['before']+value[offset+len(edit['after']):]
    need(value.encode()==before,'whole original source restored byte for byte')
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--manifest-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source checker')
    root=a.source.resolve();inputs={}
    def read(relative,want=None):
        path=root/relative;first=path.lstat();need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
        raw=path.read_bytes();last=path.lstat()
        need(all(getattr(first,k)==getattr(last,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete source')
        value=pin(raw)
        if want is not None:need(value==want,'whole exact source pin '+relative)
        inputs[relative]=value;return raw
    raw=read('source-manifest.json');need(pin(raw)['sha256']==a.manifest_sha256,'whole source manifest')
    manifest=json.loads(raw);paths={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
    need(paths==set(manifest['files'])|{'source-manifest.json'} and len(paths)==34,'all thirty-four source files')
    for relative,want in manifest['files'].items():
        raw=read(relative,want)
        if relative.endswith('.py'):ast.parse(raw)
    need(manifest['source']==SOURCE and manifest['native']==NATIVE,'actual completed production image binding')
    binding=json.loads(read('binding.json'))
    need(binding['source']==SOURCE and binding['native']==NATIVE and binding['paired_build_report']==manifest['paired_build_report'] and
         binding['resource_build_report']==manifest['resource_build_report'] and binding['actual_paired_job']=='1a28a93d7d1-774e-6272',
         'same concrete complete paired production identity')
    need(read('cases.json',CASES)==read('native/cases.json',CASES)==read('reference/cases.json',CASES),'all exact frozen case copies')
    plan=json.loads(read('cases.json'));need(len(plan['cases'])==48 and plan['expected_snapshot_count']==3450,'complete unchanged matrix')
    need(plan['comparison']==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),
         'unchanged exact finite comparison policy')
    ref=json.loads(read('reference/source-index.json',dict(bytes=1834,sha256='fb3f90448012b5b47532ebf9598d9e2a9fe8bc45bcea73e372624535bb2bae0b')))
    need(set(ref['files'])|{'source-index.json'}=={p.name for p in (root/'reference').iterdir()},'all fourteen original reference source files')
    for relative,want in ref['files'].items():read('reference/'+relative,want)
    for name in ('run','collect','driver'):
        inverse(read('reference/basis-'+name+'.py'),read('reference/'+name+'.py'),json.loads(read('reference/'+name+'-inverse.json')))
    native=json.loads(read('native/native-source-manifest.json'))
    need(set(native['files'])|{'native-source-manifest.json'}=={p.name for p in (root/'native').iterdir()},'complete native observer source population')
    for relative,want in native['files'].items():read('native/'+relative,want)
    need(native['source']==SOURCE and native['native']==NATIVE,'same native producer binding')
    read('native/public_wire.py',dict(bytes=8001,sha256='718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151'))
    read('native/basis-resource.py',dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'))
    inverse(read('native/basis-native.py'),read('native/native.py'),json.loads(read('native/native-inverse.json')))
    inverse(read('native/basis-run_native.py'),read('native/run_native.py'),json.loads(read('native/resource-inverse.json')))
    before=read('basis-compare.py',dict(bytes=37218,sha256='35f1c015c886775be7387fc64cf06158d7dc95e298c28ef6a55638ed1b04e6ac'))
    inverse(before,read('compare.py'),json.loads(read('compare-inverse.json')))
    n=constants(read('native/native.py'));need(n['SOURCE']==SOURCE and n['NATIVE']==NATIVE and n['STATES']==('step','sum','reserved3','reserved4') and
        n['OPTIONS']==('lr','lr_decay','weight_decay','initial_accumulator_value','eps','maximize'),'actual kind-5 scalar and state interface')
    spec=importlib.util.spec_from_file_location('adagrad_saved_fixture_checks',root/'reader_checks.py')
    checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks);fixture=checks.run(root)
    need(fixture['cases']==48 and fixture['cycles']==384 and fixture['snapshots']==3450,'complete independent plan census')
    for relative,want in list(inputs.items()):read(relative,want)
    result=dict(schema='heptatorch.owned-adagrad3633.public-source-admission.v1',status='PASS_COMPLETE_ADAGRAD_PUBLIC48_SOURCE_ONLY',
        source=SOURCE,native=NATIVE,files=len(paths),source_manifest=pin((root/'source-manifest.json').read_bytes()),
        cases=48,cycles=384,snapshots=3450,whole_original_reader_inverse=True,whole_original_native_inverse=True,
        whole_original_resource_inverse=True,all_fourteen_reference_source_files_unchanged=True,
        frozen_exact_policy_unchanged=True,fixture=fixture,inputs=inputs,native_executed=False,Torch_executed=False,
        process_memory_accessed=False,numerical_qualification_granted=False,legacy_Owner_qualification_granted=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','files','cases','cycles','snapshots','source_manifest')}),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
