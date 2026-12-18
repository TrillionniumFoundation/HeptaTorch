import base64,gzip,hashlib,json,re,sys,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
R=Path("/dev/shm/heptatorch-root-publisher-r149-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n")
def load(path,name):
 b=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw,count):
 rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
 out={x[1].decode():x[0] for x in rows}
 assert len(out)==len(rows)==count and raw[:rows[0].start()]+b"".join(out.values())==raw
 return out
result=dict(schema="heptatorch.original35.actual3335-dispatch-composition.r147.v1",status="RUNNING",native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
try:
 assert sys.flags.isolated and not sys.flags.optimize and __debug__
 config_raw=(H/"config.json").read_bytes();config=json.loads(config_raw)
 before={}
 for base,key in ((H,"local"),(R,"external")):
  for n,p in config[key].items():
   path=base/n;b=path.read_bytes();assert path.resolve()==path and path.stat().st_nlink==1 and pin(b)==p
   before[str(path)]=p
 index=json.loads((R/"source-index.json").read_bytes());parts=[]
 for part in index["parts"]:
  assert part["ordinal"]==len(parts)
  raw=base64.b64decode((R/("part-"+str(part["ordinal"]).zfill(2)+".base64")).read_bytes().strip(),validate=True)
  assert pin(raw)==dict(bytes=part["bytes"],sha256=part["sha256"]);parts.append(raw)
 packed=b"".join(parts);assert pin(packed)==index["gzip"]
 raw=gzip.decompress(packed);assert pin(raw)==index["raw"]
 source=raw[:10930800];canonical=raw[10930800:13595017]
 assert pin(source)==dict(bytes=10930800,sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")
 assert pin(canonical)==dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 actual,old=functions(source,3335),functions(canonical,800)
 d=load(H/"command_dispatch.py","audit_actual3335_complete_dispatch")
 basis=d.load(H/"command_routes_basis.py",d.BASIS,"audit_original_dispatch_basis")
 guard=d.load(H/"bounded_guard.py",d.GUARD,"audit_original_dispatch_guard")
 changed=(H/"command_dispatch.py").read_bytes();prior=(H/"command_dispatch_r146.py").read_bytes()
 inverse=json.loads((H/"command-dispatch-r147-inverse.json").read_bytes())
 assert pin(changed)==inverse["derived"] and pin(prior)==inverse["original"]
 restored=changed.decode()
 for e in reversed(inverse["edits"]):
  off=e["offset"];assert restored[off:off+len(e["after"])]==e["after"]
  restored=restored[:off]+e["before"]+restored[off+len(e["after"]):]
 assert restored.encode()==prior
 result.update(stages=[],source=pin(source),canonical=pin(canonical),all_thirteen_original_components_retained=True,complete_dispatch_whole_inverse=inverse)
 def stage(name,fn):
  started=time.monotonic();row=dict(name=name,status="FAIL")
  try:row["result"]=fn();row["status"]="PASS_SOURCE_PREDICATE_ONLY"
  except BaseException:row["traceback"]=traceback.format_exc()
  row["seconds"]=time.monotonic()-started;result["stages"].append(row)
  save("report.json",result);print(json.dumps({k:row[k] for k in ("name","status","seconds")},sort_keys=True),flush=True)
 def primitives():
  names=("getr","getw","object_address","dptr","so_uget","tensor_dtype","frame_valid")
  assert all(actual[n]==old[n] for n in names)
  return {n:pin(actual[n]) for n in names}
 stage("all-original-primitive-bodies",primitives)
 stage("retained-whole-body-inverses",lambda:d.actual_retained_bodies(actual,old,basis))
 stage("actual-outer-command-prefixes",lambda:d.command_prefixes(actual,guard))
 stage("actual-family-tail",lambda:d.command_family_suffix(actual,guard,basis))
 stage("actual-frame-family-induction",lambda:d.frame_family_induction(actual,old,guard,basis))
 stage("actual-entry",lambda:d.entry_protocol(actual,old,basis))
 stage("actual-lookup-original-domain",lambda:d.lookup_domains(actual,old,guard))
 stage("actual-command-argument",lambda:d.command_argument_domain(actual,old,basis))
 stage("original-predicate-delegations",lambda:basis.predicate_routes(actual))
 stage("original-to-command-delegations",lambda:basis.to_command_routes(actual["to_command"],old["to_command"]))
 stage("original-logical-dispatch",lambda:basis.logical_previous_route(actual,old))
 stage("original-owner-offset",lambda:basis.original_owner_offset_path(actual,old))
 stage("original-resource-binary",lambda:d.actual_resource_binary(actual,old,basis))

 assert all(pin(Path(p).read_bytes())==expected for p,expected in before.items())
 assert (H/"config.json").read_bytes()==config_raw
 result["whole_input_before_after"]=before;result["all_complete_inputs_unchanged"]=True
 failures=[r["name"] for r in result["stages"] if r["status"]!="PASS_SOURCE_PREDICATE_ONLY"]
 result["failures"]=failures
 result["status"]="FAIL_ACTUAL_SOURCE_DOMAIN_RETAINED" if failures else "PASS_ALL_ORIGINAL_DISPATCH_COMPONENTS_SOURCE_ONLY"
 save("report.json",result)
except BaseException:
 result.update(status="FAIL_DISPATCH_CONTROLLER_RETAINED",traceback=traceback.format_exc())
 save("report.json",result);print(result["traceback"],file=sys.stderr,flush=True);raise
full=(H/"report.json").read_bytes();packed=gzip.compress(full,compresslevel=9,mtime=0)
(H/"report.json.gz").write_bytes(packed)
summary=dict(status=result["status"],stages=len(result["stages"]),passed=len(result["stages"])-len(failures),failed=len(failures),failures=failures,report=pin(full),gzip=pin(packed),all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
save("summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(int(bool(failures)))
