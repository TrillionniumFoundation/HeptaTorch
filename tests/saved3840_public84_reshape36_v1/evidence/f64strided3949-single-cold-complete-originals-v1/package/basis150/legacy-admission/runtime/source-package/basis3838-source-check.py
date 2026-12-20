#!/usr/bin/env python3
"""Whole HIA inverses and executable source-model counter censuses; no native/Torch."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,re,stat,sys
HERE=Path(__file__).resolve().parent
OLD='stridedchain2414_incoming_valid'
NEW='f32savedfill3838_incoming_valid'
META='f32savedfill3836_metadata'
MASK=(1<<64)-1
CAP=(1<<32)-1
PARSED={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parser():
 p=HERE/'basis-focused-checker.py';need(pin(p.read_bytes())==dict(bytes=10035,sha256='ba6e56d8e651de6723eaac506063b453abeb69cc5826221d62ee7884028f5ab0'),'whole original focused parser')
 s=importlib.util.spec_from_file_location('incoming3838_original_parser',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def package():
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks');files={p.name:p.read_bytes()for p in HERE.iterdir()if p.is_file()};lock=json.loads(files['source-lock.json'])
 need(set(files)=={r['path']for r in lock['files']}|{'source-lock.json'},'whole closed source package')
 for r in lock['files']:
  p=HERE/r['path'];s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(files[r['path']])=={k:r[k]for k in('bytes','sha256')},'exact input bytes/mode '+r['path'])
 return files
def inverse(before,after,d):
 need(pin(before)==d['before']and pin(after)==d['after'],'whole inverse identities');v=before.decode()
 for e in d['edits']:need(v.count(e['before'])==1,'unique whole forward edit');v=v.replace(e['before'],e['after'],1)
 need(v.encode()==after,'entire forward body')
 for e in reversed(d['edits']):need(v.count(e['after'])==1,'unique whole reverse edit');v=v.replace(e['after'],e['before'],1)
 need(v.encode()==before,'entire reverse body')
class VM:
 """Typed HIA over an owned Python dictionary, never host or process memory."""
 def __init__(self,B,bodies,words,node_count,root_valid=True,version=1,creation=None):
  self.B=B;self.bodies=bodies;self.parsed={};self.words=dict(words);self.node_count=node_count;self.root_valid=root_valid;self.version=version;self.creation=creation;self.trace=[];self.writes=[];self.errors=[];self.steps=0
 def pointer(self,n):
  need(isinstance(n,int)and 1<=n<self.node_count,'model descriptor within declared table');return 100000+n*1024
 def call(self,name,args,depth):
  self.trace.append([name,list(args)])
  if name=='dptr':need(args[0]=='state','same model state');return self.pointer(args[1])
  if name=='getw':need(args[0]=='state'and args[1]in self.words,'initialized modeled word');return self.words[args[1]]
  if name=='putw':
   need(args[0]=='state'and args[1]in self.words,'initialized modeled write');self.words[args[1]]=args[2];self.writes.append([args[1],args[2]]);return 1
  if name=='terror':self.errors.append(args[1]);return 0
  if name=='to_view_base_node':need(args==['state',1],'same leaf complete root-validator boundary');return 2 if self.root_valid else 0
  if name=='tversion':need(args==['state',1],'same leaf Version boundary');return self.version
  if name=='record_body'and self.creation is not None:
   need(args==self.creation,'exact actual creation call ABI');return args[1]
  need(name in self.bodies,'unmodeled callee '+name);return self.run(name,args,depth+1)
 def run(self,name,args,depth=0):
  need(depth<=128,'source-model call-depth128');key=(name,self.bodies[name]);parsed=PARSED.get(key)
  if parsed is None:parsed=self.B.parse(self.bodies[name]);PARSED[key]=parsed
  head,blocks,types=parsed;at=head[4];need(len(args)==len(blocks[at]['params']),'whole entry ABI');values={n:v for(n,t),v in zip(blocks[at]['params'],args)}
  def jump(label,raw):
   nonlocal at,values
   a=[]if not raw else[values[n]for n in raw.split(',')];need(len(a)==len(blocks[label]['params']),'complete edge ABI');at=label;values={n:v for(n,t),v in zip(blocks[label]['params'],a)}
  for block_step in range(4096):
   for line in blocks[at]['body']:
    self.steps+=1;m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?',line)
    if m:
     n,t,op,raw,attrs=m.groups();a=[]if not raw else[values[v]for v in raw.split(',')];meta={}if not attrs else json.loads(attrs)
     if op=='const':v=meta['value']
     elif op=='call':v=self.call(meta['function'],a,depth)
     elif op=='compare.eq':v=a[0]==a[1]
     elif op=='compare.ne':v=a[0]!=a[1]
     elif op=='compare.le':v=a[0]<=a[1]
     elif op=='compare.lt':v=a[0]<a[1]
     elif op=='compare.ge':v=a[0]>=a[1]
     elif op=='compare.gt':v=a[0]>a[1]
     elif op=='bool.and':v=bool(a[0]and a[1])
     elif op=='bool.or':v=bool(a[0]or a[1])
     elif op=='bit.and':v=a[0]&a[1]
     elif op=='bit.or':v=a[0]|a[1]
     elif op=='select':v=a[1]if a[0]else a[2]
     elif op=='int.add.wrap':v=(a[0]+a[1])&MASK
     elif op=='int.sub.wrap':v=(a[0]-a[1])&MASK
     elif op=='int.mul.wrap':v=(a[0]*a[1])&MASK
     elif op=='int.shr.checked':need(0<=a[1]<64,'modeled valid shift');v=a[0]>>a[1]
     else:raise ValueError('unmodeled instruction '+op)
     values[n]=v;continue
    m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
    if m:jump(m[2]if values[m[1]]else m[4],m[3]if values[m[1]]else m[5]);break
    m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line)
    if m:jump(m[1],m[2]);break
    m=re.fullmatch(r'ret\((\w+)\)',line)
    if m:return values[m[1]]
    raise ValueError('unmodeled terminator')
  raise ValueError('whole source-model4096 block bound')
def graphs():
 # Tuple: kind, live, requires, ordered slots. Equal parent slots stay distinct.
 return [
  ('zero',[]),('one-left',[(3,1,1,[1,0])]),('one-right',[(3,1,1,[2,1])]),
  ('same-parent-two',[(3,1,1,[1,1])]),('two-children',[(3,1,1,[1,2]),(1,1,1,[2,1])]),
  ('other-only',[(3,1,1,[2,2])]),('dead-child',[(3,0,1,[1,1])]),
  ('untracked-child',[(3,1,0,[1,1])]),('nonunit-live',[(3,2,1,[1,1])]),
  ('nonunit-requires',[(3,1,2,[1,1])]),('kind-zero',[(0,1,1,[1,1])]),
  ('variable37',[(37,1,1,[1,2,1,1])]),('variable38',[(38,1,1,[2,1,1])]),
  ('variable-empty',[(37,1,1,[])]),('mixed',[(3,1,1,[1,1]),(37,1,1,[1,2,1]),(3,0,1,[1,1])])]
def model(edges,history,incoming,*,scratch=0,children=0,view=False,snapshot=0):
 end=3+len(edges);words={8:end,0:0}
 for node in range(1,end):
  d=100000+node*1024
  for field in(32,40,48,56,72,80,88,184,208,304,408,576,600,616,640,648,656,664):words[d+field]=0
  words[d+304]=1
 leaf=101024;words[leaf+32]=1;words[leaf+88]=history;words[leaf+208]=incoming;words[leaf+616]=scratch;words[leaf+600]=children
 if view:words.update({leaf+408:1,leaf+640:2,leaf+648:1,leaf+656:snapshot,leaf+664:3})
 for node,(kind,live,requires,parents)in enumerate(edges,3):
  d=100000+node*1024;words[d+40]=kind;words[d+304]=live;words[d+32]=requires
  if kind in(37,38):
   base=10000000+node*256;words[d+184]=base;words[base]=len(parents)
   for k,parent in enumerate(parents):words[base+8+16*k]=parent;words[base+16+16*k]=0
  else:
   need(len(parents)==2,'ordinary two ordered slots');words[d+48],words[d+56]=parents
 count=sum(sum(parent==1 for parent in parents)for kind,live,requires,parents in edges if live==requires==1 and kind!=0)
 return words,end,count
def check_census(B,bodies,*,small=False):
 rows=[];total=0;highest=0
 for name,edges in graphs():
  _,_,count=model(edges,0,0);values=sorted(set([0,1,2,3,4,count,count+1,CAP,CAP+1,MASK]))
  if small:values=sorted(set([0,1,2,count,count+1]))
  for history,incoming in itertools.product(values,repeat=2):
   words,end,want=model(edges,history,incoming);vm=VM(B,bodies,words,end);got=vm.run(NEW,['state',1]);expected=int(history==incoming==want and incoming<=CAP)
   need(got==expected,'exact ordered incoming census '+name+' '+str((history,incoming,want)))
   need(not vm.errors and not vm.writes,'counter validator is read-only and no terror');total+=1;highest=max(highest,vm.steps)
  words,end,want=model(edges,count,count);vm=VM(B,bodies,words,end);new=vm.run(NEW,['state',1]);old=vm.run(OLD,['state',1])
  need(new==1 and old==int(count==0),'original zero88 refusal reproduced without changing old body')
  rows.append(dict(graph=name,ordered_target_edges=count,old_result=old,new_result=new))
 return dict(cases=total,maximum_instructions=highest,ordered_graph_partitions=rows)
def metadata_cases(B,bodies):
 total=0
 for name,edges in graphs():
  _,_,count=model(edges,0,0);counters=sorted(set([0,count,count+1]))
  for history,incoming,scratch,children,view,snapshot in itertools.product(counters,counters,(0,1),(0,1),(False,True),(0,1,2)):
   words,end,want=model(edges,history,incoming,scratch=scratch,children=children,view=view,snapshot=snapshot)
   vm=VM(B,bodies,words,end);got=vm.run(META,['state',1])
   expected=int(history==incoming==want and scratch==children==0 and(not view or snapshot<=1))
   need(got==expected,'complete metadata plus actual census '+name+' '+str((history,incoming,scratch,children,view,snapshot)))
   need(not vm.errors and not vm.writes,'complete metadata remains read-only with no terror');total+=1
 return dict(cases=total,old_root_validator_and_version_boundaries_preserved=True)
def creation_cases(B,bodies):
 rows=[]
 for parents,view in itertools.product(([1,1],[1,2],[2,1],[2,2]),(False,True)):
  words,end,_=model([(3,1,1,parents)],0,0,view=view);creation=['state',3,3,*parents];vm=VM(B,bodies,words,end,creation=creation)
  # These are the two unchanged record_body b13/b17 calls, in source order.
  for parent in parents:need(vm.run('node_retain',['state',parent])==1,'whole current node_retain count write')
  need(vm.run('history_original_record',creation)==3,'whole history_original_record count write');d=101024;expected=parents.count(1)
  need(vm.words[d+88]==vm.words[d+208]==expected,'both original counters preserve same-parent multiplicity')
  need(not vm.errors and vm.run(NEW,['state',1])==1,'actual full incoming traversal accepts exact created counts')
  rows.append(dict(parents=parents,view=view,history88=vm.words[d+88],incoming208=vm.words[d+208],writes=vm.writes,record_body_boundary='precreated child; full allocation/Saved code is retained as source, not executed by this model'))
 return rows
def check():
 files=package();B=parser();d=json.loads(files['inverse.json'])
 inverse(files['before-incoming.hepta'],files['incoming.hepta'],d['incoming']);inverse(files['before-metadata.hepta'],files['metadata.hepta'],d['metadata'])
 support=json.loads(files['complete-support.json']);pins=json.loads(files['support-pins.json']);need(set(pins)==set(support),'whole support census')
 for n,v in support.items():need(pin(v.encode())==pins[n],'whole actual support '+n)
 need(support[OLD].encode()==files['before-incoming.hepta'],'exact old incoming validator remains whole')
 bodies=dict(support);bodies[NEW]=files['incoming.hepta'].decode();bodies[META]=files['metadata.hepta'].decode()
 for n in(NEW,META):B.call_abis(bodies[n],bodies)
 need(bodies[NEW].count('v9:bool = compare.eq(v7,v4)')==1 and not re.search(r'"function":"(?:putw|terror)"',bodies[NEW]),'single relational correction and no writes/errors')
 c=check_census(B,bodies);m=metadata_cases(B,bodies);creation=creation_cases(B,bodies);controls=[]
 changes=[('old-zero88',NEW,'compare.eq(v7,v4)','compare.eq(v7,v8)'),('unequal88',NEW,'compare.eq(v7,v4)','compare.le(v7,v4)'),('skip-second-slot',NEW,'v40:u64 = const() {"value":1}','v40:u64 = const() {"value":2}'),('skip-final-census',NEW,'compare.eq(done_internal,done_total)','compare.eq(done_internal,done_internal)'),('ignore-live',NEW,'bool.and(v23,v28)','bool.and(v28,v28)'),('ignore-requires',NEW,'bool.and(v23,v28)','bool.and(v23,v23)'),('forbid-zero',NEW,'compare.eq(v7,v4)','compare.ne(v7,v8)'),('ignore-child-retains',META,'compare.eq(retained,count_zero)','compare.eq(count_zero,count_zero)'),('ignore-scratch',META,'compare.eq(scratch,zero)','compare.eq(zero,zero)')]
 for label,n,before,after in changes:
  need(bodies[n].count(before)==1,'unique complete-body negative mutation '+label);bad=dict(bodies);bad[n]=bad[n].replace(before,after,1)
  try:check_census(B,bad,small=True)if n==NEW else metadata_cases(B,bad)
  except ValueError:controls.append(label)
  else:raise ValueError('semantic source control accepted '+label)
 need(len(controls)==9 and package()==files,'all controls and complete input reread')
 return dict(schema='heptatorch.f32_saved_fill.incoming_counter.focused_source.v1',status='PASS_WHOLE_INVERSES_AND_FULL_COUNTER_SOURCE_MODEL',parent=d['parent'],incoming=pin(files['incoming.hepta']),metadata=pin(files['metadata.hepta']),whole_inverses=2,inverse_edits=[2,1],additional_call_sites=9,old_incoming_body_unchanged=True,census=c,metadata_domain=m,creation_counter_writer_models=creation,negative_controls=controls,source_models_do_not_execute_native_or_allocate_Saved=True,whole_source_gate_pending=True,paired_native_pending=True,fixed84_numeric_qualification=False,Torch_executed=False,native_executed=False,inputs={n:pin(b)for n,b in files.items()})
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source Python');p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check()
 with a.output.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
 a.output.chmod(0o644);print(json.dumps({k:r[k]for k in('status','incoming','metadata','whole_inverses','additional_call_sites','negative_controls')},sort_keys=True))
if __name__=='__main__':main()
