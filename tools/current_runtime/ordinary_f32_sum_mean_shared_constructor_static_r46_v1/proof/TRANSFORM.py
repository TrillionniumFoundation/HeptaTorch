import hashlib,re
HELPER="capacity_f32_sd_reduce_tensor_body_r46_v1"
EXPECTED={
 "sd_sum_tensor":(3513,"4eeaa2735a217452bfdaf90ff3d3b143e0a5095446e0e418f644f654ba6941c0"),
 "sd_mean_tensor_r46_v1":(3524,"e4651fa040cc7c32fb4640c69f14774b82b964bca93d8309ee2faa1f9df80993"),
}
KINDS={"sd_sum_tensor":47,"sd_mean_tensor_r46_v1":63324}
MODE={n:"sd_kind_"+n for n in("b0","b2","b4","b6","b8","b10","b12","b14","b16")}
def body(text,name):
 m=re.search(r"(?m)^fn "+re.escape(name)+r"\([^\n]*entry\([^\n]*\)\n.*?^end\n",text,re.S)
 assert m,name
 return m.group(0)
def transform(owner):
 assert HELPER not in owner
 old={n:body(owner,n)for n in EXPECTED}
 for n,b in old.items():
  raw=b.encode();assert(len(raw),hashlib.sha256(raw).hexdigest())==EXPECTED[n]
 assert old["sd_mean_tensor_r46_v1"].replace("sd_mean_tensor_r46_v1","sd_sum_tensor").replace('"value":63324','"value":47')==old["sd_sum_tensor"]
 h=old["sd_sum_tensor"].replace("fn sd_sum_tensor(","fn "+HELPER+"(",1).replace("v6:u64) ->","v6:u64,sd_kind_b0:u64) ->",1)
 lines=[];block=None;removed=0;carried=[]
 for line in h.splitlines():
  m=re.fullmatch(r"block (\w+)\(([^()]*)\)",line)
  if m:
   block=m[1]
   if block in MODE:
    line="block "+block+"("+m[2]+","+MODE[block]+":u64)";carried.append(block)
  elif line=='  v233:u64 = const() {"value":47}':
   assert block=="b16";removed+=1;continue
  elif block=="b16"and'{"function":"record"}'in line:
   assert line=='  v234:u64 = call(v216,v227,v233,v223,v231) {"function":"record"}'
   line=line.replace("v233",MODE[block])
  elif line.startswith(("  branch ","  jump ")):
   def edge(m):
    d,args=m.groups()
    if d not in MODE:return m.group(0)
    assert block in MODE
    return d+"("+args+(","if args else"")+MODE[block]+")"
   line=re.sub(r"\b(b\d+)\(([^()]*)\)",edge,line)
  lines.append(line)
 assert removed==1 and carried==list(MODE)
 helper="\n".join(lines)+"\n"
 wrappers={}
 for n,kind in KINDS.items():
  header=old[n].splitlines()[0];params=re.match(r"fn \w+\(([^()]*)\)",header)[1]
  wrappers[n]=header+"\nblock b0("+params+")\n"+'  v7:u64 = const() {"value":'+str(kind)+'}\n'+\
   '  v8:u64 = call(v0,v1,v2,v3,v4,v5,v6,v7) {"function":"'+HELPER+'"}\n  ret(v8)\nend\n'
 result=owner;edits=[]
 def splice(before,after,kind):
  nonlocal result
  assert before and result.count(before)==1,(kind,result.count(before))
  at=result.index(before);edits.append(dict(offset=at,before=before,after=after,kind=kind))
  result=result[:at]+after+result[at+len(before):]
 for n in KINDS:splice(old[n],wrappers[n],"whole_function:"+n)
 ex=result.splitlines()[1];assert ex.startswith("exports(")and ex.endswith(")")
 splice(ex,ex[:-1]+","+HELPER+")","append_one_owner_export")
 edits.append(dict(offset=len(result),before="",after=helper,kind="append_one_helper"))
 result+=helper
 reverse=result
 for e in reversed(edits):
  at=e["offset"];assert reverse[at:at+len(e["after"])]==e["after"]
  reverse=reverse[:at]+e["before"]+reverse[at+len(e["after"]):]
 assert reverse==owner
 return result,dict(whole_before=owner,whole_after=result,edits=edits,before_functions=old,after_functions=wrappers,new_helper=helper,kinds=KINDS,mode_parameters=MODE,complete_forward_reverse_equal=True)
