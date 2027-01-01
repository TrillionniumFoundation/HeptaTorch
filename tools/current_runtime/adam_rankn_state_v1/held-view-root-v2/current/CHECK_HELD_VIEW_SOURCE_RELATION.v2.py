#!/usr/bin/env python3
"""Independent whole SSA review and pure source-code mutants; no Owner/wire mutations."""
import copy,hashlib,importlib.util,json,os,re,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent;BASE=Path("/workspace/library-files/heptatorch-execution-cp175");D=R/"source-v1"
VP=BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py";SP=BASE/"precision/metadata-address-cache-v1/PREPARE_METADATA_CACHE.v2.py"
FIXED={VP:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),SP:(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
C="owned_rankn_adam_counts";B="owned_rankn_adam_basic";G="rankn_adview_common_private_base"
OLD={C:"c5e3433979ee2bede04ca8bfbab396ed48fd3018",B:"5dd5d170b34c4fc8af9b7c6b58f756b02818f6c8",G:"5ac57eb1c1ee3c2f27495d8fca09c9ad36460dcd"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only artifact")
 need(p.read_bytes()==b,"whole actual artifact readback")
def module(p,name):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==FIXED[p],"original parser/checker exact")
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def op(name,typ,code,args,attr=None):return("op",[[name,typ]],code,args,attr or{})
def check(V,S,old,new):
 need(set(old)==set(new)==set(OLD),"exact three-body domain");rows=[]
 for name in OLD:
  need(pin(old[name])["git_blob_sha"]==OLD[name],"whole pinned old body")
  p=S.check_ssa(V,old[name].decode());q=S.check_ssa(V,new[name].decode());want=copy.deepcopy(p)
  need(old[name].split(b"\n",1)[0]==new[name].split(b"\n",1)[0],"same complete ABI/effects")
  if name==C:
   code=want["blocks"]["start"]["code"];replacement=[]
   for inst in code:
    if inst==op("total","u64","call",["s","total_at"],{"function":"selfmul_getw_capacity_pub4_v1"}):
     replacement.extend([inst,op("held_offset","u64","const",[],{"value":600}),op("held_at","u64","int.add.wrap",["p","held_offset"]),op("held_count","u64","call",["s","held_at"],{"function":"selfmul_getw_capacity_pub4_v1"}),op("held_bounded","bool","compare.le",["held_count","limit"])])
    elif inst==op("expected","u64","int.add.wrap",["subtotal","grad_count"]):
     replacement.extend([op("referenced","u64","int.add.wrap",["subtotal","grad_count"]),op("expected","u64","int.add.wrap",["referenced","held_count"])])
    elif inst==op("accepted","bool","bool.and",["header_ok","exact"]):
     replacement.extend([op("exact_counts","bool","bool.and",["exact","held_bounded"]),op("accepted","bool","bool.and",["header_ok","exact_counts"])])
    else:replacement.append(inst)
   need(len(replacement)==len(code)+6,"six only new typed operations");want["blocks"]["start"]["code"]=replacement
  elif name==B:
   code=want["blocks"]["metadata"]["code"];oldop=op("_ident165","u64","bit.or",["_ident161","_ident164"]);need(code.count(oldop)==1,"old held-field zero union");code[code.index(oldop)]=op("_ident165","u64","bit.or",["_ident161","_ident8"])
   calls=lambda f:[x for b in f["blocks"].values()for x in b["code"]if x[0]=="op"and x[2]=="call"]
   need(calls(p)==calls(q),"all ordered basic calls/arguments retained")
  else:
   term=want["blocks"]["ng_root"]["code"][-1];need(term==("branch","ng_root_ok","private",["ng_root_s","ng_root_node","ng_root_generation"],"zero",[]),"only final old failure edge")
   want["blocks"]["ng_root"]["code"][-1]=("branch","ng_root_ok","private",["ng_root_s","ng_root_node","ng_root_generation"],"adam_plain",["ng_root_s","ng_root_node","ng_root_generation"])
   added=dict(params=[["ah_s","mutbuf"],["ah_node","u64"],["ah_generation","u64"]],code=[op("ah_valid","u64","call",["ah_s","ah_node"],{"function":"owned_rankn_adam_plain"}),op("ah_one","u64","const",[],{"value":1}),op("ah_ok","bool","compare.eq",["ah_valid","ah_one"]),("branch","ah_ok","private",["ah_s","ah_node","ah_generation"],"zero",[])])
   ordered={}
   for label,block in want["blocks"].items():
    ordered[label]=block
    if label=="ng_root":ordered["adam_plain"]=added
   want["blocks"]=ordered
   need(all(q["blocks"][k]==p["blocks"][k]for k in p["blocks"]if k!="ng_root"),"all original success/private/generation/failure bodies unchanged")
  need(q==want and list(q["blocks"])==list(want["blocks"]),"whole exact ordered SSA relation")
  rows.append(dict(function=name,before=pin(old[name]),after=pin(new[name]),whole_SSA_relation=True))
 return rows
def main():
 out=R/"independent-source-v1";out.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.adam-held-view-root.independent-source.v1",status="FAIL",native_executed=False,VM_executed=False,damaged_Owner_executed=False,malformed_wire_executed=False,pure_source_AST_mutations_only=True,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),refusals=[])
 try:
  V=module(VP,"original_parser");S=module(SP,"original_ssa");old={n:(D/"before"/(n+".hepta")).read_bytes()for n in OLD};new={n:(D/"after"/(n+".hepta")).read_bytes()for n in OLD};r["relations"]=check(V,S,old,new)
  mutations=[
  ("omit-held-sum",C,"int.add.wrap(referenced,held_count)","int.add.wrap(referenced,zero)"),
  ("count-inexact",C,"compare.eq(total,expected)","compare.ge(total,expected)"),
  ("held-unbounded",C,"bool.and(exact,held_bounded)","bool.and(exact,exact)"),
  ("wrong-held-field",C,'held_offset:u64 = const() {"value":600}','held_offset:u64 = const() {"value":608}'),
  ("wrong-held-read",C,'call(s,held_at) {"function":"selfmul_getw_capacity_pub4_v1"}','call(s,total_at) {"function":"selfmul_getw_capacity_pub4_v1"}'),
  ("wrong-private-sum",C,"int.add.wrap(graph_count,private_count)","int.add.wrap(graph_count,zero)"),
  ("wrong-gradient-sum",C,"int.add.wrap(subtotal,grad_count)","int.add.wrap(subtotal,zero)"),
  ("unbounded-private",C,"compare.le(private_count,limit)","compare.ge(private_count,zero)"),
  ("audit-ignored",C,"bool.and(bounded,audited)","bool.and(bounded,bounded)"),
  ("F64-expansion",C,"compare.eq(dtype,zero)","compare.ge(dtype,zero)"),
  ("lowrank-expansion",C,"compare.gt(rank,four)","compare.ge(rank,zero)"),
  ("u64-bound-expansion",C,'limit:u64 = const() {"value":4294967295}','limit:u64 = const() {"value":18446744073709551615}'),
  ("held-still-zero",B,"bit.or(_ident161,_ident8)","bit.or(_ident161,_ident164)"),
  ("remove-another-field",B,"bit.or(_ident157,_ident160)","bit.or(_ident157,_ident8)"),
  ("drop-held-read",B,'call(metadata_s,_ident163) {"function":"selfmul_getw_capacity_pub4_v1"}','const() {"value":0}'),
  ("skip-counter-check",B,"bool.and(_ident255,_ident257)","bool.and(_ident255,_ident255)"),
  ("wrong-self-check",B,"compare.eq(_ident217,metadata_node)","compare.ne(_ident217,metadata_node)"),
  ("total-bound-relaxed",B,"compare.le(_ident225,_ident226)","compare.ge(_ident225,_ident8)"),
  ("graph-bound-relaxed",B,"compare.le(_ident230,_ident231)","compare.ge(_ident230,_ident8)"),
  ("root-view-accepted",B,"bit.or(_ident181,_ident184)","bit.or(_ident181,_ident8)"),
  ("bridge-any-leaf",G,'{"function":"owned_rankn_adam_plain"}','{"function":"owned_rankn_adam_any"}'),
  ("bridge-zero-accepted",G,"compare.eq(ah_valid,ah_one)","compare.ne(ah_valid,ah_one)"),
  ("bridge-uid-wrong",G,"private(ah_s,ah_node,ah_generation)","private(ah_s,ah_node,ah_node)"),
  ("bridge-failure-accepted",G,"branch ah_ok private(ah_s,ah_node,ah_generation) zero()","branch ah_ok private(ah_s,ah_node,ah_generation) private(ah_s,ah_node,ah_generation)"),
  ("bridge-wrong-node",G,"call(ah_s,ah_node)","call(ah_s,ah_generation)"),
  ("bridge-direct-pointer",G,'call(private_s,private_node,private_generation) {"function":"rankn_previous_private_tensor"}','call(private_s,private_node) {"function":"dptr"}')]
  for label,name,a,b in mutations:
   t=new[name].decode();need(t.count(a)==1,"one pure source mutation");body=t.replace(a,b,1).encode();candidate=dict(new);candidate[name]=body;caught=None
   try:check(V,S,old,candidate)
   except Exception as e:caught=dict(type=type(e).__name__,message=str(e))
   need(caught is not None,"updated-pin source mutant refused");put(out/(label+".hepta"),body);r["refusals"].append(dict(label=label,function=name,mutant=pin(body),updated_pin=True,rejection=caught))
  parent=(BASE/"owner/adam-rankn-state-v2/source-v2/package/source82/tools/current_runtime/source/runtime.hepta").read_bytes();candidate=(D/"package/source82/tools/current_runtime/source/runtime.hepta").read_bytes()
  need(pin(parent)["sha256"]=="82680f16700731ccdfaebd9afce0e22f7c8a23275be26f7e25e0158864c62ec9"and pin(candidate)["sha256"]=="38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac","complete runtime pins")
  parse=lambda b:{m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M)}
  pd,nd=parse(parent),parse(candidate);need(set(pd)==set(nd)and len(pd)==4540 and {n for n in pd if pd[n]!=nd[n]}==set(OLD),"all4537 other bodies unchanged");need(all(pd[n]==old[n]and nd[n]==new[n]for n in OLD),"complete three actual body bindings")
  callers=lambda name:sorted(n for n,b in pd.items()if ('"function":"'+name+'"').encode()in b)
  need(callers(C)==[B]and callers(B)==["owned_rankn_adam_leaf","owned_rankn_adam_plain"],"complete counts-call domain")
  closure=set();todo=["owned_rankn_adam_plain"]
  while todo:
   n=todo.pop()
   if n in closure:continue
   closure.add(n);todo.extend(x.decode()for x in re.findall(rb'"function":"([^"]+)"',nd[n]))
  need(G not in closure,"no bridge recursion")
  context={}
  for n in sorted(closure|{"owned_rankn_adam_leaf","private_tensor","rankn_previous_private_tensor","private_tensor_retain","private_tensor_release","to_view_root_retain","to_view_base_node","to_view_base_release","gradient_leaf_state_r53_v1"}):
   if n not in OLD:need(pd[n]==nd[n],"original lifecycle/provider unchanged")
   context[n]=dict(content=pin(nd[n]),complete_text=nd[n].decode())
  put(out/"COMPLETE_CONTEXT.json",enc(context));r["context"]=pin(enc(context))
  r["whole_runtime_binding"]=dict(parent=pin(parent),candidate=pin(candidate),unchanged_other_bodies=4537,counts_callers=callers(C),basic_callers=callers(B),bridge_closure=sorted(closure),bridge_recursive=False)
  r["integer_argument"]=dict(bound_each=4294967295,sum_upper_bound=17179869180,sum_strictly_below_u64=True,conditional_on_complete_basic=True,counts_alone_not_full_domain=True,old_basic_success_requires_held_zero=True,original_leaf_extra_equality_still_forces_held_zero=True,old_read_order_retained=True,new_basic_success_requires_exact_graph_private_gradient_view_sum=True)
  r["scope"]="Plain high-rank F32 root geometry and exact bounded counters; original incarnation/storage/version/view checks remain. Pure source relations do not grant arbitrary malformed-Owner or first-trap qualification. No forbidden dynamic inputs are constructed or run."
  need(len(r["refusals"])==26 and time.process_time()-cpu<=10 and time.monotonic()-start<15,"complete26 and original bounds")
  r["status"]="PASS_THREE_COMPLETE_BODIES_26_PURE_SOURCE_REFUSALS"
 except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e))
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(out/"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(r["status"]!="PASS_THREE_COMPLETE_BODIES_26_PURE_SOURCE_REFUSALS")
if __name__=="__main__":raise SystemExit(main())
