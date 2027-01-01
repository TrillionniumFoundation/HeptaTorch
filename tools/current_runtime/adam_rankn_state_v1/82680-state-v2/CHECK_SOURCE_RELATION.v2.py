#!/usr/bin/env python3
"""Independent exact source relation and updated-pin semantic refusals; no VM/native."""
import copy,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent;B=Path("/workspace/library-files/heptatorch-execution-cp175");D=R/"source-v2"
VPATH=B/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py";SPATH=B/"precision/metadata-address-cache-v1/PREPARE_METADATA_CACHE.v2.py"
PINS={VPATH:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),SPATH:(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
C="adam_public_state_command_r46_v1";T="adam_public_state_tensor_r46_v1";K="adam_public_state_bind_r46_v1"
OLD={C:(8935,"fffbd56c2b98dcfe5bca1a8a26671ea73cbd2900c3bbbc60d05d0f13308bc0c8"),K:(13536,"14eb4e94d7f01e2f7aaff170c777bc2811a50efa141465bd2a25e6575330ea15"),T:(5200,"e56e8462943294e9e38e5f8fcbbe6b38bef30f8daf4c3cd59fa3cf526d9f3096")}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only");f.flush()
 need(p.read_bytes()==b,"whole output")
def module(p,name):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==PINS[p],"fixed original parser/checker")
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def op(n,t,k,a,x=None):return("op",[[n,t]],k,a,x or {})
def alpha(x):
 if isinstance(x,str):return {"start_s":"legacy_s","start_h":"legacy_h","start_p":"legacy_p","start_k":"legacy_k"}.get(x,x)
 if isinstance(x,list):return [alpha(v)for v in x]
 if isinstance(x,tuple):return tuple(alpha(v)for v in x)
 if isinstance(x,dict):return {k:alpha(v)for k,v in x.items()}
 return x
def public_blocks(original_start):
 def block(params,code):return dict(params=[[n,t]for n,t in params],code=code)
 args=[("start_s","mutbuf"),("start_h","u64"),("start_p","u64"),("start_k","u64")]
 result={"start":block(args,[op("adam_pub_zero","u64","const",[],{"value":0}),op("adam_pub_scalar","bool","compare.eq",["start_k","adam_pub_zero"]),("branch","adam_pub_scalar","legacy",[x[0]for x in args],"rankn_resolve",[x[0]for x in args])])}
 p=[("resolve_s","mutbuf"),("resolve_h","u64"),("resolve_p","u64"),("resolve_k","u64")]
 result["rankn_resolve"]=block(p,[op("adam_pub_node","u64","call",["resolve_s","resolve_h"],{"function":"rankn_previous_public_node"}),op("adam_pub_none","u64","const",[],{"value":0}),op("adam_pub_live","bool","compare.ne",["adam_pub_node","adam_pub_none"]),("branch","adam_pub_live","rankn_rank",[x[0]for x in p]+["adam_pub_node"],"invalid",["resolve_s"])])
 p=[("rank_s","mutbuf"),("rank_h","u64"),("rank_p","u64"),("rank_k","u64"),("rank_n","u64")]
 result["rankn_rank"]=block(p,[op("adam_pub_ptr","u64","call",["rank_s","rank_n"],{"function":"dptr"}),op("adam_pub_rank","u64","call",["rank_s","adam_pub_ptr"],{"function":"r43_local_getw_scan3920v1_26"}),op("adam_pub_four","u64","const",[],{"value":4}),op("adam_pub_limit","u64","const",[],{"value":64}),op("adam_pub_high","bool","compare.gt",["adam_pub_rank","adam_pub_four"]),op("adam_pub_bounded","bool","compare.le",["adam_pub_rank","adam_pub_limit"]),op("adam_pub_rankok","bool","bool.and",["adam_pub_high","adam_pub_bounded"]),("branch","adam_pub_rankok","rankn_kind",[x[0]for x in p]+["adam_pub_ptr"],"legacy",[x[0]for x in p[:4]])])
 p=[("kind_s","mutbuf"),("kind_h","u64"),("kind_p","u64"),("kind_k","u64"),("kind_n","u64"),("kind_ptr","u64")]
 result["rankn_kind"]=block(p,[op("adam_pub_kindoff","u64","const",[],{"value":40}),op("adam_pub_kindat","u64","int.add.wrap",["kind_ptr","adam_pub_kindoff"]),op("adam_pub_kind","u64","call",["kind_s","adam_pub_kindat"],{"function":"r43_local_getw_scan3920v1_26"}),op("adam_pub_plain","u64","const",[],{"value":0}),op("adam_pub_ordinary","bool","compare.eq",["adam_pub_kind","adam_pub_plain"]),("branch","adam_pub_ordinary","rankn_type",[x[0]for x in p[:5]],"legacy",[x[0]for x in p[:4]])])
 p=[("type_s","mutbuf"),("type_h","u64"),("type_p","u64"),("type_k","u64"),("type_n","u64")]
 result["rankn_type"]=block(p,[op("adam_pub_dtype","u64","call",["type_s","type_n"],{"function":"tensor_dtype"}),op("adam_pub_F32","u64","const",[],{"value":0}),op("adam_pub_typeok","bool","compare.eq",["adam_pub_dtype","adam_pub_F32"]),op("adam_pub_distinct","bool","compare.ne",["type_n","type_p"]),op("adam_pub_accept","bool","bool.and",["adam_pub_typeok","adam_pub_distinct"]),("branch","adam_pub_accept","meta",["type_s","type_n","type_p","type_k"],"legacy",[x[0]for x in p[:4]])])
 result["legacy"]=alpha(original_start);return result
