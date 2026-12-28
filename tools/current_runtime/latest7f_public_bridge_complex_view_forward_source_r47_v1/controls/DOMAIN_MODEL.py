"""Exact HIA block projections for current half and new low-complex domains.
Terminal cuts are explicit selector boundaries, not native Owner qualification.
The unchanged typed interpreter executes all projected arithmetic and pure helpers.
"""
import hashlib,itertools,json,re,types
MASK=(1<<64)-1
VM_ID=dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def whole(raw):
 result={}
 for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw.decode(),re.M|re.S):
  need(m[1]not in result,"unique whole function");result[m[1]]=m[0]
 return result
def block(body,name):
 m=re.search(r"^block "+re.escape(name)+r"\([^\n]*\)\n.*?(?=^block |^end\n)",body,re.M|re.S)
 need(m is not None,"whole block "+name);return m[0]
def header(body,name):return block(body,name).splitlines(True)[0]
def params(head):return re.fullmatch(r"block \w+\(([^\n]*)\)\n",head)[1]
def projection(body,kind):
 labels={"classifier":("gradfn_classify",),"sg":("sg_fields","sg_half_gate","sg_half_origin"),"ax":("ax_fields","ax_half_gate","ax_half_layout"),"offset":("sg_offset",)}[kind]
 returns={"classifier":"u64,u64,u64","sg":"u64","ax":"u64","offset":"u64,u64"}[kind]
 name="_union_projection_"+kind;result="fn "+name+"("+params(header(body,labels[0]))+") -> ("+returns+") effects(read,write,trap) entry("+labels[0]+")\n"+"".join(block(body,n)for n in labels);cuts={}
 if kind!="classifier":
  terminal={"sg":"sg_offset","ax":"ax_hold","offset":"sg_presence"}[kind]
  accepted=header(body,terminal)+'  projection_yes:u64 = const() {"value":1}\n'
  if kind=="offset":
   value=params(header(body,terminal)).split(",")[-1].split(":")[0];need(value=="op_offset","explicit quotient")
   accepted+="  ret(projection_yes,"+value+")\n"
  else:accepted+="  ret(projection_yes)\n"
  rejected=header(body,"gradfn_unsupported")+'  projection_no:u64 = const() {"value":0}\n'
  rejected+="  ret(projection_no,projection_no)\n"if kind=="offset"else"  ret(projection_no)\n"
  result+=accepted+rejected;cuts={terminal:accepted,"gradfn_unsupported":rejected}
 result+="end\n";return name,result,dict(selected_blocks={n:block(body,n)for n in labels},explicit_cuts=cuts,projection=pin(result))
