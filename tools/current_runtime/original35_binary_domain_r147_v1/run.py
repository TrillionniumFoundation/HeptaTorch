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
result=dict(schema="heptatorch.original35.actual3335-binary-independent-proof.r147.v1",status="RUNNING",native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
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
 helper=load(H/"binary_prefix.py","audit_actual3335_binary")
 basis=load(H/"command_routes_basis.py","audit_original_command_basis")
 partition=load(H/"fe_partition.py","audit_original_partition")
 proof=helper.prove_binary(actual,old,basis,partition);save("binary-proof.json",proof)
 controls=[]
 changes=[
 ("F64-prefix-dtype-boundary","binary",b'{"value":4}',b'{"value":0}'),
 ("Half-prefix-dtype-boundary","f64inplacead_previous_binary",b'v15:u64 = const() {"value":5}',b'v15:u64 = const() {"value":0}'),
 ("retained-copysign-operation-boundary","halfscalar2975_previous_binary",b'{"value":16}',b'{"value":3}'),
 ("original-rank-boundary","valid",b'{"value":4}',b'{"value":3}'),
 ("original-error-return","terror",b'v13:u64 = const() {"value":0}',b'v13:u64 = const() {"value":1}'),
 ("original-terminal-body","public_f64_binary",b"end\n",b"end\n\n")]
 for label,name,a,b in changes:
  count=2 if label=="F64-prefix-dtype-boundary" else 1
  assert actual[name].count(a)==count
  bad=dict(actual);bad[name]=actual[name].replace(a,b,count)
  try:helper.prove_binary(bad,old,basis,partition)
  except (ValueError,AssertionError,KeyError) as exc:controls.append(dict(name=label,function=name,rejected=True,error=str(exc),original=pin(actual[name]),altered=pin(bad[name])))
  else:raise AssertionError("source corruption admitted: "+label)
 save("six-source-corruption-controls.json",controls)
 assert all(pin(Path(p).read_bytes())==expected for p,expected in before.items())
 assert (H/"config.json").read_bytes()==config_raw
 result.update(status="PASS_ACTUAL_BINARY_PREFIXES_AND_SIX_SOURCE_CONTROLS",source=pin(source),canonical=pin(canonical),full_proof=pin((H/"binary-proof.json").read_bytes()),controls=pin((H/"six-source-corruption-controls.json").read_bytes()),controls_rejected=len(controls),all_complete_inputs_unchanged=True,inputs=before)
except BaseException:
 result.update(status="FAIL_ACTUAL_BINARY_PREFIX_RETAINED",traceback=traceback.format_exc())
 save("report.json",result);print(result["traceback"],file=sys.stderr,flush=True);raise
save("report.json",result)
print(json.dumps({k:result[k] for k in ("status","full_proof","controls_rejected","source","canonical","all_complete_inputs_unchanged")},sort_keys=True),flush=True)
