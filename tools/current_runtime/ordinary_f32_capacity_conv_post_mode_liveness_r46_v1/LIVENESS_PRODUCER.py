import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)


import difflib,itertools,re,textwrap
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
NAME="publicinspect_typed_body_v1";MAX=(1<<64)-1
BIND=json.loads(read(q["binding_report"]["path"],q["binding_report"]))
actual={k:read(d["selected_bodies"][NAME]["path"],d["selected_bodies"][NAME]).decode()for k,d in BIND["sources"].items()}
normal={k:read(e["path"],e).decode()for k,e in q["normalized"].items()}
PP=json.loads(read(q["max_parameter"]["path"],q["max_parameter"]));PF=json.loads(read(q["max_pure"]["path"],q["max_pure"]));MA=json.loads(read(q["max_selector"]["path"],q["max_selector"]))
assert actual["maxpool"]==PF["whole_after"] and normal["maxpool"]==PP["before"]
assert PP["after"].count(MA["complete_before"])==1
assert PP["after"].replace(MA["complete_before"],MA["complete_after"])==PF["whole_before"]
assert PF["whole_before"].replace(MA["complete_after"],MA["complete_before"])==PP["after"]
C=types.ModuleType("ce_selector");exec(compile(read(q["selector"]["path"],q["selector"]),q["selector"]["path"],"exec"),C.__dict__)
cb=read(q["selector_before"]["path"],q["selector_before"]);ca=read(q["selector_after"]["path"],q["selector_after"])
cv,cp=C.transform(normal["ce"].encode(),cb,ca);assert cv.decode()==actual["ce"]
Q0=types.ModuleType("original_selector");exec(compile(read(q["selector_original"]["path"],q["selector_original"]),q["selector_original"]["path"],"exec"),Q0.__dict__)
ob=read(q["selector_original_before"]["path"],q["selector_original_before"]);oa=read(q["selector_original_after"]["path"],q["selector_original_after"])
current_after,current_map=Q0.transform(normal["current"].encode(),ob,oa);assert current_after.decode()==actual["current"]
def rename(t,mapping):
 return re.sub(r"\b("+("|".join(map(re.escape,mapping)))+r")\b",lambda m:mapping[m[0]],t)
mn={"gcl_conv_prior_class":"gcl_dropout_previous_class","gcl_conv_prior_prov":"gcl_pool_previous_prov"}
assert rename(ob.decode(),mn)==MA["complete_before"] and rename(oa.decode(),mn)==MA["complete_after"]
# The shared boolean consumed by later Dropout/Neg branches is also explicitly equal.
mi=C._parse(MA["complete_before"]);mo=C._parse(MA["complete_after"]);max_mapping=[]
for lo,hi in [(0,60)]+[(i,i)for i in range(61,80)]+[(80,MAX)]:
 for f32,inline in itertools.product((False,True),repeat=2):
  inp={"gcl_kind":{"symbol":"kind","lo":lo,"hi":hi},"gcl_f32":f32,"gcl_norm_inline_rank":inline,"gcl_piecewise_base_class":{"arbitrary_u64":"class"},"gcl_piecewise_base_prov":{"arbitrary_u64":"provenance"},"gcl_zero":0}
  a,ash=C._execute(mi,inp);b,bsh=C._execute(mo,inp)
  names=("gcl_dropout_previous_class","gcl_pool_previous_prov","gcl_piecewise_inline_f32")
  av={n:a[n]for n in names};bv={n:b[n]for n in names};assert av==bv
  max_mapping.append({"kind_interval":[lo,hi],"F32":f32,"rank_le4":inline,"before":av,"after":bv,"checked_shifts":bsh})
maxmap_pin=put(O/"proofs"/"MAX_SELECTOR_THREE_OUTPUTS.json",enc(max_mapping))
# Reuse the complete original supplied-parameter verifier, without source creation.
pv=read(q["parameter_validator"]["path"],q["parameter_validator"]).decode()
pstart=pv.index("def blocks(f):");pend=pv.index('\nsource_q=q["source_request"]');pcore=pv[pstart:pend]
def parameter_verify(d,label):
 env=dict(globals());env.update({"q":{"projections":{NAME:d},"definitions":{NAME:d["after"]}},"O":O/"parameter-verifications"/label})
 exec(compile(pcore,q["parameter_validator"]["path"]+"#complete-verifier-core","exec"),env)
 return env["projection_pins"][NAME]
