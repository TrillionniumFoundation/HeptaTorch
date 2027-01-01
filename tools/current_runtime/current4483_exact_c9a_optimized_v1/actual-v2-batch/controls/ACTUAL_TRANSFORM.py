#!/usr/bin/env python3
"""Version3: original fixed85 checks plus one-pass disjoint whole-function aggregate replay."""
import ast,collections,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
I=json.loads("{\"root\":\"/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1/actual-v2-batch/transformed\",\"build\":{\"path\":\"/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1/actual-v2-batch/historical-source-population/build.json\",\"bytes\":106463,\"sha256\":\"6aba3360b3dbb7d8c61f5afb4484b7aad99aa65366494f8a82970cf5a0186fe9\"},\"builder\":{\"path\":\"/workspace/library-files/heptatorch-execution-cp175/source/recovered9d0b/package/tools/current_runtime/build.py\",\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\"},\"VM\":{\"path\":\"/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1/frozen-v5/ORIGINAL_SOURCE_VM.py\",\"bytes\":7092,\"sha256\":\"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c\"},\"excluded_units\":[\"rng03\",\"owners\",\"scan3920v1_24\"],\"runtime\":{\"path\":\"/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1/actual-v2-batch/historical-source-population/runtime.hepta\",\"bytes\":15672403,\"sha256\":\"9d0b0b335f20ba5f73a14cf16938fec50582d5eaa99d5337a7affd85903b2208\"},\"frozen_scope\":{\"path\":\"/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1/frozen-v5/ORIGINAL263_FROZEN85_SCOPE.json\",\"bytes\":76598,\"sha256\":\"3e5416c8cf8e42d88cf15e2e786c463ca55d20fe24c06287a1029d09e4f4b424\"}}")
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path(I["root"]);R.mkdir(exist_ok=False);(R/"units").mkdir();started=time.monotonic();cpu=time.process_time();watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.stat();return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");a=phys(p)
 need(stat.S_ISREG(a["mode"])and a["nlink"]==1,"single regular input");b=p.read_bytes()
 need(phys(p)==a and pin(b)=={"bytes":row["bytes"],"sha256":row["sha256"]},"whole stable fixed input")
 watch[str(p)]={"pin":pin(b),"physical":a};return b
