"""Prepare an isolated 8773 original33 source candidate without native execution."""
import ast,base64,copy,gzip,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
S="tools/current_runtime/successor_admission"
D="tools/current_runtime/original35_a38_dispatch_r151_v1"
G="tools/current_runtime/generator131_full35_tools_r151_v1/source.py"
F="tools/current_runtime/resource_frame_domain_r151_v1"
SOURCE="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
IMAGE="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
def need(x,m):
 if not x:raise ValueError("original33 8773 preparation: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def decode_member(row):
 need(type(row)is dict and set(row)=={"content","pin"} and type(row["content"])is str,"actual complete UTF-8 cold capsule member")
 raw=row["content"].encode();need(pin(raw)==row["pin"],"entire original cold capsule member identity")
 return raw
def edited(before,row):
 need(pin(before)==row["original"],"complete edit predecessor")
 edits=row.get("replacements",row.get("edits"));need(type(edits)is list and edits,"complete edit population")
 current=before
 for e in edits:
  a,b=e["before"].encode(),e["after"].encode()
  need(e["count"]==1 and a!=b and current.count(a)==1,"one entire forward anchor")
  current=current.replace(a,b,1)
 need(pin(current)==row["derived"],"entire derived source")
 restored=current
 for e in reversed(edits):
  a,b=e["before"].encode(),e["after"].encode()
  need(restored.count(b)==1,"one entire reverse anchor");restored=restored.replace(b,a,1)
 need(restored==before,"complete original bytes and order recovered")
 return current,dict(original_sha256=sha(before),derived_sha256=sha(current),replacements=edits,whole_file_inverse_exact=True)
def literal_ast_inverse(current,previous,mapping):
 class Normalize(ast.NodeTransformer):
  def visit_Constant(self,node):
   if type(node.value)is str:
    for before,after in reversed(mapping):node.value=node.value.replace(after,before)
   elif type(node.value)is bytes:
    for before,after in reversed(mapping):node.value=node.value.replace(after.encode(),before.encode())
   elif type(node.value)is int and node.value==3398:node.value=3397
   return node
 need(ast.dump(Normalize().visit(ast.parse(current)),include_attributes=False)==ast.dump(ast.parse(previous),include_attributes=False),
      "original AST except explicitly declared identity/count literals")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated Python policy")
 request_raw=(HERE/"request.json").read_bytes();request=json.loads(request_raw)
 need(request["schema"]=="heptatorch.original33-3398-preparation-request.r153.v1" and request["source_sha256"]==SOURCE and request["native_sha256"]==IMAGE,"fixed source/image request")
 data={}
 for name,expected in request["inputs"].items():
  p=HERE/name
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and p.resolve(strict=True)==p and p.is_file() and not p.is_symlink(),"canonical regular frozen input")
  raw=p.read_bytes();need(pin(raw)==expected,"whole frozen input before: "+name);data[name]=raw
 prior_raw=data["prior-overlay-package.json"]
 need(pin(prior_raw)==dict(bytes=6485361,sha256="399e178c4e7f8b715368a881fd0987a0535b90fbbb8d811a813ad9920cdd030e"),"whole executed original33-v2 package")
 prior=json.loads(prior_raw);overlay={p:base64.b64decode(v,validate=True) for p,v in prior["files"].items()}
 need(len(overlay)==149 and all(pin(b)==prior["pins"][p] for p,b in overlay.items()),"all149 original overlay files")
 old_overlay=dict(overlay);config=json.loads(overlay[S+"/run-config.json"]);original_config=copy.deepcopy(config)
 helpers=config["helper_inputs"];original_helpers=dict(helpers)
 ledger=json.loads(overlay[S+"/derivations.json"]);original_ledger=copy.deepcopy(ledger)
 need(sha(overlay[S+"/derivations.json"])==config["derivations_sha256"],"whole prior inverse ledger")
 inventory=json.loads(data["original-inputs.json"])
 need(sha(data["original-inputs.json"])=="a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78","complete original205 inventory")
 registered={**inventory["original_files"],**config["additional_original_inputs"]}
 need(len(registered)==206 and len(ledger["files"])==52,"all206 original inputs and52 inverse chains")
 metadata=json.loads(data["metadata-plan.json"])
 need(metadata["prior_package"]==pin(prior_raw) and metadata["source_sha256"]==SOURCE and metadata["native_sha256"]==IMAGE,"entire metadata plan")
 helper_changes={}
 def helper(path,raw):
  overlay[path]=raw;helpers[path]=sha(raw)
 def stage(path,raw,proof):
  need(sha(overlay[path])==proof["original_sha256"] and sha(raw)==proof["derived_sha256"],"complete stage identity")
  if path in ledger["files"]:
   row=ledger["files"][path];need(row["derived_sha256"]==sha(overlay[path]),"whole previous chain")
   row["stages"].append(proof);row["derived_sha256"]=sha(raw)
  else:helper_changes[path]=proof
  overlay[path]=raw
  if path in helpers or path.startswith("tools/"):helpers[path]=sha(raw)
 for name,key in (("runtime.py","runtime_implementation_sha256"),("transition.py","transition_implementation_sha256")):
  raw=data["baseline/"+name];need(sha(raw)==config[key],"unchanged complete inherited source admission reader")
  if S+"/"+name in helpers:need(helpers[S+"/"+name]==sha(raw),"same original helper declaration")
  helper(S+"/"+name,raw)
 for path,row in metadata["changes"].items():
  previous=overlay[path];current,proof=edited(previous,row)
  literal_ast_inverse(current,previous,row["literal_mapping"])
  stage(path,current,dict(proof,only_explicit_identity_count_or_dependency_literals_changed=True,original_case_numeric_control_flow_and_family_predicates_changed=False))
 need(len(metadata["changes"])==23 and sum(len(x["replacements"]) for x in metadata["changes"].values())==85,"all23 files and85 complete metadata edits")
 helper(S+"/source33-3398-metadata-plan.json",data["metadata-plan.json"])
 helper(S+"/basis-generator-tools-r151.py",old_overlay[G])
 cold=json.loads(data["cold-package.json"]);cold_files={p:decode_member(v) for p,v in cold["files"].items()}
 for path,proof_name in (("tools/current_runtime/qualification.py","derivations/qualification.py.json"),(S+"/cold_binding.py","derivations/successor_admission--cold_binding.py.json")):
  row=json.loads(cold_files[proof_name]);current,proof=edited(overlay[path],row)
  need(current==cold_files["repository/"+path] and row["all_original_function_bodies_unchanged"] is True,"exact original cold-reader path derivation")
  def bodies(raw):
   lines=raw.splitlines(keepends=True)
   return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
  need(bodies(current)==bodies(overlay[path]),"every whole cold-reader function body unchanged")
  stage(path,current,dict(proof,all_original_object_link_EOF_stack_source_predicates_retained=True))
  helper(S+"/cold3398-"+proof_name.split("/")[-1],cold_files[proof_name])
 identity_raw=cold_files["repository/"+S+"/cold-identity.json"];identity_proof=json.loads(cold_files["derivations/cold-identity.json"])
 need(pin(overlay[S+"/cold-identity.json"])==identity_proof["original"] and pin(identity_raw)==identity_proof["derived"],"entire old/new cold identity")
 recovered=json.loads(identity_raw)
 for name,row in identity_proof["changed_fields"].items():
  need(recovered[name]==row["after"],"whole actual cold identity field");recovered[name]=row["before"]
 need((json.dumps(recovered,indent=2)+"\n").encode()==overlay[S+"/cold-identity.json"],"entire old cold identity restored")
 helper(S+"/basis-cold-identity-a38-r153.json",overlay[S+"/cold-identity.json"])
 helper(S+"/cold-identity.json",identity_raw)
 helper(S+"/cold3398-identity-inverse.json",cold_files["derivations/cold-identity.json"])
 cold_report=json.loads(data["cold-reader-actual-report.json"])
 need(cold_report["status"]=="PASS_COMPLETE_ORIGINAL_COLD_READER_ON_BOTH_EXISTING_BUILDS" and cold_report["source_sha256"]==SOURCE and cold_report["native_sha256"]==IMAGE and cold_report["all_inputs_unchanged"] is True and len(cold_report["all_bound_inputs"])==239,"complete actual original cold-reader execution")
 need(all(cold_report[k] is False for k in ("native_executable_executed","compiler_executed","linker_executed","Torch_executed")),"read-only cold admission scope")
 helper(S+"/cold3398-actual-readback.json",data["cold-reader-actual-report.json"])
 for path,row in cold_report["all_bound_inputs"].items():
  if path in config["component_admission_inputs"]:need(config["component_admission_inputs"][path]==row["sha256"],"same immutable component input")
  config["component_admission_inputs"][path]=row["sha256"]
 prefix="resource-inputs/repository/"+D+"/"
 current_domain={n[len(prefix):]:b for n,b in data.items() if n.startswith(prefix)}
 domain_index=json.loads(current_domain["runtime-inputs.json"])
 need(domain_index["schema"]=="heptatorch.original35.3398-complete-route-inputs.r153.v1" and domain_index["source_sha256"]==SOURCE and len(domain_index["files"])==76,"exact current helper inventory")
 need(set(current_domain)==set(domain_index["files"])|{"runtime-inputs.json"},"all77 live helper files")
 for name,expected in domain_index["files"].items():need(pin(current_domain[name])==expected,"entire current helper: "+name)
 for name,raw in current_domain.items():helper(D+"/"+name,raw)
 need(overlay[S+"/runtime.py"]==data["resource-inputs/repository/"+S+"/runtime.py"],"original generic runtime remains exact")
 fe_inverses={}
 for stem,module_name,inverse_name in (("domain","fe_domain.py","fe-domain-inverse.json"),("routes","fe_routes.py","fe-routes-inverse.json")):
  raw=data["fe-inputs/"+module_name];inverse_raw=data["fe-inputs/"+inverse_name];proof=json.loads(inverse_raw);restored=raw
  need(pin(raw)==proof["derived"],"complete current FE helper")
  for e in reversed(proof["edits"]):
   a,b=e["before"].encode(),e["after"].encode();need(restored.count(b)==1,"one complete FE inverse anchor");restored=restored.replace(b,a,1)
  need(pin(restored)==proof["original"],"entire original FE helper restored")
  previous=json.loads(overlay[S+"/"+inverse_name]);need(previous["original"]==proof["original"],"same whole original FE denominator")
  helper(S+"/"+module_name,raw);helper(S+"/"+inverse_name,inverse_raw)
  fe_inverses[stem]=dict(original=pin(restored),derived=pin(raw),complete_edits=len(proof["edits"]),FE_execution_performed_by_preparation=False)
 old_profile_raw=overlay[S+"/actual-profile.json"];old_profile=json.loads(old_profile_raw)
 lineage_profile=json.loads(data["lineage/actual-build-profile.json"]);profile=copy.deepcopy(old_profile)
 for k in (set(profile)&set(lineage_profile))-{"schema"}:profile[k]=lineage_profile[k]
 profile["derived_qualification_sha256"]=sha(overlay["tools/current_runtime/qualification.py"])
 profile["cold_build_manifest"]=profile["build_directory"]+"/manifest.json"
 profile["original_source_manifest"]=profile["source_manifest"]
 need(profile["schema"]==old_profile["schema"] and set(profile)==set(old_profile) and profile["functions"]==3398 and profile["units"]==29 and profile["source_sha256"]==SOURCE and profile["native_sha256"]==IMAGE,"same original profile fields and actual identity")
 cold_identity=json.loads(identity_raw)
 for k in ("source_sha256","native_sha256","functions","units","manifest_sha256","build_sha256","object_order","object_sha256"):need(profile[k]==cold_identity[k],"same entire cold profile: "+k)
 profile_raw=enc(profile);profile_changes={k:dict(before=old_profile[k],after=profile[k]) for k in old_profile if old_profile[k]!=profile[k]}
 recovered=copy.deepcopy(profile)
 for k,row in profile_changes.items():
  need(recovered[k]==row["after"],"whole profile field inverse");recovered[k]=row["before"]
 need(enc(recovered)==old_profile_raw,"entire original profile bytes restored")
 helper(S+"/basis-actual-profile-a38-r153.json",old_profile_raw);helper(S+"/actual-profile.json",profile_raw)
 helper(S+"/actual-profile3398-inverse.json",enc(dict(original=pin(old_profile_raw),derived=pin(profile_raw),changed_fields=profile_changes,complete_actual_lineage_profile=pin(data["lineage/actual-build-profile.json"]),whole_original_json_inverse_exact=True,numerical_qualification_transferred=False)))
 for target,source in {
   "lineage-actual-build-profile.json":"lineage/actual-build-profile.json",
   "source-transition.json":"lineage/source-transition.json",
   "delta.hepta":"lineage/delta.hepta",
   "actual-source-admission.json":"lineage/new-source-admission.json",
   "actual-source-partition3398.json":"cold-metadata/paired--partition--partition.json",
   "canonical3398-complete-inverse.json":"resource-inputs/actual3398-canonical800-source-inverse.json"
 }.items():helper(S+"/"+target,data[source])
 source=data["resource-inputs/actual3398.hepta"];canonical=data["resource-inputs/canonical800.hepta"]
 need(sha(source)==SOURCE and sha(canonical)==CANONICAL,"both complete source subjects")
 transition=types.ModuleType("original_source33_unchanged_transition_reader");transition.__file__=str(HERE/"original-transition.py")
 raw=overlay[S+"/transition.py"]
 need(sha(raw)=="db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391","whole original source inverse reader unchanged")
 exec(compile(raw,transition.__file__,"exec",dont_inherit=True,optimize=0),transition.__dict__)
 restored,inverse=transition.restore(source,canonical,data["lineage/delta.hepta"],json.loads(data["lineage/source-transition.json"]))
 need(restored==canonical and enc(inverse)==data["resource-inputs/actual3398-canonical800-source-inverse.json"],"same original restore returns every independent whole-source proof field")
 source_inverses={}
 for relative,row in ledger["files"].items():
  previous=original_ledger["files"][relative]
  need(row["original_sha256"]==previous["original_sha256"] and row["stages"][:len(previous["stages"])]==previous["stages"],"all previous inverse stages retained")
  restored=overlay[relative];need(sha(restored)==row["derived_sha256"],"complete current original observer")
  for proof in reversed(row["stages"]):
   need(sha(restored)==proof["derived_sha256"],"whole stage output identity")
   for e in reversed(proof["replacements"]):
    a,b=e["before"].encode(),e["after"].encode()
    need(e["count"]==1 and restored.count(b)==1,"one complete original observer inverse anchor");restored=restored.replace(b,a,1)
   need(sha(restored)==proof["original_sha256"],"whole stage inverse identity")
  need(sha(restored)==row["original_sha256"]==registered[relative],"all original observer byte identities")
  source_inverses[relative]=dict(original_sha256=sha(restored),derived_sha256=row["derived_sha256"],stages=len(row["stages"]),all_original_stages_retained=True)
 need(set(original_helpers)<=set(helpers),"every original helper declaration retained")
 for path in old_overlay:
  if path.startswith(F+"/"):need(overlay[path]==old_overlay[path],"unresolved resource boundary stays byte-exact")
 need("all_declared_guards_and_delegations_verified=False" in overlay[D+"/command_route_domain.py"].decode(),"original conditional false field preserved")
 helper(S+"/source33-3398-helper-inverses.json",enc(helper_changes))
 config.update(actual_profile_sha256=sha(profile_raw),actual_complete_source_admission_sha256=sha(data["lineage/new-source-admission.json"]),actual_source_partition_sha256=sha(data["cold-metadata/paired--partition--partition.json"]),derived_qualification_sha256=sha(overlay["tools/current_runtime/qualification.py"]),source_transition_sha256=sha(data["lineage/source-transition.json"]),delta_sha256=sha(data["lineage/delta.hepta"]),derivations_sha256=sha(enc(ledger)))
 allowed={"actual_profile_sha256","actual_complete_source_admission_sha256","actual_source_partition_sha256","derived_qualification_sha256","source_transition_sha256","delta_sha256","derivations_sha256","helper_inputs","component_admission_inputs"}
 need({k:v for k,v in config.items() if k not in allowed}=={k:v for k,v in original_config.items() if k not in allowed},"all other original configuration fields unchanged")
 overlay[S+"/derivations.json"]=enc(ledger);overlay[S+"/run-config.json"]=enc(config)
 pins={name:pin(raw) for name,raw in overlay.items()}
 report=dict(schema="heptatorch.original33-3398-preparation.r153.v1",status="PASS_COMPLETE_ORIGINAL33_3398_PREPARATION_ONLY",
  source_sha256=SOURCE,native_sha256=IMAGE,functions=3398,units=29,
  candidate=request["candidate"],predecessor_candidate=prior["candidate"],
  predecessor_overlay=pin(prior_raw),complete_metadata_plan=pin(data["metadata-plan.json"]),
  metadata_files=23,metadata_whole_line_edits=85,original_registered_inputs=206,original_observer_derivations=52,
  complete_original_observer_inverses=source_inverses,original_canonical_source_inverse=inverse,FE_complete_original_inverses=fe_inverses,
  helper_inputs=len(helpers),component_inputs=len(config["component_admission_inputs"]),files=pins,original_33_stages_executed=False,
  original_group_count=35,original_case_count=16365,mandatory_f64_cases=1124,mandatory_f64_sessions=1175,
  unresolved_resource_family_boundary_byte_exact=True,universal_family_noninterference_proved=False,conditional_false_family_field_preserved=True,
  FE_execution_performed_by_preparation=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
  original35_qualified=False,default_promoted=False,full_pytorch_rewrite_complete=False)
 out=HERE/"out";out.mkdir(exist_ok=False)
 for name,raw in overlay.items():
  p=out/"overlay"/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 package=dict(schema="heptatorch.original33-3398-complete-overlay.r153.v1",predecessor=prior["candidate"],candidate=request["candidate"],
  files={name:base64.b64encode(raw).decode() for name,raw in overlay.items()},pins=pins,complete_preparation_report=report)
 raw=enc(package);compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 (out/"overlay-package.json").write_bytes(raw);(out/"overlay-package.json.gz").write_bytes(compressed)
 (out/"overlay-package.json.gz.base64").write_bytes(base64.b64encode(compressed)+b"\n")
 (out/"report.json").write_bytes(enc(report))
 for name,expected in request["inputs"].items():need(pin((HERE/name).read_bytes())==expected,"whole frozen input unchanged: "+name)
 need((HERE/"request.json").read_bytes()==request_raw,"entire request unchanged")
 result=dict(status=report["status"],all_inputs_unchanged=True,frozen_inputs=request["inputs"],request=pin(request_raw),package=pin(raw),gzip=pin(compressed),report=pin(enc(report)),
  overlay_files=len(pins),original_registered_inputs=206,original_observer_derivations=52,original33_executed=False,original35_qualified=False,
  universal_family_noninterference_proved=False,native_executed=False,Torch_executed=False)
 (out/"execution.json").write_bytes(enc(result))
 print(json.dumps({k:result[k] for k in ("status","package","gzip","overlay_files")},sort_keys=True),flush=True)
if __name__=="__main__":main()