original_parameter_proof=parameter_verify(PP,"original-max")
# Reuse the complete original value/effect/control verifier for all blocks.
fv=read(q["pure_validator"]["path"],q["pure_validator"]).decode()
fpre=fv[fv.index("PURE={"):fv.index("\nproofs={}")]
fcore=fv[fv.index(" bh,bb=blocks(before);"):fv.index('\n ep=put(O/"functions"')]
env=dict(globals());exec(compile(fpre+"\ndef verify_pure(before,after):\n"+fcore+"\n return reports\n",q["pure_validator"]["path"]+"#complete-verifier-core","exec"),env)
verify_pure=env["verify_pure"];prior=verify_pure(PF["whole_before"],PF["whole_after"]);assert prior==PF["blocks"]
def edits(a,b):
 aa=a.splitlines(True);bb=b.splitlines(True)
 return [{"start":i,"end":j,"before":"".join(aa[i:j]),"after":"".join(bb[x:y])}for tag,i,j,x,y in difflib.SequenceMatcher(None,aa,bb,autojunk=False).get_opcodes()if tag!="equal"]
def replay(a,ds):
 rows=a.splitlines(True)
 for d in sorted(ds,key=lambda x:(x["start"],x["end"]),reverse=True):
  assert "".join(rows[d["start"]:d["end"]])==d["before"]
  rows[d["start"]:d["end"]]=d["after"].splitlines(True)
 return "".join(rows)
base_two="  gcl_class12:u64 = select(gcl_prelu_selected,gcl_prelu_class,gcl_prelu_previous_class)\n  gcl_prov9:u64 = select(gcl_prelu_selected,gcl_kind,gcl_prelu_previous_prov)\n"
ds={k:edits(normal["common"],normal[k])for k in("current","ce","maxpool")}
coll={k:[d for d in v if d["before"]==base_two]for k,v in ds.items()};assert all(len(v)==1 for v in coll.values()),coll
coll={k:v[0]for k,v in coll.items()};assert len({(v["start"],v["end"])for v in coll.values()})==1
cepart=rename(coll["ce"]["after"],{"gcl_class12":"gcl_merge_ce_class","gcl_prov9":"gcl_merge_ce_prov"})
current_prefix="  gcl_conv_prior_class:u64 = select(gcl_prelu_selected,gcl_prelu_class,gcl_prelu_previous_class)\n  gcl_conv_prior_prov:u64 = select(gcl_prelu_selected,gcl_kind,gcl_prelu_previous_prov)\n"
max_prefix="  gcl_dropout_previous_class:u64 = select(gcl_prelu_selected,gcl_prelu_class,gcl_prelu_previous_class)\n  gcl_pool_previous_prov:u64 = select(gcl_prelu_selected,gcl_kind,gcl_prelu_previous_prov)\n"
assert coll["current"]["after"].startswith(current_prefix) and coll["maxpool"]["after"].startswith(max_prefix)
currentpart=rename(coll["current"]["after"][len(current_prefix):],{"gcl_conv_prior_class":"gcl_merge_ce_class","gcl_conv_prior_prov":"gcl_merge_ce_prov","gcl_class12":"gcl_merge_conv_class","gcl_prov9":"gcl_merge_conv_prov"})
maxpart=rename(coll["maxpool"]["after"][len(max_prefix):],{"gcl_dropout_previous_class":"gcl_merge_conv_class","gcl_pool_previous_prov":"gcl_merge_conv_prov"})
combined_fragment=cepart+currentpart+maxpart
ceback=rename(cepart,{"gcl_merge_ce_class":"gcl_class12","gcl_merge_ce_prov":"gcl_prov9"})
curback=current_prefix+rename(currentpart,{"gcl_merge_ce_class":"gcl_conv_prior_class","gcl_merge_ce_prov":"gcl_conv_prior_prov","gcl_merge_conv_class":"gcl_class12","gcl_merge_conv_prov":"gcl_prov9"})
maxback=max_prefix+rename(maxpart,{"gcl_merge_conv_class":"gcl_dropout_previous_class","gcl_merge_conv_prov":"gcl_pool_previous_prov"})
assert ceback==coll["ce"]["after"]and curback==coll["current"]["after"]and maxback==coll["maxpool"]["after"]
union=[]
for k,vv in ds.items():
 for d in vv:
  if d==coll[k]:continue
  same=next((x for x in union if all(x[n]==d[n]for n in("start","end","before","after"))),None)
  if same:same["sources"].append(k);continue
  for x in union:
   assert d["end"]<=x["start"]or x["end"]<=d["start"],(d,x)
   assert not(d["start"]==d["end"]==x["start"]==x["end"])
  union.append(dict(d,sources=[k]))
