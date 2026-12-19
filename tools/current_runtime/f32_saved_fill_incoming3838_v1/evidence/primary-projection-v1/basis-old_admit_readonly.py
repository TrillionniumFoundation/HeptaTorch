#!/usr/bin/env python3
"""Prove the complete old admission call closure cannot leave a terror write.

This is a whole-source control/data-flow check.  It never executes the runtime,
reads process memory, imports Torch, or substitutes a successful validator.
"""
import argparse, hashlib, json, re
from pathlib import Path

SOURCE = dict(bytes=12572609, sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
ROOT = "u1542_rankn_adview_admit"
PINS = {
 "so_version_live":(603,"ede6776f7f1bb7ae73a2b201133f348cdf6ea4bb1ee18a8a43a2fb38a84603ce"),
 "tad218_common":(1763,"ea6a6c2da77b25f5c7511909465642ba62a531c521486fef421f07cdd0ce7abd"),
 "tad218_view_local":(21255,"9797a3851c743072357d0220e910576063f96aa0e822b5e5d424ce7f9395f6cd"),
 "tversion":(665,"d07d03908e7859f1d29747fb08da701e4d3623f7412c869251b7c5dc3ed7dfd2"),
 "typedview2765_previous_u1542_rankn_adview_view_valid":(12644,"98d4a8be5222a0e7691fa377ece31a515a78356597a163b97846c275f9c841aa"),
 "typedviewinline2776_header":(1946,"bc9f49e3ea4248b713ada4c2116416b4c9ac56104e2810c5c525bb5bd83126ea"),
 "typedviewinline2776_previous_header":(1955,"c02dc718fc844c2162b2305af85a0ac9e3026cbf3a083165bfc704d464204513"),
 "u1542_rankn_adview_header_valid":(536,"edc1f1c077d0e895ec85f5af7cf6b71b2792a25f2c3b978bfcdfae37242f9fe6"),
 "terror":(419,"ca2fb5ca86e859a3557392147009ee27974dbb7232ffa77ab448759f205e8837"),
 "putw":(796,"ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19")}
READ_OPS = set("bit.and bit.or bit.xor bool.and bool.or bool.not borrow.read buffer.len buffer.load call compare.eq compare.ge compare.gt compare.le compare.lt compare.ne const int.add.wrap int.cast int.div.checked int.mul.wrap int.rem.checked int.shl.checked int.shr.checked int.sub.wrap select".split())

def need(value, message):
 if not value: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def calls(body): return set(re.findall(r'\{"function":"(\w+)"\}',body))
def bodies(raw):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
 need(len(rows)==len({m[1]for m in rows})==3837,"complete3837 unique definitions")
 return {m[1].decode():m[0].decode('ascii') for m in rows}
def blocks(body):
 head=re.fullmatch(r'fn \w+\((.*)\) -> \([^)]*\) effects\([^)]*\) entry\((\w+)\)',body.splitlines()[0]);need(head is not None,"whole declaration")
 result={};at=None
 for line in body.splitlines()[1:]:
  m=re.fullmatch(r'block (\w+)\(([^)]*)\)',line)
  if m:
   at=m[1];need(at not in result,"unique block");result[at]=dict(params=[]if not m[2]else[x.split(':')[0]for x in m[2].split(',')],lines=[])
  elif line.startswith('  '):need(at is not None,"instruction block");result[at]['lines'].append(line.strip())
  else:need(line=='end',"complete source grammar")
 return head[2],result
def edges(row):
 line=row['lines'][-1]
 m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
 if m:return [(m[2],[]if not m[3]else m[3].split(',')),(m[4],[]if not m[5]else m[5].split(','))]
 m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line)
 if m:return [(m[1],[]if not m[2]else m[2].split(','))]
 need(re.fullmatch(r'ret\([^)]*\)',line)is not None,"closed function terminator");return []
def dominated_same_node(body,guard):
 entry,bs=blocks(body);first=bs[entry]['lines'];parameters=bs[entry]['params'];need(len(parameters)==2,"same state/node ABI")
 m=re.fullmatch(r'(\w+):u64 = call\((\w+),(\w+)\) \{"function":"'+guard+r'"\}',first[0]);need(m is not None and[m[2],m[3]]==parameters,"first whole header guard on original node")
 one=re.fullmatch(r'(\w+):u64 = const\(\) \{"value":1\}',first[1]);need(one is not None,"literal successful guard result")
 cmp=re.fullmatch(r'(\w+):bool = compare.eq\('+m[1]+','+one[1]+r'\)',first[2]);need(cmp is not None,"exact guard comparison")
 branch=re.fullmatch(r'branch '+cmp[1]+r' (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',first[3]);need(branch is not None and len(first)==4,"complete guard branch")
 success=branch[1];failure=branch[3];need(not edges(bs[failure]),"refusal terminates without rejoining accepted route")
 predecessors={n:set()for n in bs}
 for n,row in bs.items():
  for dest,args in edges(row):need(dest in bs and len(args)==len(bs[dest]['params']),"complete edge arity");predecessors[dest].add(n)
 dom={n:({entry}if n==entry else set(bs))for n in bs};changed=True
 while changed:
  changed=False
  for n in bs:
   if n==entry:continue
   p=predecessors[n];new={n}|(set.intersection(*(dom[x]for x in p))if p else set())
   if new!=dom[n]:dom[n]=new;changed=True
 # Propagate parameter identity along every edge, including both branch arms.
 incoming={n:[set()for _ in row['params']]for n,row in bs.items()};incoming[entry]=[{'state'},{'node'}]
 pending=[entry];steps=0;seen_calls={}
 while pending:
  n=pending.pop();steps+=1;need(steps<16384,"bounded complete source data-flow")
  values={p:set(tags)for p,tags in zip(bs[n]['params'],incoming[n])}
  for line in bs[n]['lines']:
   assign=re.match(r'(\w+):\w+ = ',line)
   if assign:values[assign[1]]={'other'}
   call=re.fullmatch(r'\w+:u64 = call\(([^)]*)\) \{"function":"tversion"\}',line)
   if call:
    args=call[1].split(',');need(success in dom[n],"header-success branch dominates each tversion")
    need([values[x]for x in args]==[{'state'},{'node'}],"tversion reads the identical checked state/node")
    seen_calls[n]=dict(block=n,args=args,header_success_dominates=True,same_original_node=True)
  for dest,args in edges(bs[n]):
   altered=False
   for i,arg in enumerate(args):
    before=set(incoming[dest][i]);incoming[dest][i].update(values[arg]);altered|=before!=incoming[dest][i]
   if altered:pending.append(dest)
 need(len(seen_calls)==1,"the entire caller has exactly one proven version read")
 return dict(entry=entry,guard=guard,success=success,refusal=failure,calls=list(seen_calls.values()),complete_dataflow_steps=steps)

