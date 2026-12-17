#!/usr/bin/env python3
"""Enable low-rank Half/BFloat16 leaf construction and requires_grad through real HIA.
This first increment does not claim clone/backward support. All old functions and
whole parent source are exactly reversible; no Tensor arithmetic runs in Python.
"""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT_SHA='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'
PARENT_COUNT=2774
PREFIX='halfad2774_'
WRAPPED=('scalar_previous_typed_from_wire','typed_descriptor','leaf_requires_grad','u1542_rankn_adview_admit')
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load_dsl():
 p=HERE/'basis-hia-dsl.py';raw=p.read_bytes()
 need(pin(raw)==dict(bytes=50301,sha256='22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'),'complete frozen original HIA emitter')
 spec=importlib.util.spec_from_file_location('whole_original_hia_dsl_lowrank_half',p);d=importlib.util.module_from_spec(spec);sys.modules[spec.name]=d;spec.loader.exec_module(d);d.PREFIX=PREFIX;return d
def generate(raw):
 need(pin(raw)['sha256']==PARENT_SHA,'whole exact2774 v12 parent')
 text=raw.decode();matches=list(re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',text,re.M))
 old={m[1]:m[0] for m in matches}
 need(len(matches)==len(old)==PARENT_COUNT and PREFIX not in text,'exact complete parent function population')
 d=load_dsl();F=d.Function;args=d.args;result=d.result;error=d.error
 replacements={};helpers=[];inverse=[]
 def altered(name,edits):
  before=old[name];after=before;steps=[]
  for a,b in edits:
   n=after.count(a);need(n>0 and a!=b and b not in after,'unambiguous complete HIA edit '+name)
   after=after.replace(a,b);steps.append(dict(before=a,after=b,count=n))
  recover=after
  for e in reversed(steps):
   need(recover.count(e['after'])==e['count'],'whole HIA inverse cardinality')
   recover=recover.replace(e['after'],e['before'])
  need(recover==before,'entire old function restored')
  inverse.append(dict(original=name,original_pin=pin(before),derived_pin=pin(after),edits=steps,complete_original_inverse=True))
  return after
 geometry=altered('f64ad_geometry',[
  ('fn f64ad_geometry(', 'fn '+PREFIX+'geometry('),
  ('  v11:u64 = const() {"value":4}\n  v12:bool = compare.eq(v8,v11)',
   '  v11:u64 = const() {"value":5}\n  half_is_f16:bool = compare.eq(v8,v11)\n  half_dtype6:u64 = const() {"value":6}\n  half_is_bf16:bool = compare.eq(v8,half_dtype6)\n  v12:bool = bool.or(half_is_f16,half_is_bf16)')])
 helpers.append(geometry)
 # The entire F64 leaf structural zero-field set is retained, with absent
 # gradient binding required for this first leaf-only increment.
 f=F('leaf_valid',args('s','node'));s,node=f.start
 geom=f.own('geometry',s,node)
 f.branch(f.op('compare.eq',geom,f.const(1)),'fields',[s,node],'no',[])
 s,node=f.block('fields',args('s','node'));p=f.call('dptr',s,node)
 zero_fields=(24,160,168,176,184,248,256,264,272,288,344,352,368,376,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664,40,48,56,72,80,280,296,328,360,384,392)
 acc=f.const(0)
 for off in zero_fields:acc=f.op('bit.or',acc,f.load(s,p,off))
 fields_ok=f.op('compare.eq',acc,f.const(0))
 held_ok=f.op('compare.le',f.load(s,p,312),f.load(s,p,208))
 ok=f.op('bool.and',fields_ok,held_ok)
 f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,'no',0);helpers.append(f.done())
 # Both dtype admission and every original byte/shape/alignment check remain.
 replacements['scalar_previous_typed_from_wire']=altered('scalar_previous_typed_from_wire',[
  ('  v121:bool = bool.and(f64ad_non_float,v120)',
   '  halfad_five:u64 = const() {"value":5}\n  halfad_six:u64 = const() {"value":6}\n  halfad_not_half:bool = compare.ne(v110,halfad_five)\n  halfad_not_bf16:bool = compare.ne(v110,halfad_six)\n  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)\n  halfad_not_float2:bool = bool.and(halfad_not_float1,halfad_not_bf16)\n  v121:bool = bool.and(halfad_not_float2,v120)')])
 # Allocate through the untouched descriptor allocator with requires=0, then
 # publish the legal leaf requires_grad bit, as the existing F64 path does.
 f=F('descriptor',args('s','rank','shape','requires','own','dtype'));f.name='typed_descriptor';s,rank,shape,requires,own,dtype=f.start
 selected=f.op('bool.or',f.op('compare.eq',dtype,f.const(5)),f.op('compare.eq',dtype,f.const(6)))
 yes=f.op('bool.and',selected,f.op('compare.eq',requires,f.const(1)))
 f.branch(yes,'admit',[s,rank,shape,own,dtype],'legacy',[s,rank,shape,requires,own,dtype])
 s,rank,shape,own,dtype=f.block('admit',args('s','rank','shape','own','dtype'))
 f.branch(f.op('compare.eq',own,f.const(1)),'allocate',[s,rank,shape,own,dtype],'bad',[s])
 s,rank,shape,own,dtype=f.block('allocate',args('s','rank','shape','own','dtype'))
 y=f.call(PREFIX+'previous_typed_descriptor',s,rank,shape,f.const(0),own,dtype)
 f.branch(f.op('compare.ne',y,f.const(0)),'enable',[s,y],'zero',[])
 s,y=f.block('enable',args('s','y'));p=f.call('dptr',s,y);f.put(s,p,32,f.const(1));f.ret(y)
 s,rank,shape,requires,own,dtype=f.block('legacy',args('s','rank','shape','requires','own','dtype'))
 f.ret(f.call(PREFIX+'previous_typed_descriptor',s,rank,shape,requires,own,dtype));result(f,'zero',0);error(f,'bad',7);replacements['typed_descriptor']=f.done()
 # Existing public handle validation, flags0/1 and exact leaf geometry remain.
 f=F('requires',args('s','handle','flag'));f.name='leaf_requires_grad';s,handle,flag=f.start
 node=f.call('public_node',s,handle)
 f.branch(f.op('compare.ne',node,f.const(0)),'select',[s,handle,flag,node],'zero',[])
 s,handle,flag,node=f.block('select',args('s','handle','flag','node'))
 valid=f.own('leaf_valid',s,node)
 f.branch(f.op('compare.eq',valid,f.const(1)),'flag',[s,handle,flag,node],'legacy',[s,handle,flag])
 s,handle,flag,node=f.block('flag',args('s','handle','flag','node'))
 f.branch(f.op('compare.le',flag,f.const(1)),'enable',[s,handle,flag,node],'bad',[s])
 s,handle,flag,node=f.block('enable',args('s','handle','flag','node'));p=f.call('dptr',s,node);f.put(s,p,32,flag);f.ret(handle)
 s,handle,flag=f.block('legacy',args('s','handle','flag'));f.ret(f.call(PREFIX+'previous_leaf_requires_grad',s,handle,flag))
 result(f,'zero',0);error(f,'bad',7);replacements['leaf_requires_grad']=f.done()
 # Global dtype audits call this original admission. A new lowrank leaf is
 # admitted only by the complete new geometry/zero-field predicate; every
 # previous highrank/view path delegates to the whole unchanged function.
 f=F('admit',args('s','node'));f.name='u1542_rankn_adview_admit';s,node=f.start
 good=f.own('leaf_valid',s,node)
 f.branch(f.op('compare.eq',good,f.const(1)),'yes',[],'legacy',[s,node])
 s,node=f.block('legacy',args('s','node'));f.ret(f.call(PREFIX+'previous_u1542_rankn_adview_admit',s,node));result(f,'yes',1)
 replacements['u1542_rankn_adview_admit']=f.done()
 need(set(replacements)==set(WRAPPED),'exact four original entry points')
 aliases={}
 for name in WRAPPED:
  alias=PREFIX+'previous_'+name
  aliases[alias]=old[name].replace('fn '+name+'(','fn '+alias+'(',1)
 current=text
 for name,value in replacements.items():
  need(current.count(old[name])==1,'complete unique original replacement')
  current=current.replace(old[name],value)
 suffix=''.join(list(aliases.values())+helpers)
 current+=suffix
 restored=current[:-len(suffix)]
 for name,value in replacements.items():
  need(restored.count(value)==1,'complete unique wrapper inverse')
  restored=restored.replace(value,aliases[PREFIX+'previous_'+name].replace('fn '+PREFIX+'previous_'+name+'(','fn '+name+'(',1))
 need(restored==text,'every byte of whole exact2774 parent restored')
 allmatches=list(re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n',current,re.M));functions={m[1]:m[0] for m in allmatches}
 need(len(functions)==len(allmatches)==2780,'exact new2780 function census')
 need(current==text[:matches[0].start()]+''.join(m[0] for m in allmatches),'complete original aggregate envelope without unparsed bytes')
 arities={m[1]:(0 if not m[2] else len(m[2].split(','))) for m in allmatches};edges={}
 external={'cg_putw':3,'rng_next':1,'rng_next64':1,'rng_restore':3,'rng_seed':2,'rng_unit32':1,'rng_unit64':1,'round_bf16':1,'round_f16':1}
 def external_calls(source,names):
  pairs={(callee,0 if not values else len(values.split(','))) for values,callee in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',source) if callee not in names}
  return pairs
 need(external_calls(text,old)==external_calls(current,functions)==set(external.items()),'exact unchanged nine original external call signatures')
 arities.update(external)
 for name,body in functions.items():
  calls=re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',body)
  edges[name]=set()
  for values,callee in calls:
   need(callee in arities,'closed complete call graph and exact original external signatures '+callee)
   need((0 if not values else len(values.split(',')))==arities[callee],'complete call arity '+name+' -> '+callee)
   if callee in functions:edges[name].add(callee)
 active=set();done=set()
 def visit(name):
  need(name not in active,'acyclic complete native call graph '+name)
  if name in done:return
  active.add(name)
  for child in sorted(edges[name]):visit(child)
  active.remove(name);done.add(name)
 for name in functions:visit(name)
 closure=set()
 def collect(name):
  if name in closure:return
  closure.add(name)
  for child in edges[name]:collect(child)
 collect(PREFIX+'leaf_valid')
 forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
 for name in closure:
  need(not external_calls(functions[name],functions),'no opaque external call in new read-only admission closure '+name)
  need(not any(x in functions[name] for x in forbidden),'read-only admission closure '+name)
 report=dict(schema='heptatorch.lowrank-half-leaf2780.complete-source.v1',status='PASS_COMPLETE_SOURCE_INVERSE',parent=pin(raw),source=pin(current),parent_functions=PARENT_COUNT,functions=len(functions),complete_parent_inverse=True,changed_originals=list(WRAPPED),preserved_original_functions=PARENT_COUNT-len(WRAPPED),complete_original_aliases={name:pin(body) for name,body in aliases.items()},new_helpers=[PREFIX+'geometry',PREFIX+'leaf_valid'],helper_readonly_closure=sorted(closure),full_call_graph_acyclic=True,all_call_arities_valid=True,unchanged_external_call_signatures=external,whole_function_specializations=inverse,native_built=False,native_executed=False,scope='First normal lowrank Half/BFloat16 leaf/factory/requires_grad increment only; clone/backward remain separate subsequent work.',reference_qualification_transferred=False)
 return current,report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=a.parent.read_bytes();source,report=generate(raw);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_text(source)
 (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','source','parent','functions','complete_parent_inverse')},sort_keys=True))
if __name__=='__main__':main()
