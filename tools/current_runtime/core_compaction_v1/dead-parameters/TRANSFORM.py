#!/usr/bin/env python3
"""Eliminate only unobserved non-entry block parameters; retain every operation."""
import ast,collections,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
I=json.loads("{\"root\":\"/tmp/heptatorch-nonentry-dead-parameters-61units-v1\",\"build\":{\"path\":\"/tmp/heptatorch-empty-where4483-native-cp169-v2/native/result/cold/build.json\",\"bytes\":104427,\"sha256\":\"4a3eba8e5efa5a4a4dc95a580b640557498bf944b515248c517501ab47f71cc1\"},\"builder\":{\"path\":\"/tmp/heptatorch-empty-where-composed4483-v2/package/tools/current_runtime/build.py\",\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\"},\"VM\":{\"path\":\"/tmp/heptatorch-empty-gradient-remote-cp166-v1/ORIGINAL_SOURCE_VM.py\",\"bytes\":7092,\"sha256\":\"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c\"},\"runtime\":{\"path\":\"/tmp/heptatorch-empty-where4483-native-cp169-v2/native/result/cold/runtime.hepta\",\"bytes\":15676925,\"sha256\":\"7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3\"},\"excluded_units\":[\"rng03\",\"owners\",\"scan3920v1_24\"]}")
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
def analyze(F):
 blocks=F["blocks"];entry=F["entry"];need(entry in blocks and F["params"]==blocks[entry]["params"],"exact function entry binding")
 seeds={(entry,i)for i in range(len(blocks[entry]["params"]))};edges=[];operations=0
 for label,b in blocks.items():
  names=[x[0]for x in b["params"]];need(len(set(names))==len(names),"unique block formal names")
  scope={n:("param",i)for i,n in enumerate(names)}
  def use(n):
   need(n in scope,"defined source operand");value=scope[n]
   if value[0]=="param":seeds.add((label,value[1]))
  def edge(target,values):
   need(target in blocks and len(values)==len(blocks[target]["params"]),"whole typed edge arity")
   for j,n in enumerate(values):
    need(n in scope,"defined edge operand")
    if scope[n][0]=="param":edges.append(((label,scope[n][1]),(target,j)))
  need(b["code"]and b["code"][-1][0]in("jump","branch","ret"),"complete terminator")
  for ordinal,inst in enumerate(b["code"]):
   kind=inst[0]
   if kind=="op":
    operations+=1
    for n in inst[3]:use(n)
    for n,t in inst[1]:scope[n]=("result",ordinal)
   else:
    need(ordinal==len(b["code"])-1,"no skipped source instructions")
    if kind=="jump":edge(inst[1],inst[2])
    elif kind=="branch":use(inst[1]);edge(inst[2],inst[3]);edge(inst[4],inst[5])
    elif kind=="ret":
     for n in inst[1]:use(n)
    else:raise AssertionError("unknown original parser instruction")
 incoming=collections.defaultdict(list)
 for a,b in edges:incoming[b].append(a)
 live=set(seeds);queue=collections.deque(seeds)
 while queue:
  for p in incoming[queue.popleft()]:
   if p not in live:live.add(p);queue.append(p)
 remove={label:[i for i in range(len(b["params"]))if(label,i)not in live]for label,b in blocks.items()}
 need(not remove[entry],"public entry formals preserved")
 return remove,{"seeds":[list(x)for x in sorted(seeds)],"live":[list(x)for x in sorted(live)],"forwarding_edges":[[list(a),list(b)]for a,b in edges],"operations":operations}
def rewrite(body,F,remove):
 lines=body.decode("ascii").splitlines();out=[lines[0]];label=None;at=0
 for line in lines[1:-1]:
  m=V.BLOCK.fullmatch(line)
  if m:
   label=m[1];at=0;kept=[x for i,x in enumerate(F["blocks"][label]["params"])if i not in remove[label]]
   out.append("block "+label+"("+",".join(n+":"+t for n,t in kept)+")");continue
  inst=F["blocks"][label]["code"][at];at+=1
  def edge(target,values):return target+"("+",".join(x for i,x in enumerate(values)if i not in remove[target])+")"
  if inst[0]=="jump":out.append("  jump "+edge(inst[1],inst[2]))
  elif inst[0]=="branch":out.append("  branch "+inst[1]+" "+edge(inst[2],inst[3])+" "+edge(inst[4],inst[5]))
  else:out.append(line)
 out.append(lines[-1]);return("\n".join(out)+"\n").encode()
def verify(before,after,remove):
 old,new=V.parse(before.decode()),V.parse(after.decode());expected=json.loads(json.dumps(old))
 needed,graph=analyze(old);need(remove==needed,"exact least fixed point removal")
 for label,block in expected["blocks"].items():
  block["params"]=[x for i,x in enumerate(block["params"])if i not in remove[label]]
  for inst in block["code"]:
   if inst[0]=="jump":inst[2]=[x for i,x in enumerate(inst[2])if i not in remove[inst[1]]]
   elif inst[0]=="branch":
    inst[3]=[x for i,x in enumerate(inst[3])if i not in remove[inst[2]]]
    inst[5]=[x for i,x in enumerate(inst[5])if i not in remove[inst[4]]]
 need(json.loads(json.dumps(new))==expected,"complete original-parser AST except proved dead argument slots")
 need(before.splitlines()[0]==after.splitlines()[0],"entire public function header identical")
 oldops=[x for x in before.splitlines()if b" = "in x];newops=[x for x in after.splitlines()if b" = "in x]
 need(oldops==newops,"every original operation line and operand unchanged")
 analyze(new)
 return graph
