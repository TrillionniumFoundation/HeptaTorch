#!/usr/bin/env python3
"""Independent F32 Softmax word/reduction layer; complete protocol and original800 inverse."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="softmin_autograd_protocol_v2_serialized"
PARENT_PROJECT="94a64ad2fde279057e718a5705e290f3cbd77ceb9bec56a5f41242495909d74d"
PARENT_CONTRACT="cf8582a4860faf8e71f7e250bec21d94d337d4cda34aa274a4703d8211b57ea9"
PARENT="7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9"
NORMALIZATION="c88125ae6cac30c4187c7b1808955651f4483e553cf9329a68debfec0bf93a42"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6";FUNCTIONS=1247
PACKAGE="502f88922cb4681d423931d9b549619275dfe227e6981fe9d852cbbe439a4a81"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
MODELS="2a69a63b33875966aa053791ea51c54c5535b926041483ffe89f0bd6e9a0b25a";OFFICIAL="05103e625713edb56c6019ced9d58cb30f452922a9cf096dfa63c998f28746fc";ROLES="9e624163f61817eff4e3aebd19784260990bb2c80912dd35b4d966f7cf7de985"
CHANGED={"softmax","softmax_group","softmax_forward_group","native_softmin_protocol_nograd_softmax"}
ADDED={"native_softmax_exact_"+n for n in ("add","sub","mul","div","maximum","exp","combine","read","lane","reduce","fill","normalize","group","scalar")}
SUFFIX=("words.hepta","reduction.hepta","group.hepta","scalar.hepta")
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("Softmax exact F32 source: "+message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical whole single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and(expected is None or sha(raw)==expected),"stable complete input "+str(path));return raw
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete exact replacement");return raw.replace(before,after,1)
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 read(RUNTIME/PARENT_DIRECTORY/"source-contract.json",PARENT_CONTRACT)
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"softmax_exact_canonical_protocol_parent")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def compiler_sha256():return COMPILER
def local_names():
 value=json.loads(read(HERE/"file-roles.json",ROLES))
 need(value["schema"]=="heptatorch.softmax-exact-f32.complete-local-roles.v1","fixed roles schema")
 names=value["files"];need(names==sorted(set(names))and all(isinstance(n,str)and not n.startswith("/")and ".."not in Path(n).parts for n in names),"exact unique relative local files")
 need(set(("project.py","source_controls.py","seal.py","preflight.py","generic_preflight.py","build_pair.py","README.md","file-roles.json","source-models.json","official-evidence.json","framework-derivation.json","derivation.json"))<=set(names),"complete fixed framework roles")
 return tuple(names)
def derivation():
 d=json.loads(read(HERE/"derivation.json",PACKAGE))
 need(d["parent_protocol_source_sha256"]==PARENT and d["normalization_source_sha256"]==NORMALIZATION and d["functions"]==FUNCTIONS and set(d["changed"])==CHANGED and set(d["added"])==ADDED,"complete two-stage fixed source package")
 need(set(d["normalization_changes"])=={"softmax_group","softmax_forward_group"},"independent two-body normalization stage")
 for name,text in d["files"].items():need(read(HERE/name)==text.encode(),"entire original13 local draft bytes")
 return d
def edit_body(row):
 old=row["before"].encode();new=row["after"].encode();forward=old
 for e in row["edits"]:
  a=e["before"].encode();b=e["after"].encode();need(e["count"]>0 and forward.count(a)==e["count"],"exact full-body edit multiplicity");forward=forward.replace(a,b)
 need(forward==new,"complete forward body")
 inverse=new
 for e in reversed(row["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(inverse.count(a)==e["count"],"exact inverse body multiplicity");inverse=inverse.replace(a,b)
 need(inverse==old,"complete original body restored");return old,new
def construct(parent):
 need(sha(parent)==PARENT,"entire fixed protocol parent");d=derivation();old=bodies(parent)
 need(len(old)==1233,"complete original1233 bodies");normal=parent
 for name,row in d["normalization_changes"].items():
  before,after=edit_body(row);need(old[name]==before,"complete normalization original");normal=once(normal,before,after)
 need(sha(normal)==NORMALIZATION,"entire independently preserved normalization predecessor")
 candidate=normal;intermediate=bodies(normal)
 for name,row in d["changed"].items():
  before,after=edit_body(row);need(intermediate[name]==before,"complete exact-word predecessor body")
  need(read(HERE/"origin"/(name+".hepta"))==before and read(HERE/"changes"/(name+".hepta"))==after,"whole physical before and after bodies")
  candidate=once(candidate,before,after)
 candidate+=b"".join(read(HERE/n)for n in SUFFIX);new=bodies(candidate)
 need(len(new)==FUNCTIONS and set(new)==set(old)|ADDED and {n for n in old if new[n]!=old[n]}==CHANGED,"all and only declared complete changes")
 need(sha(candidate)==SOURCE,"entire exact F32 candidate");return candidate
def recover_normalization(candidate):
 need(sha(candidate)==SOURCE,"complete candidate identity");d=derivation();suffix=b"".join(read(HERE/n)for n in SUFFIX)
 need(candidate.endswith(suffix),"entire native14 suffix");normal=candidate[:-len(suffix)]
 for row in reversed(tuple(d["changed"].values())):normal=once(normal,row["after"].encode(),row["before"].encode())
 need(sha(normal)==NORMALIZATION,"complete intermediate normalization restored");return normal
def recover_parent(candidate):
 normal=recover_normalization(candidate);parent=normal
 for row in reversed(tuple(derivation()["normalization_changes"].values())):parent=once(parent,row["after"].encode(),row["before"].encode())
 need(sha(parent)==PARENT and construct(parent)==candidate,"whole serialized protocol recovered");return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate);need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all original parser limits")
 sigs=signatures(parsed["definitions"])
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed

def put_input(watched,path,pin,expected_bytes=None):
 path=Path(path);raw=read(path,pin)
 need(expected_bytes is None or len(raw)==expected_bytes,"complete bound evidence length")
 need(path not in watched or watched[path]==raw,"one exact evidence input identity");watched[path]=raw;return raw
def document(watched,row):
 need(set(row)=={"path","sha256","bytes"}and re.fullmatch("[0-9a-f]{64}",row["sha256"])is not None and type(row["bytes"])is int and row["bytes"]>=0,"complete immutable document locator")
 return put_input(watched,row["path"],row["sha256"],row["bytes"])
def validate_terminal(terminal,output,job):
 need(terminal["job_id"]==output["job_id"]==job and terminal["state"]=="succeeded"and type(terminal["exit_code"])is int and terminal["exit_code"]==0,"same actual successful job")
 for key in ("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[key]is True,"actual terminal complete durable "+key)
 for key in ("timed_out","cancelled"):need(terminal[key]is False,"actual terminal no "+key)
 need(terminal.get("automatic_retry",False)is False,"no hidden automatic retry")
 for stream in ("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(raw==row["text"].encode()and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True,"entire actual "+stream+" byte stream and EOF")
  need(terminal["log_bytes"][stream]=={"seen":len(raw),"stored":len(raw)}and terminal["log_synced"][stream]is True and terminal["log_truncated"][stream]is False and terminal["log_errors"][stream]is None,"actual durable log counters")
 need(output["stderr"]["size"]==0 and output["stdout"]["size"]>0,"complete success logs")
 return output["stdout"]["text"]
def verify_models():
 manifest=json.loads(read(HERE/"source-models.json",MODELS));watched={}
 need(manifest["schema"]=="heptatorch.softmax-exact-f32.same-source-actual-models.v1"and manifest["source_sha256"]==SOURCE and manifest["functions"]==FUNCTIONS,"one actual candidate model manifest")
 jobs={"geometry205":"1a265166c02-10ced-90c1","lifecycle150":"1a26516452d-10ced-90bb","main1576":"1a265162e19-10ced-90b8","axis36":"1a2652104c2-10ced-9161"}
 need(set(manifest["roles"])==set(jobs),"all and only four original complete matrices")
 proofs={}
 for role,item in manifest["roles"].items():
  need(item["job_id"]==jobs[role],"exact single original model job")
  report_raw=document(watched,item["report"]);report=json.loads(report_raw)
  terminal=json.loads(document(watched,item["terminal"]));output=json.loads(document(watched,item["output"]))
  stdout=validate_terminal(terminal,output,jobs[role])
  emissions=[]
  for line in stdout.splitlines():
   try:value=json.loads(line)
   except json.JSONDecodeError:continue
   if isinstance(value,dict)and value.get("report_sha256")==sha(report_raw):emissions.append(value)
  need(len(emissions)==1,"actual complete report hash emitted by same successful process")
  need(report["source_sha256"]==SOURCE and report["functions"]==FUNCTIONS and report["native_executed"]is False and report["Torch_executed"]is False,"exact candidate and explicit model-only scope")
  if role=="geometry205":
   need(report["status"]=="PASS_SOFTMIN_PROTOCOL_FULL_HIA_IDENTITY_MODEL_ONLY"and report["counts"]=={"frames":205,"legacy_frames_equal":30,"mode1_frames_equal":5,"targeted_calls":15,"audit_frames":30},"all original205 and whole-owner equality predicates")
   need([r["name"]for r in report["cases"]]==["contiguous","fortran","dense-singleton","empty","scalar"]and report["original40_preserved"]is True,"all five original geometries")
   inputs=report["complete_inputs"]
  elif role=="lifecycle150":
   need(report["status"]=="PASS_COMPLETE_SOFTMIN40_AND110_PURE_HIA_MODEL_ONLY"and report["alias_cases"]==40 and report["lifecycle_cases"]==110 and len(report["cases"])==150,"complete original40 and110")
   need(len({r["case"]for r in report["cases"]})==150 and all(r["frames"]>0 and r["captures"]>0 for r in report["cases"]),"all distinct actual lifecycle cases")
   inputs=report["all_complete_inputs"]
  elif role=="main1576":
   need(report["status"]=="PASS_COMPLETE_FIXED1576_FORWARD_HIA_MODEL_ONLY"and report["cases"]==1576 and report["successfully_compared_forwards"]==1440 and report["exact_dimension_refusals"]==136 and report["failures"]==[],"full1576 original strict forward and refusal matrix")
   need([r["index"]for r in report["rows"]]==list(range(1576))and all(r["status"]=="PASS_FORWARD_CASE"for r in report["rows"]),"complete unchanged ordered1576")
   inputs=report["complete_inputs"]
  else:
   need(report["status"]=="PASS_COMPLETE_FIXED36_AXIS_HIA_MODEL_ONLY"and report["cases"]==report["graph_checks"]==report["strict_successes"]==36 and report["failures"]==[],"all36 additional axis cases")
   need([r["index"]for r in report["rows"]]==list(range(36))and all(r["status"]=="PASS_AXIS_CASE"for r in report["rows"]),"complete unchanged additional36")
   negative=report["wrong_inner_one_as_last_axis_control"]
   need(negative["status"]=="PASS_SEMANTIC_NEGATIVE_CONTROL_ONLY"and negative["original_source_sha256"]==SOURCE and negative["corrupted_source_sha256"]!=SOURCE and negative["whole_source_inverse"]is True and negative["fixture_index"]==4,"actual wrong-axis whole-source inverse control")
   need(negative["actual"]["metadata"]==negative["expected"]["metadata"]and negative["actual"]["words"]!=negative["expected"]["words"]and len(negative["differences"])>0,"original exact words actually reject inner-one as last-axis")
   inputs=report["complete_inputs"]
  for path,row in inputs.items():put_input(watched,path,row["sha256"],row["bytes"])
  for row in item["program_inputs"]:document(watched,row)
  proofs[role]=dict(job_id=jobs[role],report_sha256=sha(report_raw),terminal_sha256=item["terminal"]["sha256"],output_sha256=item["output"]["sha256"],actual_source_sha256=SOURCE)
 need(manifest["native_executed"]is False and manifest["all_original_references_unchanged"]is True,"source models never native qualification")
 return watched,proofs
def verify_official():
 data=json.loads(read(HERE/"official-evidence.json",OFFICIAL));watched={}
 need(data["schema"]=="heptatorch.softmax-exact-f32.fixed-official-source-and-machine-evidence.v1"and data["torch_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed upstream identity")
 need(data["libtorch_cpu_sha256"]=="afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"and data["libtorch_cpu_bytes"]==440280512,"same physically observed official reference image")
 need(data["source_sha256"]==SOURCE and data["actual_machine_job_id"]=="1a265101672-10ced-903e","exact complete-source machine evidence role")
 fixed_blobs={"SoftMaxKernel.cpp":"5423bef3211d806cd99be23866708afae7fcdd5e","functional_base.h":"bca8a719818db846b99d3b5bcabaa905680a59f3","vec256_float.h":"f3af1a0b5b893e815f12a4a664086542889dc198"}
 need(set(data["source_files"])==set(fixed_blobs),"all three complete upstream source roles")
 for name,row in data["source_files"].items():
  raw=document(watched,row["document"])
  need(row["git_blob_sha1"]==fixed_blobs[name]and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==fixed_blobs[name],"complete official Git blob identity")
 for row in data["documents"]:document(watched,row)
 def payload(row):
  outer=json.loads(document(watched,row))
  need(set(outer)=={"content","structuredContent","isError"}and outer["isError"]is False and outer["structuredContent"]is None and len(outer["content"])==1 and set(outer["content"][0])=={"type","text"}and outer["content"][0]["type"]=="text","entire original tool envelope retained")
  return json.loads(outer["content"][0]["text"])
 terminal=payload(data["terminal"]);output=payload(data["output"]);stdout=validate_terminal(terminal,output,data["actual_machine_job_id"])
 need(any(json.loads(line).get("report_sha256")==data["disassembly_report_sha256"]for line in stdout.splitlines()),"actual full disassembly report hash emitted")
 need(data["full_lastdim_multiply_operands"]==["invsum","exp"]and data["partial_lastdim_multiply_operands"]==["exp","invsum"],"actual fixed instruction operand ordering")
 need(data["mathematical_commutativity_not_assumed_for_nan_payloads"]is True and data["native_candidate_not_executed"]is True,"exact bounded evidence scope")
 return watched,data
def verify_framework():
 proof=json.loads(read(HERE/"framework-derivation.json"))
 need(proof["schema"]=="heptatorch.softmax-exact-f32.complete-framework-inverse.v1","complete original framework derivation")
 need(set(proof["files"])=={"seal.py","preflight.py","generic_preflight.py","source_controls.py","build_pair.py"},"all five executable framework origins")
 for name,row in proof["files"].items():
  old=read(HERE/"framework-origin"/name,row["original_sha256"]);new=read(HERE/name,row["derived_sha256"]);forward=old
  for e in row["edits"]:
   before=e["before"].encode();after=e["after"].encode();need(forward.count(before)==e["count"],"framework edit multiplicity");forward=forward.replace(before,after)
  need(forward==new,"whole derived framework")
  inverse=new
  for e in reversed(row["edits"]):
   before=e["after"].encode();after=e["before"].encode();need(inverse.count(before)==e["count"],"framework inverse multiplicity");inverse=inverse.replace(before,after)
  need(inverse==old,"entire frozen framework restored")
 cli=proof["projection_cli"];old=read(HERE/"framework-origin/projection-project.py",cli["original_project_sha256"])
 need(old.endswith(cli["original"].encode())and sha(cli["original"].encode())==cli["original_cli_sha256"],"full frozen original projection framework and CLI")
 before=cli["original"];after=before
 for e in cli["edits"]:
  need(after.count(e["before"])==e["count"],"projection CLI edit multiplicity");after=after.replace(e["before"],e["after"])
 need(after==cli["derived"]and sha(after.encode())==cli["derived_cli_sha256"]and read(HERE/"project.py").endswith(after.encode()),"entire original projection CLI derivation")
 for e in reversed(cli["edits"]):
  need(after.count(e["after"])==e["count"],"projection CLI inverse multiplicity");after=after.replace(e["after"],e["before"])
 need(after==before,"entire original projection CLI restored")
 return proof

def expected_contract():
 names=local_names();d=derivation();verify_framework();_,model_proofs=verify_models();_,official=verify_official()
 need(set(d["files"])|{"derivation.json"}<=set(names),"all original13 production files included")
 return dict(schema="heptatorch.softmax-exact-f32.source-contract.v2",parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,intermediate_normalization_source_sha256=NORMALIZATION,source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),unchanged_parent_functions=1229,local_inputs={n:sha(read(HERE/n))for n in names},complete_parent_byte_inverse=True,complete_intermediate_normalization_inverse=True,numerical_bodies_changed=True,global_shared_add_sub_mul_div_exp_helpers_unchanged=True,softmax_mathematical_operation=20,log_softmax_mathematical_operation21_original_path_preserved=True,public_softmax_command=[21,20,"input","rawdim"],public_softmin_command=[3,65563,"input","rawdim"],last_axis_test="normalized_axis + 1 == effective_rank; never inner_size == 1",last_axis_reduction="eight lanes followed by4/2/1; original scalar short-row path",nonlast_axis_reduction="eight complete inner columns use vector exp; remainder uses scalar exp; sequential dimension reduction",nan_semantics="private input sign/payload quiet propagation and classified negative indefinite; fixed AVX2 full/tail operand order",official_torch_commit=official["torch_commit"],official_libtorch_cpu_sha256=official["libtorch_cpu_sha256"],same_source_actual_model_evidence=model_proofs,model_denominators=dict(five_geometry_frames=205,alias_cases=40,lifecycle_cases=110,forward_cases=1576,forward_successes=1440,dimension_refusals=136,additional_axis_cases=36,actual_wrong_axis_negative_controls=1),all_original_references_and_strict_bit_comparisons_unchanged=True,source_control_counts=dict(ancestor861=861,common65=65,protocol58=58,exact_math46=46,total_variants=1030,total_production_refusals=2060,original111_executions=1,math_actual_terminal_refusals=32),physical_compiler_units_dynamic=True,original_compiler_unit_seconds=120,original_source_controls_seconds=7200,original_projection_seconds=1800,original_each_cold_seconds=1800,model_scope="finite frozen matrices and complete HIA entry/Owner interpretation only; not native qualification or all possible NaN payload combinations",native_execution_performed=False,native_qualification_transferred=False)
def contract():
 need(sys.version_info[:2]==(3,12)and __debug__ and not sys.flags.optimize,"unoptimized CPython3.12")
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"entire fixed source contract");return actual
def source_sha256():return contract()["source_sha256"]
def local_input_map():
 c=contract();watched={HERE/n:read(HERE/n,pin)for n,pin in c["local_inputs"].items()}
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 for extra in (verify_models()[0],verify_official()[0]):
  for path,raw in extra.items():need(path not in watched or watched[path]==raw,"one local and evidence input");watched[path]=raw
 for name,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):put_input(watched,RUNTIME/PARENT_DIRECTORY/name,pin)
 return watched
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual repository");watched=dict(base().verify_inputs(repository))
 for path,raw in local_input_map().items():need(path not in watched or watched[path]==raw,"one parent and exact math input");watched[path]=raw
 return watched
def apply_extension(parent):return construct(parent)
def full_changes(parent):
 candidate=construct(parent);old=bodies(parent);new=bodies(candidate)
 return {n:dict(before=old[n],after=new[n])for n in sorted(CHANGED)}
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"complete source identities")
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"entire two-stage forward and reverse source chain")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,intermediate_normalization_source_sha256=NORMALIZATION,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),complete_parent_byte_inverse=True,complete_intermediate_normalization_inverse=True,numerical_bodies_changed=True,native_execution_performed=False)
def project(fixed858):return construct(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"]and inherited["source_sha256"]==PARENT,"whole original canonical ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 # The immediate parent's complete original checker runs exactly as defined.
 # This layer captures its own complete inputs, then delegates once; it does
 # not repeat an extra whole-ancestry verify_inputs before that same checker.
 watched=local_input_map()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all actual complete local and evidence inputs")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"]and inherited["source_sha256"]==PARENT,"whole actual parent to original800")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"every complete local and evidence input unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original),same_source_actual_models=verify_models()[1]);return original,proof

def compose(parent):
 candidate=construct(parent);d=derivation()
 steps=[dict(name="last-axis-normalization",before_source_sha256=PARENT,after_source_sha256=NORMALIZATION,changes=d["normalization_changes"],complete_body_inverse=True),
 dict(name="exact-softmax-words-and-reduction",before_source_sha256=NORMALIZATION,after_source_sha256=SOURCE,changes=d["changed"],added_files={name:read(HERE/name).decode()for name in SUFFIX},complete_body_and_suffix_inverse=True)]
 need(recover_parent(candidate)==parent,"all projection source steps have complete byte inverse")
 return candidate,steps

def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 args=a.parse_args();watched=verify_inputs();parent=read(args.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_complete(read(args.fixed858_source.resolve(strict=True),FIXED858),candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 _,steps=compose(parent);(args.output/"complete-layer-inverses.json").write_text(json.dumps(steps,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),"--name","softmax-exact-f32-1247","--prefix","softmaxexact1247","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"every complete source input unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
