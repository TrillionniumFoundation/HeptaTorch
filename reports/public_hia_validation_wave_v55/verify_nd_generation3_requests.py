from pathlib import Path
import ast,base64,hashlib,json,zlib
ROOT=Path("/run/heptatorch-root-workbench/wave49-evidence")
P=ROOT/"checkout/tests/class_index_common3692_reference_generation3_admission_v1"
S=P/"source";E=P/"evidence";H=E/"H-source-request-v1";R=E/"H-reference-admission-request-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(p):return json.loads(p.read_bytes())
def payload(folder):
 metadata=js(folder/"payload-pins.json")
 compressed=base64.b64decode(b"".join((folder/"payload.json.gz.base64").read_bytes().split()),validate=True)
 assert pin(compressed)==metadata["gzip"]
 decoder=zlib.decompressobj(31);raw=decoder.decompress(compressed,2*1024*1024)+decoder.flush()
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==metadata["raw"]
 return metadata,json.loads(raw)
sp,sv=payload(H);rp,rv=payload(R)
assert sp["files"]==len(sv["source_files"])==88 and sp["source_lock"]==sv["source_lock"]==pin((S/"source-lock.json").read_bytes())
for name,text in sv["source_files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name
 assert text.encode()==(S/rel).read_bytes()
assert sv["original_process_source"].encode()==(R/"current_runtime_process.py").read_bytes()==(S/"basis-fixed215/basis-process.py").read_bytes()
assert sp["original_source_timeout"]==300 and sp["outer_timeout"]==1200
request=js(H/"request.json");stage=(H/"stage.py").read_bytes()
assert request["timeout_seconds"]==1200 and request["args"]==["-I","-S","-B","-c",stage.decode()]
tree=ast.parse(stage)
exec_calls=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=="execute"]
assert len(exec_calls)==1 and ast.literal_eval(exec_calls[0].args[2])==300
assert rp["source_lock"]==rv["source_lock"]==sp["source_lock"]
assert rp["source_proof"]==rv["source_proof"]==pin((ROOT/"nd-gen3-root-source-report.json").read_bytes())
assert len(rv["wrapper_files"])==18
for name,text in rv["wrapper_files"].items():
 assert Path(name).name==name and text.encode()==(R/name).read_bytes()
 if name.endswith(".py"):ast.parse(text,filename=name)
configuration=js(R/"config.json");assert configuration==rv["configuration"]
assert configuration["reference_wrapper_manifest"]==pin((R/"reference-wrapper-manifest.json").read_bytes())
old=js(ROOT/"checkout/tests/class_index_common3692_reference_rebind_v1/evidence/complete-missing-restoration-source-report-v2/original/config.json")
changed={k for k in old if old[k]!=configuration[k]};assert set(old)==set(configuration) and changed=={"reference_environment_successor","reference_wrapper_manifest"}
assert (configuration["cases"],configuration["cycles"],configuration["snapshots"],configuration["compared_fields"])==(192,384,2850,34200)
new_contract=js(S/"rebind-contract.json");assert configuration["reference_environment_successor"]==new_contract["configuration"]
raws={p.name:p.read_bytes() for p in R.iterdir() if p.is_file()}
index={hashlib.sha256(b).hexdigest():name for name,b in raws.items()}
want_counts={"generation3-run_reference-inverse.json":2,"generation3-runner-inverse.json":2,"reference-wrapper-inverse.json":9,"run-pure-inverse.json":19,"run-pure-predecessor-inverse.json":14,"run-pure-successor-inverse.json":5,"stage-inverse.json":6}
checked=[]
for name,count in want_counts.items():
 d=json.loads(raws[name]);before=raws[index[d["original"]["sha256"]]];after=raws[index[d["derived"]["sha256"]]]
 assert pin(before)==d["original"] and pin(after)==d["derived"] and len(d["edits"])==count
 text=before.decode()
 for edit in d["edits"]:
  assert text.count(edit["before"])==edit["count"];text=text.replace(edit["before"],edit["after"],edit["count"])
 assert text.encode()==after
 for edit in reversed(d["edits"]):
  assert text.count(edit["after"])==edit["count"];text=text.replace(edit["after"],edit["before"],edit["count"])
 assert text.encode()==before
 checked.append(dict(file=name,edits=count,original=d["original"],derived=d["derived"],whole_forward_and_reverse=True))
request=js(R/"request.json");stage=raws["stage.py"]
assert request["timeout_seconds"]==3900 and request["args"]==["-I","-S","-B","-c",stage.decode()]
resource_old=ast.parse(raws["basis-generation2-run_reference.py"]);resource_new=ast.parse(raws["run_reference.py"])
def selected(tree):
 return {x.targets[0].id:ast.dump(x.value,include_attributes=False) for x in tree.body if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id in ("PROFILE","LIMITS","RESOURCE","SUPERVISOR","BAD")}
assert selected(resource_old)==selected(resource_new) and selected(resource_old)
scope=js(R/"scope.json");assert scope["original_durable_timeout"]==3900 and scope["original_worker_resource_timeout"]==3600 and scope["original_source_timeout"]==300
result=dict(schema="heptatorch.root-nd192-generation3-staged-request-review.v1",status="PASS_COMPLETE88_SOURCE_PAYLOAD18_WRAPPERS_AND_SEVEN_FULL_INVERSES",source_payload=sp,reference_payload=rp,whole_source_files=88,whole_wrapper_files=18,inverses=checked,configuration_changed_fields=sorted(changed),historical_reference_native_source_pair_and_census_unchanged=True,original_cases=192,original_cycles=384,original_snapshots=2850,original_fields=34200,source_timeout_seconds=300,source_outer_seconds=1200,reference_resource_seconds=3600,reference_outer_seconds=3900,root_external_request_launched=False,physical_reference_admission_result_verified=False,numerical_qualification=False,full_pytorch_acceptance="HOLD")
(ROOT/"nd-generation3-staged-request-root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
