"""Bounded execution of pinned HIA predicates; no native or whole-graph qualification."""
import copy,hashlib,json,pathlib,re,sys
MAX=(1<<64)-1
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 b=pathlib.Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def write(p,b):
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def parse(body):
 lines=body.splitlines();entry=re.search(r" entry\(([^)]+)\)$",lines[0])[1];blocks={}
 for line in lines[1:]:
  if line.startswith("block "):
   m=re.fullmatch(r"block (\w+)\((.*)\)",line);name=m[1];args=[x.split(":")[0]for x in m[2].split(",")]if m[2]else[];assert name not in blocks;blocks[name]=(args,[])
  elif line=="end":break
  else:blocks[name][1].append(line)
 return entry,blocks
class Machine:
 def __init__(self,bodies,state):self.bodies={n:parse(t)for n,t in bodies.items()};self.state=state;self.mem=state["memory"];self.calls=[];self.steps=0
 def invoke(self,name,args,start=None):
  self.calls.append(name)
  if name=="dptr":return args[1]*1024
  if name in("getw","selfmul_getw_capacity_pub4_v1"):return self.mem.get(args[1],0)
  if name=="valid":return int(self.state["root_valid"] and self.mem.get(args[1]*1024+304)==1)
  if name=="rankn_descriptor_valid":return int(self.state["live_descriptor"])
  if name=="rankn_shape_base":
   assert self.mem[args[1]*1024]<=4
   return args[1]*1024+96
  if name=="so_slot_at":return 100000+args[1]*4096+args[2]*32
  if name=="so_uget":
   if args[1]==16:return self.state["slot_count"]
   assert args[1]==100000+4096+2*32
   return self.state["generation"]
  if name=="so_slot_lookup":
   token=args[2];slot=token&16777215;kind=(token>>24)&255;gen=token>>32
   return 50000 if slot==2 and kind==args[1]==1 and gen==self.state["generation"]else 0
  entry,blocks=self.bodies[name];current=start or entry;values=list(args)
  while True:
   self.steps+=1;assert self.steps<20000
   params,lines=blocks[current];assert len(params)==len(values);env=dict(zip(params,values))
   def vals(t):return [env[x]for x in t.split(",")]if t else[]
   for line in lines:
    if " = "in line:
     m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);assert m,line
     dest,typ,op,argstr,extra=m.groups();a=vals(argstr);meta=json.loads(extra)if extra else{}
     if op=="const":v=meta["value"]
     elif op=="call":v=self.invoke(meta["function"],a)
     elif op.startswith("compare."):v={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1]}[op.split(".")[1]]()
     elif op=="bool.and":v=bool(a[0]and a[1])
     elif op=="bool.or":v=bool(a[0]or a[1])
     elif op=="bit.or":v=a[0]|a[1]
     elif op=="bit.and":v=a[0]&a[1]
     elif op=="select":v=a[1]if a[0]else a[2]
     elif op.startswith("int."):
      action=op.split(".")[1];checked=op.endswith(".checked")
      if action in("shr","shl"):assert 0<=a[1]<64
      v={"add":lambda:a[0]+a[1],"sub":lambda:a[0]-a[1],"mul":lambda:a[0]*a[1],"shr":lambda:a[0]>>a[1],"shl":lambda:a[0]<<a[1]}[action]()
      if checked:assert 0<=v<=MAX
      v&=MAX
     else:raise AssertionError(op)
     assert dest not in env;env[dest]=v
    elif line.startswith("  ret("):return env[line[6:-1]]
    elif line.startswith("  jump "):
     m=re.fullmatch(r"  jump (\w+)\((.*)\)",line);current=m[1];values=vals(m[2]);break
    elif line.startswith("  branch "):
     m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);assert m,line
     current,raw=(m[2],m[3])if env[m[1]]else(m[4],m[5]);values=vals(raw);break
    elif line.strip():raise AssertionError(line)
   else:raise AssertionError("unterminated block")
def baseline(rank,kind):
 dims=[2,3,1,1][:rank];count=1
 for x in dims:count*=x
 mem={0:0,8:5}
 for n in range(1,5):mem[n*1024]=rank;mem[n*1024+8]=count;mem[n*1024+304]=1;mem[n*1024+320]=n
 for n in(1,2,3):
  for i,x in enumerate(dims):mem[n*1024+96+i*8]=x
  mem[n*1024+32]=1;mem[n*1024+216]=100;mem[n*1024+224]=7
 mem[1024+208]=1;mem[1024+88]=1;mem[1024+200]=1;mem[1024+240]=1
 for off,v in {40:kind,48:1,72:1,192:(1<<32)|(1<<24)|2,208:1,408:1}.items():mem[2048+off]=v
 for off,v in {40:43,48:2,72:1,216:200}.items():mem[3072+off]=v
 mem[4096+192]=(2<<32)|(1<<24)|2;mem[4096+200]=1;mem[4096+240]=1
 return dict(memory=mem,generation=2,slot_count=2,root_valid=True,live_descriptor=False)
