#!/usr/bin/env python3
"""Freeze full-file successor inverses while preserving every original cold limit."""
from pathlib import Path
import ast,hashlib,json,stat
W=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-root-float-cumprod3844-v1/native-package')
REPAIR=Path('/run/heptatorch-optimizer-capacity3844-v1/repair-package-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def edit(original,edits):
 b=original;rows=[]
 for before,after,count in edits:
  before=before.encode();after=after.encode();assert b.count(before)==count,(before[:100],b.count(before),count);b=b.replace(before,after,count);rows.append(dict(before=before.decode(),after=after.decode(),occurrences=count))
 r=b
 for e in reversed(rows):
  a=e['after'].encode();o=e['before'].encode();assert r.count(a)==e['occurrences'],(a[:100],r.count(a));r=r.replace(a,o,e['occurrences'])
 assert r==original
 return b,dict(original=pin(original),current=pin(b),edits=rows,whole_file_inverse=True)
def main():
 measured=json.loads((W/'source-preflight-v1/repacked/report.json').read_bytes())
 assert measured['units']==31 and measured['functions']==3641 and measured['external_calls']<=32768
 calls=measured['external_calls'];headroom=32768-calls
 oldrepair=(REPAIR/'repair.py').read_bytes()
 repairs=[('exact 3844 partition','exact 3845 partition',1),
 ('SOURCE=dict(bytes=11467620,sha256="985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a")','SOURCE=dict(bytes=11472102,sha256="89236da63b844f92deb6a35dcab1394e567f94bde591206e3d1364ccd1fbc955")',1),
 ('final["functions"]==3640','final["functions"]==3641',1),('final["external_calls"]==30931',f'final["external_calls"]=={calls}',1),
 ('heptatorch.complete-whole-function-repair3844.v2','heptatorch.complete-whole-function-repair3845.v1',1),('functions=3640','functions=3641',1),('external_calls=30931',f'external_calls={calls}',1),('headroom=1837',f'headroom={headroom}',1)]
 repair,repair_inverse=edit(oldrepair,repairs)
 save(W/'repair-package-v1/repair.py',repair)
 rnames=['repair.py','refine_partition_v3.py','repack.py','original-repack-v1.py','repack-whole-inverse.json']
 save(W/'repair-package-v1/source-index.json',encode(dict(schema='heptatorch.storagegrowth3845.repair-source.v1',files={n:pin((W/'repair-package-v1'/n).read_bytes())for n in rnames})))
 oldbuild=(OLD/'build.py').read_bytes();oldcheck=(OLD/'check_repaired.py').read_bytes()
 newsource='dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6")'
 oldsource='dict(bytes=12608599,sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")'
 oldparent='dict(bytes=12592828,sha256="215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1")'
 source_check_block=''' delta_root=Path(__file__).resolve().parent.parent/"source-package"
 delta_index_raw=(delta_root/"source-index.json").read_bytes()
 assert pin(delta_index_raw)==dict(bytes=1463,sha256="db2ed8f46450873ea0c983a8cfc7f469bb570451ee9a430e6e654db1363beae9")
 delta_index=json.loads(delta_index_raw)["files"]
 assert len(delta_index)==10 and {p.relative_to(delta_root).as_posix()for p in delta_root.rglob("*")if p.is_file()}==set(delta_index)|{"source-index.json"}
 for name,want in list(delta_index.items())+[("source-index.json",pin(delta_index_raw))]:
  path=delta_root/name;before=path.lstat();raw=path.read_bytes();after=path.lstat()
  assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
  assert all(getattr(before,k)==getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))and pin(raw)==want
  admitted[str(path)]=want
'''
 build_edits=[(oldsource,newsource,1),('f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d','b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974',1),
 (oldparent,oldsource,1),(' out.mkdir(exist_ok=False,parents=True);phases=[]\n',source_check_block+' out.mkdir(exist_ok=False,parents=True);phases=[]\n',1),
 ('heptatorch.cumprod3844-retain800.paired-native.v1','heptatorch.storagegrowth3845-retain800.paired-native.v1',1)]
 build,build_inverse=edit(oldbuild,build_edits)
 before_block='''    need(all(actual[name] == parent[name] for name in canonical),
         'every selected800 complete current parent body unchanged by cumprod')
'''
 after_block='''    delta_root = Path(__file__).resolve().parent.parent / 'source-package'
    delta_index_raw = read(delta_root / 'source-index.json')
    need(pin(delta_index_raw) == dict(bytes=1463, sha256='db2ed8f46450873ea0c983a8cfc7f469bb570451ee9a430e6e654db1363beae9'),
         'complete frozen3845 source delta package')
    delta_index = json.loads(delta_index_raw)['files']
    need(len(delta_index) == 10 and {p.relative_to(delta_root).as_posix() for p in delta_root.rglob('*') if p.is_file()}
         == set(delta_index) | {'source-index.json'}, 'all eleven frozen delta source files')
    for name, want in delta_index.items():
        path = delta_root / name
        need(not path.is_symlink() and path.lstat().st_nlink == 1 and stat.S_IMODE(path.lstat().st_mode) == 0o644
             and pin(read(path)) == want, 'whole exact-mode source delta member')
    A = module('storagegrowth3845_complete_delta', delta_root / 'derive.py')
    recomposed, original_functions, successor_functions = A.derive(parent_raw)
    need(recomposed == full and A.TARGET == 'storage_capacity' and A.HELPER == 'storagegrowth3845_increment',
         'whole current source equals complete one-function parent successor')
    need(all(actual[name] == parent[name] for name in canonical if name != A.TARGET),
         'all799 other selected800 current parent bodies unchanged')
    need(A.TARGET in canonical and actual[A.TARGET] == successor_functions[A.TARGET]
         and parent[A.TARGET] == original_functions[A.TARGET], 'one selected800 body explicitly bound to full inverse')
'''
 check_edits=[('import sys\n','import sys\nimport stat\n',1),
 ('f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d','b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974',2),
 ("'full3844'","'full3845'",2),("'original3638'","'original3639'",2),("'retained3640'","'retained3641'",2),
 ('[3844, 3638, 3640]','[3845, 3639, 3641]',1),("proof['external_calls'] == 30931",f"proof['external_calls'] == {calls}",1),
 ("dict(bytes=12592828, sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')","dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')",1),
 ('complete fixed current3840 parent','complete fixed current3844 parent',1),(before_block,after_block,1),
 ('whole_current_parent_selected800_unchanged=True,','whole_current_parent_selected800_unchanged=False,\n                  selected800_changed_functions=[A.TARGET], selected800_changed_body_whole_inverse=True,\n                  complete3844_parent_inverse=True, unchanged_other_parent_functions=3843,',1)]
 check,check_inverse=edit(oldcheck,check_edits)
 old_ast=ast.parse(oldbuild.decode());new_ast=ast.parse(build.decode())
 old_run=next(n for n in ast.walk(old_ast)if isinstance(n,ast.FunctionDef)and n.name=='run');new_run=next(n for n in ast.walk(new_ast)if isinstance(n,ast.FunctionDef)and n.name=='run')
 assert ast.dump(old_run,include_attributes=False)==ast.dump(new_run,include_attributes=False)
 for name,current,old,inv in [('build.py',build,oldbuild,build_inverse),('check_repaired.py',check,oldcheck,check_inverse),('repair.py',repair,oldrepair,repair_inverse)]:
  save(W/'native-preparation-v1'/('basis-'+name),old);save(W/'native-preparation-v1'/(name+'-inverse.json'),encode(inv))
  ast.parse(current.decode())
  if name!='repair.py':save(W/'native-package-v1'/name,current)
 out=W/'runtime-package-v1';assert not out.exists()
 for target,original in [('source-package',W/'source-package'),('projection-package',W/'projection-package-v1'),('repair-package',W/'repair-package-v1'),('native-package',W/'native-package-v1')]:
  for p in original.rglob('*'):
   if p.is_file():save(out/target/p.relative_to(original),p.read_bytes())
 files={p.relative_to(out).as_posix():pin(p.read_bytes())for p in out.rglob('*')if p.is_file()};assert len(files)==33
 save(out/'runtime-source-index.json',encode(dict(schema='heptatorch.storagegrowth3845.runtime-source.v1',files=files)))
 report=dict(status='PASS_COMPLETE_NATIVE_REPAIR_AND_SOURCE_GATE_INVERSES',source=pin((W/'derived-v1/aggregate.hepta').read_bytes()),projection=pin((W/'source-preflight-v1/projection/aggregate.hepta').read_bytes()),functions=3845,projected_functions=3641,units=31,external_calls=calls,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,original_image_limit=16777216,all_original_build_run_AST_unchanged=True,selected800_changed_functions=['storage_capacity'],whole_selected800_changed_body_inverse=True,unchanged_selected800_functions=799,all_original_capacity_limits_unchanged=True,files=files,compiler_executed=False,native_executed=False)
 save(W/'native-preparation-v1/report.json',encode(report));print(json.dumps({k:v for k,v in report.items()if k!='files'},sort_keys=True))
if __name__=='__main__':main()