union.append({"start":coll["ce"]["start"],"end":coll["ce"]["end"],"before":base_two,"after":combined_fragment,"sources":["ce","current","maxpool"],"composition":"CE Neg then Conv/Squeeze then Dropout/AvgPool/MaxPool; disjoint source predicates"})
merged=replay(normal["common"],union)
# Check every read/call added by the overlapping fragments is exactly the complete Max fragment trace.
def calls(t):return [line for line in t.splitlines()if" = call("in line]
assert not calls(coll["ce"]["after"]) and not calls(coll["current"]["after"])
assert calls(combined_fragment)==calls(coll["maxpool"]["after"])
# Complete all-u64 interval proof of the three disjoint semantic overlays.
def bounds(x):
 if type(x)is int:return x,x
 assert isinstance(x,dict)and"lo"in x and"hi"in x,x
 return x["lo"],x["hi"]
def compare(op,a,b):
 aa,bb=bounds(a),bounds(b)
 if op in("compare.eq","compare.ne"):
  if aa[0]==aa[1]==bb[0]==bb[1]:v=True
  elif aa[1]<bb[0]or bb[1]<aa[0]:v=False
  else:raise AssertionError((op,a,b))
  return not v if op=="compare.ne"else v
 if op=="compare.ge":return compare("compare.le",b,a)
 if op=="compare.le":
  if aa[1]<=bb[0]:return True
  assert aa[0]>bb[1],(a,b);return False
 raise AssertionError(op)
