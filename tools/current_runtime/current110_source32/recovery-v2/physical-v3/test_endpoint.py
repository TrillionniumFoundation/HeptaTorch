#!/usr/bin/env python3
"""Real canonical110 endpoint controls; no full physical gate or model execution."""
import copy,hashlib,json,os,time,types,ast
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=Path('/workspace/heptatorch-r56-baseline/runtime/current110')
ORIGIN=HERE.parent/'physical/inputs/ORIGIN_SOURCE_INDEX.json'
OUTPUT=HERE/'endpoint-controls'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==b
 else:
  with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==b
 return dict(path=str(path),**pin(b))
def identity(path):
 s=path.lstat();assert path.is_file()and not path.is_symlink()and s.st_nlink==1
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def rawread(path,expected,reads):
 before=identity(path);b=path.read_bytes();after=identity(path)
 assert before==after and pin(b)==expected
 reads.append(dict(path=str(path),**expected,before=before,after=after));return b
def module(raw):
 ast.parse(raw);m=types.ModuleType('_whole_current110_physical_gate');m.__file__=str(HERE/'CURRENT110_PHYSICAL_GATE.py');exec(compile(raw,m.__file__,'exec'),m.__dict__);return m
def rebound(C,source=None,mapping=None):
 q=C['ci_source_endpoint']
 for name,key,obj in [('source_index','source_index_raw',source),('member_path_map','member_path_map_raw',mapping)]:
  if obj is not None:q[key]=enc(obj);q['endpoint'][name].update(pin(q[key]))
 B=C['current_physical_binding']
 for key in('source_index_raw','origin_index_raw','member_path_map_raw','actual_local_members'):B[key]=q[key]
 B['current_endpoint']=q['endpoint']
