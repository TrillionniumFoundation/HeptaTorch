#!/usr/bin/env python3
"""Independent exact source relation and updated-pin semantic refusals; no VM/native."""
import copy,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent;B=Path("/workspace/library-files/heptatorch-execution-cp175");D=R/"source-v1"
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
   ordered={}
   for label,body in w["blocks"].items():
    if label=="moment":ordered.update(moment_rank=mb,rankn_moment=rb)
    ordered[label]=body
   w["blocks"]=ordered
   need(all(p["blocks"][k]==q["blocks"][k]for k in("start","scalar","moment","dimensions","dimension","invalid","done")),"original scalar/inline-loop/identity/failure bodies exact")
  need(q==w and list(q["blocks"])==list(w["blocks"]),"complete ordered old/new relation")
  need(new[n].count(b" = ")-b.count(b" = ")==(5 if n==T else 0),"five new operations only")
  rows.append(dict(function=n,before=pin(b),after=pin(new[n]),whole_relation_exact=True))
 return rows
def main():
 out=R/"independent-source-v1";out.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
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
   ("tensor-parameter-alias",T,'compare.ne(adam_new_v1,start_p)','compare.eq(adam_new_v1,start_p)'),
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
  for label,name,a,b in mutations:
   text=new[name].decode();need(text.count(a)==1,"one exact fixture mutation");changed=dict(new);changed[name]=text.replace(a,b,1).encode();caught=None
   try:check(V,S,old,changed)
   except Exception as e:caught=dict(type=type(e).__name__,message=str(e))
   need(caught is not None,"updated-pin semantic mutant rejected");r["refusals"].append(dict(label=label,function=name,mutant=pin(changed[name]),updated_pin_used=True,rejection=caught));put(out/(label+".hepta"),changed[name])
  need(len(r["refusals"])==20,"all20 mutations")
  r.update(status="PASS_THREE_BODY_SOURCE_RELATION_AND_20_UPDATED_PIN_REFUSALS",helper=pin(helper),low_rank_scope="Ranks0..4 retain all original calls/loads/stores/traps/returns in original ordered blocks; the added low-rank work is a pure compare and edge. This is a source relation, not executed VM or full Owner proof.",high_rank_scope="Only ranks5..64 after original F32/private_tensor/kind/identity checks. Existing shape_equal compares rank/dtype/count and validated external shape. Step remains scalar rank0/count1.")
  need(time.process_time()-cpu<=10 and time.monotonic()-start<15,"original actual bounds")
 except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e))
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(out/"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_THREE_BODY_SOURCE_RELATION_AND_20_UPDATED_PIN_REFUSALS")
if __name__=="__main__":raise SystemExit(main())
