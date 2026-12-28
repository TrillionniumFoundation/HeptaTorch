"""Create-only c6d8 view component preparation. No HIA/compiler/native execution."""
import ast,base64,hashlib,json,lzma,os,re,resource,signal,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole write/readback")
 return dict(path=str(p),**pin(b))
def read(e):
 raw=Path(e["path"]).read_bytes();need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole input "+e["path"]);return raw
def mod(raw,path):
 m=types.ModuleType(Path(path).stem.replace(".","_"));m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python -I -S -B")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 qr=Path(sys.argv[1]).read_bytes();q=json.loads(qr);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
 put(O/"REQUEST.raw.json",qr);start=time.monotonic();cpu=time.process_time();R=dict(schema="r47.f32-view-query.preparation.v1",status="RUNNING",host="desktop",budget=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),files=[],HIA_model_executed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False)
 exitcode=1
 try:
  need(read(q["controller"])==Path(__file__).read_bytes(),"whole executing controller")
  need(q["schema"]==R["schema"],"fixed preparation schema")
  controls={}
  for rel,row in q["files"].items():
   need(rel and not rel.startswith("/")and".."not in Path(rel).parts,"safe relative member")
   raw=base64.b64decode(row["base64"],validate=True)if"base64"in row else row["text"].encode()
   need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete transfer "+rel)
   R["files"].append(put(O/"controls"/rel,raw));controls[rel]=raw
   if rel.endswith(".py"):ast.parse(raw);compile(raw,str(O/"controls"/rel),"exec")
  I=json.loads(read(q["index"]));runtime=read(q["runtime"]);owner=read(q["owner"]);builder=read(q["builder"])
  B=mod(builder,q["builder"]["path"]);parsed=B.parse_source(runtime);F=parsed["definitions"]
  need(len(F)==I["functions"]==4460,"complete parent aggregate definitions")
  S=json.loads(controls["PATCH_SPEC.json"]);V=mod(controls["VERIFY.py"],str(O/"controls/VERIFY.py"))
  structure=V.verify(controls["PATCH_SPEC.json"],owner,controls["TRANSFORM.py"],controls["SSA_CHECK.original.py"])
  T=mod(controls["TRANSFORM.py"],str(O/"controls/TRANSFORM.py"));after=T.apply_owner(owner,S)
  ap=B.parse_source(after,unit=True);bp=B.parse_source(owner,unit=True)
  need(set(ap["definitions"])==set(bp["definitions"]),"original parser all owner definitions")
  for row in S["functions"]:
   need(F[row["name"]]==row["before"]["text"].encode(),"actual aggregate complete before")
   need(ap["definitions"][row["name"]]==row["after"]["text"].encode(),"actual unit complete after")
  put(O/"STRUCTURE.json",structure)
  roots={"view","record","descriptor","typed_descriptor","tnew","gradient_parent_at","native_f32_graph_arity_r46_v1","native_f32_graph_lease_r46_v1","publicinspect_lookup_v1","getr","getw","dptr","putw","so_uget","native_half_owned_graph_type_admit_r47_v1","native_half_complex_owned_graph_type_admit_r47_v1"}
  need(roots<=set(F),"all exact named contracts")
  names=set(roots);queue=list(roots)
  while queue:
   name=queue.pop()
   for child in re.findall(rb'"function":"([^"]+)"',F[name]):
    child=child.decode()
    if ("record"in child or"descriptor"in child)and child in F and child not in names:names.add(child);queue.append(child)
  C={name:dict(pin(F[name]),whole_utf8=F[name].decode())for name in sorted(names)}
  contracts=put(O/"CONTRACTS.json",dict(schema="r47.f32-view-query.contracts.v1",parent_runtime=pin(runtime),whole_definitions=len(F),functions=C))
  xz=read(q["root_owner"]);raw=lzma.decompress(xz)
  need(pin(raw)==q["root_owner_decoded"],"whole actual root Owner decode")
  census_raw=read(q["root_census"]);census=json.loads(census_raw)
  need(census["frame"]==4 and census["label"]=="root-created"and census["next_node"]==2 and set(census["all_live_descriptors84"])=={"1"},"fixed root-only historical snapshot")
  put(O/"ROOT_OWNER.xz",xz);put(O/"ROOT_CENSUS.json",census_raw)
  for label in("runtime","owner","builder","index","root_owner","root_census"):read(q[label])
  R.update(status="PASS_PREPARATION_AND_COMPONENT_STRUCTURE_ONLY",structure=structure,contracts=contracts,original_runtime=pin(runtime),actual_owner=pin(owner),candidate_owner=pin(after),root_owner_decoded=pin(raw),ast_count=sum(n.endswith(".py")for n in controls),changed_functions=[r["name"]for r in S["functions"]])
  exitcode=0
 except BaseException as e:R.update(status="FAIL_PREPARATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(O/"REPORT.json",R);put(O/"ACTUAL.json",dict(schema="r47.f32-view-query.preparation-actual.v1",report=rp,exit_code=exitcode,argv=sys.argv,python=sys.executable,host="desktop",resource_cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),resource_as=list(resource.getrlimit(resource.RLIMIT_AS)),HIA_model_executed=False,compiler_executed=False,native_executed=False))
  print(json.dumps(dict(status=R["status"],report=rp,exit_code=exitcode,wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"],error=R.get("error")),sort_keys=True),flush=True)
  signal.alarm(0)
 raise SystemExit(exitcode)
if __name__=="__main__":main()