def verify(D):
 for name,(size,sha)in PINS.items():need(name in D and pin(D[name].encode())==dict(bytes=size,sha256=sha),"entire semantic guard body "+name)
 reached=set();pending=[ROOT]
 while pending:
  name=pending.pop()
  if name in reached:continue
  need(name in D,"complete old-admission call closure "+name);reached.add(name);pending.extend(calls(D[name]))
 need(len(reached)==204,"complete original204 admission closure")
 parents=lambda target:{n for n in reached if target in calls(D[n])}
 need(parents('terror')=={'tversion'}and parents('putw')=={'terror'},"only version-refusal can reach the error write")
 version_callers={'tad218_view_local','typedview2765_previous_u1542_rankn_adview_view_valid'}
 need(parents('tversion')==version_callers,"all complete error-capable caller sites accounted")
 ops=set();count=0
 for name in sorted(reached-{'terror','putw'}):
  for line in D[name].splitlines():
   if line.startswith(('fn ','block '))or line=='end':continue
   text=line.strip()
   if text.startswith(('branch ','jump ','ret(')):continue
   m=re.fullmatch(r'\w+:\w+ = ([\w.]+)\([^\n]*\)(?: \{[^\n]*\})?',text)
   need(m is not None,"complete ordinary instruction "+name+': '+text)
   need(m[1]in READ_OPS,"non-read-only instruction rejected "+name+': '+m[1]);ops.add(m[1]);count+=1
 # Both complete header variants return1 only after the same descriptor224 token
 # produces a nonzero so_version_live.  Their entire original bodies are pinned.
 for name in('typedviewinline2776_header','typedviewinline2776_previous_header'):
  text=D[name]
  need(text.count('"function":"so_version_live"')==1 and 'select(av45,av46,av47)'in text and 'compare.ne(av43,av44)'in text,"whole live-version successful header return")
 need(D['tad218_common'].startswith('fn tad218_common')and D['tad218_common'].count('"function":"u1542_rankn_adview_header_valid"')==1,"whole common entry delegates original header")
 guard_proofs=[dominated_same_node(D['typedview2765_previous_u1542_rankn_adview_view_valid'],'u1542_rankn_adview_header_valid'),dominated_same_node(D['tad218_view_local'],'tad218_common')]
 need('branch v8 b1(v0) b2(v0,v6)'in D['tversion']and 'compare.eq(v6,v7)'in D['tversion'],"whole tversion refuses only a zero live-version row")
 return dict(complete_closure_functions=len(reached),complete_closure_bytes=sum(len(D[n].encode())for n in reached),whole_function_pins={n:pin(D[n].encode())for n in sorted(reached)},read_only_functions=len(reached)-2,read_only_instruction_count=count,read_only_operations=sorted(ops),only_error_edge='tversion -> terror -> putw',guarded_version_callers=guard_proofs,all_version_reads_dominated_by_same_node_live_version=True,no_intervening_state_write=True,old_admit_cannot_leave_error_state_before_fallback=True,status_not_reset_or_masked=True)

def prove(raw):
 need(pin(raw)==SOURCE,"whole actual3837 source identity");D=bodies(raw);proof=verify(D);refused=[]
 def negative(name,changed):
  try:verify(changed)
  except(ValueError,KeyError):refused.append(name);return
  raise ValueError('status-purity control accepted: '+name)
 for name in('typedviewinline2776_header','typedviewinline2776_previous_header','tad218_common','tversion'):
  negative('change-complete-'+name,{**D,name:D[name].replace('compare.', 'compare.not_',1)})
 negative('direct-error-from-admit',{**D,ROOT:D[ROOT].replace('"function":"halfmmad2962_node_valid"','"function":"terror"',1)})
 negative('direct-state-store',{**D,ROOT:D[ROOT].replace('call(start_s,start_node) {"function":"halfmmad2962_node_valid"}','buffer.store(start_s,start_node)',1)})
 broken=dict(D);del broken['so_version_live'];negative('missing-version-guard-body',broken)
 need(len(refused)==7,"all original status-proof negative controls")
 return dict(schema='heptatorch.joint3837.old-admission-status-source-proof.v1',status='PASS_COMPLETE_READ_ONLY_CLOSURE_AND_VERSION_GUARD_DOMINANCE',source=SOURCE,proof=proof,negative_controls=refused,native_executed=False,Torch_executed=False,old_runtime_reexecuted=False,numerical_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.source.read_bytes();report=prove(raw);need(a.source.read_bytes()==raw,'whole source reread unchanged')
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','source','negative_controls')},sort_keys=True))
if __name__=='__main__':main()
