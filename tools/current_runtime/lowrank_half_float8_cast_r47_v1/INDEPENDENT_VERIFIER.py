"""Independent bounded control-flow checks for half/BF16 ToCopy Float8 outputs.

This verifies scope, unchanged old call traces, and exact delegation to the
existing numerical conversion helper. Native numerical qualification remains
the unmodified 318-case observer/comparer.
"""
import itertools,json,re
MASK=(1<<64)-1
DTYPES=tuple(range(20))+(MASK,)
REAL=(0,4,5,6)
FP8=(14,15,16,17)
def require(x,m):
 if not x:raise ValueError(m)
def blocks(raw):
 text=raw.decode()if isinstance(raw,bytes)else raw
 head=text.splitlines()[0]
 require(head.startswith("fn ")and text.endswith("\nend\n"),"complete HIA body")
 entry=re.search(r" entry\((\w+)\)$",head).group(1)
 items={}
 for m in re.finditer(r"(?m)^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |\nend\n)",text):
  name,params,body=m.groups();require(name not in items,"unique block")
  ps=[x.split(":")[0]for x in params.split(",")if x]
  items[name]=(ps,[x.strip()for x in body.splitlines()if x.strip()])
 require(entry in items,"entry block")
 return entry,items
def operation(line,env,call):
 m=re.fullmatch(r"(\w+):(?:u64|bool|mutbuf|buf) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
 require(m is not None,"supported independent operation: "+line)
 dst,op,params,meta=m.groups();a=[env[x]for x in params.split(",")if x];at=json.loads(meta)if meta else{}
 if op=="const":v=at["value"]
 elif op=="call":v=call(at["function"],a)
 elif op.startswith("compare."):
  v={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[op[8:]]()
 elif op=="bool.and":v=bool(a[0]and a[1])
 elif op=="bool.or":v=bool(a[0]or a[1])
 elif op=="bool.not":v=not a[0]
 elif op=="select":v=a[1]if a[0]else a[2]
 elif op in("int.add.wrap","int.add.checked"):v=(a[0]+a[1])&MASK
 elif op in("int.sub.wrap","int.sub.checked"):v=(a[0]-a[1])&MASK
 elif op in("int.mul.wrap","int.mul.checked"):v=(a[0]*a[1])&MASK
 elif op=="bit.xor":v=a[0]^a[1]
 elif op=="bit.or":v=a[0]|a[1]
 elif op=="bit.and":v=a[0]&a[1]
 else:raise ValueError("unsupported independent operation "+op)
 env[dst]=v
def run(raw,args,call,stop=()):
 label,bs=blocks(raw);values=list(args)
 for _ in range(10000):
  require(label in bs,"defined edge target");names,lines=bs[label]
  require(len(names)==len(values),"edge arity");env=dict(zip(names,values))
  if label in stop:return("block",label,values)
  for line in lines:
   if line.startswith("ret("):return("ret",[env[x]for x in line[4:-1].split(",")if x])
   if line.startswith("jump "):
    m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line);require(m is not None,"jump syntax")
    label=m[1];values=[env[x]for x in m[2].split(",")if x];break
   if line.startswith("branch "):
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);require(m is not None,"branch syntax")
    label=m[2]if env[m[1]]else m[4];a=m[3]if env[m[1]]else m[5]
    values=[env[x]for x in a.split(",")if x];break
   operation(line,env,call)
  else:raise ValueError("unterminated block")
 raise ValueError("bounded verifier exceeded control-flow bound")
def check_public(before,after):
 total=0
 for sd,td,rank,mode,ok in itertools.product(DTYPES,DTYPES,(0,1,4,5,64,MASK),(0,1,2,MASK),(0,1)):
  def call(n,a):
   if n=="valid":return ok
   if n=="dptr":return 10000
   if n=="getw":return sd if a[1]==10576 else rank
   raise ValueError("unexpected public scope call "+n)
  b=run(before,[0,1,td,mode],call,("refresh","previous"))
  a=run(after,[0,1,td,mode],call,("refresh","previous"))
  selected=ok==1 and rank<=4 and mode<=1 and(((sd in(0,4))and(td in(0,4)))or(sd in(5,6)and td in REAL+FP8))
  expected=("block","refresh")if selected else(("block","previous")if ok==1 else("ret",[0]))
  require(a[:2]==expected,"public route scope mismatch")
  if not(sd in(5,6)and td in FP8 and rank<=4 and mode<=1 and ok==1):require(a==b,"old public route changed")
  total+=1
 return total
def allocation_trace(raw,dt,req,private,made):
 calls=[]
 def call(n,a):
  calls.append((n,a))
  if n=="dptr":return a[1]*1024
  if n=="getw":return 2
  if n=="typed_descriptor":return made
  if n=="putw":return a[2]
  raise ValueError("unexpected allocator call "+n)
 result=run(raw,[0,2,dt,req,private],call)
 return result,calls