def check(V,S,old,new):
 need(set(old)==set(new)==set(OLD),"exact three-body domain");rows=[]
 for n,b in old.items():
  need((len(b),pin(b)["sha256"])==OLD[n],"fixed complete old body")
  p=S.check_ssa(V,b.decode());q=S.check_ssa(V,new[n].decode());w=copy.deepcopy(p)
  need(b.split(b"\n",1)[0]==new[n].split(b"\n",1)[0],"same whole ABI/effects")
  block,var={C:("scope","adam_new_v52"),K:("mode","adam_new_v28"),T:("meta","adam_new_v20")}[n]
  code=w["blocks"][block]["code"];ids=[i for i,v in enumerate(code)if v[0]=="op"and v[1]==[[var,"u64"]]]
  need(len(ids)==1,"unique rank constant");i=ids[0];need(code[i][2:]==("const",[],{"value":4}),"old rank4 literal");v=list(code[i]);v[4]={"value":64};code[i]=tuple(v)
  if n==T:
   term=list(w["blocks"]["shape"]["code"][-1])
   need(term==["branch","adam_new_v26","scalar",["shape_s","shape_n","shape_ptr","shape_r"],"moment",["shape_s","shape_n","shape_p","shape_ptr","shape_r"]],"old scalar/moment edge");term[4]="moment_rank";w["blocks"]["shape"]["code"][-1]=tuple(term)
   mp=[["moment_rank_s","mutbuf"],["moment_rank_n","u64"],["moment_rank_p","u64"],["moment_rank_ptr","u64"],["moment_rank_r","u64"]];rp=[["rankn_moment_s","mutbuf"],["rankn_moment_n","u64"],["rankn_moment_p","u64"]]
   mb=dict(params=mp,code=[op("adam_rankn_four","u64","const",[],{"value":4}),op("adam_rankn_low","bool","compare.le",["moment_rank_r","adam_rankn_four"]),("branch","adam_rankn_low","moment",[x[0]for x in mp],"rankn_moment",[x[0]for x in mp[:3]])])
   rb=dict(params=rp,code=[op("adam_rankn_equal","u64","call",[x[0]for x in rp],{"function":"ranknmmad3128_shape_equal"}),op("adam_rankn_one","u64","const",[],{"value":1}),op("adam_rankn_ok","bool","compare.eq",["adam_rankn_equal","adam_rankn_one"]),("branch","adam_rankn_ok","done",["rankn_moment_n"],"invalid",["rankn_moment_s"])])
   ordered=public_blocks(w["blocks"]["start"])
   for label,body in w["blocks"].items():
    if label=="start":continue
    if label=="moment":ordered.update(moment_rank=mb,rankn_moment=rb)
    ordered[label]=body
   w["blocks"]=ordered
   need(all(p["blocks"][k]==q["blocks"][k]for k in("scalar","moment","dimensions","dimension","invalid","done")),"original scalar/inline-loop/identity/failure bodies exact")
   need(q["blocks"]["legacy"]==alpha(p["blocks"]["start"]),"complete old public_node path with exact parameter alpha renaming")
  need(q==w and list(q["blocks"])==list(w["blocks"]),"complete ordered old/new relation")
  need(new[n].count(b" = ")-b.count(b" = ")==(27 if n==T else 0),"twenty-seven exact new operations only")
  rows.append(dict(function=n,before=pin(b),after=pin(new[n]),whole_relation_exact=True))
 return rows