def evaluate(text,env0,reads):
 e=dict(env0);trace=[]
 for line in text.splitlines():
  m=re.fullmatch(r'  (\w+):(u64|bool) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
  name,ty,op,argstr,attrs=m.groups();args=[e[x]for x in argstr.split(",")]if argstr else[];attrs=json.loads(attrs)if attrs else{}
  if op=="const":v=attrs["value"]
  elif op=="call":assert attrs=={"function":"r43_local_getw_scan3920v1_27"};trace.append(line);v=reads[name]
  elif op.startswith("compare."):v=compare(op,*args)
  elif op=="bool.and":assert all(type(x)is bool for x in args);v=args[0]and args[1]
  elif op=="bool.or":assert all(type(x)is bool for x in args);v=args[0]or args[1]
  elif op=="select":assert type(args[0])is bool;v=args[1]if args[0]else args[2]
  elif op=="int.add.wrap":v=["u64_wrap_add",*args]
  else:raise AssertionError(op)
  e[name]=v
 return e,trace
def intervals(points):
 cur=0;out=[]
 for v in sorted(set(points)):
  if cur<v:out.append((cur,v-1))
  out.append((v,v));cur=v+1
 if cur<=MAX:out.append((cur,MAX))
 return out
kind_ranges=intervals([1,3,6,16,22,23,24]);rank_ranges=[(0,2),(3,3),(4,4),(5,MAX)];origin_ranges=intervals([65580,65581]);marker_ranges=intervals([1146244945]);poolrank_ranges=[(0,2),(3,MAX)]
for domain_ranges in(kind_ranges,rank_ranges,origin_ranges,marker_ranges,poolrank_ranges):
 assert domain_ranges[0][0]==0 and domain_ranges[-1][1]==MAX and all(a[1]+1==b[0]for a,b in zip(domain_ranges,domain_ranges[1:]))
ce_tail=coll["ce"]["after"].splitlines(True)[2:];cur_tail=coll["current"]["after"].splitlines(True)[2:];max_tail=coll["maxpool"]["after"].splitlines(True)[2:]
tails={"ce":"".join(ce_tail),"current":"".join(cur_tail),"maxpool":"".join(max_tail)}
combined_tail="".join(cepart.splitlines(True)[2:])+currentpart+maxpart
rows=[]
for ki,ra,ori,mark,pr,f32,inline in itertools.product(kind_ranges,rank_ranges,origin_ranges,marker_ranges,poolrank_ranges,(False,True),(False,True)):
 def span(n,p):return {"symbol":n,"lo":p[0],"hi":p[1]}
 kind=span("kind",ki);rank=span("rank",ra);origin=span("origin",ori);marker=span("marker",mark);poolrank=span("poolrank",pr)
 baseclass={"arbitrary_u64":"prior_class"};baseprov={"arbitrary_u64":"prior_provenance"}
 inp={"gcl_kind":kind,"gcl_rank":rank,"gcl_origin":origin,"gcl_f32":f32,"gcl_piecewise_inline_f32":inline,"gcl_binary_add":compare("compare.eq",kind,1),"gcl_binary_mul":compare("compare.eq",kind,3),"gcl_three":3,"gcl_four":4,"gcl_slices_class":23,"gcl_hard_pointer":{"opaque_u64":"pointer"},"gcl_s":{"opaque_mutbuf":"state"},"gcl_ce_prelu_class":baseclass,"gcl_ce_prelu_prov":baseprov,"gcl_conv_prior_class":baseclass,"gcl_conv_prior_prov":baseprov,"gcl_dropout_previous_class":baseclass,"gcl_pool_previous_prov":baseprov}
 reads={"gcl_dropout_marker":marker,"mp_query_rank":poolrank}
 component={k:evaluate(t,inp,reads)[0]for k,t in tails.items()}
 gates={"ce":component["ce"]["gcl_ce_negative_selected"],"current":component["current"]["gcl_conv_selected"]or component["current"]["gcl_squeeze_selected"],"maxpool":component["maxpool"]["gcl_dropout_slices"]or component["maxpool"]["gcl_pool_selected"]or component["maxpool"]["mp_query_selected"]}
 assert sum(gates.values())<=1
 got,tr=evaluate(combined_tail,inp,reads);selected=[k for k,v in gates.items()if v]
 want=(component[selected[0]]["gcl_class12"],component[selected[0]]["gcl_prov9"])if selected else(baseclass,baseprov)
 assert(got["gcl_class12"],got["gcl_prov9"])==want
 for k,v in component.items():
  if not gates[k]:assert(v["gcl_class12"],v["gcl_prov9"])==(baseclass,baseprov)
 assert tr==calls(coll["maxpool"]["after"])
 rows.append({"kind_interval":ki,"rank_interval":ra,"origin_interval":ori,"marker_interval":mark,"poolrank_interval":pr,"F32":f32,"inline_predicate":inline,"selected":selected,"result":{"class":got["gcl_class12"],"provenance":got["gcl_prov9"]}})
domain=put(O/"proofs"/"ALL_U64_SEMANTIC_OVERLAY_PARTITIONS.json",enc({"all_interval_domains_complete_disjoint":True,"opaque_original_reads_not_executed":True,"arbitrary_prior_class_and_provenance":True,"partitions":rows}))
unprojected=put(O/"stages"/"semantic-unprojected.hepta",merged.encode())
compressed,selproof=C.transform(merged.encode(),cb,ca);compressed=compressed.decode()
sp=put(O/"proofs"/"COMBINED_SELECTOR12.json",enc(selproof));sel_stage=put(O/"stages"/"selector12.hepta",compressed.encode())
# Derive complete block-parameter liveness from actual merged bodies, including new NLL blocks.
def parseblocks(t):
 header,tail=t.split("\nblock ",1);assert tail.endswith("end\n");tail="block "+tail[:-4]
 blocks={re.match(r"block (\w+)\(",x)[1]:x for x in re.split(r"(?=^block )",tail,flags=re.M)if x}
 return header+"\n",blocks
h,blocks=parseblocks(compressed);params={};live={};edges={}
for bn,body in blocks.items():
 lines=body.splitlines();pt=re.fullmatch(r"block \w+\(([^)]*)\)",lines[0])[1];ps=[{"name":v.split(":")[0],"type":v.split(":")[1]}for v in pt.split(",")]if pt else[]
 params[bn]=ps;pn={x["name"]for x in ps};used=set();ed=[]
 for line in lines[1:]:
  if line.strip().startswith(("jump ","branch ")):
   if line.strip().startswith("branch "):used.add(line.strip().split()[1])
   for dst,arg in re.findall(r"(\w+)\(([^()]*)\)",line):ed.append((dst,arg.split(",")if arg else[]))
  elif line.strip().startswith("ret("):used.update(x for x in line.strip()[4:-1].split(",")if x)
  else:
   m=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
   used.update(m[4].split(",")if m[4]else[])
 live[bn]=pn&used;edges[bn]=ed
entry=re.search(r"entry\((\w+)\)",h)[1];live[entry]={x["name"]for x in params[entry]}
iterations=0
while True:
 previous={k:set(v)for k,v in live.items()}
 for bn,ed in edges.items():
  own={p["name"]for p in params[bn]}
  for dst,args in ed:
   assert len(args)==len(params[dst])
   for arg,parameter in zip(args,params[dst]):
    if parameter["name"]in live[dst]and arg in own:live[bn].add(arg)
 iterations+=1
 if previous==live:break
 assert iterations<=len(blocks)+1
proj=[{"block":bn,"before":ps,"retained":[v for v in ps if v["name"]in live[bn]],"removed":[v for v in ps if v["name"]not in live[bn]]}for bn,ps in params.items()]
pm={x["block"]:x for x in proj};parts=[]
for bn,body in blocks.items():
 ps=pm[bn];lines=["block "+bn+"("+",".join(v["name"]+":"+v["type"]for v in ps["retained"])+")"]
 for line in body.splitlines()[1:]:
  if line.strip().startswith(("branch ","jump ")):
   def edge(m):
    dst,args=m[1],m[2].split(",")if m[2]else[]
    return dst+"("+",".join(a for a,p in zip(args,params[dst])if p["name"]in live[dst])+")"
   line=re.sub(r"(\w+)\(([^()]*)\)",edge,line)
  lines.append(line)
 parts.append("\n".join(lines)+"\n")
projected=h+"".join(parts)+"end\n"
new_projection={"method":"complete fixed-point block parameter liveness; every original noncontrol instruction retained","before":compressed,"after":projected,"parameter_projection":proj}
projection_pin=parameter_verify(new_projection,"combined")
assert list(parseblocks(compressed)[1])==list(parseblocks(projected)[1])
# Reapply only the five original pure-v9 constant aliases, with full block proof.
fold_aliases={"gcl_cap_split":"gcl_k10","gcl_cap_width":"gcl_mul_class","gcl_pool_operation":"gcl_slices_class","gcl_pool_class":"gcl_k44","mp_query_rank_min":"gcl_three"}
def fold_constants(text):
 hh,bs=parseblocks(text);bb=bs["gradfn_classify"];known={}
 for line in bb.splitlines():
  m=re.fullmatch(r'  (\w+):u64 = const\(\) \{"value":([0-9]+)\}',line)
  if m:known[m[1]]=int(m[2])
 for a,b in fold_aliases.items():assert known[a]==known[b]
 lines=[line for line in bb.splitlines(True)if not any(line.startswith("  "+v+":")for v in fold_aliases)]
 folded=rename("".join(lines),fold_aliases)
 assert list(bs).count("gradfn_classify")==1
 return hh+"".join(folded if n=="gradfn_classify"else body for n,body in bs.items())+"end\n"
assert fold_constants(PF["whole_before"])==PF["whole_after"]
final=fold_constants(projected);reports=verify_pure(projected,final)
pureproof=put(O/"proofs"/"COMBINED_PURE_VALUE_EFFECT_CONTROL.json",enc({"whole_before":projected,"whole_after":final,"blocks":reports,"same_five_original_constant_aliases":fold_aliases,"all_arbitrary_parameters_and_opaque_operation_results":True,"all_FP_memory_trap_calls_and_order_preserved":True,"all_control_edges_and_values_preserved":True}))
# Parse with frozen builder; perform local typed SSA/edge/call checks against current full native ABI.
CS=json.loads(read(q["sources"]["current"]["path"],q["sources"]["current"]));cr=Path(CS["candidate"]);br=read(cr/"tools/current_runtime/build.py",CS["after"]["tools/current_runtime/build.py"])
builder=types.ModuleType("build");builder.__file__=str(cr/"tools/current_runtime/build.py");exec(compile(br,builder.__file__,"exec"),builder.__dict__)
runtime=read(cr/"tools/current_runtime/source/runtime.hepta",CS["after"]["tools/current_runtime/source/runtime.hepta"]);orig=builder.parse_source(runtime);sig=orig["signatures"]
p=builder.parse_source(runtime.split(b"\n",1)[0]+b"\n"+final.encode());assert p["signatures"][NAME]==sig[NAME]
fh,fbs=parseblocks(final);fps={n:[tuple(v.split(":"))for v in re.fullmatch(r"block \w+\(([^)]*)\)",v.splitlines()[0])[1].split(",")if v]for n,v in fbs.items()}
for bn,body in fbs.items():
 types0=dict(fps[bn])
 for line in body.splitlines()[1:-1]:
  m=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
  dst,ty,op,args,attrs=m.groups();aa=args.split(",")if args else[];assert dst not in types0 and all(x in types0 for x in aa),(bn,line)
  if op=="call":
   target=json.loads(attrs)["function"];ps,rs,ef=sig[target];assert tuple(types0[x].encode()for x in aa)==ps and rs==(ty.encode(),),(bn,target)
  types0[dst]=ty
 term=body.splitlines()[-1].strip()
 if term.startswith("ret("):assert tuple(types0[x].encode()for x in term[4:-1].split(",")if x)==sig[NAME][1]
 else:
  if term.startswith("branch "):assert types0[term.split()[1]]=="bool"
  else:assert term.startswith("jump ")
  for dst,args in re.findall(r"(\w+)\(([^()]*)\)",term):
   aa=args.split(",")if args else[];assert dst in fps and len(aa)==len(fps[dst]);assert [types0[x]for x in aa]==[x[1]for x in fps[dst]],(bn,dst)
finalpin=put(O/"functions"/"after"/(NAME+".hepta"),final.encode());inverses={}
for k,body in actual.items():
 f=edits(body,final);r=edits(final,body);assert replay(body,f)==final and replay(final,r)==body
 inverses[k]={"before":put(O/"functions"/"before"/k/(NAME+".hepta"),body.encode()),"forward":f,"inverse":r}
proof={"schema":"heptatorch.cumulative.ce.maxpool.complete-query-merge.r46.v1","source_binding":q["binding_report"],"sources":q["sources"],"normalization":{"Max_pure_inverse":q["max_pure"],"Max_intermediate_selector_inverse":q["max_selector"],"Max_parameter_inverse":q["max_parameter"],"Max_original_parameters_reverified":original_parameter_proof,"Max_three_selector_outputs":maxmap_pin,"CE_original_selector":cp,"current_original_selector":current_map},"complete_common_splices":union,"overlap_original_fragments":coll,"overlap_renamed_components":{"ce":cepart,"current":currentpart,"maxpool":maxpart},"three_complete_fragment_inverses":True,"all_u64_overlay_partitions":domain,"overlay_partition_count":len(rows),"semantic_unprojected":unprojected,"combined_selector":sp,"selector_stage":sel_stage,"parameter_projection":projection_pin,"liveness_iterations":iterations,"dead_parameter_count":sum(len(v["removed"])for v in proj),"entry_ABI_unchanged":True,"pure_expression_equivalence":pureproof,"whole_function_after":finalpin,"all_seven_whole_forward_inverse":inverses,"typed_ABI":repr(sig[NAME]),"owner":"scan3920v1_27","frozen_builder_shape_counts":{k:p[k]for k in("functions","blocks","instructions")},"all_calls_typed_against_current_full_runtime_ABI":True,"complete_local_SSA_and_branch_edge_types_validated":True,"no_native_Torch_compiler_linker_execution":True,"behavior_qualification_not_inferred":True}
dp=put(O/"DERIVATION.json",enc(proof));ap=put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc({"status":"PASS_COMPLETE_QUERY_SEMANTIC_COMPOSITION_AND_ALL_SOURCE_INVERSES","function":finalpin,"derivation":dp,"all_inputs":ap,"typed_ABI":repr(sig[NAME]),"owner":"scan3920v1_27","counts":proof["frozen_builder_shape_counts"],"liveness_iterations":iterations,"dead_parameter_count":proof["dead_parameter_count"],"complete_overlay_partition_count":len(rows),"behavior_qualified":False,"no_native_Torch_compiler_linker_execution":True}))
finish_watch();print(json.dumps({"report":rp,"derivation":dp,"function":finalpin,"partitions":domain,"parameter_projection":projection_pin,"pure_proof":pureproof,"counts":proof["frozen_builder_shape_counts"],"dead_parameters":proof["dead_parameter_count"]},sort_keys=True))
