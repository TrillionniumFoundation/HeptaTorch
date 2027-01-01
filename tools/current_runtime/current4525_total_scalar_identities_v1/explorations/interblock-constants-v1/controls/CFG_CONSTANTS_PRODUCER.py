"""Propose inter-block constants and unreachable CFG removal; not an admission checker."""
import collections,json
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def exact(a,b):return type(a)is type(b)and a==b
def same_state(a,b):
 return a is None and b is None or a is not None and b is not None and len(a)==len(b)and all(exact(x,y)for x,y in zip(a,b))
def join(old,incoming):
 if old is None:return list(incoming)
 assert len(old)==len(incoming)
 return [x if x is not None and y is not None and exact(x,y)else None for x,y in zip(old,incoming)]
def transfer(f,label,incoming,total):
 block=f["blocks"][label];assert len(incoming)==len(block["params"])
 env={}
 for slot,((name,typ),value)in enumerate(zip(block["params"],incoming)):
  assert name not in env and (value is None or total.literal_ok(typ,value))
  env[name]={"id":("parameter",label,slot),"type":typ,"known":value is not None,"value":value}
 folds=[];edges=[];selected=None;code=block["code"]
 assert code and code[-1][0]in("jump","branch","ret")and all(i[0]=="op"for i in code[:-1])
 for ordinal,inst in enumerate(code[:-1]):
  inputs=[env[n]for n in inst[3]];known=False;value=None;rule=None
  if total.is_total(inst,[v["type"]for v in inputs]):
   known,value,rule=total.infer_constant(inst,inputs)
   assert not known or total.literal_ok(inst[1][0][1],value)
   if known and inst[2]!="const":folds.append({"ordinal":ordinal,"value":value,"type":inst[1][0][1],"rule":rule,"opcode":inst[2]})
  for slot,(name,typ)in enumerate(inst[1]):
   env[name]={"id":("operation",label,ordinal,slot),"type":typ,"known":known and slot==0,"value":value if known and slot==0 else None}
 def edge(target,names):
  params=f["blocks"][target]["params"];assert len(params)==len(names)
  assert [env[n]["type"]for n in names]==[t for _,t in params]
  edges.append((target,[env[n]["value"]if env[n]["known"]else None for n in names]))
 term=code[-1]
 if term[0]=="jump":edge(term[1],term[2])
 elif term[0]=="branch":
  value=env[term[1]];assert value["type"]=="bool"
  if value["known"]:
   assert type(value["value"])is bool
   target,names=term[2:4]if value["value"]else term[4:6]
   edge(target,names);selected={"value":value["value"],"target":target,"arguments":list(names)}
  else:edge(term[2],term[3]);edge(term[4],term[5])
 else:assert [env[n]["type"]for n in term[1]]==f["returns"]
 return edges,folds,selected
def analyze(f,total):
 assert f["entry"]in f["blocks"]
 assert [t for _,t in f["blocks"][f["entry"]]["params"]]==[t for _,t in f["params"]]
 states={b:None for b in f["blocks"]};states[f["entry"]]=[None]*len(f["blocks"][f["entry"]]["params"])
 queue=collections.deque([f["entry"]]);queued={f["entry"]};visits=0
 bound=1+sum(1+len(b["params"])for b in f["blocks"].values())
 while queue:
  label=queue.popleft();queued.remove(label);visits+=1;assert visits<=bound
  edges,_,_=transfer(f,label,states[label],total)
  for target,values in edges:
   merged=join(states[target],values)
   if not same_state(states[target],merged):
    states[target]=merged
    if target not in queued:queue.append(target);queued.add(target)
 return states,visits,bound
def propose(before,vm,total):
 f,header,labels,headers,lines=total.split_text(before,vm)
 if f["name"]in PROTECTED:
  return before,{"schema":"heptatorch.interblock-constant-proposal.v1","protected":True,"name":f["name"]}
 states,visits,bound=analyze(f,total);kept=[];out={};folds=[];branches=[];dropped=[]
 for label in labels:
  if states[label]is None:dropped.append(label);continue
  kept.append(label);out[label]=list(lines[label])
  _,local,selected=transfer(f,label,states[label],total)
  for row in local:
   ordinal=row["ordinal"];inst=f["blocks"][label]["code"][ordinal];lhs=",".join(n+":"+t for n,t in inst[1])
   out[label][ordinal]="  "+lhs+" = const() "+json.dumps({"value":row["value"]},sort_keys=True,separators=(",",":"),allow_nan=False)
   folds.append({"block":label,**row})
  if selected is not None:
   out[label][-1]="  jump "+selected["target"]+"("+",".join(selected["arguments"])+")"
   branches.append({"block":label,**selected})
 after=total.render(header,kept,headers,out)
 return after,{"schema":"heptatorch.interblock-constant-proposal.v1","name":f["name"],"protected":False,
  "block_parameter_abstract_states":states,"producer_transfers":visits,"finite_worklist_bound":bound,
  "constant_folds":folds,"known_branches":branches,"unreachable_blocks":dropped,
  "semantics_admitted":False}
