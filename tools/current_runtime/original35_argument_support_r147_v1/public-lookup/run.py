import base64,gzip,hashlib,json,re,sys,traceback,types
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
result=dict(schema="heptatorch.original35.actual-public-lookup-effects-execution.r147.v1",status="RUNNING",native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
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
 helper=load(H/"public_lookup_effects.py","audit_complete_public_lookup_effects")
 partition=load(H/"fe_partition.py","audit_original_lookup_partition")
 readonly=load(H/"f64_clone_guard.py","audit_complete_readonly_closure")
 binary=load(H/"binary_prefix.py","audit_original_error_writer_proof")
 proof=helper.prove_lookup_effects(actual,old,partition,readonly,binary);save("proof.json",proof)
 controls=[]
 changes=[
 ("public-error-code","rankn_previous_public_node",b'v20:u64 = const() {"value":1}',b'v20:u64 = const() {"value":2}'),
 ("public-existing-error-return","rankn_previous_public_node",b'v9:u64 = const() {"value":0}',b'v9:u64 = const() {"value":1}'),
 ("original-rank-boundary","public_node",b'v6:u64 = const() {"value":4}',b'v6:u64 = const() {"value":3}'),
 ("original-public-count-boundary","native_softmin_protocol_public_count",b'v1:u64 = const() {"value":1}',b'v1:u64 = const() {"value":0}'),
 ("live-Tensor-hidden-error-write","so_tensor_live",b'{"function":"so_uget"}',b'{"function":"terror"}')]
 for label,name,a,b in changes:
  assert a in actual[name]
  bad=dict(actual);bad[name]=actual[name].replace(a,b,1)
  try:helper.prove_lookup_effects(bad,old,partition,readonly,binary)
  except (ValueError,AssertionError,KeyError) as exc:controls.append(dict(name=label,function=name,rejected=True,error=str(exc),original=pin(actual[name]),altered=pin(bad[name])))
  else:raise AssertionError("source corruption admitted: "+label)
 save("five-controls.json",controls)
 assert all(pin(Path(p).read_bytes())==expected for p,expected in before.items())
 assert (H/"config.json").read_bytes()==config_raw
 result.update(status="PASS_COMPLETE_PUBLIC_LOOKUP_EFFECTS_AND_FIVE_CONTROLS",source=pin(source),
  proof=pin((H/"proof.json").read_bytes()),controls=pin((H/"five-controls.json").read_bytes()),
  controls_rejected=len(controls),completed_leaves=proof["completed_leaves"],complete_cases=proof["complete_cases"],
  all_complete_inputs_unchanged=True,inputs=before)
except BaseException:
 result.update(status="FAIL_PUBLIC_LOOKUP_EFFECTS_PROOF_RETAINED",traceback=traceback.format_exc())
 save("report.json",result);print(result["traceback"],file=sys.stderr,flush=True);raise
save("report.json",result)
full=(H/"proof.json").read_bytes();packed=gzip.compress(full,compresslevel=9,mtime=0);(H/"proof.json.gz").write_bytes(packed)
print(json.dumps({k:result[k] for k in ("status","source","proof","controls_rejected","completed_leaves","complete_cases","all_complete_inputs_unchanged")},sort_keys=True),flush=True)
print(json.dumps(dict(proof_gzip=pin(packed)),sort_keys=True),flush=True)
