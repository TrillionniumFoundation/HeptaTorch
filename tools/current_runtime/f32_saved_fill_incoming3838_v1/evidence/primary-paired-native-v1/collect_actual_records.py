#!/usr/bin/env python3
"""Preserve complete original paired-build records; no numeric qualification is granted."""
from pathlib import Path
import hashlib,json,stat

ROOT=Path(__file__).resolve().parent
BUILD=ROOT/'build'
OUT=ROOT/'publication-actual-v1'
PREFIX='tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/primary-paired-native-v1'
OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
 b=p.read_bytes();assert identity(p.lstat())==identity(s)and len(b)==s.st_size
 return b,dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=identity(s))

paired_raw,_=read(BUILD/'paired.json');paired=json.loads(paired_raw)
assert paired['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'
assert paired['source']==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
assert paired['native']==dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
assert paired['products_count']==66 and paired['all_inputs_unchanged']and paired['all_products_whole_bytes_and_modes_identical']
expected_limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
physical={};processes=0;limits=[]
for side in ('native-first','native-second'):
 raw,row=read(BUILD/side/'build.json');physical[str(BUILD/side/'build.json')]=row;r=json.loads(raw)
 assert r['status']=='PASS_NATIVE_BUILD_ONLY'and r['limits']==expected_limits and r['units_planned']==31
 assert r['all_inputs_unchanged']and not r['objects_reused']and not r['runtime_qualified']
 assert r['native_sha256']==paired['native']['sha256']and r['native_bytes']==paired['native']['bytes']
 assert len(r['processes'])==32
 for p in r['processes']:
  assert p['started']and p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0
  processes+=1
 limits.append(r['limits'])
 for wanted in paired['products']:
  raw,row=read(BUILD/side/wanted['path']);assert pin(raw)=={k:wanted[k]for k in('bytes','sha256')}and row['mode']==wanted['mode'];physical[str(BUILD/side/wanted['path'])]=row
for name,want in paired['inputs'].items():
 raw,row=read(Path(name));assert pin(raw)==want;physical[name]=row
assert processes==64
terminal=json.loads(read(ROOT/'control/terminal.json')[0])
assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200
assert not any(terminal.get(k)for k in('forced_cleanup','timed_out','execution_error','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
rows=[]
def add(p,relative):
 b,_=read(p);t=b.decode();assert t.encode()==b;rows.append(dict(path=PREFIX+'/'+relative,content=t,**pin(b),mode='100644'))
for p in sorted((ROOT/'control').iterdir()):
 if p.is_file():add(p,'control/'+p.name)
for name in ('paired.json','phases-through-project.json','phases-through-partition.json','phases-through-native-first.json','phases-through-native-second.json','partition/manifest.json','partition/partition.json','reachable/report.json','reachable/inverse.json','reachable/original-project/report.json','reachable/original-project.stdout','reachable/original-project.stderr','native-first/build.json','native-second/build.json'):
 add(BUILD/name,'build/'+name)
for phase in ('project','partition','native-first','native-second'):
 for p in sorted((BUILD/(phase+'-control')).iterdir()):
  if p.is_file():add(p,'build/'+phase+'-control/'+p.name)
summary=dict(status='PASS_COMPLETE_PAIRED_NATIVE_ORIGINAL_RECORDS_RECHECKED',source=paired['source'],native=paired['native'],projected=paired['projected_source'],products_per_side=66,compiler_linker_processes=64,unchanged_original_limits=expected_limits,outer_terminal=pin(read(ROOT/'control/terminal.json')[0]),paired=pin(paired_raw),all_whole_product_bytes_modes_checked=True,physical_input_and_product_records=physical,raw_native_products_included=False,original_complete_reproducer_required=True,complete_portable_admission_pending=True,numeric_qualification_granted=False,original84_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
b=dump(summary);(OUT/'report.json').write_bytes(b);(OUT/'report.json').chmod(0o644);add(OUT/'report.json','report.json');add(Path(__file__),'collect_actual_records.py')
for name,row in physical.items():assert read(Path(name))[1]==row
assert len({r['path']for r in rows})==len(rows)
(OUT/'payload.json').write_bytes(dump(rows));(OUT/'payload.json').chmod(0o644)
print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes']for r in rows),payload=pin((OUT/'payload.json').read_bytes()),status=summary['status'],native=paired['native']),sort_keys=True))
