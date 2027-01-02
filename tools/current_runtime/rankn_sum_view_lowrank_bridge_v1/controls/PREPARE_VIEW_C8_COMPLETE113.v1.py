#!/usr/bin/env python3
"""C8 -> private sum-view/low-rank gradient bridge; retain original full113/64 source gates."""
import argparse,copy,hashlib,json,os,resource,signal,time,types
from pathlib import Path

PARENT_PROFILE={'bytes':22680,'sha256':'24e79f711ce948568e66f79575d58560a0533d14ecf828bf319f0ca9c62acf46'}
PARENT_RUNTIME={'bytes':16383943,'sha256':'c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1'}
PARENT_ENTRY={'bytes':11421,'sha256':'c6ee331bc0f9aae5f91c448981c320d96937279866abfe866540d3c6d0119211'}
PATCH={'bytes':46333,'sha256':'ef4a8caceffef6bf202d23254db5f574e940f3356b087cce8804fb847d04d73e'}
ASSEMBLER={'bytes':13112,'sha256':'5df9c154dff98a2086b3c6f5de6d0371cffd8b3007bdbe86b06ca87b9fd96001'}
ASSEMBLY_RELATION={'bytes':417902,'sha256':'bcfd42ee78e59243f7b28577163e8f58cdaee3bcaf759f4dc7a6a6a174cbd750'}
EXPECTED_RUNTIME={'bytes':16395548,'sha256':'3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b'}
EXPECTED_COUNTS={'blocks':45700,'functions':4715,'instructions':217090,'units_planned':64}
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
    report={'schema':'heptatorch.f32-rankn-sum-view-bridge-on-C8.complete113-source.v1','status':'FAIL','native_executed':False,'source_VM_executed':False,'Torch_executed':False,'runtime_qualified':False,'whole_Owner_proof':False,'limits':{'CPU_seconds':10,'wall_seconds':15,'AS_bytes':268435456,'nice':19}}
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
        manifest=E.parse(parent['data'][MANIFEST]);manifest['name']='current4715-public-f32-rankn-sum-view-backward-on-C8-v1'
        manifest['runtime'].update({k:EXPECTED_COUNTS[k] for k in ('functions','blocks','instructions')});manifest['runtime']['sha256']=EXPECTED_RUNTIME['sha256']
        touched=[]
        for row in manifest['units']:
            path='source82/tools/current_runtime/source/'+row['path']
            if path in value['units']:row['sha256']=pin(value['units'][path])['sha256'];touched.append(row['name'])
        need(touched==['normalization_cast_high_r46_v1'],'exact one scoped source unit')
        changes={ROOT:value['runtime'],**value['units'],MANIFEST:enc(manifest)}
        profile=copy.deepcopy(parent['profile']);profile['name']=manifest['name'];profile['source_counts']=EXPECTED_COUNTS
        profile['expected_native_sha256']=None;profile['runtime_qualified']=False;profile['full_pytorch_rewrite_complete']=False
        profile['source_derivation']={'schema':'heptatorch.f32-rankn-sum-view-bridge-on-C8.source-derivation.v1','parent_profile':PARENT_PROFILE,'parent_runtime':PARENT_RUNTIME,'parent_source_derivation':parent['profile']['source_derivation'],'patch':PATCH,'assembler':ASSEMBLER,'assembly_relation':ASSEMBLY_RELATION,'generator':pin(Path(__file__).read_bytes()),'changed_original_functions':['sum32_rankn_backward_v2'],'added_private_functions':[x['name'] for x in patch['new_functions']],'changed_units':touched,'scope':patch['scope'],'all_old_ABI_preserved':True,'original14_limits_unchanged':True,'native_qualification_inherited':False,'view_backward_qualified':False}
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
        relation={'schema':'heptatorch.f32-rankn-sum-view-bridge-on-C8.complete113-profile-inverses.v1','assembly_relation':old_relation,'manifest_before':parent['data'][MANIFEST].decode(),'manifest_after':changes[MANIFEST].decode(),'profile_before':parent['data']['PROFILE.json'].decode(),'profile_after':changes['PROFILE.json'].decode(),'entry_before':entry.decode(),'entry_after':new_entry.decode(),'unchanged_complete_members':unchanged,'exact_changed_members':sorted(changes),'original14_limits_unchanged':True,'new_native_qualification':False,'view_backward_qualification':False}
        relation_pin=put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(relation))
        E.recheck(parent);N.recheck(candidate)
        for path,expected,raw,version in controls:
            after,afterversion=E.read(path,expected);need(after==raw and afterversion==version,'whole physical control unchanged')
        need(a.entry.read_bytes()==entry,'original entry unchanged')
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original actual CPU/wall')
        report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=EXPECTED_RUNTIME,profile=new_profile,ENTRY=pin(new_entry),source_counts=EXPECTED_COUNTS,changed_units={x:pin(y)for x,y in value['units'].items()},unchanged_files=109,complete_relation=relation_pin,original14_limits=profile['original14_limits'],parent_input_versions=parent['versions'],candidate_input_versions=candidate['versions'],all113_final_whole_reads=True,CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'output':str(a.output)}),flush=True)
if __name__=='__main__':main()
