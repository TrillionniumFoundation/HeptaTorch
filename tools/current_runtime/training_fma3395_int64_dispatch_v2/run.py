import ast,base64,gzip,hashlib,json,re,sys,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
R=H/"original-source-packet"
SOURCE=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/aggregate.hepta")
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
result=dict(schema="heptatorch.original35.actual3395-int64-dispatch-composition.v2",status="RUNNING",native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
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
 source=SOURCE.read_bytes();canonical=raw[10930800:13595017]
 assert SOURCE.resolve()==SOURCE and SOURCE.stat().st_nlink==1
 before[str(SOURCE)]=pin(source)
 assert pin(source)==dict(bytes=11118177,sha256="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad")
 assert pin(canonical)==dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
 actual,old=functions(source,3395),functions(canonical,800)
 d=load(H/"command_dispatch.py","audit_actual3397_complete_dispatch")
 basis=d.load(H/"command_routes_basis.py",d.BASIS,"audit_original_dispatch_basis")
 guard=d.load(H/"bounded_guard.py",d.GUARD,"audit_original_dispatch_guard")
 changed=(H/"command_dispatch_r147.py").read_bytes();prior=(H/"command_dispatch_r146.py").read_bytes()
 inverse=json.loads((H/"command-dispatch-r147-inverse.json").read_bytes())
 assert pin(changed)==inverse["derived"] and pin(prior)==inverse["original"]
 restored=changed.decode()
 for e in reversed(inverse["edits"]):
  off=e["offset"];assert restored[off:off+len(e["after"])]==e["after"]
  restored=restored[:off]+e["before"]+restored[off+len(e["after"]):]
 assert restored.encode()==prior
 derivation_chain=[]
 for current_name,previous_name,inverse_name in (
  ("command_dispatch.py","command_dispatch_r147.py","command-dispatch-r150-inverse.json"),
  ("binary_prefix.py","binary-prefix-r147.py","binary-prefix-r150-inverse.json"),
  ("publisher_domain.py","publisher-domain-r149.py","publisher-domain-r150-inverse.json"),
  ("f64_clone_guard.py","previous-f64-clone-guard.py","f64-helper-inverse.json"),
  ("basis-driver-r150.py","previous-driver-r147.py","driver-r150-inverse.json")):
  current_raw=(H/current_name).read_bytes();previous_raw=(H/previous_name).read_bytes()
  journal=json.loads((H/inverse_name).read_bytes())
  assert pin(current_raw)==journal["derived"] and pin(previous_raw)==journal.get("original",journal.get("previous"))
  back=current_raw.decode()
  for edit in reversed(journal["edits"]):
   if "offset" in edit:
    off=edit["offset"];assert back[off:off+len(edit["after"])]==edit["after"]
    back=back[:off]+edit["before"]+back[off+len(edit["after"]):]
   else:
    assert back.count(edit["after"])==1;back=back.replace(edit["after"],edit["before"],1)
  assert back.encode()==previous_raw
  replay=previous_raw.decode()
  for edit in journal["edits"]:
   if "offset" in edit:
    off=edit["offset"];assert replay[off:off+len(edit["before"])]==edit["before"]
    replay=replay[:off]+edit["after"]+replay[off+len(edit["before"]):]
   else:
    assert replay.count(edit["before"])==1;replay=replay.replace(edit["before"],edit["after"],1)
  assert replay.encode()==current_raw
  derivation_chain.append(dict(current=current_name,previous=previous_name,journal=inverse_name,
   current_pin=pin(current_raw),previous_pin=pin(previous_raw),whole_inverse=True,whole_forward_roundtrip=True))
 def function_ast(path,name):
  return ast.dump(next(n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name==name),include_attributes=False)
 unchanged_names=("retained_bodies","command_prefixes","command_family_suffix","frame_family_induction",
  "entry_protocol","lookup_domains","command_argument_domain")
 assert all(function_ast(H/"command_dispatch.py",n)==function_ast(H/"command_dispatch_r147.py",n) for n in unchanged_names)
 new_driver=(H/"run.py").read_bytes();old_driver=(H/"basis-driver-r150.py").read_bytes()
 new_inverse=json.loads((H/"driver-I64-inverse.json").read_bytes())
 assert pin(new_driver)==new_inverse["derived"] and pin(old_driver)==new_inverse["original"]
 recovered=new_driver.decode()
 for edit in reversed(new_inverse["edits"]):
  assert recovered.count(edit["after"])==edit["count"]
  recovered=recovered.replace(edit["after"],edit["before"])
 assert recovered.encode()==old_driver
 replayed=old_driver.decode()
 for edit in new_inverse["edits"]:
  assert replayed.count(edit["before"])==edit["count"]
  replayed=replayed.replace(edit["before"],edit["after"])
 assert replayed.encode()==new_driver
 proof_path=SOURCE.with_name("source-admission.json");proof_raw=proof_path.read_bytes()
 assert proof_path.resolve()==proof_path and proof_path.stat().st_nlink==1
 assert pin(proof_raw)==dict(bytes=3418130,sha256="c4fc87b85d472b829b58debad75e26ed001cae5405103daa085fe19045fdffd0")
 proof=json.loads(proof_raw)
 assert proof["status"]=="PASS_COMPLETE_TRAINING_FMA3395_INT64_ARGUMENT_SOURCE_ONLY" and proof["source"]==pin(source) and proof["functions"]==3395
 assert proof["all_complete_inputs_unchanged"] and proof["all3395_function_SSA_checked"] and proof["parent_producer_reexecuted"]
 before[str(proof_path)]=pin(proof_raw)
 result["actual_source_admission"]=dict(path=str(proof_path),**pin(proof_raw))
 result["complete_current_driver_inverse"]=new_inverse
 result["derivation_chain"]=derivation_chain
 result["unchanged_original_predicate_ASTs"]=list(unchanged_names)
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
 publisher_adapter=d.load(H/"publisher_adapter.py",'cb115b8dccaf4863d3b97a91fbd9458cf5b2f032d9f04b589759f8a3e5ab1d05',"actual3395_complete_publisher_census")
 stage("retained-whole-body-inverses",lambda:publisher_adapter.prove(actual,old,basis))
 stage("actual-outer-command-prefixes",lambda:d.command_prefixes(actual,guard))
 stage("actual-family-tail",lambda:d.command_family_suffix(actual,guard,basis))
 stage("actual-frame-family-induction",lambda:d.frame_family_induction(actual,old,guard,basis))
 stage("actual-entry",lambda:d.entry_protocol(actual,old,basis))
 stage("actual-lookup-original-domain",lambda:d.lookup_domains(actual,old,guard))
 stage("actual-command-argument",lambda:d.actual_argument_domain(actual,old,basis))
 stage("original-predicate-delegations",lambda:basis.predicate_routes(actual))
 stage("original-to-command-delegations",lambda:basis.to_command_routes(actual["to_command"],old["to_command"]))
 stage("original-logical-dispatch",lambda:basis.logical_previous_route(actual,old))
 stage("original-owner-offset",lambda:basis.original_owner_offset_path(actual,old))
 stage("original-resource-binary",lambda:d.actual_resource_binary(actual,old,basis))

 binary_controls=[]
 corruptions=[
  ("new-binary-dtype-guard","binary",(
   (b'v17:u64 = const() {"value":4}',b'v17:u64 = const() {"value":0}'),
   (b'v22:u64 = const() {"value":4}',b'v22:u64 = const() {"value":0}'))),
  ("new-binary-original-argument-order","binary",(
   (b'call(previous_s,previous_operation,previous_left,previous_right)',
    b'call(previous_s,previous_operation,previous_right,previous_left)'),)),
  ("new-binary-first-failure-return","binary",(
   (b'v60:u64 = const() {"value":0}',b'v60:u64 = const() {"value":1}'),)),
  ("retained-binary-validation-effect","f64binaryad_previous_binary",(
   (b'{"function":"valid"}',b'{"function":"terror"}'),))]
 for label,name,changes in corruptions:
  bad=dict(actual);body=actual[name]
  for before_edit,after_edit in changes:
   assert before_edit in body;body=body.replace(before_edit,after_edit,1)
  assert body!=actual[name];bad[name]=body
  try:d.actual_resource_binary(bad,old,basis)
  except (ValueError,AssertionError,KeyError) as exc:
   binary_controls.append(dict(name=label,function=name,rejected=True,error=str(exc),
    original=pin(actual[name]),altered=pin(body)))
  else:raise AssertionError("unrejected binary semantic corruption: "+label)
 save("four-binary-controls.json",binary_controls)
 result["new_binary_controls_rejected"]=len(binary_controls)
 result["new_binary_controls"]=pin((H/"four-binary-controls.json").read_bytes())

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
