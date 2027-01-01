"""Eliminate exact total scalar identity operations, preserving typed consumers."""
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
WIDTH={"u8":8,"u16":16,"u32":32,"u64":64,"usize":64}
def choose(inst,refs):
 if inst[0]!="op"or len(inst[1])!=1:return None
 _,outs,op,names,attrs=inst;t=outs[0][1];ts=[r["type"]for r in refs]
 def integer(i,n):return refs[i]["known"]and type(refs[i]["value"])is int and refs[i]["value"]==n
 def boolean(i,v):return refs[i]["known"]and refs[i]["value"]is v
 if op=="int.cast"and attrs=={"mode":"wrap"}and t in WIDTH and ts==[t]:return 0
 if attrs:return None
 if t in WIDTH and ts==[t,t]:
  if op in("int.add.wrap","int.add.checked","bit.or","bit.xor"):
   if integer(0,0):return 1
   if integer(1,0):return 0
  if op in("int.sub.wrap","int.sub.checked")and integer(1,0):return 0
  if op in("int.mul.wrap","int.mul.checked"):
   if integer(0,1):return 1
   if integer(1,1):return 0
  if op in("int.div.checked","int.div.wrap")and integer(1,1):return 0
  if op in("int.shl.checked","int.shr.checked","int.shl.wrap","int.shr.wrap")and integer(1,0):return 0
  if op=="bit.and":
   if integer(0,2**WIDTH[t]-1):return 1
   if integer(1,2**WIDTH[t]-1):return 0
  if op in("bit.and","bit.or")and refs[0]["id"]==refs[1]["id"]:return 0
 if t=="bool"and ts==["bool","bool"]:
  if op=="bool.and":
   if boolean(0,True):return 1
   if boolean(1,True):return 0
  if op=="bool.or":
   if boolean(0,False):return 1
   if boolean(1,False):return 0
  if op in("bool.and","bool.or")and refs[0]["id"]==refs[1]["id"]:return 0
 if op=="select"and(t in WIDTH or t=="bool")and ts==["bool",t,t]:
  if boolean(0,True):return 1
  if boolean(0,False):return 2
  if refs[1]["id"]==refs[2]["id"]:return 1
 return None
def optimize(before,vm,text_tools):
 f,header,labels,heads,lines=text_tools.split_text(before,vm)
 if f["name"]in PROTECTED:return before,before,[],{}
 allnames=set()
 for b in f["blocks"].values():
  allnames.update(n for n,t in b["params"])
  for i in b["code"]:
   if i[0]=="op":allnames.update(n for n,t in i[1]);allnames.update(i[3])
 serial=0;changed={};removed={}
 for label in labels:
  b=f["blocks"][label];scope={n:{"name":n,"id":("parameter",label,k),"type":t,"known":False,"value":None}for k,(n,t)in enumerate(b["params"])}
  emitted=[];gone=[]
  for ordinal,inst in enumerate(b["code"]):
   line=lines[label][ordinal]
   if inst[0]!="op":
    emitted.append(text_tools.terminal_line(line,inst,{n:r["name"]for n,r in scope.items()}));continue
   refs=[scope[n]for n in inst[3]];selected=choose(inst,refs)
   if selected is not None:
    assert refs[selected]["type"]==inst[1][0][1];scope[inst[1][0][0]]=dict(refs[selected]);gone.append(ordinal);continue
   inputs=[r["name"]for r in refs];outputs=[]
   for slot,(name,typ)in enumerate(inst[1]):
    while True:
     fresh="_ident"+str(serial);serial+=1
     if fresh not in allnames:break
    allnames.add(fresh);outputs.append([fresh,typ])
    value=inst[4].get("value")if inst[2]=="const"and not inst[3]and set(inst[4])=={"value"}else None
    known=(typ=="bool"and type(value)is bool)or(typ in WIDTH and type(value)is int and 0<=value<2**WIDTH[typ])
    scope[name]={"name":fresh,"id":("operation",label,ordinal,slot),"type":typ,"known":known,"value":value if known else None}
   emitted.append(text_tools.operation_line(line,inst,inputs,outputs,vm))
  if gone:changed[label]=emitted;removed[label]=gone
  else:changed[label]=lines[label]
 if not removed:return before,before,[],{}
 return before,text_tools.render(header,labels,heads,changed),[],removed
