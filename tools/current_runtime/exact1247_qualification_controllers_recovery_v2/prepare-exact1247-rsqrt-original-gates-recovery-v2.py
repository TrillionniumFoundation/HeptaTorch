#!/usr/bin/env python3
"""Bind original Rsqrt gates to one frozen exact1247 proof bridge; never execute native."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,subprocess,sys,textwrap,time,traceback
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=B/"HeptaTorch";TOOLS=ROOT/"tools/current_runtime"
OLD_MAIN=TOOLS/"rsqrt_f32_qualification_v1";OLD_RES=TOOLS/"rsqrt_f32_resources_v1"
OLD_MAIN_CONTRACT="d1a8941f58ef4602aeeb4fdf50a0371b7e60cf5fc92895b708a652de5aeae717"
OLD_RES_CONTRACT="a8f01a4d05a3029beafd4f6f838ae1824ff3f25b890532f96750a0770bc2ccbd"
OLD_SOURCE="010acca761c6caeabf3b7dd4e50d525ad741e3cd20677021fb2e995cb0b09a87"
OLD_INPUT="d129919152666937376fef4d54f9d22249cff78e9d2b5b4647fd245bad73ae29"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary independent complete input")
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable pinned input "+str(p));return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode)
def module(p,pin,name):
 raw=stable(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def original_directory(directory,pin):
 raw=stable(directory/"source-contract.json",pin);contract=json.loads(raw);wanted=set(contract["local_inputs"])|{"source-contract.json"};actual=set()
 for p in directory.rglob("*"):
  need(not p.is_symlink()and(p.is_file()or p.is_dir()),"complete original source directory census")
  if p.is_file():actual.add(p.relative_to(directory).as_posix())
 need(actual==wanted,"all and only original sealed source files");files={"source-contract.json":raw}
 for name,digest in contract["local_inputs"].items():
  r=PurePosixPath(name);need(not r.is_absolute()and".."not in r.parts,"bounded original role")
  files[name]=stable(directory/r,digest)
 return contract,files
def edit(before,after,count=1):
 need(before!=after and count>0,"meaningful exact identity edit")
 return dict(before=before,after=after,count=count)
def apply(raw,edits):
 text=raw.decode()
 for e in edits:
  need(text.count(e["before"])==e["count"],"unique whole-source forward anchor: "+e["before"])
  text=text.replace(e["before"],e["after"],e["count"])
 derived=text.encode();back=derived.decode()
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"unique whole-source inverse anchor")
  back=back.replace(e["after"],e["before"],e["count"])
 need(back.encode()==raw,"all original source bytes exactly restored");return derived
def derive_row(path,old,new,edits):
 need(apply(old,edits)==new,"actual whole-file derivative")
 return dict(original_path=str(path),before_bytes=len(old),before_sha256=sha(old),after_bytes=len(new),after_sha256=sha(new),edits=edits)
def append_proof(proof,name,new,edits):
 row=proof["files"][name];row["edits"].extend(copy.deepcopy(edits));row["derived_sha256"]=sha(new)
 if "declared_literal_changes"in row:row["declared_literal_changes"].extend([dict(label="common-candidate identity",**e)for e in edits])
 back=new.decode()
 for e in reversed(row["edits"]):
  need(back.count(e["after"])==e.get("count",1),"complete inherited inverse anchor")
  back=back.replace(e["after"],e["before"],e.get("count",1))
 need(back.encode()==stable(row["original_path"],row["original_sha256"]),"every earlier framework byte restored")
def destination(name):
 need(type(name)is str and name and Path(name).name==name and name not in(".",".."),"one direct current_runtime directory")
 return TOOLS/name
def candidate(a):
 r=PurePosixPath(a.candidate_directory)
 need(not r.is_absolute()and".."not in r.parts and len(r.parts)==3 and r.parts[:2]==("tools","current_runtime"),"one exact repository candidate")
 d=ROOT/r;c=json.loads(stable(d/"source-contract.json",a.expected_candidate_contract_sha256))
 need(a.candidate_directory=="tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2"
  and a.expected_source_sha256=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
  and a.expected_functions==1247 and c["source_sha256"]==a.expected_source_sha256
  and type(c["functions"])is int and c["functions"]==a.expected_functions,"one exact declared math proof bridge and actual HIA identity")
 stable(d/"project.py",a.expected_project_sha256)
 return d,c,stable(a.candidate_source,a.expected_source_sha256)

def prepare_main(a,old,files):
 result=copy.deepcopy(old);original=files["source-contract.json"];output=dict(files)
 fields=dict(candidate_directory=a.candidate_directory,candidate_contract_sha256=a.expected_candidate_contract_sha256,
  candidate_project_sha256=a.expected_project_sha256,candidate_source_sha256=a.expected_source_sha256,candidate_functions=a.expected_functions)
 for key,value in fields.items():result[key]=value
 proof=dict(schema="heptatorch.rsqrt.exact1247-original-gate-candidate-identity.v1",
  original_directory=str(OLD_MAIN),original_source_contract_sha256=sha(original),
  changed_candidate_fields={key:dict(before=old[key],after=value)for key,value in fields.items()},
  unchanged_original_local_inputs=old["local_inputs"],
  all_original_qualifier_source_files_byte_identical=True,
  proof_bridge_directory=a.candidate_directory,proof_bridge_project_sha256=a.expected_project_sha256,
  proof_bridge_contract_sha256=a.expected_candidate_contract_sha256,
  original_protocol_and_all11_negative_cases_byte_identical=True,
  old_common_single_alias_adapter_not_applied=True,
  cases=13276,gradient_cases=13203,lifecycle_cases=42,
  original_producer_sha256=old["local_inputs"]["qualify.py"],original_reader_sha256=old["local_inputs"]["read_record.py"],
  native_executed=False,numerical_qualification_transferred=False)
 extras={"original-source-contract.json":original,"candidate-identity-derivation.json":enc(proof),
  "BINDING.md":("# Exact1247 candidate admission through the original Rsqrt gate\n\n"
   "Every original local source file remains byte-identical, including project.py, source_protocol.py, framework-derivation.json, producer, reader, references and source controls. Only five candidate identity fields change in the original contract; three separate documentation/origin files are added to its local input map. Removing these added files and restoring the five identity fields recovers the full original contract bytes.\n\n"
   "The candidate is the explicit exact1247 proof bridge, which binds the real unique SOURCE completion and full math contract. It preserves the canonical800 byte object and every actual math proof field, adds two declared false compatibility fields, and offers an exact inverse to the complete actual math proof. The old common1217 single-alias adapter is not applied. The complete proof returned to this gate is tested by the unchanged original eleven tuple refusals and original profile predicate; no previous adapter or native result is transferred.\n\n"
   "The original 77 main source controls, 99 resource source controls, 16 reference-metadata refusals, 13,276 main rows, 13,203 gradient cases, 42 lifecycle cases and four fixed resource cases retain their definitions and budgets. This binding run is source-only; actual numerical qualification still requires the new fixed candidate builds and all original native gates.\n").encode()}
 output.update(extras)
 for name,raw in output.items():
  if name!="source-contract.json":result["local_inputs"][name]=sha(raw)
 restored=copy.deepcopy(result)
 for key in fields:restored[key]=old[key]
 restored["local_inputs"]=copy.deepcopy(old["local_inputs"])
 need(restored==old and enc(restored)==original,"entire original main contract byte inverse")
 need(all(output[name]==raw for name,raw in files.items()),"every original local source and contract input retained before five identity updates")
 output["source-contract.json"]=enc(result)
 return result,output,proof

def prepare_resources(a,old,files,main_contract):
 output=dict(files);changes={};count=str(a.expected_functions)
 edits=[edit('SOURCE = "'+OLD_SOURCE+'"','SOURCE = "'+a.expected_source_sha256+'"'),
  edit('profile["functions"] == 1197','profile["functions"] == '+count),
  edit('receipt["functions"] == 1197','receipt["functions"] == '+count),
  edit('functions=1197','functions='+count),
  edit('"only the exact preserve-repaired1197 source and externally pinned image"','"only the exact common source and externally pinned image"')]
 output["capacity.py"]=apply(files["capacity.py"],edits);changes["capacity.py"]=derive_row(OLD_RES/"capacity.py",files["capacity.py"],output["capacity.py"],edits)
 derivation=json.loads(files["derivation.json"]);row=[r for r in derivation["files"]if r["derived"]=="capacity.py"]
 need(len(row)==1,"one complete old capacity source derivation")
 row[0]["edits"].extend(copy.deepcopy(edits));row[0]["derived_sha256"]=sha(output["capacity.py"])
 restored=output["capacity.py"].decode()
 for e in reversed(row[0]["edits"]):
  need(restored.count(e["after"])==e.get("count",1),"whole capacity chain inverse")
  restored=restored.replace(e["after"],e["before"],e.get("count",1))
 need(restored.encode()==stable(row[0]["original_path"],row[0]["original_sha256"]),"entire original ancestor capacity source")
 output["derivation.json"]=enc(derivation)
 input_edits=[edit(sha(files["capacity.py"]),sha(output["capacity.py"])),edit(sha(files["derivation.json"]),sha(output["derivation.json"]))]
 output["input-contract.json"]=apply(files["input-contract.json"],input_edits)
 old_input=json.loads(files["input-contract.json"]);new_input=json.loads(output["input-contract.json"])
 expected=copy.deepcopy(old_input)
 for name in("capacity.py","derivation.json"):expected["local_inputs"][name]=sha(output[name])
 need(new_input==expected and sha(files["input-contract.json"])==OLD_INPUT,"only two source-identity pins changed; every original resource fixture remains exact")
 new_input_sha=sha(output["input-contract.json"])
 support_edits=[edit('SOURCE="'+OLD_SOURCE+'"','SOURCE="'+a.expected_source_sha256+'"'),
  edit('FUNCTIONS=1197','FUNCTIONS='+count),
  edit('INPUT="'+OLD_INPUT+'"','INPUT="'+new_input_sha+'"\nREFERENCE_INPUT="'+OLD_INPUT+'"'),
  edit('directory="rsqrt_f32_qualification_v1",source_contract_sha256="'+OLD_MAIN_CONTRACT+'"','directory="'+a.main_directory+'",source_contract_sha256="'+sha(enc(main_contract))+'"'),
  edit('and contract["labels"]==["C","F"] and contract["input_contract_sha256"]==INPUT',
       'and contract["labels"]==["C","F"] and contract["input_contract_sha256"]==INPUT\n         and contract["reference_input_contract_sha256"]==REFERENCE_INPUT'),
  edit('result["input_contract_sha256"]==INPUT','result["input_contract_sha256"]==REFERENCE_INPUT')]


 old_line='    inputs=json.loads(bind(HERE/"input-contract.json",INPUT))\n'
 new_block=old_line+('    original_inputs=json.loads(bind(HERE/"original-input-contract.json",REFERENCE_INPUT))\n'
  '    restored_inputs=dict(inputs);restored_inputs["local_inputs"]=dict(inputs["local_inputs"])\n'
  '    for name in ("capacity.py","derivation.json"):\n'
  '        need(inputs["local_inputs"][name]==sha(bind(HERE/name)),"actual derived source metadata pin")\n'
  '        restored_inputs["local_inputs"][name]=original_inputs["local_inputs"][name]\n'
  '    need(json.dumps(restored_inputs,sort_keys=True,allow_nan=False)==json.dumps(original_inputs,sort_keys=True,allow_nan=False),"all original reference fixtures and only two declared source-identity changes")\n')
 support_edits.append(edit(old_line,new_block))
 output["support.py"]=apply(files["support.py"],support_edits)
 changes["support.py"]=derive_row(OLD_RES/"support.py",files["support.py"],output["support.py"],support_edits)
 qualifier_edits=[edit('state["profile"]["functions"]==1197','state["profile"]["functions"]=='+count),
  edit('functions=1197','functions='+count),
  edit('"exact repaired1197 actual candidate, no fallback"','"exact actual common candidate, no fallback"')]
 reader_edits=[edit('report["functions"]==1197','report["functions"]=='+count),edit('functions=1197','functions='+count)]
 for name,edits in(("qualify.py",qualifier_edits),("read_record.py",reader_edits)):
  output[name]=apply(files[name],edits);changes[name]=derive_row(OLD_RES/name,files[name],output[name],edits)
 framework=json.loads(files["framework-derivation.json"])
 for name,edits in(("support.py",support_edits),("qualify.py",qualifier_edits),("read_record.py",reader_edits)):
  append_proof(framework,name,output[name],edits)
 output["framework-derivation.json"]=enc(framework)
 for name in("forward_resources.py","backward_resources.py","reference.py","source_controls.py","fixed-resource-reference-files.json"):
  need(output[name]==files[name],"complete original numerical/physical/control/reference file unchanged")
 # These original raw metadata files remain separate from the new source identities.
 extras={"original-source-contract.json":files["source-contract.json"],
  "original-input-contract.json":files["input-contract.json"],
  "original-framework-derivation.json":files["framework-derivation.json"],
  "original-resource-derivation.json":files["derivation.json"]}
 proof=dict(schema="heptatorch.rsqrt.common-resource-whole-identity-derivation.v1",
  original_directory=str(OLD_RES),original_source_contract_sha256=OLD_RES_CONTRACT,
  original_reference_input_contract_sha256=OLD_INPUT,derived_input_contract_sha256=new_input_sha,
  actual_source_sha256=a.expected_source_sha256,actual_functions=a.expected_functions,
  complete_source_file_inverses=changes,
  complete_input_contract_inverse=derive_row(OLD_RES/"input-contract.json",files["input-contract.json"],output["input-contract.json"],input_edits),
  original_fixed_reference_report_sha256=old["fixed_resource_reference_report_sha256"],
  reference_report_rewritten=False,all_four_original_fixtures_unchanged=True,
  all_original_capacity_arithmetic_unchanged=True,original_full_Owner_OS_limit_and_recovery_predicates_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False)
 extras["common-identity-derivation.json"]=enc(proof)
 extras["BINDING.md"]=("# Common candidate identity for the four frozen Rsqrt resource gates\n\n"
  "The capacity admission, producer and pure reader bind the new source and actual function count. All capacity arithmetic, 128-attempt pressure loop, successful-pressure requirement, complete Owner rollback, original OS evidence checks, exact recovery words and the four C/F fixtures retain their original predicates.\n\n"
  "The original fixed reference input contract remains byte-identical as original-input-contract.json. The new input-contract.json changes only capacity.py and derivation.json source hashes; both metadata replacements have a complete byte inverse. The frozen reference report still carries and is checked against its original input hash, never the new candidate identity.\n\n"
  "Complete earlier contracts and both original derivation manifests are retained. Every derived source reverses through the original Rsqrt and ancestor resource framework. Actual qualification requires the two new cold builds, an externally pinned actual image, complete source-to800 admission and the four new OS-pressure runs; no previous numerical or resource result is transferred.\n").encode()
 output.update(extras);result=copy.deepcopy(old)
 result.update(native_source_sha256=a.expected_source_sha256,functions=a.expected_functions,input_contract_sha256=new_input_sha,
  reference_input_contract_sha256=OLD_INPUT,original_resource_source_contract_sha256=OLD_RES_CONTRACT)
 result["local_inputs"]={name:sha(raw)for name,raw in output.items()if name!="source-contract.json"}
 back=copy.deepcopy(result)
 back["native_source_sha256"]=old["native_source_sha256"];back["functions"]=old["functions"];back["input_contract_sha256"]=old["input_contract_sha256"]
 del back["reference_input_contract_sha256"];del back["original_resource_source_contract_sha256"]
 back["local_inputs"]=copy.deepcopy(old["local_inputs"])
 need(back==old and enc(back)==files["source-contract.json"],"complete original canonical resource source contract byte inverse")
 output["source-contract.json"]=enc(result)
 return result,output,proof


def metadata_controls(files,derived):
 text=derived["support.py"].decode();start=text.index('    inputs=json.loads(bind(HERE/"input-contract.json",INPUT))\n')
 end=text.index('    need(set(result["resources"])',start)
 block=text[start:end];full=ast.parse(text);f=next(x for x in full.body if isinstance(x,ast.FunctionDef)and x.name=="resource_reference")
 lo=text[:start].count("\n")+1;hi=text[:end].count("\n")+1
 original_nodes=[n for n in f.body if lo<=n.lineno<hi]
 wrapped=ast.parse("def check(bind):\n"+block+"    return inputs\n")
 need(ast.dump(ast.Module(body=original_nodes,type_ignores=[]),include_attributes=False)==ast.dump(ast.Module(body=wrapped.body[0].body[:-1],type_ignores=[]),include_attributes=False),"actual production metadata guard AST without replacement")
 old=files["input-contract.json"];current=derived["input-contract.json"];old_json=json.loads(old)
 def execute(raw,reference_pin=OLD_INPUT):
  env=dict(HERE=Path("/whole-fixed-source-model"),INPUT=sha(raw),REFERENCE_INPUT=reference_pin,json=json,sha=sha,need=need)
  exec(compile(wrapped,"actual_resource_reference_metadata_guard","exec",dont_inherit=True,optimize=0),env)
  pool={"input-contract.json":raw,"original-input-contract.json":old,"capacity.py":derived["capacity.py"],"derivation.json":derived["derivation.json"]}
  def bind(p,pin=None):
   buf=pool[Path(p).name];need(pin is None or sha(buf)==pin,"actual complete reference metadata input hash")
   return buf
  return env["check"](bind)
 need(execute(current)==json.loads(current),"actual production metadata guard accepts the complete new source-identity envelope")
 changes=[]
 def add(label,fn):
  obj=json.loads(current);fn(obj);changes.append((label,enc(obj)))
 for key,value in(("wire_selector",65563),("graph",84),("resource_cases",3),("source_word_bits",0),("seed_word_bits",0),
  ("capacity_policy","changed"),("fixed_margin_bytes",65537),("resource_cases",4.0),("budget_adaptive_retries_allowed",0)):
  add(key+":"+repr(value),lambda d,k=key,v=value:d.__setitem__(k,v))
 add("forward-shape",lambda d:d["fixtures"]["forward"]["shape"].__setitem__(0,63))
 add("backward-extent",lambda d:d["fixtures"]["backward"].__setitem__("extent",1))
 add("unknown-fixture-field",lambda d:d.__setitem__("undeclared_relaxation",True))
 add("changed-reference-source",lambda d:d["local_inputs"].__setitem__("reference.py","0"*64))
 add("missing-reference-source",lambda d:d["local_inputs"].pop("reference.py"))
 add("wrong-derived-capacity-source",lambda d:d["local_inputs"].__setitem__("capacity.py","0"*64))
 rejected=[]
 for label,raw in changes:
  try:execute(raw)
  except (AssertionError,KeyError):rejected.append(label)
  else:raise AssertionError("production metadata guard admitted changed fixed fixture: "+label)
 try:execute(current,sha(current))
 except AssertionError:rejected.append("old-reference-input-hash-cannot-be-relabelled-as-new-candidate-input")
 else:raise AssertionError("reference identity was silently rebound")
 need(len(rejected)==16,"all sixteen concrete metadata and provenance mutations rejected")
 return dict(status="PASS_ACTUAL_PRODUCTION_METADATA_GUARD_AST_AND16_REFUSALS_ONLY",block_sha256=sha(block.encode()),negative_controls=rejected,
  negative_controls_count=16,complete_original_reference_input_sha256=sha(old),new_metadata_input_sha256=sha(current),
  native_executed=False,Torch_executed=False,numerical_qualification=False)
def stage(out,name,argv):
 started=time.time();timed_out=False
 try:
  p=subprocess.run(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=7200)
  code=p.returncode;stdout=p.stdout;stderr=p.stderr
 except subprocess.TimeoutExpired as e:
  code=None;stdout=e.stdout or b"";stderr=e.stderr or b"";timed_out=True
 write(out/(name+".stdout"),stdout);write(out/(name+".stderr"),stderr)
 receipt=dict(argv=argv,exit_code=code,elapsed_seconds=time.time()-started,timeout_seconds=7200,timed_out=timed_out,
  stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
 write(out/(name+".process.json"),enc(receipt));need(code==0 and not timed_out,"source-only stage "+name);return receipt

def verify_only(a):
 out=a.output;out.mkdir(parents=True,exist_ok=False);(out/"source-inputs").mkdir()
 directory=destination(a.main_directory);c,files=original_directory(directory,a.expected_main_contract_sha256)
 source=stable(a.candidate_source,c["candidate_source_sha256"]);records={}
 def bind(path,pin=None):
  path=Path(path).resolve(strict=True);raw=stable(path,pin);digest=sha(raw)
  row=dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(path.stat().st_mode),snapshot="source-inputs/"+digest+".bin")
  need(str(path)not in records or records[str(path)]==row,"one complete captured source identity")
  snapshot=out/row["snapshot"]
  if snapshot.exists():need(stable(snapshot)==raw,"whole repeated source snapshot")
  else:write(snapshot,raw,0o400)
  records[str(path)]=row;return raw
 project=module(directory/"project.py",c["local_inputs"]["project.py"],"common_rsqrt_actual_source_project")
 result=project.verify_source(source,bind=bind)
 protocol=module(directory/"source_protocol.py",c["local_inputs"]["source_protocol.py"],"common_rsqrt_unchanged_tuple_protocol")
 controls=protocol.refusal_controls(result,c["candidate_source_sha256"],c["candidate_functions"])
 canonical,proof=result
 bridge_dir=ROOT/c["candidate_directory"]
 bridge=module(bridge_dir/"project.py",c["candidate_project_sha256"],"exact1247_rsqrt_frozen_proof_bridge")
 actual_proof=bridge.original_proof(proof)
 need("native_qualification_transferred"not in actual_proof and"numerical_qualification_transferred"not in actual_proof
  and proof["native_qualification_transferred"]is False and proof["numerical_qualification_transferred"]is False
  and set(proof)==set(actual_proof)|{"native_qualification_transferred","numerical_qualification_transferred"},
  "only two declared compatibility fields, both exact False, with complete actual math proof inverse")
 actual_path=B/"softmax-exact1247-source-v2/recovery-v1/sealed/aggregate.source-proof.json"
 actual_raw=bind(actual_path,a.expected_math_source_proof_sha256)
 need(actual_proof==json.loads(actual_raw) and sha(canonical)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
  "complete original canonical800 bytes and exact actual9794 sealed math proof, not old candidate evidence")
 need(len(controls["refusals"])==11,"all original eleven source tuple refusals")
 profile_path=TOOLS/"successor_admission/profile.py"
 profile_raw=bind(profile_path,"6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55")
 tree=ast.parse(profile_raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="admit_pair")
 guards=[n for n in fn.body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and len(n.value.args)==2 and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value=="explicit complete actual-to-original800 source inverse"]
 need(len(guards)==1,"one exact downstream ancestry predicate in frozen profile")
 guard=guards[0];compiled=compile(ast.fix_missing_locations(ast.Module(body=[guard],type_ignores=[])),"frozen_profile_actual_ancestry_predicate","exec",dont_inherit=True,optimize=0)
 exec(compiled,dict(ancestry=proof,sha=sha,source=source,need=need))
 profile_rejections=[]
 for label,bad in(("missing-legacy-alias",actual_proof),("true-legacy-alias",{**proof,"numerical_qualification_transferred":True})):
  try:exec(compiled,dict(ancestry=bad,sha=sha,source=source,need=need))
  except(AssertionError,KeyError):profile_rejections.append(label)
  else:raise AssertionError("original profile ancestry guard accepted malformed compatibility result")
 need(len(profile_rejections)==2,"actual downstream profile field requirement exercised")
 for path,row in records.items():need(stable(path,row["sha256"])==stable(out/row["snapshot"]),"complete source input unchanged after source proof")
 for name,raw in files.items():need(stable(directory/name)==raw,"all generated main inputs unchanged")
 write(out/"canonical800.hepta",canonical);write(out/"actual-math-proof.json",enc(actual_proof));write(out/"profile-compatible-proof.json",enc(proof))
 write(out/"source-inputs.json",enc(records));write(out/"original-protocol-controls.json",enc(controls))
 report=dict(status="PASS_EXACT1247_RSQRT_ORIGINAL_PROTOCOL_AND_COMPLETE_ACTUAL_SOURCE800_ONLY",
  source_sha256=sha(source),functions=c["candidate_functions"],canonical800_sha256=sha(canonical),complete_inputs=len(records),
  original_protocol_refusals=len(controls["refusals"]),explicit_two_field_bridge_inverse_verified=True,
  actual_math_source_proof_sha256=a.expected_math_source_proof_sha256,old_single_alias_adapter_applied=False,
  actual_frozen_profile_ancestry_predicate_refusals=profile_rejections,
  profile_predicate_AST_sha256=sha(ast.dump(guard,include_attributes=False).encode()),
  actual_proof_sha256=sha(enc(actual_proof)),augmented_profile_proof_sha256=sha(enc(proof)),
  all_inputs_unchanged=True,native_executed=False,compiler_executed=False,Torch_executed=False,numerical_qualification=False)
 write(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)

def prepare(a):
 out=a.output;out.mkdir(parents=True,exist_ok=False)
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated CPython3.12 source controls")
 main_dir=destination(a.main_directory);resource_dir=destination(a.resource_directory)
 need(main_dir!=resource_dir and not main_dir.exists()and not resource_dir.exists(),"fresh separate candidate qualification directories")
 cand,cc,source=candidate(a)
 old_main,main_files=original_directory(OLD_MAIN,OLD_MAIN_CONTRACT)
 old_res,res_files=original_directory(OLD_RES,OLD_RES_CONTRACT)
 mc,mfiles,mp=prepare_main(a,old_main,main_files)
 rc,rfiles,rp=prepare_resources(a,old_res,res_files,mc)
 metadata=metadata_controls(res_files,rfiles);write(out/"resource-reference-metadata-controls.json",enc(metadata))
 for directory,files in((main_dir,mfiles),(resource_dir,rfiles)):
  directory.mkdir()
  for name,raw in files.items():
   if name.endswith(".py"):compile(raw,str(directory/name),"exec",dont_inherit=True,optimize=0)
   write(directory/name,raw)
 write(out/"main-identity-derivation.json",enc(mp));write(out/"resource-identity-derivation.json",enc(rp))
 write(out/"prepared-inputs.json",enc({str(d):{n:dict(bytes=len(v),sha256=sha(v))for n,v in f.items()}for d,f in((main_dir,mfiles),(resource_dir,rfiles))}))
 stages=[]
 stages.append(stage(out,"main-source-controls",[sys.executable,"-I","-S","-B",str(main_dir/"source_controls.py"),"--output",str(out/"main-controls")]))
 stages.append(stage(out,"resource-source-controls",[sys.executable,"-I","-S","-B",str(resource_dir/"source_controls.py"),
  "--expected-source-contract-sha256",sha(rfiles["source-contract.json"]),"--output",str(out/"resource-controls")]))
 stages.append(stage(out,"complete800-and-profile-protocol",[sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),
  "--verify-source-only","--main-directory",a.main_directory,"--expected-main-contract-sha256",sha(mfiles["source-contract.json"]),
  "--candidate-source",str(a.candidate_source),"--expected-math-source-proof-sha256",a.expected_math_source_proof_sha256,
  "--output",str(out/"source800")]))
 _,rmain=original_directory(OLD_MAIN,OLD_MAIN_CONTRACT);_,rres=original_directory(OLD_RES,OLD_RES_CONTRACT)
 need(rmain==main_files and rres==res_files,"both complete original source directories unchanged")
 for directory,files in((main_dir,mfiles),(resource_dir,rfiles)):
  _,actual=original_directory(directory,sha(files["source-contract.json"]))
  need(actual==files,"complete generated source directory unchanged after all source gates")
 need(stable(a.candidate_source,a.expected_source_sha256)==source,"actual common aggregate unchanged")
 stable(cand/"source-contract.json",a.expected_candidate_contract_sha256);stable(cand/"project.py",a.expected_project_sha256)
 full=json.loads(stable(out/"source800/report.json"))
 report=dict(status="PASS_EXACT1247_RSQRT_MAIN_AND_FOUR_RESOURCE_SOURCE_BINDING_ONLY",
  source_sha256=a.expected_source_sha256,functions=a.expected_functions,candidate_directory=a.candidate_directory,
  candidate_contract_sha256=a.expected_candidate_contract_sha256,candidate_project_sha256=a.expected_project_sha256,
  main_directory=str(main_dir),main_contract_sha256=sha(mfiles["source-contract.json"]),main_files=len(mfiles),
  resources_directory=str(resource_dir),resources_contract_sha256=sha(rfiles["source-contract.json"]),resource_files=len(rfiles),
  original_main_source_controls=77,original_resource_source_controls=99,reference_metadata_refusals=16,
  original_source_protocol_refusals=11,explicit_two_field_bridge_inverse_verified=True,
  actual_math_source_proof_sha256=a.expected_math_source_proof_sha256,old_single_alias_adapter_applied=False,
  original_profile_predicate_refusals=2,
  full800_source_gate=full,cases=13276,gradient_cases=13203,lifecycle_cases=42,resource_cases=4,
  all_original_case_inputs_and_comparison_predicates_unchanged=True,all_inputs_unchanged=True,
  native_executed=False,compiler_executed=False,Torch_executed=False,cold_started=False,
  source_only=True,numerical_qualification_transferred=False,stages=stages)
 write(out/"report.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","source_sha256","functions","main_contract_sha256","resources_contract_sha256","source_only")},sort_keys=True),flush=True)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--output",type=Path,required=True)
 p.add_argument("--main-directory",default="softmax_exact1247_rsqrt_qualification_recovery_v2")
 p.add_argument("--resource-directory",default="softmax_exact1247_rsqrt_resources_recovery_v2")
 p.add_argument("--candidate-directory",default="tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2")
 p.add_argument("--candidate-source",type=Path,default=B/"softmax-exact1247-source-v2/recovery-v1/sealed/aggregate.hepta")
 p.add_argument("--expected-source-sha256",default="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6")
 p.add_argument("--expected-project-sha256")
 p.add_argument("--expected-candidate-contract-sha256")
 p.add_argument("--expected-math-source-proof-sha256",required=True)
 p.add_argument("--expected-functions",type=int,default=1247)
 p.add_argument("--expected-main-contract-sha256")
 p.add_argument("--verify-source-only",action="store_true")
 a=p.parse_args()
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original CPython3.12 with assertions")
 try:
  if a.verify_source_only:
   need(a.expected_main_contract_sha256 is not None,"explicit whole derived contract pin");verify_only(a)
  else:
   need(a.expected_project_sha256 is not None and a.expected_candidate_contract_sha256 is not None,"explicit complete bridge source pins after actual9794 success")
   prepare(a)
 except BaseException as e:
  if a.output.is_dir()and not(a.output/"failure.json").exists():
   write(a.output/"failure.json",enc(dict(status="FAIL_SOURCE_ONLY",exception=type(e).__name__,error=str(e),
    traceback=traceback.format_exc(),native_executed=False,compiler_executed=False,Torch_executed=False,cold_started=False)))
  raise
if __name__=="__main__":main()