def main():
 out=R/"independent-source-v2";out.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 r=dict(status="FAIL",native_executed=False,VM_executed=False,Torch_executed=False,source_parser_only=True,refusals=[],limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 try:
  V=module(VPATH,"original_VM_parser");S=module(SPATH,"original_SSA");old={n:(D/"before"/(n+".hepta")).read_bytes()for n in OLD};new={n:(D/"after"/(n+".hepta")).read_bytes()for n in OLD}
  helper=(D/"frozen/ranknmmad3128_shape_equal.hepta").read_bytes();need((len(helper),pin(helper)["sha256"])==(2079,"3f46048496ac2e096a5ced2ac8e18842e55c22680aaa37942010c840712ebfc8"),"complete original shape helper")
  h=S.check_ssa(V,helper.decode());need(h["params"]==[["start_s","mutbuf"],["start_a","u64"],["start_b","u64"]]and h["returns"]==["u64"],"actual complete callee ABI")
  calls=[i[4]["function"]for b in h["blocks"].values()for i in b["code"]if i[0]=="op"and i[2]=="call"];need(calls.count("rankn_shape_base")==2 and set(calls)=={"dptr","getw","rankn_shape_base"},"original external shape readers")
  r["relations"]=check(V,S,old,new)
  mutations=[
   ("command-rank65",C,'adam_new_v52:u64 = const() {"value":64}','adam_new_v52:u64 = const() {"value":65}'),
   ("command-non-F32",C,'compare.eq(adam_new_v54,adam_new_v55)','compare.ne(adam_new_v54,adam_new_v55)'),
   ("command-wrong-mode",C,'adam_new_v58:u64 = const() {"value":6}','adam_new_v58:u64 = const() {"value":7}'),
   ("bind-rank65",K,'adam_new_v28:u64 = const() {"value":64}','adam_new_v28:u64 = const() {"value":65}'),
   ("bind-wrong-mask",K,'adam_new_v18:u64 = const() {"value":14}','adam_new_v18:u64 = const() {"value":15}'),
   ("bind-allow-duplicate",K,'compare.ne(adam_new_v82,previous_node)','compare.eq(adam_new_v82,previous_node)'),
   ("bind-omit-uid",K,'bool.and(adam_new_v68,adam_new_v72)','bool.or(adam_new_v68,adam_new_v72)'),
   ("bind-non-F32",K,'compare.eq(adam_new_v30,adam_new_v13)','compare.ne(adam_new_v30,adam_new_v13)'),
   ("tensor-rank65",T,'adam_new_v20:u64 = const() {"value":64}','adam_new_v20:u64 = const() {"value":65}'),
   ("tensor-parameter-alias",T,'compare.ne(adam_new_v1,legacy_p)','compare.eq(adam_new_v1,legacy_p)'),
   ("tensor-wrong-kind",T,'compare.eq(adam_new_v14,adam_new_v16)','compare.ne(adam_new_v14,adam_new_v16)'),
   ("tensor-non-F32",T,'compare.eq(adam_new_v15,adam_new_v16)','compare.ne(adam_new_v15,adam_new_v16)'),
   ("tensor-nonscalar-step",T,'compare.eq(scalar_r,adam_new_v27)','compare.ge(scalar_r,adam_new_v27)'),
   ("tensor-step-count2",T,'adam_new_v32:u64 = const() {"value":1}','adam_new_v32:u64 = const() {"value":2}'),
   ("tensor-low-rank-reroute",T,'compare.le(moment_rank_r,adam_rankn_four)','compare.ge(moment_rank_r,adam_rankn_four)'),
   ("tensor-self-shape",T,'call(rankn_moment_s,rankn_moment_n,rankn_moment_p)','call(rankn_moment_s,rankn_moment_n,rankn_moment_n)'),
   ("tensor-wrong-result",T,'adam_rankn_one:u64 = const() {"value":1}','adam_rankn_one:u64 = const() {"value":0}'),
   ("tensor-ignore-shape",T,'branch adam_rankn_ok done(rankn_moment_n) invalid(rankn_moment_s)','branch adam_rankn_ok done(rankn_moment_n) done(rankn_moment_n)'),
   ("tensor-low-loop-corrupt",T,'compare.eq(adam_new_v53,adam_new_v57)','compare.ne(adam_new_v53,adam_new_v57)'),
   ("tensor-unreachable",T,'block invalid(invalid_s:mutbuf)','block extra_unreachable(extra_n:u64)\n  ret(extra_n)\nblock invalid(invalid_s:mutbuf)')]
  mutations.extend([
   ("public-resolver-cut",T,'{"function":"rankn_previous_public_node"}','{"function":"resolve_handle"}'),
   ("public-step-reroute",T,'compare.eq(start_k,adam_pub_zero)','compare.ne(start_k,adam_pub_zero)'),
   ("public-rank4-leak",T,'compare.gt(adam_pub_rank,adam_pub_four)','compare.ge(adam_pub_rank,adam_pub_four)'),
   ("public-rank65-leak",T,'adam_pub_limit:u64 = const() {"value":64}','adam_pub_limit:u64 = const() {"value":65}'),
   ("public-nonplain-leak",T,'compare.eq(adam_pub_kind,adam_pub_plain)','compare.ne(adam_pub_kind,adam_pub_plain)'),
   ("public-nonF32-leak",T,'compare.eq(adam_pub_dtype,adam_pub_F32)','compare.ne(adam_pub_dtype,adam_pub_F32)'),
   ("public-parameter-alias",T,'compare.ne(type_n,type_p)','compare.eq(type_n,type_p)'),
   ("public-private-validation-cut",T,'{"function":"private_tensor"}','{"function":"rankn_previous_private_tensor"}')])
  for label,name,a,b in mutations:
   text=new[name].decode();need(text.count(a)==1,"one exact fixture mutation");changed=dict(new);changed[name]=text.replace(a,b,1).encode();caught=None
   try:check(V,S,old,changed)
   except Exception as e:caught=dict(type=type(e).__name__,message=str(e))
   need(caught is not None,"updated-pin semantic mutant rejected");r["refusals"].append(dict(label=label,function=name,mutant=pin(changed[name]),updated_pin_used=True,rejection=caught));put(out/(label+".hepta"),changed[name])
  need(len(r["refusals"])==28,"all28 mutations")
  r.update(status="PASS_THREE_BODY_SOURCE_RELATION_AND_28_UPDATED_PIN_REFUSALS",helper=pin(helper),low_rank_scope="Scalar steps execute the original public_node path after a pure test. Low-rank moments and nonordinary/nonF32 values reach the complete original public_node path after an explicit resolver/rank prefix. The old meta, scalar, inline loop and invalid bodies are retained. Additional reads are not asserted to preserve arbitrary malformed-Owner first traps by this static relation.",high_rank_scope="Only non-scalar, live public, rank5..64, kind0, F32, nonparameter handles may bypass the old rank4-only public-node wrapper. They still execute the complete original private_tensor/meta checks and existing full shape_equal. Scalar steps, low ranks and nonkind0 preserve their original validation path. No model or native proof is implied.")
  need(time.process_time()-cpu<=10 and time.monotonic()-start<15,"original actual bounds")
 except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e))
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(out/"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_THREE_BODY_SOURCE_RELATION_AND_28_UPDATED_PIN_REFUSALS")
if __name__=="__main__":raise SystemExit(main())