report={"schema":"heptatorch.nonentry-dead-parameters.all61-core-units.v1","status":"FAIL","compiler_executed":False,"native_executed":False,"models_executed":False,"qualification":None}
try:
 put("PROGRAM.py",Path(__file__).read_bytes());put("FIXED_INPUTS.json",enc(I));M=mod("_deadparams_original_builder",I["builder"]);V=mod("_deadparams_original_parser",I["VM"]);J=json.loads(read(I["build"]));runtime=read(I["runtime"])
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and len(J["units"])==64,"complete original native population")
 cold=Path(I["build"]["path"]).parent;records=[];unit_rows=[];changes={};counts={"functions_examined":0,"changed_functions":0,"removed_nonentry_parameters":0,"removed_incoming_argument_slots":0,"operations_preserved":0};failures=[]
 for u,pr in zip(J["units"],J["processes"]):
  need(u["name"]==pr["name"],"fixed unit order");raw=read({"path":str(cold/(u["name"]+".hepta")),"bytes":pr["input_bytes"],"sha256":u["source_sha256"]});parsed=M.parse_source(raw,unit=True);newraw=raw;local=[]
  if u["name"]not in I["excluded_units"]:
   for name,body in parsed["definitions"].items():
    F=V.parse(body.decode());remove,g=analyze(F);counts["functions_examined"]+=1;counts["operations_preserved"]+=g["operations"];number=sum(map(len,remove.values()))
    if not number:continue
    after=rewrite(body,F,remove);verify(body,after,remove);need(body!=after and raw.count(body)==newraw.count(body)==1,"whole unique function replacement")
    newraw=newraw.replace(body,after,1);need(name not in changes,"one changed aggregate function");changes[name]=(body,after)
    slots=sum(1 for a,b in g["forwarding_edges"]if b[1]in remove[b[0]])
    actual_slots=0
    for block in F["blocks"].values():
     inst=block["code"][-1]
     if inst[0]=="jump":actual_slots+=len(remove[inst[1]])
     elif inst[0]=="branch":actual_slots+=len(remove[inst[2]])+len(remove[inst[4]])
    row={"unit":u["name"],"function":name,"before":pin(body),"after":pin(after),"complete_before_utf8":body.decode(),"complete_after_utf8":after.decode(),"removed_positions":remove,"liveness":g,"removed_nonentry_parameters":number,"removed_incoming_argument_slots":actual_slots,"all_original_operations_and_control_targets_unchanged":True,"entry_and_function_ABI_unchanged":True}
    local.append(row);records.append(row);counts["changed_functions"]+=1;counts["removed_nonentry_parameters"]+=number;counts["removed_incoming_argument_slots"]+=actual_slots
  inverse=newraw
  for row in reversed(local):inverse=inverse.replace(row["complete_after_utf8"].encode(),row["complete_before_utf8"].encode(),1)
  need(inverse==raw,"whole unit forward/reverse equality");q=M.parse_source(newraw,unit=True)
  for key in("imports","signatures","exports","calls","functions","blocks","instructions"):need(q[key]==parsed[key],"original complete source contract "+key)
  file=put("units/"+u["name"]+".hepta",newraw);unit_rows.append({"name":u["name"],"before":pin(raw),"after":file,"changed_functions":len(local),"removed_nonentry_parameters":sum(r["removed_nonentry_parameters"]for r in local),"removed_incoming_argument_slots":sum(r["removed_incoming_argument_slots"]for r in local),"excluded_unit_unchanged":u["name"]in I["excluded_units"]})
 original_runtime=runtime
 for name,(before,after)in changes.items():
  need(runtime.count(before)==1,"one complete aggregate body");runtime=runtime.replace(before,after,1)
 inverse=runtime
 for name,(before,after)in reversed(list(changes.items())):inverse=inverse.replace(after,before,1)
 need(inverse==original_runtime,"whole aggregate inverse")
 a=M.parse_source(original_runtime);b=M.parse_source(runtime)
 for key in("signatures","calls","functions","blocks","instructions"):need(a[key]==b[key],"aggregate complete unchanged contract")
 for name in a["definitions"]:
  need(b["definitions"][name]==(changes[name][1]if name in changes else a["definitions"][name]),"every aggregate body accounted")
 runtime_row=put("runtime.hepta",runtime)
 for path,item in watch.items():need(phys(Path(path))==item["physical"]and pin(Path(path).read_bytes())==item["pin"],"all actual input identities unchanged")
 proof={"schema":"heptatorch.nonentry-dead-parameter-complete-source-relation.v1","fixed_inputs":I,"actual_physical_inputs":watch,"original_scope_reset_semantics":I["VM"],"counts":counts,"units":unit_rows,"functions":records,"runtime_before":pin(original_runtime),"runtime_after":runtime_row,"whole_aggregate_and_all64_unit_inverses":True,"every_original_operation_call_argument_and_possible_trap_retained":True,"only_unobserved_nonentry_parameter_copies_removed":True}
 raw=enc(proof);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"lossless complete proof")
 proof_row=put("COMPLETE_SOURCE_RELATION.json.zlib",packed)
 report.update(status="PASS_ALL61_CORE_UNIT_DEAD_PARAMETER_SOURCE_RELATIONS",counts=counts,units=unit_rows,runtime=runtime_row,proof={"compressed":proof_row,"decoded":pin(raw)},excluded_units_preserved=I["excluded_units"],all_inputs_unchanged=True,original14_limits=M.LIMITS,complete113_package_constructed=False,actual_machine_byte_saving=None)
except BaseException as e:report["exception"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
finally:
 report.update(cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-started);row=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":row,"counts":report.get("counts"),"runtime":report.get("runtime"),"proof":report.get("proof"),"exception":report.get("exception")},sort_keys=True),flush=True)
if report["status"]!="PASS_ALL61_CORE_UNIT_DEAD_PARAMETER_SOURCE_RELATIONS":raise SystemExit(1)
