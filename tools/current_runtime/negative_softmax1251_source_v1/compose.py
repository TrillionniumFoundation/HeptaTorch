#!/usr/bin/env python3
"""Exact-body Neg composition onto frozen Softmax1247. No compiler or execution."""
import hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=T/"negative_f32_preserve_format_v1"
P=T/"softmax_exact_f32_v2"
O=B/"negative-softmax1251-composition-v1"
PARENT_PATH=B/"softmax-exact-words-draft-v1/source-v2/aggregate.hepta"
NEG_PATH=B/"negative-f32-layout-draft-v1/production-source-preflight-v1/sealed/aggregate.hepta"
PARENT="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
NEG="d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede"
COMMON="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
NP="dfb2f83ec3896242e62e7d60ce2d69e2d9dfdfd0ef9936ef929fda8e508b5d20"
NC="650a97ae677f8e8a826931e660c4622fdb379b4b6a77965a2f20495b051c3c27"
PP="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
PC="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
CHANGED=("unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets")
ADDED=("negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout")
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular canonical single-link: "+str(p))
 raw=p.read_bytes();b=p.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(sig(a)==sig(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable whole input: "+str(p))
 need(p not in WATCH or WATCH[p]==raw,"one input identity")
 WATCH[p]=raw;return raw
def load(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def emit(rel,raw):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
def js(rel,obj):return emit(rel,(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode())
def rows(raw):return {m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"unique whole replacement")
 return raw.replace(before,after,1)
def main():
 need(sys.version_info[:2]==(3,12) and not sys.flags.optimize and __debug__,"unoptimized frozen Python3.12")
 O.mkdir(parents=True,exist_ok=False)
 read(Path(__file__).resolve())
 n=load(N/"project.py",NP,"negative_softmax_composition_frozen_neg")
 nc=json.loads(read(N/"source-contract.json",NC));need(n.contract()==nc,"whole independent Neg contract")
 for name,pin in nc["local_inputs"].items():read(N/name,pin)
 read(P/"project.py",PP);pc=json.loads(read(P/"source-contract.json",PC))
 parent=read(PARENT_PATH,PARENT);negative=read(NEG_PATH,NEG)
 common=n.recover_parent(negative);need(sha(common)==COMMON and n.construct(common)==negative,"entire independent Neg inverse")
 old=rows(parent);negrows=rows(negative);base=rows(common)
 need(len(old)==1247 and len(negrows)==1221 and len(base)==1217,"three exact complete function counts")
 originals={name:read(N/"original"/(name+".hepta"))for name in CHANGED}
 changes={name:read(N/"changes"/(name+".hepta"))for name in CHANGED}
 additions={name:read(N/"helpers"/(name+".hepta"))for name in ADDED}
 need(set(base)<=set(old),"Softmax candidate retains every common function")
 parent_changed=sorted(name for name in base if old[name]!=base[name]);parent_added=sorted(set(old)-set(base))
 conflicts=[];checks=[]
 for name in CHANGED:
  actual=old.get(name);expected=originals[name]
  row=dict(name=name,expected_original_sha256=sha(expected),actual_parent_sha256=sha(actual)if actual else None,complete_bytes_equal=actual==expected)
  checks.append(row)
  if actual!=expected:conflicts.append(dict(**row,complete_expected=expected.decode(),complete_actual=actual.decode()if actual else None))
 for name in ADDED:
  if name in old:conflicts.append(dict(name=name,reason="added name already present",complete_actual=old[name].decode(),complete_requested=additions[name].decode()))
 for before,alias in (("unary","negative_layout_previous_unary"),("to_original_incoming_describe","negative_layout_previous_incoming_describe")):
  expected=old[before].replace(("fn "+before+"(").encode(),("fn "+alias+"(").encode(),1)
  if additions[alias]!=expected:conflicts.append(dict(name=alias,reason="whole actual-parent alias mismatch",complete_expected=expected.decode(),complete_requested=additions[alias].decode()))
 compatibility=dict(schema="heptatorch.negative-softmax.exact-body-compatibility.v1",parent_source_sha256=PARENT,parent_project_sha256=PP,parent_contract_sha256=PC,negative_source_sha256=NEG,negative_project_sha256=NP,negative_contract_sha256=NC,common_source_sha256=COMMON,parent_changed_from_common=parent_changed,parent_added_from_common=parent_added,neg_changed_from_common=list(CHANGED),neg_added=list(ADDED),shared_changed_intersection=sorted(set(parent_changed)&set(CHANGED)),complete_body_checks=checks,conflicts=conflicts)
 js("compatibility.json",compatibility)
 for name in CHANGED:
  emit("original/"+name+".hepta",originals[name]);emit("changes/"+name+".hepta",changes[name])
 for name in ADDED:emit("helpers/"+name+".hepta",additions[name])
 if conflicts:
  js("report.json",dict(status="CONFLICT_NO_CANDIDATE",compatibility=compatibility,native_executed=False,compiler_executed=False));raise ValueError("whole-body compatibility conflict; candidate not constructed")
 candidate=parent
 for name in CHANGED:candidate=once(candidate,originals[name],changes[name])
 tail=b"".join(additions[name]for name in ADDED);candidate+=tail
 expected=sha(candidate);new=rows(candidate)
 need(len(new)==1251 and set(new)==set(old)|set(ADDED),"only four declared complete additions")
 need({name for name in old if old[name]!=new[name]}==set(CHANGED),"exact three declared changes")
 need(all(new[name]==old[name]for name in set(old)-set(CHANGED)),"all 1244 other functions whole unchanged")
 need(all(new[name]==negrows[name]for name in CHANGED+ADDED),"all seven replacement and added bodies equal frozen Neg")
 need(new["entry"]==old["entry"],"wire entry entirely unchanged; no wire142 composition")
 def construct(raw):
  need(raw==parent and sha(raw)==PARENT,"exact actual Softmax parent")
  result=raw
  for name in CHANGED:result=once(result,originals[name],changes[name])
  result+=tail;need(sha(result)==expected,"exact candidate identity");return result
 def recover(raw):
  need(sha(raw)==expected and raw.endswith(tail),"whole candidate and complete four-function suffix")
  result=raw[:-len(tail)]
  for name in reversed(CHANGED):result=once(result,changes[name],originals[name])
  need(result==parent and sha(result)==PARENT,"entire frozen241f restoration")
  need(construct(result)==raw,"whole forward inverse");return result
 need(recover(candidate)==parent and construct(parent)==candidate,"complete two-direction source inverse")
 b=n.builder();need(b.LIMITS["parameters"]==16,"original parameter limit remains16")
 parsed=b.parse_source(candidate);need(parsed["functions"]==1251,"original complete parser function count")
 signatures=n.signatures(parsed["definitions"],WATCH)
 audits={}
 for name,body in parsed["definitions"].items():audits[name]=n.alpha().audit(body,signatures,True)
 blocks=[]
 for match in re.finditer(rb"^block (\w+)\(([^)]*)\)$",candidate,re.M):
  values=match[2].split(b",")if match[2]else[];blocks.append(len(values))
 need(blocks and max(blocks)<=16,"all actual blocks within original16")
 controls=load(N/"source_controls.py",nc["local_inputs"]["source_controls.py"],"negative_softmax_original_controls")
 variants=controls.variants(n,candidate);need(len(variants)==18,"all original Neg eighteen full-source controls retained")
 rejections=[]
 def validate(raw):
  need(sha(raw)==expected,"candidate hash guard");need(construct(parent)==raw,"whole source construction");return recover(raw)
 for name,bad,edits in variants:
  restored=candidate
  for edit in edits:
   if edit["before"]:restored=once(restored,edit["before"].encode(),edit["after"].encode())
   else:restored+=edit["after"].encode()
  need(restored==bad,"actual complete mutated source and full edit record")
  outcomes=[]
  for role,fun in (("validate",validate),("recover_parent",recover)):
   try:fun(bad)
   except ValueError as e:outcomes.append(dict(role=role,rejected=True,error=str(e)))
   else:raise AssertionError("accepted actual source mutation "+name)
  rejections.append(dict(name=name,sha256=sha(bad),bytes=len(bad),complete_edits=edits,outcomes=outcomes))
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent)
 js("complete-derivation.json",dict(schema="heptatorch.negative-softmax.complete-derivation.v1",parent_sha256=PARENT,candidate_sha256=expected,negative_sha256=NEG,complete_forward_and_inverse=True,changes=[dict(name=name,before=originals[name].decode(),after=changes[name].decode())for name in CHANGED],added=[dict(name=name,complete_body=additions[name].decode())for name in ADDED],unchanged_functions=[dict(name=name,bytes=len(old[name]),sha256=sha(old[name]))for name in sorted(set(old)-set(CHANGED))],no_wire142_added=True))
 js("source-controls.json",dict(status="PASS_ORIGINAL18_NEG_SOURCE_MUTATIONS_ONLY",source_sha256=expected,variants=len(rejections),production_refusals=2*len(rejections),records=rejections,other_parent_controls_not_reexecuted=True))
 sm=read(P/"source-models.json","2a69a63b33875966aa053791ea51c54c5535b926041483ffe89f0bd6e9a0b25a")
 emit("frozen-softmax-source-models.json",sm)
 plan=dict(schema="heptatorch.negative-softmax.model-rebinding-plan.v1",candidate_source_sha256=expected,candidate_functions=1251,model_execution_performed=False,reference_execution_performed=False,source_model_metadata=json.loads(sm),neg_scope=dict(cases=290,rounds=870,forward_words=6976,direct_gradient_words=20928,original_reference_report=str(B/"negative-f32-layout-draft-v1/reference-v1/report.json"),original_reference_report_sha256="7a1e5e1a5bfab24c68b2eb324d6649bebfa1d0c34bc7e4c4cfed396607163917",original_model_report=str(B/"negative-f32-layout-draft-v1/entry-model-v3-exact-public-gradient-fixture/report.json"),original_model_report_sha256="44928ad7a86a596a87db48bb075c184dd5c39c87271be50e3e4376223d293876",original_model_larger_aggregate_excluded_wire142_from_candidate=True),softmax_scope=dict(main1576="forward only,1440 successful outputs and136 matched refusals",geometry205="original full205-frame geometry model",lifecycle150="original complete40+110 model",fixed36="original36 axis-model denominator"),requirements=["Freeze all reference and comparison bytes.","Record complete original checker byte inverse for each candidate identity adapter.","Do not insert wire142 into the candidate to reuse a prototype observer.","Do not transfer SOURCE,compiler,model,native,cold,or whole-contract qualification."])
 js("model-rebinding-plan.json",plan)
 for path,raw in list(WATCH.items()):need(read(path)==raw,"all complete physical inputs unchanged")
 inventory=[dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.lstat().st_mode))for path,raw in sorted(WATCH.items(),key=lambda r:str(r[0]))]
 js("input-inventory.json",inventory)
 report=dict(status="PASS_EXACT_BODY_COMPOSITION_AND_ORIGINAL_PARSER_SSA_ONLY",source_sha256=expected,functions=parsed["functions"],blocks=parsed["blocks"],bytes=len(candidate),parent_source_sha256=PARENT,parent_project_sha256=PP,parent_contract_sha256=PC,negative_source_sha256=NEG,negative_project_sha256=NP,negative_contract_sha256=NC,changed_functions=list(CHANGED),added_functions=list(ADDED),unchanged_parent_functions=1244,complete_parent_forward_and_inverse=True,seven_neg_bodies_byte_identical=True,all_function_global_ssa_and_call_abi=True,functions_audited=len(audits),original_parameter_limit=16,maximum_observed_block_parameters=max(blocks),original_neg_variants=18,production_refusals=36,physical_input_files=len(inventory),all_inputs_unchanged=True,no_wire142_added=True,whole800_source_seal_performed=False,compiler_executed=False,native_executed=False,cold_build_executed=False,reference_executed=False,model_executed=False,native_qualification_transferred=False)
 js("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists() and not (O/"failure.json").exists():js("failure.json",dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),native_executed=False,compiler_executed=False))
  raise