def verify(runtime_raw,union_raw,original_spec_raw,vm_raw):
 S=json.loads(union_raw);O=json.loads(original_spec_raw)
 need(pin(runtime_raw)==ident(S["parent_runtime"]),"whole current runtime")
 need(pin(original_spec_raw)==ident(S["original_owner_query_spec"]),"whole original complex component")
 need(pin(vm_raw)==VM_ID,"whole typed interpreter")
 F=whole(runtime_raw);need(len(F)==4456,"current function population")
 for n,r in S["functions"].items():
  need(F[n]==r["before"]["text"]and pin(F[n])==ident(r["before"]),"whole actual before");t=F[n]
  for e in r["exact_edits"]:need(e["before"]and t.count(e["before"])==1,"unique forward");t=t.replace(e["before"],e["after"],1)
  need(t==r["after"]["text"]and pin(t)==ident(r["after"]),"whole resolved after")
  for e in reversed(r["exact_edits"]):need(e["after"]and t.count(e["after"])==1,"unique reverse");t=t.replace(e["after"],e["before"],1)
  need(t==F[n],"whole reverse")
 B=types.ModuleType("_original_union_read_vm");exec(compile(vm_raw,"SOURCE_MODEL.original.py","exec"),B.__dict__)
 contexts={};projections={}
 for kind,name in (("classifier","capacity_graph_classification_shared_r46_v1"),("sg","native_f32_owned_graph_query_r46_v1"),("ax","native_f32_owned_graph_query_r46_v1"),("offset","native_f32_owned_graph_query_r46_v1")):
  for version,body in(("current",S["functions"][name]["before"]["text"]),("union",S["functions"][name]["after"]["text"]),("original_complex",O["functions"][name]["after"]["text"])):
   pname,pbody,proof=projection(body,kind);functions=dict(F);functions[pname]=pbody;contexts[kind,version]=(pname,functions,{})
   projections[kind+"/"+version]=dict(whole_function=pin(body),**proof)
 all_helpers=set()
 class VM(B.VM):
  def __init__(self,context,state):
   self.target,self.functions,self.cache=context;self.memory=bytearray();self.steps=0;self.calls={};self.reads=0;self.trace=[];self.call_trace=[]
   self.words={10000:state["rank"],10032:state["requires"],10040:state["kind"],10056:state.get("mask",0),10176:state["origin"],10232:state.get("offset",0),10304:state["live"],10320:state["birth"],10576:state["dtype"],10664:state["flags"]}
  def call(self,name,args):
   self.call_trace.append([name,list(args)]);all_helpers.add(name)
   if name=="dptr":
    need(pin(self.functions[name])==B.PRIMITIVES["dptr"]and args==[1,11],"descriptor-address cutpoint");self.trace.append([name,list(args),10000]);return 10000
   if name=="getw"or name.startswith("r43_local_getw_"):
    canonical=re.sub(r"^fn \w+\(","fn getw(",self.functions[name],count=1)
    need(pin(canonical)==B.PRIMITIVES["getw"]and len(args)==2 and args[0]==1 and args[1]in self.words,"bounded pinned u64 read")
    value=self.words[args[1]];self.trace.append([name,list(args),value]);return value
   return super().call(name,args)
 def run(kind,version,state):
  v=VM(contexts[kind,version],state)
  if kind=="classifier":args=[1,11,state["kind"],state["dtype"],state["origin"],state.get("rebased",False),state["rank"]]
  elif kind=="sg":args=[1,1,0,96,0,11]
  elif kind=="ax":args=[1,1,0,96,0,10000,state["kind"],5]
  else:args=[1,1,0,96,0,11,10000,state["rank"],state["birth"],state["dtype"]]
  answer=v.call(v.target,args);need(v.memory==bytearray(),"no data writes")
  return dict(value=list(answer)if isinstance(answer,tuple)else answer,primitive_trace=v.trace,calls=v.call_trace,steps=v.steps)
 def state(rank,dtype,**values):
  r=dict(rank=rank,dtype=dtype,kind=44,live=1,requires=1,birth=1,flags=1,origin=111,mask=0,rebased=False,offset=0);r.update(values);return r
 records=[];counts={};added_classifier=0
 def record(group,s,old,new,comparison):
  records.append(dict(group=group,state=s,current=old,candidate=new,comparison=comparison));counts[group]=counts.get(group,0)+1
 ranks=(0,1,4,5,6,64,65,MASK);dtypes=(0,1,3,4,5,6,7,8,9,13,17,MASK);origins=(0,110,111,112,113,114,144,MASK)
 cases=[state(r,d,origin=o,rebased=b)for r,d,o,b in itertools.product(ranks,dtypes,origins,(False,True))]
 cases +=[state(r,d,kind=q,origin=112,mask=int(q==64))for r,d,q in itertools.product(ranks,(0,4,5,6,7,8),(0,1,2,3,4,6,7,10,17,20,21,43,48,64,65,64162))]
 for s in cases:
  old=run("classifier","current",s);new=run("classifier","union",s);added=s["dtype"]in(7,8)and s["rank"]<=4 and s["kind"]==44
  need(old["primitive_trace"]==new["primitive_trace"],"classifier primitive trace")
  if added:
   expected=run("classifier","original_complex",s);need(new["value"]==expected["value"]and new["primitive_trace"]==expected["primitive_trace"],"original low-complex complete predicate")
   added_classifier+=int(old["value"]!=new["value"]);comparison="original complex low-rank predicate"
  else:need(old["value"]==new["value"],"existing classifier results");comparison="current predicate and primitive trace"
  record("classifier",s,old,new,comparison)
 gates=[state(r,d,origin=o)for r,d,o in itertools.product(ranks,dtypes,(0,111,112,113,114,MASK))]
 for r,d in itertools.product((0,4,5,64),(0,4,5,6,7,8)):
  for field in("kind","live","requires","birth","flags"):
   for value in(0,2,MASK):gates.append(state(r,d,**{field:value}))
 gates=list({json.dumps(s,sort_keys=True):s for s in gates}.values())
 for kind in("sg","ax"):
  for s in gates:
   old=run(kind,"current",s);new=run(kind,"union",s);dt=s["dtype"];rank=s["rank"]
   common=s["kind"]==44 and s["live"]==1 and s["requires"]==1 and s["birth"]!=0
   if kind=="sg":expected=common and rank<=64 and(dt in(0,4)or(dt in(5,6,7,8)and rank<=4 and s["origin"]==111 and s["flags"]==1))
   else:expected=common and(dt in(0,4)or(dt in(5,6)and rank<=64 and s["flags"]==1)or(dt in(7,8)and rank<=4 and s["flags"]==1))
   need(new["value"]==int(expected),"independent complete gate expectation")
   if dt not in(7,8):
    need(old["value"]==new["value"]and old["primitive_trace"]==new["primitive_trace"],"all old dtype return/read paths preserved");comparison="current complete gate and primitive trace"
   elif rank<=4:
    prior=run(kind,"original_complex",s);need(prior["value"]==new["value"]and prior["primitive_trace"]==new["primitive_trace"],"original low-complex gate/read sequence");comparison="original low-complex gate and primitive trace"
   else:
    need(old["value"]==new["value"]==0,"high complex remains rejected")
    need(new["primitive_trace"][:len(old["primitive_trace"])]==old["primitive_trace"],"extra highcomplex reads have original prefix")
    comparison="high complex rejected; explicit extra read-only rank/flag checks"
   record(kind,s,old,new,comparison)
 widths={0:4,4:8,5:2,6:2,7:8,8:16}
 for dt,offset in itertools.product(widths,(0,1,2,3,4,6,7,8,15,16,24,31,32,(1<<63)-1,1<<63,MASK)):
  s=state(4,dt,offset=offset);old=run("offset","current",s);new=run("offset","union",s)
  okay=offset<(1<<63)and offset%widths[dt]==0;expected=[1,offset//widths[dt]]if okay else[0,0]
  need(new["value"]==expected,"actual component-width offset arithmetic")
  reference=old if dt in(0,4,5,6)else run("offset","original_complex",s)
  need(reference["value"]==new["value"]and reference["primitive_trace"]==new["primitive_trace"],"offset complete return/read preservation")
  record("offset",s,old,new,"same old-width result or original complex-width result; pinned dtype_width is pure")
 mutations=[]
 def mutation(kind,label,find,replace,s):
  name="capacity_graph_classification_shared_r46_v1"if kind=="classifier"else"native_f32_owned_graph_query_r46_v1"
  raw=S["functions"][name]["after"]["text"];need(raw.count(find)==1,"unique negative-control span")
  body=raw.replace(find,replace,1);pn,pb,pr=projection(body,kind);functions=dict(F);functions[pn]=pb;contexts[kind,"mutant"]=(pn,functions,{})
  baseline=run(kind,"union",s);changed=run(kind,"mutant",s)
  need(changed["value"]!=baseline["value"],"negative control detected "+label)
  mutations.append(dict(name=label,state=s,baseline=baseline["value"],mutated=changed["value"],source=pin(body)))
 mutation("classifier","complex-rank-gate-lost","cxg_complex_inline:bool = bool.and(cad_class_complex,half_gcl_inline)","cxg_complex_inline:bool = bool.or(cad_class_complex,half_gcl_inline)",state(5,7,origin=112))
 mutation("classifier","high-half-domain-lost",'high_gcl_max:u64 = const() {"value":64}','high_gcl_max:u64 = const() {"value":4}',state(5,5,origin=112))
 mutation("classifier","shared-half-six-corrupted",'half_gcl_last:u64 = const() {"value":6}','half_gcl_last:u64 = const() {"value":8}',state(0,0,kind=3))
 mutation("ax","high-complex-axes-admitted",'cxq_complex_limit:u64 = const() {"value":4}','cxq_complex_limit:u64 = const() {"value":64}',state(5,7))
 mutation("ax","high-half-axes-rejected",'al_rank_limit:u64 = const() {"value":64}','al_rank_limit:u64 = const() {"value":4}',state(5,5))
 mutation("sg","high-complex-asstrided-admitted","hg_low:bool = compare.le(sg_tmp_60,sg_tmp_76)",'hg_low:bool = const() {"value":true}',state(5,7))
 mutation("offset","c128-width-confused",'sg_tmp_98:u64 = call(sg_offset_dtype) {"function":"dtype_width"}','sg_tmp_98:u64 = const() {"value":8}',state(4,8,offset=8))
 mutation("ax","view-flags-lost","al_valid:bool = bool.and(al_low,al_tracked)","al_valid:bool = bool.or(al_low,al_tracked)",state(4,7,flags=0))
 local=S["functions"]["normalization_cast_local_r46_v1"];tail=local["after"]["text"][local["after"]["text"].index("block cast_ad_local("):]
 need(local["before"]["text"].split("\n",1)[1]==tail,"entire current local validation tail unchanged")
 primitive={n:dict(pin(F[n]),whole_utf8=F[n])for n in sorted(all_helpers)if n in F}
 encoded=(json.dumps(records,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
 report=dict(schema="r47.latest-half-lowcomplex-domain-model.v1",status="PASS_EXACT_BLOCK_DOMAIN_AND_TRACE_MODEL_ONLY",parent_runtime=pin(runtime_raw),union_spec=pin(union_raw),original_spec=pin(original_spec_raw),interpreter=pin(vm_raw),control_counts=counts,total_controls=len(records),added_classifier_results=added_classifier,negative_controls=mutations,full_records=pin(encoded),projections=projections,complete_executed_helpers=primitive,local_entire_original_validation_tail_preserved=True,old_half_domain_outputs_and_read_traces_preserved=True,new_complex_view_rank_maximum=4,high_complex_view_domain_not_added=True,compiler_executed=False,native_executed=False,native_Owner_qualification=None)
 return report,encoded