def check_allocation(before,after):
 total=0
 for dt,req,private,made in itertools.product(DTYPES,(0,1,2,MASK),(0,1,2),(0,9)):
  b=allocation_trace(before,dt,req,private,made);a=allocation_trace(after,dt,req,private,made)
  td=[v for n,v in a[1]if n=="typed_descriptor"];require(len(td)==1,"one original allocation")
  enable=dt in FP8 and req==1
  require(td[0]==[0,2,2144,0 if enable else req,1,dt],"exact allocation arguments")
  puts=[v for n,v in a[1]if n=="putw"]
  expected=[]
  if made and enable:expected.append([0,made*1024+32,1])
  if made and private==1:expected.append([0,made*1024+200,0])
  require(puts==expected,"allocator write scope/order")
  require(a[0]==("ret",[made]),"allocation result unchanged")
  if not enable:require(a==b,"old allocator call trace changed")
  total+=1
 return total
def copy_trace(raw,sd,td,count,source_count,neg):
 calls=[]
 widths={0:4,4:8,5:2,6:2,14:1,15:1,16:1,17:1}
 def call(n,a):
  calls.append((n,a))
  if n=="dptr":return a[1]*1024
  if n=="getw":
   return {1024+576:sd,2048+576:td,1024+8:source_count,2048+8:count}[a[1]]
  if n=="dtype_width":return widths.get(a[0],0)
  if n=="tget":return (a[2]*53+0x123456)&MASK
  if n=="normalization_cast_word_r46_v1":return (a[2]+100*a[0]+a[1])&MASK
  if n=="rankn_to_copy_value":return (a[1]+100*a[2]+a[3])&MASK
  if n=="taddr":return 9000+a[2]*widths[td]
  if n=="typed_store":return 1
  if n=="terror":return 0
  raise ValueError("unexpected copy call "+n)
 result=run(raw,[0,2,1,neg],call)
 return result,calls
def check_copy(before,after):
 old_count=0;new_count=0
 for sd,td,count,neg in itertools.product(REAL,REAL,(0,1,3),(0,1,2)):
  for sc in(count,count+1):
   require(copy_trace(before,sd,td,count,sc,neg)==copy_trace(after,sd,td,count,sc,neg),"old copy numerical/call/write trace changed")
   old_count+=1
 for sd,td,count,neg in itertools.product(REAL+FP8,REAL+FP8,(0,1,3),(0,1)):
  if sd not in FP8 and td not in FP8:continue
  result,cs=copy_trace(after,sd,td,count,count,neg)
  require(result==("ret",[1]),"new copy result")
  numeric=[a for n,a in cs if n=="rankn_to_copy_value"]
  require(not any(n=="normalization_cast_word_r46_v1"for n,a in cs),"Float8 must use original generic numerical helper")
  expected=[]
  for i in range(count):
   word=(i*53+0x123456)&MASK
   if td in FP8 and neg==1:
    expected.append([0,word,sd,0,count,i])
    converted=(word+100*sd)&MASK
    expected.append([0,converted^0x80000000,0,td,count,i])
   else:expected.append([0,word,sd,td,count,i])
  require(numeric==expected,"original converter arguments/ordering")
  require(len([1 for n,a in cs if n=="typed_store"])==count,"one store per element")
  new_count+=1
 for sd,td in itertools.product(DTYPES,DTYPES):
  if sd in REAL+FP8 and td in REAL+FP8:continue
  r,cs=copy_trace(after,sd,td,0,0,0)
  require(r==("ret",[0])and [a for n,a in cs if n=="terror"]==[[0,2]],"other copy dtype rejection")
 return dict(old_traces=old_count,Float8_delegation_traces=new_count)
def pure_edit(text,env):
 env=dict(env)
 for line in text.splitlines():
  if line.strip():operation(line.strip(),env,lambda n,a:(_ for _ in()).throw(ValueError("effect in pure predicate")))
 return env
