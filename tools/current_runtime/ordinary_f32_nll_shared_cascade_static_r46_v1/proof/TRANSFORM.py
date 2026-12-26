import hashlib,re
SHARED="capacity_f32_nll_shared_cascade_r46_v1"
COUNT="capacity_f32_nll_cascade_count_r46_v1"
MODES={"classnd3595_cascade":1,"classweight3471_cascade":0}
EXPECTED_OWNER=(410988,"ac2d99b7186aae140c7a9623a88ebd9e53a51234a83fb7cba5303835ac2cc985")
EXPECTED={
 "classnd3595_cascade":(16861,"3b8ab5cbe873bb3c7be5a04ba167e0d8e0800172e034d7b1c18fd1d7f8d36d1c"),
 "classweight3471_cascade":(17076,"39dcd9699f0cc64965968d415a068513e74b25932b76d17e6ab5c7f0a03ac424"),
}
COUNT_TEXT="fn capacity_f32_nll_cascade_count_r46_v1(count_s:mutbuf,count_input:u64,count_target:u64,count_mode:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(count_s:mutbuf,count_input:u64,count_target:u64,count_mode:u64)\n  count_zero:u64 = const() {\"value\":0}\n  count_weighted:bool = compare.eq(count_mode,count_zero)\n  branch count_weighted weighted(count_s,count_input,count_zero) nd(count_s,count_target)\nblock weighted(weighted_s:mutbuf,weighted_input:u64,weighted_mode:u64)\n  weighted_count:u64 = call(weighted_s,weighted_input,weighted_mode) {\"function\":\"capacity_f32_nll_dimensions_r46_v1\"}\n  ret(weighted_count)\nblock nd(nd_s:mutbuf,nd_target:u64)\n  nd_pointer:u64 = call(nd_s,nd_target) {\"function\":\"dptr\"}\n  nd_eight:u64 = const() {\"value\":8}\n  nd_address:u64 = int.add.wrap(nd_pointer,nd_eight)\n  nd_count:u64 = call(nd_s,nd_address) {\"function\":\"r43_local_getw_scan3920v1_19\"}\n  ret(nd_count)\nend\n"
def body(text,name):
 m=re.search(r"(?m)^fn "+re.escape(name)+r"\([^\n]*entry\([^\n]*\)\n.*?^end\n",text,re.S)
 assert m,name
 return m.group(0)
def blocks(raw):
 parts=re.split(r"(?m)(?=^block )",raw)
 header=parts.pop(0);out={}
 for part in parts:
  part=re.sub(r"(?m)^end\n?$","",part)
  m=re.match(r"block (\w+)\(([^()]*)\)\n",part);assert m
  out[m[1]]=dict(raw=part,params=m[2].split(",")if m[2]else[],lines=part.rstrip("\n").split("\n")[1:])
 return header,out
def renamed(raw,mapping):
 return re.sub(r"\b\w+\b",lambda m:mapping.get(m[0],m[0]),raw)
