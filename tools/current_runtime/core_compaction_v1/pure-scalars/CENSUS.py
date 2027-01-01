import ast,collections,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
I=json.loads("{\"root\":\"/tmp/heptatorch-dead-pure-scalar-census61-v1\",\"build\":{\"bytes\":104691,\"path\":\"/tmp/heptatorch-dead-parameters-native-cp172-v1/native/result/cold/build.json\",\"sha256\":\"9d7499b575072004a4ef4cc4b3f44933407b48611d807af942dce77e2299df6f\"},\"builder\":{\"path\":\"/tmp/heptatorch-empty-where-composed4483-v2/package/tools/current_runtime/build.py\",\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\"},\"VM\":{\"path\":\"/tmp/heptatorch-empty-gradient-remote-cp166-v1/ORIGINAL_SOURCE_VM.py\",\"bytes\":7092,\"sha256\":\"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c\"},\"excluded_units\":[\"rng03\",\"owners\",\"scan3920v1_24\"]}")
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path(I["root"]);R.mkdir(exist_ok=False);start=time.monotonic();cpu=time.process_time();watch={}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(row):
 p=Path(row["path"]);need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink")
 a=version(p);need(stat.S_ISREG(a[2])and a[3]==1,"regular single link")
 b=p.read_bytes();need(version(p)==a and pin(b)=={k:row[k]for k in("bytes","sha256")},"whole input")
 watch[str(p)]={"version":a,"pin":pin(b)};return b
def put(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output");return {"path":str(p),**pin(b)}
def module(name,row):
 raw=read(row);ast.parse(raw);m=types.ModuleType(name);m.__file__=row["path"];sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def audit(event,args):
 if event=="subprocess.Popen" or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("readonly census")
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
report={"schema":"heptatorch.dead-pure-scalar.census61.v1","status":"FAIL","source_modified":False,"native_executed":False,"semantic_qualification":False}
try:
 M=module("_census_builder",I["builder"]);V=module("_census_vm",I["VM"]);build=json.loads(read(I["build"]));need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and len(build["units"])==64,"actual complete native inputs")
 cold=Path(I["build"]["path"]).parent;records=[];counts=collections.Counter();by_opcode=collections.Counter()
 for unit,proc in zip(build["units"],build["processes"]):
  need(unit["name"]==proc["name"],"all units in order")
  raw=read({"path":str(cold/(unit["name"]+".hepta")),"bytes":proc["input_bytes"],"sha256":unit["source_sha256"]})
  if unit["name"]in I["excluded_units"]:continue
  parsed=M.parse_source(raw,unit=True)
  for name,body in parsed["definitions"].items():
   f=V.parse(body.decode());counts["functions"]+=1;removed=[]
   for label,block in f["blocks"].items():
    counts["blocks"]+=1;scope=dict(block["params"]);pure=[];ops=block["code"][:-1];terminal=block["code"][-1]
    for ordinal,op in enumerate(ops):
     need(op[0]=="op"and all(n in scope for n in op[3]),"all whole operations defined")
     pure.append(eligible(op,scope))
     for out,t in op[1]:scope[out]=t
     counts["operations"]+=1
    kind=terminal[0]
    if kind=="ret":used=terminal[1]
    elif kind=="jump":used=terminal[2]
    elif kind=="branch":used=[terminal[1]]+terminal[3]+terminal[5]
    else:raise AssertionError("original terminator")
    need(all(x in scope for x in used),"all terminal operands")
    live=set(used)
    for ordinal in range(len(ops)-1,-1,-1):
     op=ops[ordinal];outputs=[x[0]for x in op[1]]
     if pure[ordinal]and all(x not in live for x in outputs):
      removed.append({"block":label,"ordinal":ordinal,"instruction":op,"later_live_uses":False});by_opcode[op[2]]+=1
     else:
      live.difference_update(outputs);live.update(op[3])
   if removed:records.append({"unit":unit["name"],"function":name,"original":pin(body),"removed_candidate_operations":list(reversed(removed))})
 for path,x in watch.items():need(version(Path(path))==x["version"]and pin(Path(path).read_bytes())==x["pin"],"all original inputs stable")
 report.update(status="PASS_COMPLETE61_READONLY_PURE_SCALAR_CENSUS",counts=dict(counts),candidate_functions=len(records),candidate_operations=sum(by_opcode.values()),by_opcode=dict(by_opcode),functions=records,fixed_inputs=I,physical_inputs=watch,original14_limits=M.LIMITS,excluded_units=I["excluded_units"],all_original_functions_and_effectful_operations_retained=True)
except BaseException as e:report["error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
report.update(cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start)
row=put("REPORT.json",enc(report))
print(json.dumps({"status":report["status"],"report":row,"counts":report.get("counts"),"candidate_functions":report.get("candidate_functions"),"candidate_operations":report.get("candidate_operations"),"by_opcode":report.get("by_opcode"),"error":report.get("error")},sort_keys=True),flush=True)
if report["status"]!="PASS_COMPLETE61_READONLY_PURE_SCALAR_CENSUS":raise SystemExit(1)