def main():
 started=time.monotonic();cpu=time.process_time();reads=[]
 source=(HERE/'CURRENT110_PHYSICAL_GATE.py').read_bytes();assert pin(source)==dict(bytes=169874,sha256='e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a');M=module(source)
 profile_raw=rawread(PACKAGE/'PROFILE.json',M.CI_PROFILE_PIN,reads);profile=json.loads(profile_raw)
 origin_raw=rawread(ORIGIN,M.CI_ORIGIN_PIN,reads);origin=json.loads(origin_raw)
 groups={g:{}for g,c in M.GROUPS};local={g:{}for g,c in M.GROUPS};dirs={'source82':'source82','client14':'client14','canonical_client14':'canonical-client14'}
 members=[]
 for group,count in M.GROUPS:
  assert len(origin[group])==count
  for name,row in origin[group].items():
   relative=dirs[group]+'/'+name;b=rawread(PACKAGE/relative,profile['files'][relative],reads)
   assert pin(b)=={k:row[k]for k in('bytes','sha256')}
   groups[group][name]=b;local[group][name]=dict(path=str(PACKAGE/relative),**pin(b))
   members.append(dict(group=group,name=name,before=row,after=local[group][name],whole_bytes_equal=True))
 source_index=copy.deepcopy(origin)
 for g,c in M.GROUPS:source_index[g]=local[g]
 mapping=dict(schema='heptatorch.current110.ci-source110-logical-path-map.v1',original_source_index=M.CI_ORIGIN_PIN,canonical_profile=M.CI_PROFILE_PIN,members=members,full_SOURCE_admission=None)
 ep=dict(source_index=put(OUTPUT/'inputs/SOURCE_INDEX.json',enc(source_index)),original_index=dict(path=str(ORIGIN),**pin(origin_raw)),member_path_map=put(OUTPUT/'inputs/MEMBER_PATH_MAP.json',enc(mapping)))
 q=dict(profile_raw=profile_raw,source_index_raw=enc(source_index),origin_index_raw=origin_raw,member_path_map_raw=enc(mapping),endpoint=ep,actual_local_members=local)
 B={key:None for key in M.R54_BINDING_KEYS};B.update(schema='r54.c8fd.current-physical-binding.v1',counts=dict(M.CI_CURRENT_COUNTS,unit_count=64))
 C=dict(after=groups,ci_source_endpoint=q,current_physical_binding=B);rebound(C)
 positive=M.ci_canonical_source_endpoint(C);assert len(positive['members'])==110 and positive['all110_original_and_current_members_read']and positive['historical_qualification_transferred']is False
 cases=[]
 def reject(label,change):
  candidate=copy.deepcopy(C);change(candidate)
  try:M.ci_canonical_source_endpoint(candidate)
  except(AssertionError,ValueError,KeyError)as error:cases.append(dict(label=label,rejected=True,error_type=type(error).__name__,error=str(error)));return
  raise AssertionError('required complete endpoint refusal '+label)
 reject('whole profile changed',lambda c:c['ci_source_endpoint'].__setitem__('profile_raw',profile_raw+b'\n'))
 reject('whole original index changed',lambda c:c['ci_source_endpoint'].__setitem__('origin_index_raw',origin_raw+b'\n'))
 reject('missing endpoint role',lambda c:c['ci_source_endpoint'].pop('profile_raw'))
 reject('unknown endpoint role',lambda c:c['ci_source_endpoint'].__setitem__('unknown',True))
 reject('unknown original binding role',lambda c:c['current_physical_binding'].__setitem__('unknown',True))
 reject('wrong full current counters',lambda c:c['current_physical_binding']['counts'].__setitem__('instructions',210403))
 reject('wrong source endpoint whole hash',lambda c:c['ci_source_endpoint']['endpoint']['source_index'].__setitem__('sha256','0'*64))
 def map_change(c,change):
  m=json.loads(c['ci_source_endpoint']['member_path_map_raw']);change(m);rebound(c,mapping=m)
 reject('duplicate mapping member',lambda c:map_change(c,lambda m:m['members'].__setitem__(1,copy.deepcopy(m['members'][0]))))
 reject('missing mapping member',lambda c:map_change(c,lambda m:m['members'].pop()))
 reject('false source equality assertion',lambda c:map_change(c,lambda m:m['members'][0].__setitem__('whole_bytes_equal',False)))
 reject('borrowed qualification',lambda c:map_change(c,lambda m:m.__setitem__('full_SOURCE_admission','PASS')))
 reject('unknown mapping role',lambda c:map_change(c,lambda m:m.__setitem__('unknown',True)))
 reject('original locator changed',lambda c:map_change(c,lambda m:m['members'][0]['before'].__setitem__('path','/different/original')))
 reject('current mapping locator changed',lambda c:map_change(c,lambda m:m['members'][0]['after'].__setitem__('path','/different/current')))
 def source_change(c,change):
  x=json.loads(c['ci_source_endpoint']['source_index_raw']);change(x);rebound(c,source=x)
 reject('undeclared original index field change',lambda c:source_change(c,lambda x:x.__setitem__('extra',True)))
 reject('source index count change',lambda c:source_change(c,lambda x:x.__setitem__('functions',4469)))
 reject('whole current runtime changed',lambda c:c['after']['source82'].__setitem__(M.RP,c['after']['source82'][M.RP]+b'\n'))
 for group in('source82','client14','canonical_client14'):
  name=next(iter(C['after'][group]))
  reject('missing complete member '+group,lambda c,group=group,name=name:c['after'][group].pop(name))
 def move_local(c,kind):
  q=c['ci_source_endpoint'];s=json.loads(q['source_index_raw']);m=json.loads(q['member_path_map_raw']);r=m['members'][0];g,n=r['group'],r['name']
  path='relative/member'if kind=='relative'else m['members'][1]['after']['path']
  new=dict(q['actual_local_members'][g][n],path=path);q['actual_local_members'][g][n]=new;s[g][n]=new;r['after']=new;rebound(c,source=s,mapping=m)
 reject('relative physical source path',lambda c:move_local(c,'relative'))
 reject('duplicate actual physical source path',lambda c:move_local(c,'duplicate'))
 reject('duplicate endpoint physical file path',lambda c:c['ci_source_endpoint']['endpoint']['member_path_map'].__setitem__('path',c['ci_source_endpoint']['endpoint']['source_index']['path']))
 assert len(cases)==23
 after=[]
 for row in reads:rawread(Path(row['path']),{k:row[k]for k in('bytes','sha256')},after)
 assert [r['before']for r in reads]==[r['before']for r in after]
 report=dict(schema='heptatorch.current110.canonical-source110-endpoint-controls.v1',status='PASS_REAL110_SOURCE_INPUTS_AND23_REFUSALS_ONLY',controller=pin(source),canonical_inputs=reads,after=after,positive=positive,refusals=cases,cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-started,complete_original64_gate_executed=False,semantic_models_executed=False,native_executed=False,full_SOURCE_admission=None)
 print(json.dumps(put(OUTPUT/'REPORT.json',enc(report)),sort_keys=True))
if __name__=='__main__':main()
