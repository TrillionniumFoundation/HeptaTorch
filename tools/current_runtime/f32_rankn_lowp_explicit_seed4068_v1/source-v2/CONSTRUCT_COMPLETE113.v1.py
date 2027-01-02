#!/usr/bin/env python3
"""2817 -> private Half/BFloat16 seed conversion; original typed SSA and all113/64 gates."""
import argparse,copy,hashlib,json,os,resource,signal,time,types
from pathlib import Path

PARENT_PROFILE={"bytes":46556,"sha256":"0054265ddddb7e8ac5df0c09b9606f53afb2b3e90a30ad3f9ba9faced56877c8"}
PARENT_RUNTIME={"bytes":16440907,"sha256":"2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33"}
PARENT_ENTRY={"bytes":11421,"sha256":"e82ad1978d66d4213d3bdf8107d7065138274df20df3500235ecdd9d6c13458a"}
PATCH={"bytes":77395,"sha256":"3fc8048ecba60c3b22bcd0a01f2fbe0458e9f95fdfbf1d5cdcaf2dfd252c5f79"}
ASSEMBLER={"bytes":15218,"sha256":"678ef0bf661de8fc11d9090226e114fc58b247e7274e76801fd10b94255a246e"}
PEER_RELATION_REPORT={"bytes":6704,"sha256":"c0d88d70351538bc57f8dcd70c76bc6ac62b73d12d223f3ed74a5c14484ad031"}
EXPECTED_RUNTIME={"bytes":16461501,"sha256":"4068b9b01742bc0b66ac4f953c6939e297da92361b0bac781c4e80d8f5704f20"}
EXPECTED_COUNTS={"blocks":45882,"functions":4736,"instructions":217891,"units_planned":64}
ROOT='source82/tools/current_runtime/source/runtime.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:need(f.write(raw)==len(raw),'whole exclusive write');f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,'whole output readback');return pin(raw)
def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def one(raw,before,after):
    need(raw.count(before)==1,'unique whole edit');result=raw.replace(before,after)
    need(result.count(after)==1 and result.replace(after,before)==raw,'complete inverse');return result

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('package','entry','patch','assembler','peer-relation-report','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={'schema':'heptatorch.f32-rankn-lowp-explicit-seed.complete113-source.v1','status':'FAIL','native_executed':False,'source_VM_executed':False,'Torch_executed':False,'runtime_qualified':False,'whole_Owner_proof':False,'limits':{'CPU_seconds':10,'wall_seconds':15,'AS_bytes':268435456,'nice':19}}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.nice(0)==19,'original nice19')
        entry=a.entry.read_bytes();need(pin(entry)==PARENT_ENTRY,'whole parent ENTRY')
        E=module(entry,a.entry,'_rankn_parent_entry');need(E.EXPECTED_PROFILE==PARENT_PROFILE,'parent fixed profile')
        controls=[]
        for path,expected in ((a.patch,PATCH),(a.assembler,ASSEMBLER),(a.peer_relation_report,PEER_RELATION_REPORT)):
            raw,version=E.read(path,expected);controls.append((path,expected,raw,version))
        patch=E.parse(controls[0][2]);peer_relation=E.parse(controls[2][2]);A=module(controls[1][2],a.assembler,'_rankn_exact_assembler')
        need(patch['parent_runtime']==PARENT_RUNTIME,'fixed complete parent source relation')
        need(peer_relation['status']=='PASS_ORIGINAL_PARSER_TYPED_SSA_WHOLE_SOURCE_INVERSES_ONLY','prior actual source assembly result')
        need(peer_relation['runtime']==EXPECTED_RUNTIME and peer_relation['source_counts']==EXPECTED_COUNTS,'exact whole preliminary assembly and counts')
        parent=E.load(a.package);need(len(parent['data'])==113 and pin(parent['data'][ROOT])==PARENT_RUNTIME,'whole113 parent')
        report['parent_source_check']=E.check(parent)
        value=A.assemble(a.package,patch)
        need(pin(value['runtime'])==EXPECTED_RUNTIME and value['counts']==EXPECTED_COUNTS,'expected whole runtime/population')
        checker_raw=A.OLD_CHECKER.read_bytes();need(pin(checker_raw)==A.OLD_CHECKER_PIN,'whole original typed checker')
        C=module(checker_raw,A.OLD_CHECKER,'_clear_original_typed_checker')
        vm_raw=A.ORIGINAL_VM.read_bytes();need(pin(vm_raw)==C.VM_PIN,'whole original source parser')
        V=module(vm_raw,A.ORIGINAL_VM,'_clear_original_source_parser')
        report['original_typed_SSA_check']=C.check_functions(value['new_texts']+[c['after']for c in patch['changed']],A.headers(value['runtime']),V)
        old_relation={'schema':'heptatorch.f32-rankn-lowp-explicit-seed.whole-runtime-unit-inverses.v1','patch':patch,'runtime_before':PARENT_RUNTIME,'runtime_after':EXPECTED_RUNTIME,'counts':EXPECTED_COUNTS,'unit_relation':value['unit_relation'],'unit_counts':value['unit_counts'],'complete_unit_dependencies':value['complete_unit_dependencies'],'old4727_ABI_exact':True,'old4725_complete_functions_unchanged':True,'all_shared_validator_unbind_numeric_providers_unchanged':True}
        assembly_relation_pin=put(a.output/'COMPLETE_ASSEMBLY_RELATION.json',enc(old_relation))
        E.recheck(parent)
        manifest=E.parse(parent['data'][MANIFEST]);manifest['name']='current4736-f32-rankn-lowp-explicit-seed-v1'
        manifest['runtime'].update({k:EXPECTED_COUNTS[k] for k in ('functions','blocks','instructions')});manifest['runtime']['sha256']=EXPECTED_RUNTIME['sha256']
        touched=[]
        for row in manifest['units']:
            path='source82/tools/current_runtime/source/'+row['path']
            if path in value['units']:row['sha256']=pin(value['units'][path])['sha256'];touched.append(row['name'])
        need(sorted(touched)==['layernorm_interface_r46_v1'],'one typed private-helper source unit')
        changes={ROOT:value['runtime'],**value['units'],MANIFEST:enc(manifest)}
        profile=copy.deepcopy(parent['profile']);profile['name']=manifest['name'];profile['source_counts']=EXPECTED_COUNTS
        profile['expected_native_sha256']=None;profile['runtime_qualified']=False;profile['full_pytorch_rewrite_complete']=False
        profile['source_derivation']={'schema':'heptatorch.f32-rankn-lowp-explicit-seed.source-derivation.v1','parent_profile':PARENT_PROFILE,'parent_runtime':PARENT_RUNTIME,'parent_source_derivation':parent['profile']['source_derivation'],'patch':PATCH,'assembler':ASSEMBLER,'assembly_relation':assembly_relation_pin,'independent_full_body_report':PEER_RELATION_REPORT,'generator':pin(Path(__file__).read_bytes()),'changed_original_functions':[c['name']for c in patch['changed']],'relocated_original_functions':patch['relocated_original_functions'],'added_private_functions':[x['name'] for x in patch['new_functions']],'changed_units':touched,'scope':patch['scope'],'all_old_ABI_preserved':True,'original14_limits_unchanged':True,'native_qualification_inherited':False,'lowp_seed_qualified':False}
        for path,raw in changes.items():profile['files'][path]=pin(raw)
        changes['PROFILE.json']=enc(profile);new_profile=pin(changes['PROFILE.json'])
        for path,raw in sorted(parent['data'].items()):put(a.output/'package'/path,changes.get(path,raw))
        oldline=('EXPECTED_PROFILE = '+json.dumps(PARENT_PROFILE,separators=(',',':'))+'\n').encode()
        newline=('EXPECTED_PROFILE = '+json.dumps(new_profile,separators=(',',':'))+'\n').encode()
        new_entry=one(entry,oldline,newline);put(a.output/'ENTRY.py',new_entry)
        N=module(new_entry,a.output/'ENTRY.py','_rankn_candidate_entry');candidate=N.load(a.output/'package');report['candidate_source_check']=N.check(candidate)
        unchanged=sorted(set(parent['data'])-set(changes));need(len(unchanged)==109 and len(candidate['data'])==113,'exact four changes/all113')
        need(all(candidate['data'][x]==parent['data'][x] for x in unchanged),'whole109 unchanged')
        need(all(candidate['data'][x]==v for x,v in changes.items()),'all four complete new members')
        for field in ('original14_limits','toolchain','original_supervised_gate','builder','stack_inspector','source_roots'):
            need(profile[field]==parent['profile'][field],'original contract unchanged '+field)
        relation={'schema':'heptatorch.f32-rankn-lowp-explicit-seed.complete113-profile-inverses.v1','assembly_relation':old_relation,'manifest_before':parent['data'][MANIFEST].decode(),'manifest_after':changes[MANIFEST].decode(),'profile_before':parent['data']['PROFILE.json'].decode(),'profile_after':changes['PROFILE.json'].decode(),'entry_before':entry.decode(),'entry_after':new_entry.decode(),'unchanged_complete_members':unchanged,'exact_changed_members':sorted(changes),'original14_limits_unchanged':True,'new_native_qualification':False,'lowp_seed_qualification':False}
        relation_pin=put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(relation))
        E.recheck(parent);N.recheck(candidate)
        for path,expected,raw,version in controls:
            after,afterversion=E.read(path,expected);need(after==raw and afterversion==version,'whole physical control unchanged')
        need(a.entry.read_bytes()==entry,'original entry unchanged')
        need(A.OLD_CHECKER.read_bytes()==checker_raw and A.ORIGINAL_VM.read_bytes()==vm_raw,'original typed/parser final whole reads')
        old_imported_call_occurrences=0;imported_call_occurrences=0;actual_unit_call_census={}
        for unit_path,unit_raw in candidate['data'].items():
            if unit_path.startswith('source82/tools/current_runtime/source/units/') and unit_path.endswith('.hepta'):
                imports={A.name(h)for h in A.headers(unit_raw)if b'external()'in h}
                old_raw=parent['data'][unit_path];old_imports={A.name(h)for h in A.headers(old_raw)if b'external()'in h}
                need(old_imports<=imports,'all original imports preserved')
                after_calls=sum(x.decode()in imports for x in A.re.findall(rb'"function":"([^"]+)"',unit_raw))
                before_calls=sum(x.decode()in old_imports for x in A.re.findall(rb'"function":"([^"]+)"',old_raw))
                if unit_path not in value['units']:need(old_raw==unit_raw and imports==old_imports and after_calls==before_calls,'other63 units exact')
                else:
                    ur=value['unit_relation'][Path(unit_path).stem]
                    need(unit_raw.decode()==ur['after'] and old_raw.decode()==ur['before'],'exact full changed unit census binding')
                    need(imports-old_imports=={A.name(h)for h in A.headers(ur['added_externals'].encode())},'exact declared new imports')
                imported_call_occurrences+=after_calls;old_imported_call_occurrences+=before_calls
                actual_unit_call_census[Path(unit_path).stem]={'before':before_calls,'after':after_calls,'delta':after_calls-before_calls,'added_imports':sorted(imports-old_imports)}
        need(len(actual_unit_call_census)==64,'complete actual64 external-call census')
        report['imported_call_occurrences']=imported_call_occurrences;report['parent_imported_call_occurrences']=old_imported_call_occurrences
        report['exact_imported_call_delta']=imported_call_occurrences-old_imported_call_occurrences
        report['complete64_imported_call_census']=actual_unit_call_census
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original actual CPU/wall')
        report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=EXPECTED_RUNTIME,profile=new_profile,ENTRY=pin(new_entry),source_counts=EXPECTED_COUNTS,changed_units={x:pin(y)for x,y in value['units'].items()},unchanged_files=109,complete_relation=relation_pin,original14_limits=profile['original14_limits'],parent_input_versions=parent['versions'],candidate_input_versions=candidate['versions'],all113_final_whole_reads=True,CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'output':str(a.output)}),flush=True)
if __name__=='__main__':main()