def check_gates(replacements):
 total=0
 simple=[
 ("normalization_cast_selected_r46_v1",0,"v22","half_selected_original","half_selected_type","v32"),
 ("normalization_cast_dense_header_r46_v1",0,"v359","half_header_original","half_header_type","v364"),
 ("normalization_cast_local_r46_v1",0,"v9","half_local_original","half_local_type","v17"),
 ("normalization_cast_local_r46_v1",1,"v187","half_parent_original","half_parent_type","v192"),
 ("capacity_graph_classification_shared_r46_v1",0,"gcl_dtype","gcl_norm_real","gcl_cast_half","gcl_cast_real_or_half")]
 for name,ix,d,a,b,out in simple:
  text=replacements[name]["exact_edits"][ix]["after"]
  for dt,aa,bb in itertools.product(DTYPES,(False,True),(False,True)):
   e=pure_edit(text,{d:dt,a:aa,b:bb})
   require(e[out]==(aa or bb or dt in FP8),"pure dtype gate exact domain")
   total+=1
 owned=[
 ("native_f32_graph_external_owner_r46_v1",0,"life_owner_target_x26","life_owner_target_x36_original","half_owner_target_admitted","half_owner_target_low","half_owner_target_tocopy","life_owner_target_x36"),
 ("native_f32_graph_lease_r46_v1",0,"rgl_descriptor_x16","rgl_descriptor_x25_original","half_lease_admitted","half_lease_low","half_lease_tocopy","rgl_descriptor_x25"),
 ("native_f32_owned_graph_query_r46_v1",0,"life_query_public_type_x55","life_query_public_type_x57_original","half_public_admitted","half_public_low","half_public_tocopy","life_query_public_type_x57"),
 ("native_f32_owned_graph_query_r46_v1",1,"real_graph_query_target_x81","real_graph_query_target_x89_original","half_target_admitted","half_target_low","half_target_tocopy","real_graph_query_target_x89"),
 ("native_f32_owned_graph_query_r46_v1",2,"gmv_dtype","gradfn_metadata_validate_x5_original","half_metadata_admitted","half_metadata_low","half_metadata_tocopy","gradfn_metadata_validate_x5")]
 for name,ix,d,a,b,rank,kind,out in owned:
  text=replacements[name]["exact_edits"][ix]["after"]
  for dt,aa,bb,low,cast in itertools.product(DTYPES,(False,True),(False,True),(False,True),(False,True)):
   e=pure_edit(text,{d:dt,a:aa,b:bb,rank:low,kind:cast})
   require(e[out]==(aa or bb or(dt in FP8 and low and cast)),"owned Float8 requires low-rank ToCopy")
   total+=1
 return total
def verify(replacements):
 names=set(replacements)
 expected={"cast_public_to_copy_r48_v1","normalization_cast_selected_r46_v1","normalization_cast_dense_header_r46_v1","normalization_cast_local_r46_v1","normalization_cast_copy_into_r46_v1","normalization_cast_allocate_r46_v1","normalization_cast_seed_r46_v1","native_f32_graph_external_owner_r46_v1","native_f32_graph_lease_r46_v1","native_f32_owned_graph_query_r46_v1","capacity_graph_classification_shared_r46_v1"}
 require(names==expected,"closed eleven-body delta")
 for name,row in replacements.items():
  b=row["before_utf8"];a=row["after_utf8"]
  require(b.splitlines()[0]==a.splitlines()[0],"whole ABI unchanged")
  f=b
  for ed in row["exact_edits"]:
   require(f.count(ed["before"])==1,"unique forward span");f=f.replace(ed["before"],ed["after"],1)
  require(f==a,"all bytes outside declared spans unchanged")
  for ed in reversed(row["exact_edits"]):
   require(f.count(ed["after"])==1,"unique reverse span");f=f.replace(ed["after"],ed["before"],1)
  require(f==b,"whole body reverse")
 def pair(n):return replacements[n]["before_utf8"],replacements[n]["after_utf8"]
 public=check_public(*pair("cast_public_to_copy_r48_v1"))
 alloc=check_allocation(*pair("normalization_cast_allocate_r46_v1"))
 copied=check_copy(*pair("normalization_cast_copy_into_r46_v1"))
 gates=check_gates(replacements)
 seed_b,seed_a=pair("normalization_cast_seed_r46_v1")
 require(seed_b.split("block start(")[0]==seed_a.split("block start(")[0],"all high-rank seed bytes unchanged")
 require('call(fsm_s,fsm_one32,fsm_zero,fsm_dtype,fsm_zero,fsm_zero) {"function":"rankn_to_copy_value"}'in seed_a,"implicit Float8 seed uses original scalar encoding")
 require('{"value":1065353216}'in seed_a,"implicit seed is original numeric one")
 negative=[]
 def rejected(label,fn):
  try:fn()
  except ValueError:negative.append(label)
  else:raise ValueError("negative control accepted "+label)
 b,a=pair("cast_public_to_copy_r48_v1")
 rejected("widen_Float8_to_complex32",lambda:check_public(b,a.replace('fp8_target_first:u64 = const() {"value":14}','fp8_target_first:u64 = const() {"value":13}',1)))
 b,a=pair("normalization_cast_allocate_r46_v1")
 rejected("enable_invalid_requires",lambda:check_allocation(b,a.replace("fp8_alloc_enable:bool = bool.and(fp8_alloc_type,fp8_alloc_req)","fp8_alloc_enable:bool = bool.or(fp8_alloc_type,fp8_alloc_req)",1)))
 b,a=pair("normalization_cast_copy_into_r46_v1")
 rejected("swap_converter_dtype_arguments",lambda:check_copy(b,a.replace("call(fpl_s,fpl_word,fpl_source,fpl_target,fpl_count,fpl_index)","call(fpl_s,fpl_word,fpl_target,fpl_source,fpl_count,fpl_index)",1)))
 return dict(status="PASS_BOUNDED_INDEPENDENT_CONTROL_FLOW",public_routes=public,allocation_traces=alloc,copy_traces=copied,pure_predicate_cases=gates,negative_controls=negative,scope="low-rank half/BF16 source to Float8 ToCopy; original318 native numerical comparison still mandatory",native_executed=False)
