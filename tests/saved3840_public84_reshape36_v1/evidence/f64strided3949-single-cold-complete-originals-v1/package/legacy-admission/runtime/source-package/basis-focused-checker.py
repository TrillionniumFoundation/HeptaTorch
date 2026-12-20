#!/usr/bin/env python3
"""Focused source and exact public selector controls, without executing HIA/native/Torch."""
from pathlib import Path
import argparse,hashlib,itertools,json,re,sys
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def params(s):
 return []if not s else [tuple(x.split(':'))for x in s.split(',')]
def parse(text):
 lines=text.splitlines();head=re.fullmatch(r'fn (\w+)\((.*)\) -> \((.*)\) effects\([^)]*\) entry\((\w+)\)',lines[0]);need(head is not None,'complete HIA function header')
 blocks={};types={};block=None
 for line in lines[1:]:
  m=re.fullmatch(r'block (\w+)\((.*)\)',line)
  if m:
   need(m[1]not in blocks,'unique block');ps=params(m[2]);need(len(ps)<=16,'original16 block parameter limit');block={'params':ps,'body':[]};blocks[m[1]]=block
   for n,t in ps:need(n not in types,'global SSA block parameter '+n);types[n]=t
  elif line=='end':pass
  elif line.startswith('  '):
   need(block is not None,'instruction in block');m=re.match(r'  (\w+):(\w+) = ',line)
   if m:need(m[1]not in types,'global SSA instruction '+m[1]);types[m[1]]=m[2]
   block['body'].append(line.strip())
  else:raise ValueError('unknown HIA line')
 need(params(head[2])==blocks[head[4]]['params'],'entry complete parameter ABI')
 for b in blocks.values():
  for line in b['body']:
   targets=[]
   if line.startswith('branch '):
    m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line);need(m is not None and types[m[1]]=='bool','complete branch');targets=[(m[2],m[3]),(m[4],m[5])]
   elif line.startswith('jump '):
    m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line);need(m is not None,'complete jump');targets=[(m[1],m[2])]
   for name,args in targets:
    actual=[]if not args else args.split(',');need(name in blocks and len(actual)==len(blocks[name]['params']),'branch arity')
    need([types[n]for n in actual]==[t for n,t in blocks[name]['params']],'branch type ABI')
 return head,blocks,types
def call_abis(text,support):
 _,_,types=parse(text);rows=[]
 for m in re.finditer(r'  (\w+):(\w+) = call\(([^)]*)\) \{"function":"(\w+)"\}',text):
  need(m[4]in support,'complete direct callee source');h=re.match(r'fn \w+\(([^)]*)\) -> \(([^)]*)\)',support[m[4]].splitlines()[0]);need(h is not None,'complete callee declaration')
  actual=[]if not m[3]else m[3].split(',');need([types[n]for n in actual]==[t for n,t in params(h[1])]and m[2]==h[2],'complete typed call ABI '+m[4]);rows.append(m[4])
 return rows
def execute_selector(text,opcode,dtype,requires,valid,action):
 head,blocks,types=parse(text);values={n:v for(n,_),v in zip(blocks[head[4]]['params'],('input','output','state',64,512,4096))};at=head[4];trace=[];steps=0
 def call(name,args):
  trace.append([name,list(args)])
  if name=='getr':
   need(args[0]=='input','source read buffer');return {64:opcode,72:91,104:action}[args[1]]
  if name=='scalar_peek_public':need(args==['state',91],'complete public handle argument');return 17 if valid else 0
  if name=='tensor_dtype':need(args==['state',17],'complete resolved node');return dtype
  if name=='dptr':need(args==['state',17],'resolved descriptor node');return 8192
  if name=='getw':
   need(args[0]=='state','state buffer');return {8:123,8224:requires,8232:99}.get(args[1],-99)
  if name=='terror':return 0
  if name=='shape_command_finish':return 1007
  if name=='f64_previous_to_command':return 999
  raise ValueError('unexpected selector callee '+name)
 def transition(name,args):
  nonlocal at,values
  actual=[]if not args else [values[n]for n in args.split(',')];values={n:v for(n,_),v in zip(blocks[name]['params'],actual)};at=name
 while True:
  steps+=1;need(steps<=64,'focused original selector step bound')
  for line in blocks[at]['body']:
   m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?',line)
   if m:
    name,typ,op,args,attrs=m.groups();a=[]if not args else [values[n]for n in args.split(',')];meta={}if not attrs else json.loads(attrs)
    if op=='const':v=meta['value']
    elif op=='call':v=call(meta['function'],a)
    elif op=='compare.eq':v=a[0]==a[1]
    elif op=='compare.ne':v=a[0]!=a[1]
    elif op=='bool.or':v=bool(a[0]or a[1])
    elif op=='bool.and':v=bool(a[0]and a[1])
    elif op=='int.add.wrap':v=(a[0]+a[1])&((1<<64)-1)
    else:raise ValueError('unknown focused operation '+op)
    values[name]=v;continue
   m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
   if m:transition(m[2]if values[m[1]]else m[4],m[3]if values[m[1]]else m[5]);break
   m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line)
   if m:transition(m[1],m[2]);break
   m=re.fullmatch(r'ret\((\w+)\)',line)
   if m:return {'result':values[m[1]],'observable_calls':[x for x in trace if x[0]in('terror','shape_command_finish','f64_previous_to_command')],'trace':trace,'steps':steps}
   raise ValueError('unknown selector terminator')