def put(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete durable output");return {"path":str(p),**pin(b)}
def mod(name,row):
 raw=read(row);ast.parse(raw);m=types.ModuleType(name);m.__file__=row["path"];sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source construction only")
sys.addaudithook(audit)
ints={"u8":8,"u64":64,"usize":64}
scalar=set(ints)|{"bool"}
def eligible(inst,scope):
 _,outputs,op,names,attr=inst
 if len(outputs)!=1:return False
 name,t=outputs[0];types=[scope[n]for n in names]
 if t not in scalar:return False
 if op=="const":
  if names or set(attr)!={"value"}:return False
  x=attr["value"];return type(x)is bool if t=="bool" else type(x)is int and 0<=x<(1<<ints[t])
 if attr:return op=="int.cast"and attr=={"mode":"wrap"}and len(types)==1 and types[0]in ints and t in ints
 if op in("int.add.wrap","int.sub.wrap","int.mul.wrap"):return t in("u64","usize")and len(types)==2 and all(x==t for x in types)
 if op in("bit.and","bit.or","bit.xor"):return t in ints and len(types)==2 and all(x==t for x in types)
 if op in("bool.and","bool.or"):return t=="bool"and types==["bool","bool"]
 if op=="bool.not":return t=="bool"and types==["bool"]
 if op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"):return t=="bool"and len(types)==2 and types[0]==types[1]and types[0]in ints
 if op=="select":return types==["bool",t,t]
 return False
def plan(F):
 removals={};count=collections.Counter();facts={}
 for label,b in F["blocks"].items():
  scope=dict(b["params"]);need(len(scope)==len(b["params"]),"unique block parameters");ops=b["code"][:-1];terminal=b["code"][-1];pure=[];types=[]
  for op in ops:
   need(op[0]=="op"and all(x in scope for x in op[3]),"all original op inputs defined")
   pure.append(eligible(op,scope));types.append([scope[n]for n in op[3]])
   for out,t in op[1]:
    need(out not in scope,"strict unique original block SSA");scope[out]=t
  if terminal[0]=="ret":uses=terminal[1]
  elif terminal[0]=="jump":uses=terminal[2]
  elif terminal[0]=="branch":uses=[terminal[1]]+terminal[3]+terminal[5]
  else:raise AssertionError("complete original terminator")
  need(all(n in scope for n in uses),"defined original terminal uses");live=set(uses);removed=[]
  for i in range(len(ops)-1,-1,-1):
   op=ops[i];outputs=[n for n,t in op[1]]
   if pure[i]and all(n not in live for n in outputs):
    removed.append(i);count[op[2]]+=1
   else:live.difference_update(outputs);live.update(op[3])
  removals[label]=sorted(removed)
  facts[label]={"terminal_uses":uses,"removed":[{"ordinal":i,"operation":ops[i],"input_types":types[i],"total_scalar_no_memory_or_call":True}for i in sorted(removed)]}
 return removals,facts,count
def rewrite(body,F,removed):
 out=[];label=None;ordinal=0
 for line in body.decode().splitlines():
  m=V.BLOCK.fullmatch(line)
  if m:label=m[1];ordinal=0;out.append(line)
  elif line.startswith("  "):
   if ordinal not in removed[label]:out.append(line)
   ordinal+=1
  else:out.append(line)
 return("\n".join(out)+"\n").encode()
def verify(before,after,removed):
 old=V.parse(before.decode());new=V.parse(after.decode());expected=json.loads(json.dumps(old))
 exact,_,_=plan(old);need(exact==removed,"exact original dead scalar set")
 for label,b in expected["blocks"].items():b["code"]=[x for i,x in enumerate(b["code"])if i not in removed[label]]
 need(json.loads(json.dumps(new))==expected,"complete AST only removed total dead scalar instructions")
 need(before.splitlines()[0]==after.splitlines()[0],"whole public ABI")
 again,_,_=plan(new);need(not any(again.values()),"complete one-pass local dead scalar fixed point")
def replay_disjoint_complete_bodies(original,pairs):
 spans=[]
 for name,(before,after)in pairs.items():
  marker=("fn "+name+"(").encode()
  need(before.startswith(marker)and after.startswith(marker)and before.endswith(b"\nend\n")and after.endswith(b"\nend\n")and before.splitlines()[0]==after.splitlines()[0],"same complete named function frame")
  at=original.find(before)
  need(at>=0 and original.find(before,at+1)<0,"unique complete aggregate body")
  need(at==0 or original[at-1:at]==b"\n","whole function starts at line boundary")
  spans.append((at,at+len(before),name,before,after))
 spans.sort();parts=[];cursor=0;written=0;records=[]
 for at,end,name,before,after in spans:
  need(at>=cursor,"all replacement ranges disjoint")
  prefix=original[cursor:at];parts.extend((prefix,after));written+=len(prefix)
  records.append({"function":name,"before_start":at,"before_end":end,"after_start":written,"after_end":written+len(after),"before":pin(before),"after":pin(after)})
  written+=len(after);cursor=end
 parts.append(original[cursor:]);result=b"".join(parts)
 for record,span in zip(records,spans):
  after=span[4];at=record["after_start"]
  need(result[at:record["after_end"]]==after and result.find(after)==at and result.find(after,at+1)<0,"each complete resulting body has one exact location")
 return result,records
report={"schema":"heptatorch.dead-pure-scalar.frozen85-batch-source-rewrite.v3","status":"FAIL","native_executed":False,"model_executed":False,"qualification":None}
try:
 put("PROGRAM.py",Path(__file__).read_bytes());put("FIXED_INPUTS.json",enc(I));M=mod("_pure_scalar_original_builder",I["builder"]);V=mod("_pure_scalar_original_vm",I["VM"]);J=json.loads(read(I["build"]));runtime_before=read(I["runtime"])
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and len(J["units"])==64,"complete original native population")
 S=json.loads(read(I["frozen_scope"]));need(S["schema"]=="heptatorch.original263.frozen85-exact-scope.v1"and len(S["functions"])==85,"complete frozen85 scope")
 T={x["function"]:x for x in S["functions"]};seen_target=set()
 need(len(T)==85 and S["functions_examined"]==85 and S["operations_examined"]==11227 and S["functions_whole_bound_without_typed_reanalysis"]==4343 and S["removed_operations"]==263,"honest frozen85 census")
 need(pin(runtime_before)==S["runtime_before"],"scope entire exact9d aggregate")
 cold=Path(I["build"]["path"]).parent;records=[];units=[];changes={};counts=collections.Counter();by_opcode=collections.Counter()
 for u,pr in zip(J["units"],J["processes"]):
  need(u["name"]==pr["name"],"fixed unit order")
  raw=read({"path":str(cold/(u["name"]+".hepta")),"bytes":pr["input_bytes"],"sha256":u["source_sha256"]});a=M.parse_source(raw,unit=True);newraw=raw;local=[]
  if u["name"]not in I["excluded_units"]:
   for name,body in a["definitions"].items():
    if name not in T:
     counts["functions_whole_bound_without_typed_reanalysis"]+=1
     continue
    target=T[name];need(target["unit"]==u["name"]and pin(body)==target["before"]and name not in seen_target,"fixed85 exact original body and unique unit");seen_target.add(name)
    F=V.parse(body.decode());removed,facts,ops=plan(F);counts["functions_examined"]+=1;counts["operations_examined"]+=sum(len(b["code"])-1 for b in F["blocks"].values())
    if not any(removed.values()):continue
    after=rewrite(body,F,removed);verify(body,after,removed)
    need(removed==target["removed_ordinals"]and pin(after)==target["after"],"same fixed263 deletion and whole after body")
    need(raw.count(body)==1 and newraw.count(body)==1 and name not in changes,"unique whole function")
    newraw=newraw.replace(body,after,1);changes[name]=(body,after);by_opcode.update(ops)
    row={"unit":u["name"],"function":name,"before":pin(body),"after":pin(after),"complete_before_utf8":body.decode(),"complete_after_utf8":after.decode(),"removed_ordinals":removed,"typed_dead_scalar_facts":facts,"removed_operations":sum(ops.values()),"original_ABI_block_parameters_and_all_control_edges_unchanged":True,"all_surviving_operation_lines_in_original_order":True}
    records.append(row);local.append(row);counts["changed_functions"]+=1
  b=M.parse_source(newraw,unit=True);removed_count=sum(x["removed_operations"]for x in local)
  for key in("imports","signatures","exports","calls","functions","blocks"):need(a[key]==b[key],"whole unit unchanged observable contract "+key)
  need(b["instructions"]==a["instructions"]-removed_count,"exact instruction delta")
  inverse=newraw
  for row in reversed(local):
   oldbody=row["complete_before_utf8"].encode();newbody=row["complete_after_utf8"].encode();need(inverse.count(newbody)==1,"unique inverse");inverse=inverse.replace(newbody,oldbody,1)
  need(inverse==raw,"whole unit inverse")
  for function,original_body in a["definitions"].items():
   need(b["definitions"][function]==(changes[function][1]if function in changes else original_body),"every untouched unit body entirely identical")
  units.append({"name":u["name"],"before":pin(raw),"after":put("units/"+u["name"]+".hepta",newraw),"changed_functions":len(local),"removed_operations":removed_count,"excluded_unit_unchanged":u["name"]in I["excluded_units"]})
 runtime,runtime_forward_ranges=replay_disjoint_complete_bodies(runtime_before,changes)
 inverse,runtime_inverse_ranges=replay_disjoint_complete_bodies(runtime,{name:(after,before)for name,(before,after)in reversed(list(changes.items()))})
 need(inverse==runtime_before,"whole aggregate inverse")
 a=M.parse_source(runtime_before);b=M.parse_source(runtime)
 for key in("signatures","calls","functions","blocks"):need(a[key]==b[key],"aggregate original observable contract")
 need(b["instructions"]==a["instructions"]-sum(by_opcode.values()),"complete aggregate instruction delta")
 for name,body in a["definitions"].items():need(b["definitions"][name]==(changes[name][1]if name in changes else body),"complete aggregate population")
 need(seen_target==set(T)and counts["functions_examined"]==85 and counts["operations_examined"]==11227 and counts["functions_whole_bound_without_typed_reanalysis"]==4343 and counts["changed_functions"]==85 and sum(by_opcode.values())==263,"85 typed/liveness/AST and4343 whole-body census")
 need(pin(runtime)==S["runtime_after"]and dict(by_opcode)==S["by_opcode"],"exact original c9a aggregate and opcode delta")
 runtime_row=put("runtime.hepta",runtime);counts["removed_operations"]=sum(by_opcode.values())
 for path,x in watch.items():need(phys(Path(path))==x["physical"]and pin(Path(path).read_bytes())==x["pin"],"all original inputs unchanged")
 proof={"schema":"heptatorch.dead-pure-scalar.frozen85-complete-source-inverse.v2","fixed_inputs":I,"counts":dict(counts),"by_opcode":dict(by_opcode),"functions":records,"units":units,"runtime_before":pin(runtime_before),"runtime_after":runtime_row,"whole_aggregate_and_all64_unit_inverses":True,"runtime_forward_ranges":runtime_forward_ranges,"runtime_inverse_ranges":runtime_inverse_ranges,"physical_original_inputs":watch,"surviving_ordered_effects_calls_memory_traps_and_control_edges_preserved":True,"VM_step_counts_intentionally_reduced_not_inherited":True}
 proof_raw=enc(proof);packed=zlib.compress(proof_raw,9);need(zlib.decompress(packed)==proof_raw,"whole compressed proof")
 proof_pin=put("COMPLETE_SOURCE_RELATION.json.zlib",packed)
 report.update(status="PASS_FROZEN85_TOTAL_DEAD_SCALAR_SOURCE_REWRITE",counts=dict(counts),by_opcode=dict(by_opcode),source_counts={k:b[k]for k in("functions","blocks","instructions")},source=runtime_row,units=units,proof={"compressed":proof_pin,"decoded":pin(proof_raw)},all_inputs_unchanged=True,all14_original_limits=M.LIMITS,complete113_package_constructed=False,actual_native_byte_saving=None)
except BaseException as e:report["exception"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
finally:
 report.update(cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-started);row=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":row,"counts":report.get("counts"),"source":report.get("source"),"proof":report.get("proof"),"source_counts":report.get("source_counts"),"exception":report.get("exception")},sort_keys=True),flush=True)
if report["status"]!="PASS_FROZEN85_TOTAL_DEAD_SCALAR_SOURCE_REWRITE":raise SystemExit(1)
