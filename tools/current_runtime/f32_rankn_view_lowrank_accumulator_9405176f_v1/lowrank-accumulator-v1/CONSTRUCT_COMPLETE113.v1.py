#!/usr/bin/env python3
"""4a70 -> private nonleaf F64 seed bridge; retain original complete113/64 source gates."""
import argparse,copy,hashlib,json,os,resource,signal,time,types
from pathlib import Path

PARENT_PROFILE={"bytes":38146,"sha256":"d11b4897e961efcebb07014ce793d842a6dd3d38c2a244cd7ee40bbd66a8521a"}
PARENT_RUNTIME={"bytes":16432593,"sha256":"d29aab03376124b40e58b67b0856703b7217281cfa08a5da024aa501677a1f30"}
PARENT_ENTRY={"bytes":11421,"sha256":"d9737a56376ca2000716aa657fbb99953166799b0ffccddd13dfcfbb01f160f3"}
PATCH={"bytes":32028,"sha256":"e7513b89131c306a8bbf1b28f56c88b0b2d3052fdef963ef0fbeb87c01f6d045"}
ASSEMBLER={"bytes":15183,"sha256":"198c7ae9de51a2cdbf3f2732409e165431971b5561c81df12de1f5629d64a7c2"}
ASSEMBLY_RELATION={"bytes":803190,"sha256":"8520bcfa966f3b6deb17c0e554db3eb36f1236d139a636be3f8108e54560e043"}
EXPECTED_RUNTIME={"bytes":16433051,"sha256":"9405176fc48843ef2d06a3f4b34c2f1e850c59c59f3a5cc70410b64eae24035e"}
EXPECTED_COUNTS={"blocks":45800,"functions":4726,"instructions":217564,"units_planned":64}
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
    for n in ('package','entry','patch','assembler','assembly-relation','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={'schema':'heptatorch.f32-rankn-view-lowrank-accumulator.complete113-source.v1','status':'FAIL','native_executed':False,'source_VM_executed':False,'Torch_executed':False,'runtime_qualified':False,'whole_Owner_proof':False,'limits':{'CPU_seconds':10,'wall_seconds':15,'AS_bytes':268435456,'nice':19}}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.nice(0)==19,'original nice19')
        entry=a.entry.read_bytes();need(pin(entry)==PARENT_ENTRY,'whole parent ENTRY')
        E=module(entry,a.entry,'_rankn_parent_entry');need(E.EXPECTED_PROFILE==PARENT_PROFILE,'parent fixed profile')
        controls=[]
        for path,expected in ((a.patch,PATCH),(a.assembler,ASSEMBLER),(a.assembly_relation,ASSEMBLY_RELATION)):
            raw,version=E.read(path,expected);controls.append((path,expected,raw,version))
        patch=E.parse(controls[0][2]);old_relation=E.parse(controls[2][2]);A=module(controls[1][2],a.assembler,'_rankn_exact_assembler')
        need(patch['parent_runtime']==PARENT_RUNTIME and old_relation['patch']==patch,'frozen complete source relation')
        parent=E.load(a.package);need(len(parent['data'])==113 and pin(parent['data'][ROOT])==PARENT_RUNTIME,'whole113 parent')
        report['parent_source_check']=E.check(parent)
        value=A.assemble(a.package,patch)
        need(pin(value['runtime'])==EXPECTED_RUNTIME and value['counts']==EXPECTED_COUNTS,'expected whole runtime/population')
        need(value['unit_relation']==old_relation['unit_relation'] and old_relation['runtime_after']==EXPECTED_RUNTIME and old_relation['counts']==EXPECTED_COUNTS,'complete exact static relation replay')
        E.recheck(parent)
        manifest=E.parse(parent['data'][MANIFEST]);manifest['name']='current4726-public-f32-rankn-view-lowrank-accumulator-v1'
        manifest['runtime'].update({k:EXPECTED_COUNTS[k] for k in ('functions','blocks','instructions')});manifest['runtime']['sha256']=EXPECTED_RUNTIME['sha256']
        touched=[]
        for row in manifest['units']:
            path='source82/tools/current_runtime/source/'+row['path']
            if path in value['units']:row['sha256']=pin(value['units'][path])['sha256'];touched.append(row['name'])
        need(sorted(touched)==['layernorm_interface_r46_v1'],'exact one scoped source unit; no original placement change')
        changes={ROOT:value['runtime'],**value['units'],MANIFEST:enc(manifest)}
        profile=copy.deepcopy(parent['profile']);profile['name']=manifest['name'];profile['source_counts']=EXPECTED_COUNTS
        profile['expected_native_sha256']=None;profile['runtime_qualified']=False;profile['full_pytorch_rewrite_complete']=False
        profile['source_derivation']={'schema':'heptatorch.f32-rankn-view-lowrank-accumulator.source-derivation.v1','parent_profile':PARENT_PROFILE,'parent_runtime':PARENT_RUNTIME,'parent_source_derivation':parent['profile']['source_derivation'],'patch':PATCH,'assembler':ASSEMBLER,'assembly_relation':ASSEMBLY_RELATION,'generator':pin(Path(__file__).read_bytes()),'changed_original_functions':['seed64_f32_view_backward_v1','seed64_f32_view_checked_v1'],'relocated_original_functions':patch['relocated_original_functions'],'added_private_functions':[x['name'] for x in patch['new_functions']],'changed_units':touched,'scope':patch['scope'],'all_old_ABI_preserved':True,'original14_limits_unchanged':True,'native_qualification_inherited':False,'F64_seed_backward_qualified':False}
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
        relation={'schema':'heptatorch.f32-rankn-view-lowrank-accumulator.complete113-profile-inverses.v1','assembly_relation':old_relation,'manifest_before':parent['data'][MANIFEST].decode(),'manifest_after':changes[MANIFEST].decode(),'profile_before':parent['data']['PROFILE.json'].decode(),'profile_after':changes['PROFILE.json'].decode(),'entry_before':entry.decode(),'entry_after':new_entry.decode(),'unchanged_complete_members':unchanged,'exact_changed_members':sorted(changes),'original14_limits_unchanged':True,'new_native_qualification':False,'F64_seed_backward_qualification':False}
        relation_pin=put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(relation))
        E.recheck(parent);N.recheck(candidate)
        for path,expected,raw,version in controls:
            after,afterversion=E.read(path,expected);need(after==raw and afterversion==version,'whole physical control unchanged')
        need(a.entry.read_bytes()==entry,'original entry unchanged')
        imported_call_occurrences=0
        for unit_path,unit_raw in candidate['data'].items():
            if unit_path.startswith('source82/tools/current_runtime/source/units/') and unit_path.endswith('.hepta'):
                imports={A.name(h) for h in A.headers(unit_raw) if b'external()' in h}
                imported_call_occurrences+=sum(x.decode() in imports for x in A.re.findall(rb'"function":"([^"]+)"',unit_raw))
        need(imported_call_occurrences==27961,'complete actual64 external-call census')
        report['imported_call_occurrences']=imported_call_occurrences
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original actual CPU/wall')
        report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=EXPECTED_RUNTIME,profile=new_profile,ENTRY=pin(new_entry),source_counts=EXPECTED_COUNTS,changed_units={x:pin(y)for x,y in value['units'].items()},unchanged_files=109,complete_relation=relation_pin,original14_limits=profile['original14_limits'],parent_input_versions=parent['versions'],candidate_input_versions=candidate['versions'],all113_final_whole_reads=True,CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'output':str(a.output)}),flush=True)
if __name__=='__main__':main()
