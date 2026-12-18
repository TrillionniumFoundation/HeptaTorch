import base64,gzip,hashlib,json,re,sys,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
R=Path("/dev/shm/heptatorch-root-publisher-r149-v1")
SOURCE=Path("/dev/shm/heptatorch-root-int64-lowrank-r150-v1/out/aggregate.hepta")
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
result=dict(schema="heptatorch.original35.actual3397-argument-execution.r150.v1",
 status="RUNNING",native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
try:
 assert sys.flags.isolated and not sys.flags.optimize and __debug__
 config_raw=(H/"config.json").read_bytes();config=json.loads(config_raw)
 before={}
 for base,key in ((H,"local"),(R,"external")):
  for n,p in config[key].items():
   path=base/n;b=path.read_bytes();assert path.resolve()==path and path.stat().st_nlink==1 and pin(b)==p
   before[str(path)]=p
 source=SOURCE.read_bytes();assert SOURCE.resolve()==SOURCE and SOURCE.stat().st_nlink==1
 assert pin(source)==config["actual_source"];before[str(SOURCE)]=pin(source)
 index=json.loads((R/"source-index.json").read_bytes());parts=[]
 for part in index["parts"]:
  assert part["ordinal"]==len(parts)
  raw=base64.b64decode((R/("part-"+str(part["ordinal"]).zfill(2)+".base64")).read_bytes().strip(),validate=True)
  assert pin(raw)==dict(bytes=part["bytes"],sha256=part["sha256"]);parts.append(raw)
 packed=b"".join(parts);assert pin(packed)==index["gzip"]
 raw=gzip.decompress(packed);assert pin(raw)==index["raw"]
 previous3335=raw[:10930800];canonical=raw[10930800:13595017]
 assert pin(previous3335)==dict(bytes=10930800,sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")
 assert pin(canonical)==dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 actual,old,previous=functions(source,3397),functions(canonical,800),functions(previous3335,3335)
 inverse=json.loads((H/"f64-helper-inverse.json").read_bytes())
 changed=(H/"f64_clone_guard.py").read_bytes();prior=(H/"previous-f64-clone-guard.py").read_bytes()
 assert pin(changed)==inverse["derived"] and pin(prior)==inverse["previous"]
 undo=changed.decode()
 for edit in reversed(inverse["edits"]):
  assert undo.count(edit["after"])==1;undo=undo.replace(edit["after"],edit["before"],1)
 assert undo.encode()==prior
 forward=prior.decode()
 for edit in inverse["edits"]:
  assert forward.count(edit["before"])==1;forward=forward.replace(edit["before"],edit["after"],1)
 assert forward.encode()==changed
 old_alias=actual["f64binaryad_previous_f64ad_node_valid"]
 old_head=b"fn f64binaryad_previous_f64ad_node_valid("
 assert old_alias.startswith(old_head) and b"fn f64ad_node_valid("+old_alias[len(old_head):]==previous["f64ad_node_valid"]
 argument=load(H/"argument_domain.py","audit_actual3397_argument")
 partition=load(H/"fe_partition.py","audit_actual3397_partition")
 readonly=load(H/"f64_clone_guard.py","audit_actual3397_readonly")
 lookup=load(H/"public_lookup_effects.py","audit_same_source_public_lookup")
 binary=load(H/"binary_prefix.py","audit_original_error_effects")
 basis=load(H/"command_routes_basis.py","audit_original_command_routes")
 dispatch=load(H/"command_dispatch_basis.py","audit_original480_dispatch")
 def prove(bodies):return argument.prove(bodies,old,basis,dispatch,partition,readonly,lookup,binary)
 proof=prove(actual);save("proof.json",proof)
 controls=[]
 changes=[
 ("premature-int64-descriptor-admission","ranknmm_restore_v1_previous_argument",None,previous["ranknmm_restore_v1_previous_argument"]),
 ("low-rank-boundary","ranknmm_restore_v1_previous_argument",b'original_rank_four:u64 = const() {"value":4}',b'original_rank_four:u64 = const() {"value":3}'),
 ("original-argument-order","command_argument",b'call(previous_s,previous_opcode,previous_position,previous_handle)',b'call(previous_s,previous_position,previous_opcode,previous_handle)'),
 ("early-lookup-zero-return","ranknf64legacy3_previous_command_argument",b'v13:u64 = const() {"value":0}',b'v13:u64 = const() {"value":1}'),
 ("detach-readonly-contract","f64ranknfill3219_readonly_rankn_previous_valid",b'{"function":"getw"}',b'{"function":"terror"}'),
 ("new-F64-rejection-return","f64binaryad_node_valid",b'v343:u64 = const() {"value":0}',b'v343:u64 = const() {"value":1}'),
 ("original-public-count","native_softmin_protocol_public_count",b'v1:u64 = const() {"value":1}',b'v1:u64 = const() {"value":0}'),
 ("unchanged-original480-guard","unifiedhalf2876_previous_command_argument",b'typed_detach_selected_dtype:bool = bool.or(v123,v138)',b'typed_detach_selected_dtype:bool = bool.or(v123,v133)')]
 for label,name,a,b in changes:
  bad=dict(actual)
  if a is None:bad[name]=b
  else:
   assert a in actual[name];bad[name]=actual[name].replace(a,b,1)
  assert bad[name]!=actual[name]
  try:prove(bad)
  except (ValueError,AssertionError,KeyError) as exc:
   controls.append(dict(name=label,function=name,rejected=True,error=str(exc),original=pin(actual[name]),altered=pin(bad[name])))
  else:raise AssertionError("source semantic corruption admitted: "+label)
 save("eight-controls.json",controls)
 assert all(pin(Path(p).read_bytes())==expected for p,expected in before.items())
 assert (H/"config.json").read_bytes()==config_raw
 result.update(status="PASS_ACTUAL3397_CONDITIONAL_RESOURCE_ARGUMENT_AND_EIGHT_CONTROLS",
  source=pin(source),canonical=pin(canonical),source_functions=len(actual),
  proof=pin((H/"proof.json").read_bytes()),controls=pin((H/"eight-controls.json").read_bytes()),
  controls_rejected=len(controls),original480_predicate_cases=proof["original480_predicate_cases"],
  prefix_cases=proof["actual_prefixes"]["complete_cases"],prefix_leaves=proof["actual_prefixes"]["completed_leaves"],
  F64_leaves=proof["F64_and_Half_clone_rejection"]["completed_leaves"],
  lookup_cases=proof["public_lookup_result_and_effects"]["complete_cases"],
  lookup_leaves=proof["public_lookup_result_and_effects"]["completed_leaves"],
  required_failure_cases=proof["complete_required_lookup_failures"]["complete_cases"],
  required_prerequisites=proof["required_prerequisites"],all_complete_inputs_unchanged=True,inputs=before)
except BaseException:
 result.update(status="FAIL_ACTUAL3397_ARGUMENT_PROOF_RETAINED",traceback=traceback.format_exc())
 save("report.json",result);print(result["traceback"],file=sys.stderr,flush=True);raise
save("report.json",result)
full=(H/"proof.json").read_bytes();packed=gzip.compress(full,compresslevel=9,mtime=0);(H/"proof.json.gz").write_bytes(packed)
print(json.dumps({k:result[k] for k in ("status","source","proof","controls_rejected","original480_predicate_cases","prefix_cases","prefix_leaves","F64_leaves","lookup_cases","lookup_leaves","required_failure_cases","all_complete_inputs_unchanged")},sort_keys=True),flush=True)
print(json.dumps(dict(proof_gzip=pin(packed)),sort_keys=True),flush=True)
