#!/usr/bin/env python3
"""Create source-bound Rsqrt gates for one common candidate; never execute native."""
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
 need(c["source_sha256"]==a.expected_source_sha256 and type(c["functions"])is int and c["functions"]==a.expected_functions,"exact actual common HIA identity")
 stable(d/"project.py",a.expected_project_sha256)
 return d,c,stable(a.candidate_source,a.expected_source_sha256)

COMMON_PROTOCOL_SOURCE="#!/usr/bin/env python3\n\"\"\"Add one declared legacy proof alias for the exact common1217 candidate.\"\"\"\nimport copy,hashlib,importlib.util,json,sys\nfrom pathlib import Path\nHERE=Path(__file__).resolve().parent\nSOURCE=\"00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084\"\nFUNCTIONS=1217\nORIGINAL=\"439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c\"\ndef need(value,message):\n if not value:raise AssertionError(message)\ndef encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+\"\\n\").encode()\ndef original():\n path=HERE/\"source_protocol.py\";raw=path.read_bytes()\n need(hashlib.sha256(raw).hexdigest()==ORIGINAL,\"complete original source tuple protocol\")\n spec=importlib.util.spec_from_file_location(\"rsqrt_common1217_frozen_protocol\",path)\n m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m\n exec(compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0),m.__dict__);return m\ndef validate(result,source_sha256,functions):\n need(source_sha256==SOURCE and type(functions)is int and functions==FUNCTIONS,\"only the declared actual common1217 source\")\n need(type(result)is tuple and len(result)==2,\"entire actual two-tuple\")\n canonical,proof=result\n need(isinstance(proof,dict),\"entire actual common proof\")\n need(\"native_qualification_transferred\"in proof and proof[\"native_qualification_transferred\"]is False,\"actual native qualification field present and exact False\")\n need(\"numerical_qualification_transferred\"not in proof,\"old numerical alias absent from actual common proof\")\n augmented=dict(proof)\n augmented[\"numerical_qualification_transferred\"]=proof[\"native_qualification_transferred\"]\n return original().validate((canonical,augmented),source_sha256,functions)\ndef refusal_controls(result,source_sha256,functions):\n \"\"\"The original eleven controls receive the actual augmented profile tuple.\"\"\"\n return original().refusal_controls(result,source_sha256,functions)\ndef adapter_controls(actual,source_sha256,functions):\n canonical,proof=actual;before=copy.deepcopy(proof);raw_before=encoded(proof)\n adapted=validate(actual,source_sha256,functions)\n need(adapted[0]is canonical and adapted[1]is not proof,\"same canonical bytes and distinct augmented proof\")\n restored=dict(adapted[1]);del restored[\"numerical_qualification_transferred\"]\n need(restored==proof and encoded(restored)==raw_before and proof==before,\"all actual proof fields preserved and original proof unmodified\")\n need(set(adapted[1])==set(proof)|{\"numerical_qualification_transferred\"},\"only one declared alias added\")\n malformed=[]\n for value in(True,0,None,\"false\"):\n  p=dict(proof);p[\"native_qualification_transferred\"]=value\n  malformed.append((\"native-field-\"+repr(value),(canonical,p),source_sha256,functions))\n p=dict(proof);del p[\"native_qualification_transferred\"]\n malformed.append((\"missing-native-field\",(canonical,p),source_sha256,functions))\n for value in(False,True):\n  p=dict(proof);p[\"numerical_qualification_transferred\"]=value\n  malformed.append((\"unexpected-original-numerical-field-\"+repr(value),(canonical,p),source_sha256,functions))\n malformed.extend([(\"wrong-requested-source\",actual,\"0\"*64,functions),\n  (\"wrong-requested-count\",actual,source_sha256,functions+1),\n  (\"boolean-requested-count\",actual,source_sha256,True),\n  (\"non-tuple\",list(actual),source_sha256,functions),\n  (\"three-return-roles\",(canonical,proof,None),source_sha256,functions),\n  (\"missing-proof\",(canonical,),source_sha256,functions)])\n rejected=[]\n for label,result,source,count in malformed:\n  try:validate(result,source,count)\n  except(AssertionError,KeyError,TypeError):rejected.append(label)\n  else:raise AssertionError(\"invalid actual proof alias domain admitted: \"+label)\n need(len(rejected)==13 and encoded(proof)==raw_before,\"all thirteen adapter refusals and unchanged original proof\")\n return dict(status=\"PASS_EXPLICIT_COMMON_PROOF_ALIAS_AND13_DOMAIN_REFUSALS_ONLY\",\n  actual_proof_sha256=hashlib.sha256(raw_before).hexdigest(),\n  augmented_proof_sha256=hashlib.sha256(encoded(adapted[1])).hexdigest(),\n  actual_proof_fields_preserved=True,actual_proof_object_modified=False,\n  canonical800_bytes_object_preserved=True,legacy_alias_explicitly_added=True,\n  refusal_count=len(rejected),refusals=rejected,native_executed=False,numerical_qualification=False)\n"
def prepare_main(a,old,files):
 result=copy.deepcopy(old);original=files["source-contract.json"];output=dict(files)
 output["common_protocol.py"]=COMMON_PROTOCOL_SOURCE.encode()
 je=[edit('HERE/"source_protocol.py","rsqrt_original_source_tuple"','HERE/"common_protocol.py","rsqrt_original_source_tuple"'),
  edit(sha(files["source_protocol.py"]),sha(output["common_protocol.py"]))]
 output["project.py"]=apply(files["project.py"],je)
 fw=json.loads(files["framework-derivation.json"]);selected=[r for r in fw["complete_text_derivations"]if r["derived"]=="project.py"]
 need(len(selected)==1,"one full original project inverse")
 row=selected[0];row["edits"].extend(copy.deepcopy(je));row["derived_sha256"]=sha(output["project.py"])
 back=output["project.py"].decode()
 for e in reversed(row["edits"]):
  need(back.count(e["after"])==e["count"],"full original main framework inverse")
  back=back.replace(e["after"],e["before"],e["count"])
 need(back.encode()==files[row["original"]] and sha(back.encode())==row["original_sha256"],"complete original ancestor project bytes")
 output["framework-derivation.json"]=enc(fw)
 fields=dict(candidate_directory=a.candidate_directory,candidate_contract_sha256=a.expected_candidate_contract_sha256,
  candidate_project_sha256=a.expected_project_sha256,candidate_source_sha256=a.expected_source_sha256,candidate_functions=a.expected_functions)
 for k,v in fields.items():result[k]=v
 proof=dict(schema="heptatorch.rsqrt.common-main-candidate-identity.v1",original_directory=str(OLD_MAIN),original_source_contract_sha256=sha(original),
  changed_candidate_fields={k:dict(before=old[k],after=v)for k,v in fields.items()},complete_source_file_inverses={
   "project.py":derive_row(OLD_MAIN/"project.py",files["project.py"],output["project.py"],je)},
  candidate_proof_field_adaptation=dict(actual="native_qualification_transferred",legacy_alias="numerical_qualification_transferred",
   actual_field_required_present_and_exact_False=True,legacy_alias_required_absent_from_actual_proof=True,
   all_actual_fields_preserved_in_distinct_copy=True,actual_proof_object_modified=False,
   original_protocol_and_all11_negative_cases_byte_identical=True,canonical800_bytes_object_and_two_tuple_shape_preserved=True,
   returned_proof_has_one_explicit_alias_for_original_profile=True),
  original21_other_inputs_all_byte_identical=True,cases=13276,gradient_cases=13203,lifecycle_cases=42,
  original_producer_sha256=old["local_inputs"]["qualify.py"],original_reader_sha256=old["local_inputs"]["read_record.py"],
  native_executed=False,numerical_qualification_transferred=False)
 extra={"original-source-contract.json":original,"original-project.py":files["project.py"],
  "original-framework-derivation.json":files["framework-derivation.json"],"candidate-identity-derivation.json":enc(proof),
  "BINDING.md":("# Common candidate admission for the frozen Rsqrt gate\n\n"
    "Twenty-one original inputs retain exact bytes, including producer, pure reader, gate, cases, reference, source controls and source_protocol.py. The old README describes the standalone source. The project loader selects a new explicit common_protocol.py; its complete byte inverse restores the old project and ancestor framework.\n\n"
    "The adapter requires the exact common1217 source and count, an actual native_qualification_transferred field equal to False, and absence of the old numerical field. It copies every original proof field and adds only numerical_qualification_transferred=False. The original proof object is not modified; the canonical800 byte object is reused. The augmented two-tuple is returned through the unchanged original protocol to the original profile, which explicitly reads that compatibility alias. The original eleven protocol refusals are preserved, with thirteen additional domain refusals. This is an explicit proof schema adaptation, not a claim that the original tuple or proof is returned by object identity.\n\n"
    "Actual qualification still requires two new independent cold builds and full source-to800 admission, then every 13,276 row, 13,203 first/repeated backward and all 42 lifecycle roles. No old numerical or image qualification is transferred.\n").encode()}
 output.update(extra)
 for name,raw in output.items():
  if name!="source-contract.json":result["local_inputs"][name]=sha(raw)
 reverted=copy.deepcopy(result)
 for k in fields:reverted[k]=old[k]
 reverted["local_inputs"]=copy.deepcopy(old["local_inputs"])
 need(reverted==old and enc(reverted)==original,"entire canonical original main contract byte inverse")
 changed={"source-contract.json","project.py","framework-derivation.json"}
 need(all(output[name]==raw for name,raw in files.items()if name not in changed),"every other original executable/input byte unchanged")
 need(output["source_protocol.py"]==files["source_protocol.py"],"complete original tuple protocol and eleven refusals unchanged")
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
 adapter=module(directory/"common_protocol.py",c["local_inputs"]["common_protocol.py"],"common_rsqrt_explicit_tuple_alias")
 canonical,proof=result
 actual_proof=dict(proof);need(actual_proof.pop("numerical_qualification_transferred")is False,"one exact legacy alias returned to profile")
 actual=(canonical,actual_proof);adapter_report=adapter.adapter_controls(actual,c["candidate_source_sha256"],c["candidate_functions"])
 need(enc(adapter.validate(actual,c["candidate_source_sha256"],c["candidate_functions"])[1])==enc(proof),"actual returned ancestry and alias model exactly agree")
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
 write(out/"canonical800.hepta",canonical);write(out/"actual-common-proof.json",enc(actual_proof));write(out/"profile-compatible-proof.json",enc(proof))
 write(out/"source-inputs.json",enc(records));write(out/"original-protocol-controls.json",enc(controls));write(out/"proof-alias-controls.json",enc(adapter_report))
 report=dict(status="PASS_COMMON_RSQRT_COMPLETE_SOURCE800_AND_EXPLICIT_PROFILE_ALIAS_ONLY",
  source_sha256=sha(source),functions=c["candidate_functions"],canonical800_sha256=sha(canonical),complete_inputs=len(records),
  original_protocol_refusals=len(controls["refusals"]),proof_alias_domain_refusals=adapter_report["refusal_count"],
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
  "--candidate-source",str(a.candidate_source),"--output",str(out/"source800")]))
 _,rmain=original_directory(OLD_MAIN,OLD_MAIN_CONTRACT);_,rres=original_directory(OLD_RES,OLD_RES_CONTRACT)
 need(rmain==main_files and rres==res_files,"both complete original source directories unchanged")
 for directory,files in((main_dir,mfiles),(resource_dir,rfiles)):
  _,actual=original_directory(directory,sha(files["source-contract.json"]))
  need(actual==files,"complete generated source directory unchanged after all source gates")
 need(stable(a.candidate_source,a.expected_source_sha256)==source,"actual common aggregate unchanged")
 stable(cand/"source-contract.json",a.expected_candidate_contract_sha256);stable(cand/"project.py",a.expected_project_sha256)
 full=json.loads(stable(out/"source800/report.json"))
 report=dict(status="PASS_COMMON_RSQRT_MAIN_AND_FOUR_RESOURCE_SOURCE_BINDING_ONLY",
  source_sha256=a.expected_source_sha256,functions=a.expected_functions,candidate_directory=a.candidate_directory,
  candidate_contract_sha256=a.expected_candidate_contract_sha256,candidate_project_sha256=a.expected_project_sha256,
  main_directory=str(main_dir),main_contract_sha256=sha(mfiles["source-contract.json"]),main_files=len(mfiles),
  resources_directory=str(resource_dir),resources_contract_sha256=sha(rfiles["source-contract.json"]),resource_files=len(rfiles),
  original_main_source_controls=77,original_resource_source_controls=99,reference_metadata_refusals=16,
  original_source_protocol_refusals=11,proof_alias_domain_refusals=13,original_profile_predicate_refusals=2,
  full800_source_gate=full,cases=13276,gradient_cases=13203,lifecycle_cases=42,resource_cases=4,
  all_original_case_inputs_and_comparison_predicates_unchanged=True,all_inputs_unchanged=True,
  native_executed=False,compiler_executed=False,Torch_executed=False,cold_started=False,
  source_only=True,numerical_qualification_transferred=False,stages=stages)
 write(out/"report.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","source_sha256","functions","main_contract_sha256","resources_contract_sha256","source_only")},sort_keys=True),flush=True)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--output",type=Path,required=True)
 p.add_argument("--main-directory",default="integrated_activation1217_rsqrt_qualification_v1")
 p.add_argument("--resource-directory",default="integrated_activation1217_rsqrt_resources_v1")
 p.add_argument("--candidate-directory",default="tools/current_runtime/integrated_activation1217_common")
 p.add_argument("--candidate-source",type=Path,default=B/"common1217-composition-draft-v1/aggregate.hepta")
 p.add_argument("--expected-source-sha256",default="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084")
 p.add_argument("--expected-project-sha256",default="9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a")
 p.add_argument("--expected-candidate-contract-sha256",default="af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4")
 p.add_argument("--expected-functions",type=int,default=1217)
 p.add_argument("--expected-main-contract-sha256")
 p.add_argument("--verify-source-only",action="store_true")
 a=p.parse_args()
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original CPython3.12 with assertions")
 try:
  if a.verify_source_only:
   need(a.expected_main_contract_sha256 is not None,"explicit whole derived contract pin");verify_only(a)
  else:prepare(a)
 except BaseException as e:
  if a.output.is_dir()and not(a.output/"failure.json").exists():
   write(a.output/"failure.json",enc(dict(status="FAIL_SOURCE_ONLY",exception=type(e).__name__,error=str(e),
    traceback=traceback.format_exc(),native_executed=False,compiler_executed=False,Torch_executed=False,cold_started=False)))
  raise
if __name__=="__main__":main()