def cases(rank,kind):
 yield "retired_with_reused_public_slot",baseline(rank,kind),1,0
 s=baseline(rank,kind);s["live_descriptor"]=True;s["memory"][2048+200]=1;s["memory"][2048+240]=1
 yield "existing_live_descriptor",s,1,1
 zero_fields=(56,80,200,240,400,576,600,616,640,648,656,664)
 one_fields=(32,72,304,408)
 changes=[("forbidden_"+str(o),2048+o,1)for o in zero_fields]
 changes +=[("required_"+str(o)+"_"+str(v),2048+o,v)for o in one_fields for v in(0,2)]
 changes +=[("no_birth",2048+320,0),("no_incoming",2048+208,0),("overcounted_incoming",2048+208,2),("oversized_incoming",2048+208,1<<32),("wrong_leaf_count",2048+88,1),("count_cap",2048+8,16777217),("no_parent",2048+48,0),("self_parent",2048+48,2),("unsupported_kind",2048+40,43),("high_rank",2048,5),("invalid_token",2048+192,0),("future_token",2048+192,(3<<32)|(1<<24)|2),("zero_generation",2048+192,(1<<24)|2),("wrong_token_kind",2048+192,(1<<32)|(2<<24)|2),("slot_outside_table",2048+192,(1<<32)|(1<<24)|3),("parent_dtype",1024+576,4),("untracked_parent",1024+32,0),("parent_count",1024+8,999),("parent_storage",1024+216,101),("parent_version",1024+224,8),("parent_offset",1024+232,8),("child_rank",3072,rank+1),("dirty_status",0,5)]
 if rank:changes.append(("child_shape",3072+96+8*(rank-1),9))
 for label,address,value in changes:
  s=baseline(rank,kind);s["memory"][address]=value;yield label,s,0,0
 for label,key,value in(("token_is_live","generation",1),("dead_parent","root_valid",False),("no_slot","slot_count",1)):
  s=baseline(rank,kind);s[key]=value;yield label,s,0,0
 s=baseline(rank,kind)
 for off,v in {32:1,40:43,48:2,72:1}.items():s["memory"][4096+off]=v
 yield "unrecorded_extra_graph_edge",s,0,0
def run(bodies,state):
 before=copy.deepcopy(state);m=Machine(bodies,state);v=m.invoke("normalization_cast_local_r46_v1",[0,3],start="cast_ad_parent");assert state==before
 return v,dict(steps=m.steps,calls=sorted(set(m.calls)))
def main():
 q=json.load(sys.stdin);r=json.loads(read(q["functions"]));spec=json.loads(read(q["candidate"]))
 old={n:x["body_utf8"]for n,x in r["functions"].items()}
 for n,x in r["functions"].items():assert pin(x["body_utf8"].encode())==x["original"]
 assert old[spec["function"]]==spec["whole_before"]
 new=dict(old);new[spec["function"]]=spec["whole_after"];rows=[]
 for rank in range(5):
  for kind in(10,16,44,48):
   for label,state,want,oldwant in cases(rank,kind):
    a,at=run(new,state);b,bt=run(old,state);assert(a,b)==(want,oldwant),(rank,kind,label,a,b,want,oldwant)
    rows.append(dict(rank=rank,kind=kind,fault=label,state=state,expected=want,actual=a,old_expected=oldwant,old_actual=b,trace=at,old_trace=bt))
 mutants=[]
 edits=[("row_binding", "cast_retired_view_metadata_r48_v1",'row_bound_zero:bool = compare.eq(f_row_bound,fz)','row_bound_zero:bool = compare.eq(fz,fz)',"forbidden_240"),
 ("retired_token","cast_retired_view_metadata_r48_v1",'token_retired:bool = compare.eq(retired_token,rone)','token_retired:bool = compare.eq(rone,rone)',"token_is_live"),
 ("exact_shape",spec["function"],'cadsame_v:u64 = call(cadsame_s,cadsame_n,cadsame_parent) {"function":"rankn_cast_ad_shape_equal_r46_v1"}','cadsame_v:u64 = const() {"value":1}',"child_shape")]
 for name,fn,b,a,fault in edits:
  altered=dict(new);assert altered[fn].count(b)==1;altered[fn]=altered[fn].replace(b,a,1)
  row=next(x for x in rows if x["rank"]==2 and x["kind"]==10 and x["fault"]==fault)
  got,trace=run(altered,row["state"]);assert got==1 and row["expected"]==0,name
  mutants.append(dict(name=name,function=fn,before=b,after=a,case=dict(rank=2,kind=10,fault=fault),mutant_result=got,correct_result=0,detected=True,trace=trace))
 out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 rr=write(out/"COMPLETE_BOUNDARY_CASES.json",enc(rows));mr=write(out/"COMPLETE_REJECTION_CONTROLS.json",enc(mutants))
 report=dict(status="PASS_BOUNDED_RETIRED_VIEW_PARENT_CONTROL_ONLY",cases=len(rows),new_accepted=sum(x["actual"]for x in rows),old_accepted=sum(x["old_actual"]for x in rows),rejection_mutants=len(mutants),all_memory_unchanged=True,pinned_functions=q["functions"],candidate=q["candidate"],complete_cases=rr,rejection_controls=mr,external_model=["read-only private descriptor words","Owner slot generation and lookup","already admitted live descriptor result","already admitted parent validity","inline rank <=4 shape base"],native_executed=False,compiler_executed=False,full_SOURCE_admission=None)
 h=write(out/"REPORT.json",enc(report));print(json.dumps(h),flush=True)
main()
