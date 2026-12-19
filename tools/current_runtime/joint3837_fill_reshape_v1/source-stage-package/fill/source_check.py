#!/usr/bin/env python3
"""Whole-body source inverses and finite selector partitions; no HIA/native execution."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,re,sys
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def basis():
 p=HERE/'basis-focused-checker.py';b=p.read_bytes();need(pin(b)==dict(bytes=10035,sha256='ba6e56d8e651de6723eaac506063b453abeb69cc5826221d62ee7884028f5ab0'),'whole original focused parser')
 sp=importlib.util.spec_from_file_location('saved_fill_original_focused_source',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def package():
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no package links')
 files={p.name:p.read_bytes()for p in HERE.iterdir()if p.is_file()};lock=json.loads(files['source-lock.json'])
 need(set(files)=={r['path']for r in lock['files']}|{'source-lock.json'},'closed source package')
 for r in lock['files']:need(pin(files[r['path']])=={k:r[k]for k in('bytes','sha256')}and(HERE/r['path']).stat().st_mode&511==420,'complete file and0644 '+r['path'])
 return files
def inverse(before,after,d):
 need(pin(before)==d['before']and pin(after)==d['after'],'whole before/after identities');v=before.decode()
 for e in d['edits']:need(v.count(e['before'])==1,'unique forward edit');v=v.replace(e['before'],e['after'],1)
 need(v.encode()==after,'whole forward equality')
 for e in reversed(d['edits']):need(v.count(e['after'])==1,'unique inverse edit');v=v.replace(e['after'],e['before'],1)
 need(v.encode()==before,'whole reverse equality')
def execute(parsed,args,read,call):
 head,blocks,types=parsed;at=head[4];values={n:v for(n,t),v in zip(blocks[at]['params'],args)};trace=[]
 def jump(name,s):
  nonlocal at,values
  vals=[]if not s else[values[n]for n in s.split(',')];need(len(vals)==len(blocks[name]['params']),'VM edge ABI');at=name;values={n:v for(n,t),v in zip(blocks[name]['params'],vals)}
 for step in range(128):
  for line in blocks[at]['body']:
   m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?',line)
   if m:
    n,t,op,arguments,attrs=m.groups();a=[]if not arguments else[values[v]for v in arguments.split(',')];meta={}if not attrs else json.loads(attrs)
    if op=='const':v=meta['value']
    elif op=='call':
     fn=meta['function'];trace.append([fn,a]);v=read(a[1])if fn=='getw'else call(fn,a)
    elif op=='compare.eq':v=a[0]==a[1]
    elif op=='compare.ne':v=a[0]!=a[1]
    elif op=='compare.le':v=a[0]<=a[1]
    elif op=='compare.lt':v=a[0]<a[1]
    elif op=='bool.and':v=bool(a[0]and a[1])
    elif op=='bool.or':v=bool(a[0]or a[1])
    elif op=='bit.or':v=a[0]|a[1]
    elif op=='int.add.wrap':v=(a[0]+a[1])&((1<<64)-1)
    else:raise ValueError('undeclared selector instruction '+op)
    values[n]=v;continue
   m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
   if m:jump(m[2]if values[m[1]]else m[4],m[3]if values[m[1]]else m[5]);break
   m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line)
   if m:jump(m[1],m[2]);break
   m=re.fullmatch(r'ret\((\w+)\)',line)
   if m:return values[m[1]],trace
   raise ValueError('undeclared selector terminator')
 raise ValueError('selector128 block bound')
def admit_domain(B,old,new):
 before=B.parse(old);after=B.parse(new);count=changed=0
 domains=itertools.product((0,1),(0,1),(0,1),range(7),(0,1,4,5,32),(0,1,3),(0,1,2),(0,1),(0,1),(0,1))
 for live,descriptor,oldleaf,dtype,rank,kind,requires,gradfn,binding,metadata in domains:
  words={8192:rank,8192+24:gradfn,8192+32:requires,8192+40:kind,8192+576:dtype}
  def rd(a):need(a in words,'exact admit read');return words[a]
  def call(n,a):
   if n=='dptr':need(a==['state',17],'same original leaf');return 8192
   if n=='rankn_previous_valid':return live
   if n=='u1542_rankn_adview_or_original_descriptor_valid':return descriptor
   if n=='u1542_rankn_adview_admit':return oldleaf
   if n=='typed_autograd217_binding_valid':return binding
   if n=='f32savedfill3836_metadata':return metadata
   if n=='terror':return 0
   raise ValueError('unexpected admit call '+n)
  a=execute(before,['state',17],rd,call);b=execute(after,['state',17],rd,call);count+=1
  selected=live==descriptor==1 and (gradfn|requires)!=0 and oldleaf==0 and dtype==0 and rank<=4 and kind==gradfn==0 and requires==1 and binding==metadata==1
  ao=[x for x in a[1]if x[0]=='terror'];bo=[x for x in b[1]if x[0]=='terror']
  if selected:need(a[0]==0 and ao==[['terror',['state',7]]]and b[0]==1 and bo==[],'exact new valid leaf extension');changed+=1
  else:need(a[0]==b[0]and ao==bo,'all old accepted and other refusal results remain')
 return dict(cases=count,changed_cases=changed)
def metadata_domain(B,text):
 parsed=B.parse(text);count=0
 domains=itertools.product((0,1),(0,1),(0,1),(0,1,2,3,4),(0,1),(0,1),(0,3),(0,1),(0,4),(0,2))
 for scratch,retains,incoming,flags,view,root,kind,requires,dtype,snapshot in domains:
  words={8192+616:scratch,8192+208:2 if incoming else 0,8192+600:retains,8192+408:view,8192+640:11 if flags else 0,8192+648:5 if flags else 0,8192+656:snapshot,8192+664:flags,16384+40:kind,16384+32:requires,16384+576:dtype}
  def rd(a):need(a in words,'exact metadata read');return words[a]
  def call(n,a):
   if n=='dptr':need(a[0]=='state'and a[1]in(17,11),'same selected node or validated root');return 8192 if a[1]==17 else 16384
   if n=='stridedchain2414_incoming_valid':need(a==['state',17],'complete existing incoming census');return incoming
   if n=='to_view_base_node':need(a==['state',17],'complete existing root validator');return 11 if root else 0
   if n=='tversion':need(a==['state',17],'same shared Version counter');return 1
   raise ValueError('unexpected metadata call '+n)
  got,trace=execute(parsed,['state',17],rd,call)
  expected=scratch==0 and retains==0 and incoming==1 and ((flags==0 and view==0 and snapshot==0)or(flags==3 and view==1 and root==1 and kind==requires==dtype==0 and snapshot<=1))
  need(got==int(expected),'all normal/plain and tracked genuine-view metadata predicates');count+=1
 return dict(cases=count)
def check():
 files=package();B=basis();d=json.loads(files['inverse.json']);need(d['parent']==PARENT,'fixed complete3836 source')
 inverse(files['before-admit.hepta'],files['admit.hepta'],d['admit']);inverse(files['before-metadata.hepta'],files['f32savedfill3836_metadata.hepta'],d['metadata'])
 support=json.loads(files['complete-support.json']);pins=json.loads(files['support-pins.json']);need(pins['parent']==PARENT and set(pins['functions'])==set(support),'complete direct callee census')
 for n,v in support.items():need(pin(v.encode())==pins['functions'][n],'whole actual direct callee '+n)
 support['f32savedfill3836_metadata']=files['f32savedfill3836_metadata.hepta'].decode()
 for n in ('before-admit.hepta','admit.hepta','before-metadata.hepta','f32savedfill3836_metadata.hepta'):B.call_abis(files[n].decode(),support)
 old=files['before-admit.hepta'].decode();new=files['admit.hepta'].decode();meta=files['f32savedfill3836_metadata.hepta'].decode();a=admit_domain(B,old,new);m=metadata_domain(B,meta);controls=[]
 mutations=[('wrong_dtype',new,'compare.eq(fl_dtype,fl_zero)','compare.ne(fl_dtype,fl_zero)','admit'),('nonleaf',new,'compare.eq(fl_kind,fl_zero)','compare.ne(fl_kind,fl_zero)','admit'),('grad_fn',new,'compare.eq(fl_grad_fn,fl_zero)','compare.eq(fl_zero,fl_zero)','admit'),('drop_binding',new,'compare.eq(fb_binding,fb_one)','compare.eq(fb_one,fb_one)','admit'),('drop_incoming',meta,'compare.eq(incoming_edges,count_one)','compare.eq(count_one,count_one)','metadata'),('allow_tracked_base',meta,'compare.eq(rl_all,rl_zero)','compare.eq(rl_zero,rl_zero)','metadata'),('old_view_flags',meta,'{"value":3}','{"value":1}','metadata')]
 for label,body,before,after,kind in mutations:
  need(body.count(before)==1,'unique negative mutation');bad=body.replace(before,after,1)
  try:admit_domain(B,old,bad)if kind=='admit'else metadata_domain(B,bad)
  except ValueError:controls.append(label)
  else:raise ValueError('negative mutation accepted '+label)
 need(len(controls)==7,'all seven new admission controls');need(files==package(),'complete source inputs unchanged')
 return dict(schema='heptatorch.f32-saved-fill.focused-source.v1',status='PASS_COMPLETE_SOURCE_AND_SELECTOR_PARTITIONS_ONLY',parent=PARENT,admit=pin(files['admit.hepta']),helper=pin(files['f32savedfill3836_metadata.hepta']),whole_inverses=2,inverse_edits=[2,5],complete_direct_callees=len(pins['functions']),admit_partition=a,metadata_partition=m,negative_controls=controls,original_no_grad_write_version_and_Saved_bodies_changed=False,whole_source_gate_pending=True,paired_native_pending=True,original84_fixed_reference_qualification=False,native_executed=False,Torch_executed=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source invocation');p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check()
 with a.output.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
