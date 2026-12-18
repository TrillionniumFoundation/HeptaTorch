#!/usr/bin/env python3
"""Admit the whole frozen public source; source and saved fixtures only."""
import argparse
import ast
import contextlib
import io
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

SOURCE={'bytes': 11825347, 'sha256': '35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06'}
NATIVE={'bytes': 13385728, 'sha256': '47309913ebf4403ec3fdc01788d497299bca77d97195e4b856a5bde6a060e4fe'}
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
    need(paths==set(manifest['files'])|{'source-manifest.json'} and len(paths)==178,'all178 complete source files including frozen predecessors and production sources')
    for relative,want in manifest['files'].items():
        raw=read(relative,want)
        if relative.endswith('.py'):ast.parse(raw)
    need(manifest['source']==SOURCE and manifest['native']==NATIVE,'actual completed production image binding')
    binding=json.loads(read('binding.json'))
    need(binding['source']==SOURCE and binding['native']==NATIVE and binding['paired_build_report']==manifest['paired_build_report'] and
         binding['resource_build_report']==manifest['resource_build_report'] and binding['actual_paired_job']=='1a28b28eddc-774e-6673',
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
    previous=root/'previous3633'
    old_manifest=read('previous3633/source-manifest.json',dict(bytes=5398,sha256='4f6aa858895d10c96ddce2e00e01ed96b4e0ca715891fb987b7c798828a610ef'))
    old_index=json.loads(old_manifest)
    need({str(p.relative_to(previous)) for p in previous.rglob('*') if p.is_file()}==set(old_index['files'])|{'source-manifest.json'} and
         len(old_index['files'])==33,'all34 complete original public-source files retained')
    for name,want in old_index['files'].items():read('previous3633/'+name,want)
    spec=importlib.util.spec_from_file_location('adagrad3675_entire_previous_source_gate',previous/'check_source.py')
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
    previous_output=a.output.with_name(a.output.name+'.previous3633.json')
    previous_output.parent.mkdir(parents=True,exist_ok=True)
    argv=sys.argv;capture=io.StringIO()
    try:
        sys.argv=[str(previous/'check_source.py'),'--source',str(previous),'--manifest-sha256',pin(old_manifest)['sha256'],'--output',str(previous_output)]
        with contextlib.redirect_stdout(capture):returncode=original.main()
        need(returncode==0,'complete original public-source admission reexecuted')
    finally:sys.argv=argv
    previous_report_raw=previous_output.read_bytes();previous_report=json.loads(previous_report_raw)
    need(previous_report['status']=='PASS_COMPLETE_ADAGRAD_PUBLIC48_SOURCE_ONLY' and previous_report['files']==34 and
         previous_report['cases']==48 and previous_report['cycles']==384 and previous_report['snapshots']==3450 and
         previous_report['fixture']['checks_count']==45 and previous_report['whole_original_reader_inverse'] and
         previous_report['whole_original_native_inverse'] and previous_report['whole_original_resource_inverse'],
         'every unchanged original source gate and all45 original finite saved fixtures')
    successor=json.loads(read('successor-inverses.json'))
    need(set(successor['records'])=={'native/native.py','native/run_native.py','compare.py','check_source.py'},
         'all four changed original public programs have complete reversals')
    for name,record in successor['records'].items():inverse(read('previous3633/'+name),read(name),record)
    def definitions(raw):
        text=raw.decode();lines=text.splitlines(keepends=True)
        return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body
                if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old_native=definitions(read('previous3633/native/native.py'));new_native=definitions(read('native/native.py'))
    need(all(old_native[name]==new_native[name] for name in old_native if name!='main'),
         'all complete original public observation, scalar, state and transport functions unchanged')
    old_reader=read('previous3633/compare.py').decode();new_reader=read('compare.py').decode()
    need(old_reader[:old_reader.index('def main():')]==new_reader[:new_reader.index('def main():')],
         'whole original pure audit hook, packet decoder and public protocol reader unchanged')
    def math_body(text):return text[text.index('    differences=[];counts='):text.index('    result=dict(schema=')]
    need(math_body(old_reader)==math_body(new_reader),'entire original independent reference arithmetic and saved wire traversal unchanged')
    need(read('reader_checks.py')==read('previous3633/reader_checks.py'),'all original finite saved fixtures unchanged')
    for name in ref['files']:need(read('reference/'+name)==read('previous3633/reference/'+name),'entire unchanged reference source '+name)
    production=json.loads(read('production/native-source-manifest.json',binding['production']['source_manifest']))
    need(production['functions']==3675 and len(production['files'])==86 and
         set(production['files'])|{'native-source-manifest.json'}==
         {str(p.relative_to(root/'production')) for p in (root/'production').rglob('*') if p.is_file()},'all87 complete new production source files')
    for name,want in production['files'].items():read('production/'+name,want)
    legacy=json.loads(read('basis-adagrad3633/source-lock.json',binding['legacy_adagrad_source_lock']))
    need(len(legacy['files'])==18 and set(legacy['files'])|{'source-lock.json'}==
         {str(p.relative_to(root/'basis-adagrad3633')) for p in (root/'basis-adagrad3633').rglob('*') if p.is_file()},
         'all19 original Adagrad mathematical source files retained')
    for name,want in legacy['files'].items():read('basis-adagrad3633/'+name,want)
    read('basis-adagrad3633-source-admission.json',binding['legacy_adagrad_source_proof'])
    need(binding['native_binding_pending'] is False and binding['production']['functions']==3675 and
         binding['production']['units']==32 and binding['production']['products']==103 and
         binding==json.loads(read('native/production-binding.json')),'complete actual paired consumer binding')
    n=constants(read('native/native.py'));need(n['SOURCE']==SOURCE and n['NATIVE']==NATIVE and n['STATES']==('step','sum','reserved3','reserved4') and
        n['OPTIONS']==('lr','lr_decay','weight_decay','initial_accumulator_value','eps','maximize'),'actual kind-5 scalar and state interface')
    spec=importlib.util.spec_from_file_location('adagrad_saved_fixture_checks',root/'reader_checks.py')
    checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks);fixture=checks.run(root)
    need(fixture['cases']==48 and fixture['cycles']==384 and fixture['snapshots']==3450,'complete independent plan census')
    for relative,want in list(inputs.items()):read(relative,want)
    result=dict(schema='heptatorch.owned-adagrad3675.public-source-admission.v1',status='PASS_COMPLETE_ADAGRAD_PUBLIC48_SOURCE_ONLY',
        source=SOURCE,native=NATIVE,files=len(paths),source_manifest=pin((root/'source-manifest.json').read_bytes()),
        cases=48,cycles=384,snapshots=3450,whole_original_reader_inverse=True,whole_original_native_inverse=True,
        whole_original_resource_inverse=True,all_fourteen_reference_source_files_unchanged=True,
        complete_previous_public_source_gate=previous_report,previous_source_gate_pin=pin(previous_report_raw),
        previous_source_files=34,production_source_files=87,original_mathematical_source_files=19,
        whole_original_observe_function_unchanged=True,whole_original_reader_and_math_body_unchanged=True,
        frozen_exact_policy_unchanged=True,fixture=fixture,inputs=inputs,native_executed=False,Torch_executed=False,
        process_memory_accessed=False,numerical_qualification_granted=False,legacy_Owner_qualification_granted=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','files','cases','cycles','snapshots','source_manifest')}),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
