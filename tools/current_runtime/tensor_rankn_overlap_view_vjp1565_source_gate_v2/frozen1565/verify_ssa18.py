#!/usr/bin/env python3
"""Block-local use/type, edge, call and effect checks on all changed/new bodies.

This is an independent local narrow checker, not the native HIA compiler.
It does not execute any Tensor operation or infer numerical correctness.
"""
from pathlib import Path
import hashlib,json,re,sys

N=r'[A-Za-z_][A-Za-z_0-9]*'
HEAD=re.compile(r'fn ('+N+r')\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(('+N+r')\)\n')
BLOCK=re.compile(r'block ('+N+r')\(([^\n]*)\)')
INST=re.compile(r'  ('+N+r'):('+N+r') = ([A-Za-z_0-9.]+)\(([^)]*)\)(?: (\{.*\}))?')
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def args(x):return x.split(',')if x else []
def typed(x):
 values=[tuple(p.split(':'))for p in args(x)]
 need(all(len(p)==2 and re.fullmatch(N,p[0])and re.fullmatch(N,p[1])for p in values),'typed parameter syntax')
 need(len({x[0]for x in values})==len(values),'unique parameter names')
 return values
def main():
 need(len(sys.argv)==3,'source-directory fresh-output')
 q=Path(sys.argv[1]);out=Path(sys.argv[2]);need(not out.exists(),'fresh local output')
 raw=(q/'aggregate.hepta').read_bytes();t=raw.decode();d=json.loads((q/'whole-derivation.json').read_bytes())
 need(sha(raw)==d['candidate']['sha256'],'whole candidate pin')
 matches=list(re.finditer(r'^fn ('+N+r')\([^\n]*\n.*?^end\n',t,re.M|re.S))
 whole={m[1]:m[0]for m in matches};need(len(whole)==len(matches)==1565,'exact candidate function census')
 signatures={}
 for n,b in whole.items():
  h=HEAD.match(b);need(h is not None,n+' complete header')
  signatures[n]=(tuple(x[1]for x in typed(h[2])),tuple(args(h[3])),set(args(h[4])))
 selected=d['added_functions']+d['changed_originals'];need(len(selected)==len(set(selected))==18,'all actual changed/new functions')
 rows=[]
 for n in selected:
  b=whole[n];h=HEAD.match(b);return_types=tuple(args(h[3]));effects=set(args(h[4]));lines=b.splitlines()[1:-1]
  blocks={};current=None;defined=set()
  for line in lines:
   m=BLOCK.fullmatch(line)
   if m:
    need(m[1]not in blocks,n+' unique block '+m[1]);current=m[1];params=typed(m[2]);blocks[current]=dict(parameters=params,lines=[])
    for var,typ in params:
     need(var not in defined,n+' unique SSA block parameter '+var);defined.add(var)
   else:
    need(current is not None,n+' body begins with block');blocks[current]['lines'].append(line)
  need(h[5]in blocks,n+' defined entry');need(tuple(x[1]for x in blocks[h[5]]['parameters'])==signatures[n][0],n+' entry types')
  calls=[];graph={x:set()for x in blocks};instruction_count=0
  for label,block in blocks.items():
   env=dict(block['parameters']);terminated=False
   def value(name):need(name in env,n+'/'+label+' defined local operand '+name);return env[name]
   def edge(target,operands):
    need(target in blocks,n+'/'+label+' known branch target '+target)
    need(tuple(value(x)for x in operands)==tuple(t for _,t in blocks[target]['parameters']),n+'/'+label+' exact edge argument types '+target)
    graph[label].add(target)
   for line in block['lines']:
    need(not terminated,n+'/'+label+' no code after terminator')
    m=INST.fullmatch(line)
    if m:
     var,typ,op,operands,attrs=m.groups();operands=args(operands);actual=tuple(value(x)for x in operands);attr=json.loads(attrs)if attrs else {}
     need(var not in defined and var not in env,n+'/'+label+' unique SSA assignment '+var)
     if op=='const':
      need(not operands and set(attr)=={'value'}and typ=='u64'and type(attr['value'])is int and 0<=attr['value']<(1<<64),n+' exact unsigned constant')
     elif op=='call':
      need(set(attr)=={'function'}and attr['function']in signatures,n+' complete defined callee')
      expected,results,callee_effects=signatures[attr['function']]
      need(actual==expected and results==(typ,),n+' exact callee arguments/results '+attr['function'])
      need(callee_effects<=effects,n+' callee effects subset '+attr['function']);calls.append(attr['function'])
     elif op.startswith('compare.'):
      need(op in {'compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'}and len(actual)==2 and actual[0]==actual[1]and actual[0]in {'u64','bool'}and typ=='bool'and not attr,n+' comparison typing')
     elif op in {'bool.and','bool.or'}:need(actual==('bool','bool')and typ=='bool'and not attr,n+' bool typing')
     elif op in {'bit.or','bit.and','int.add.wrap','int.sub.wrap','int.mul.wrap','int.div.checked','int.rem.checked','int.shr.checked'}:
      need(actual==('u64','u64')and typ=='u64'and not attr,n+' unsigned arithmetic typing')
      if op.endswith('.checked'):need('trap'in effects,n+' checked arithmetic effect')
     elif op=='select':need(len(actual)==3 and actual[0]=='bool'and actual[1]==actual[2]==typ and not attr,n+' select typing')
     else:raise AssertionError(n+' unsupported operation in bounded checker '+op)
     env[var]=typ;defined.add(var);instruction_count+=1
     continue
    m=re.fullmatch(r'  jump ('+N+r')\(([^)]*)\)',line)
    if m:edge(m[1],args(m[2]));terminated=True;continue
    m=re.fullmatch(r'  branch ('+N+r') ('+N+r')\(([^)]*)\) ('+N+r')\(([^)]*)\)',line)
    if m:
     need(value(m[1])=='bool',n+' branch bool');edge(m[2],args(m[3]));edge(m[4],args(m[5]));terminated=True;continue
    m=re.fullmatch(r'  ret\(([^)]*)\)',line)
    if m:need(tuple(value(x)for x in args(m[1]))==return_types,n+' exact return types');terminated=True;continue
    raise AssertionError(n+'/'+label+' unparsed whole instruction '+line)
   need(terminated,n+'/'+label+' block terminator')
  seen=set();todo=[h[5]]
  while todo:
   v=todo.pop()
   if v in seen:continue
   seen.add(v);todo.extend(graph[v]-seen)
  need(seen==set(blocks),n+' all declared blocks reachable')
  rows.append(dict(name=n,bytes=len(b.encode()),sha256=sha(b.encode()),blocks=len(blocks),instructions=instruction_count,complete_callees=sorted(set(calls)),all_local_uses_defined=True,whole_call_arguments_and_results_equal=True,effects_preserved=True))
 result=dict(status='PASS_LOCAL_18_BODY_TYPED_SSA_AND_CALL_CHECK_ONLY',candidate=d['candidate'],functions=1565,checked_bodies=rows,unchanged_parent_bodies=1547,native_compiler_executed=False,HIA_executed=False,Tensor_executed=False,remote_SOURCE_executed=False,numerical_or_lifetime_qualification_claimed=False)
 data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with out.open('xb')as f:f.write(data)
 need(out.read_bytes()==data,'whole result')
 print(json.dumps(dict(status=result['status'],bytes=len(data),sha256=sha(data),result=str(out)),sort_keys=True),flush=True)
if __name__=='__main__':main()