def check_domain(old,new):
 # Equivalence classes cover every constant compared by the whole original selector plus unrelated current public opcodes.
 ops=[0,1,2,13,17,18,90,96,108,109,110,111,112,113,114,115,116,117,118,119,138,147,159,193,201,204,60120,61100,61101,65535]
 count=changed=0;max_steps=0
 for opcode,dtype,requires,valid,action in itertools.product(ops,range(7),range(3),(False,True),range(3)):
  a=execute_selector(old,opcode,dtype,requires,valid,action);b=execute_selector(new,opcode,dtype,requires,valid,action);count+=1;max_steps=max(max_steps,a['steps'],b['steps'])
  selected=opcode==113 and dtype==4 and requires==0 and valid
  if selected:
   need(a['result']==1007 and a['observable_calls'][0]==['terror',['state',7]],'original F64 reshape refusal retained as basis')
   need(b['result']==999 and b['observable_calls']==[['f64_previous_to_command',['input','output','state',64,512,4096]]],'only new untracked F64 reshape delegates complete old shape parser')
   changed+=1
  else:need(a['result']==b['result']and a['observable_calls']==b['observable_calls'],'all original unrelated and tracked refusal behavior')
 return dict(selector_cases=count,changed_cases=changed,maximum_steps=max_steps)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated focused source gate')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--actual-capture',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 sources={p.name:p.read_bytes()for p in a.package.iterdir()if p.is_file()};lock=json.loads(sources['source-lock.json'])
 need(not any(p.is_symlink()for p in a.package.rglob('*'))and set(sources)=={x['path']for x in lock['files']}|{'source-lock.json'},'closed source package without symlinks')
 for row in lock['files']:need(pin(sources[row['path']])=={k:row[k]for k in('bytes','sha256')}and(a.package/row['path']).stat().st_mode&511==420,'complete source pin/mode '+row['path'])
 old=sources['before-to_command.hepta'];new=sources['to_command.hepta'];d=json.loads(sources['inverse.json'])
 need(pin(old)==d['before']and pin(new)==d['after']and len(d['edits'])==1,'exact complete one-body inverse')
 text=old.decode()
 for e in d['edits']:need(text.count(e['before'])==1,'unique complete forward edit');text=text.replace(e['before'],e['after'],1)
 need(text.encode()==new,'whole original forward')
 for e in reversed(d['edits']):need(text.count(e['after'])==1,'unique complete inverse edit');text=text.replace(e['after'],e['before'],1)
 need(text.encode()==old,'whole original reverse')
 raw=a.actual_capture.read_bytes();need(pin(raw)==dict(bytes=2447960,sha256='7858813355c802f6c06164c532468bb0c72de9f79ed98d27552a32ce794255a1'),'complete actual3836 body census')
 capture=json.loads(raw);need(capture['source']==d['parent'],'exact source parent');index={x['name']:x for x in capture['all_function_index']};support=json.loads(sources['complete-support.json'])
 for name,body in support.items():need(pin(body.encode())=={k:index[name][k]for k in('bytes','sha256')},'complete actual source body '+name)
 old_calls=call_abis(old.decode(),support);new_calls=call_abis(new.decode(),support);need(len(new_calls)==len(old_calls)+2,'only two additional ordinary metadata reads')
 result=check_domain(old.decode(),new.decode())
 controls=[]
 mutations=[('wrong_operation','{"value":113}','{"value":114}'),('tracked_acceptance','compare.eq(fr_requires,fr_zero)','compare.ne(fr_requires,fr_zero)'),('wrong_metadata_field','{"value":32}','{"value":40}'),('different_original_refusal','{"value":7}','{"value":9}')]
 for label,before,after in mutations:
  need(new.decode().count(before)==1,'one focused mutation target')
  bad=new.decode().replace(before,after,1)
  try:check_domain(old.decode(),bad)
  except ValueError:controls.append(label)
  else:raise ValueError('semantic mutation accepted '+label)
 need(len(controls)==4,'four semantic negative controls')
 need(a.actual_capture.read_bytes()==raw and sources=={p.name:p.read_bytes()for p in a.package.iterdir()if p.is_file()},'whole source inputs reread unchanged')
 report=dict(schema='heptatorch.f64.untracked-reshape113.focused-source.v1',status='PASS_FOCUSED_SOURCE_ONLY',parent=capture['source'],before=pin(old),after=pin(new),whole_function_inverse=True,all_direct_call_ABIs=True,global_SSA_unique=True,original_block_parameter_limit=16,complete_support_bodies=len(support),original_observable_fallback_preserved=True,selector_partition=result,semantic_negative_controls=controls,additional_call_sites=2,functions_added=0,whole_source_admission_pending=True,paired_native_pending=True,native_executed=False,Torch_executed=False,HIA_runtime_executed=False,F64_tracked_reshape_supported=False,inputs={n:pin(b)for n,b in sources.items()})
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','selector_partition','additional_call_sites','whole_source_admission_pending','native_executed')},sort_keys=True))
if __name__=='__main__':main()