def transform(owner):
 raw=owner.encode();assert(len(raw),hashlib.sha256(raw).hexdigest())==EXPECTED_OWNER
 assert SHARED not in owner and COUNT not in owner
 old={n:body(owner,n)for n in MODES}
 for n,s in old.items():
  b=s.encode();assert(len(b),hashlib.sha256(b).hexdigest())==EXPECTED[n]
 header,nd=blocks(old["classnd3595_cascade"]);_,weighted=blocks(old["classweight3471_cascade"])
 assert list(nd)==list(weighted)and len(nd)==22
 carry=[n for n in nd if n!="finish"]
 def with_mode(term,mode):
  def edge(m):
   dest,args=m.groups()
   return dest+"("+args+(","if args else"")+mode+")"if dest in carry else m[0]
  return re.sub(r"\b(\w+)\(([^()]*)\)",edge,term)
 pieces=[header.replace("fn classnd3595_cascade(","fn "+SHARED+"(",1).replace("start_weight_only:u64) ->","start_weight_only:u64,cascade_mode_start:u64) ->",1)]
 count_sites={}
 for n,b in nd.items():
  mode="cascade_mode_"+n;params=",".join(b["params"]+([mode+":u64"]if n in carry else[]))
  if n=="loss":
   actuals=[p.split(":")[0]for p in b["params"]]+[mode]
   pieces.append("block loss("+params+")\n"+'  cascade_loss_zero:u64 = const() {"value":0}\n'+
    "  cascade_loss_weighted:bool = compare.eq(cascade_mode_loss,cascade_loss_zero)\n"+
    "  branch cascade_loss_weighted weighted_loss("+",".join(actuals)+") nd_loss("+",".join(actuals)+")\n")
   for label,source,mode_name in(("nd_loss",nd[n],"nd_cascade_mode_loss"),("weighted_loss",weighted[n],"weighted_cascade_mode_loss")):
    names=[p.split(":")[0]for p in source["params"]]
    mapping={p:label+p[len("loss"):]for p in names}
    if label=="weighted_loss":
     for line in source["lines"][:-1]:
      m=re.match(r"  (\w+):",line);assert m;mapping[m[1]]=label+"_"+m[1]
    pps=[renamed(p,mapping)for p in source["params"]]+[mode_name+":u64"]
    ops=[renamed(line,mapping)for line in source["lines"][:-1]]
    term=with_mode(renamed(source["lines"][-1],mapping),mode_name)
    pieces.append("block "+label+"("+",".join(pps)+")\n"+"\n".join(ops+[term])+"\n")
   continue
  lines=list(b["lines"])
  if n=="loop"or re.fullmatch(r"cascade[0-6]",n):
   prefix=lines[:4];assert len(prefix)==4 and'{"function":"dptr"}'in prefix[0]and'{"value":8}'in prefix[1]
   assert"int.add.wrap"in prefix[2]and'{"function":"r43_local_getw_scan3920v1_19"}'in prefix[3]
   result=re.match(r"  (\w+):u64",prefix[3])[1]
   call="  "+result+":u64 = call("+",".join((n+"_s",n+"_input",n+"_target",mode))+') {"function":"'+COUNT+'"}'
   lines=[call]+lines[4:];count_sites[n]=dict(original_complete_prefix="\n".join(prefix)+"\n",replacement=call+"\n")
  if n in carry:lines[-1]=with_mode(lines[-1],mode)
  pieces.append("block "+n+"("+params+")\n"+"\n".join(lines)+"\n")
 assert len(count_sites)==8
 helper="".join(pieces)+"end\n"
 wrappers={}
 for n,mode in MODES.items():
  h=old[n].splitlines()[0];params=re.match(r"fn \w+\(([^()]*)\)",h)[1]
  actuals=[p.split(":")[0]for p in params.split(",")]
  wrappers[n]=h+"\nblock start("+params+")\n"+'  shared_cascade_mode:u64 = const() {"value":'+str(mode)+'}\n'+\
   "  shared_cascade_result:u64 = call("+",".join(actuals+["shared_cascade_mode"])+') {"function":"'+SHARED+'"}\n  ret(shared_cascade_result)\nend\n'
 result=owner;edits=[]
 def splice(before,after,kind):
  nonlocal result
  assert before and result.count(before)==1,(kind,result.count(before))
  at=result.index(before);edits.append(dict(offset=at,before=before,after=after,kind=kind))
  result=result[:at]+after+result[at+len(before):]
 for n in MODES:splice(old[n],wrappers[n],"whole_function:"+n)
 ex=result.splitlines()[1];assert ex.startswith("exports(")and ex.endswith(")")
 splice(ex,ex[:-1]+","+SHARED+","+COUNT+")","append_two_owner_exports")
 for name,text in((SHARED,helper),(COUNT,COUNT_TEXT)):
  edits.append(dict(offset=len(result),before="",after=text,kind="append_helper:"+name));result+=text
 reverse=result
 for e in reversed(edits):
  at=e["offset"];assert reverse[at:at+len(e["after"])]==e["after"]
  reverse=reverse[:at]+e["before"]+reverse[at+len(e["after"]):]
 assert reverse==owner
 return result,dict(whole_before=owner,whole_after=result,edits=edits,before_functions=old,after_functions=wrappers,
  new_functions={SHARED:helper,COUNT:COUNT_TEXT},modes=MODES,mode_carried_blocks=carry,
  count_sites=count_sites,complete_forward_reverse_equal=True)
