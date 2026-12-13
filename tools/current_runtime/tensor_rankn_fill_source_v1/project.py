#!/usr/bin/env python3
"""Fill163 complete SOURCE layer; own fixed-wheel semantics and numerical qualification remain pending."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1487-promotion-draft-v1/source-v1/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_where_promotion1487_source_v1","parent_source_sha256":"9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1","parent_source_bytes":4873464,"parent_functions":1487,"parent_project_sha256":"c15afc24a9342d045e9029595e12fa32ecdca19d640eb0b8bbae6e3e92904ee2","parent_contract_sha256":"ce42e1c70b2731d16610fd79b601e9eb69f6d73cbf9facf03100ce6cbb1a0356","source_sha256":"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c","source_bytes":4886611,"functions":1493,"changed":["command"],"added":["rankn_fill_previous_command","rankn_fill_emit_response","rankn_fill_admit","rankn_fill_address","rankn_fill_tensor","rankn_fill_command"],"atoms":{"before/command.hepta":"a16b1397740b258a1b3cf8c6776f19227ea78bc61062b4ee6a7dd3acc3ff66d0","after/command.hepta":"86a3484b5ab7fa6afeafc0af3b5d8ca524ba93fbf4ac00f10ef3ac2b60e133fd","added/rankn_fill_previous_command.hepta":"f216677d2eff0ca24fc9f37432ce96cd68a88c52588b7d68424f9d18b939abc3","added/rankn_fill_emit_response.hepta":"3935cf77cdd133cb11381565535819eaf6ed56510e167b517353226f3ff24d53","added/rankn_fill_admit.hepta":"1dc067559957a5527a5ed75b99985028dc90999fb1e0b0e2576f6904414dc06e","added/rankn_fill_address.hepta":"413cd3de748205fc7572e0cf028006ad7b2c74600c0d811e3b47f2f6686082d4","added/rankn_fill_tensor.hepta":"3609af4ed41215b97e2b73cba96e73b1d38f5fe10f096708b6cefd0fc9b4f173","added/rankn_fill_command.hepta":"1ddcf3352f4f8116cc5cb7dfe2337672160ba38b09ac3caee3e02a3fb8fa0269"},"previous_dispatcher":"rankn_fill_previous_command","semantic_reference_frozen":false}''')
PARENT=Path(CONFIG["parent_source_path"]);PARENT_DIRECTORY=Path(CONFIG["parent_directory"])
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path)
 for item in(path,*path.parents):need(not item.is_symlink(),"no source symlink")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete source")
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"stable complete source")
 need(pin is None or sha(raw)==pin,"whole source SHA "+str(path));return raw
def functions(raw):
 need(type(raw)is bytes,"whole source is bytes")
 rows=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in rows}
 need(len(result)==len(rows)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique whole functions");return result
def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result

def compose_static(parent,atoms):
 need(type(parent)is bytes and len(parent)==CONFIG["parent_source_bytes"]and sha(parent)==CONFIG["parent_source_sha256"],"whole frozen1487 parent")
 need(set(atoms)==set(CONFIG["atoms"]),"complete fill163 HIA atom denominator")
 for name,pin in CONFIG["atoms"].items():
  need(type(atoms[name])is bytes and sha(atoms[name])==pin,"complete HIA atom "+name)
 old=functions(parent);candidate=parent
 need(len(old)==1487,"exact old function count")
 for name in CONFIG["changed"]:
  before=atoms["before/"+name+".hepta"];after=atoms["after/"+name+".hepta"]
  need(old[name]==before and candidate.count(before)==1,"one complete old function "+name)
  candidate=candidate.replace(before,after,1)
 tail=b"".join(atoms["added/"+name+".hepta"]for name in CONFIG["added"]);candidate+=tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"complete own1493 bytes")
 new=functions(candidate)
 need(len(new)==1493 and list(new)==list(old)+CONFIG["added"],"complete old order and exactly six new functions")
 need([n for n in old if old[n]!=new[n]]==["command"],"only original complete command body changes")
 need(new["entry"]==old["entry"],"complete public Owner entry unchanged")
 previous=new[CONFIG["previous_dispatcher"]]
 need(previous.replace(("fn "+CONFIG["previous_dispatcher"]+"(").encode(),b"fn command(",1)==old["command"],"whole original dispatcher retained under one function-name rename")
 restored=candidate[:-len(tail)]
 for name in reversed(CONFIG["changed"]):
  after=atoms["after/"+name+".hepta"];before=atoms["before/"+name+".hepta"]
  need(restored.count(after)==1,"one complete after body inverse");restored=restored.replace(after,before,1)
 need(candidate.endswith(tail)and restored==parent,"whole original1487 inverse")
 for name in("typed_fill","public_node","valid","taddr","rankn_descriptor_valid","rankn_checked_linear_offset","rankn_command","version_can_bump","bump_version"):
  need(new[name]==old[name],"complete old fill/address/Version helper "+name)
 targets={n.decode()for name in CONFIG["changed"]+CONFIG["added"]for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name])}
 need(targets<=set(new),"all changed direct calls resolve to complete bodies")
 return candidate,dict(schema="heptatorch.fill1493.whole-source-proof.v1",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1493,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1487,unchanged_parent_functions=1486,changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_dispatcher_unchanged=False,complete_previous_dispatcher_alias=True,complete_old_fill_address_Version_helpers_unchanged=True,semantic_reference_frozen=False,official_SOURCE_executed=False,compiler_executed=False,HIA_interpreted=False,reference_executed=False,native_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)
def _construct(inputs):
 need(type(inputs)is dict and PARENT in inputs,"complete captured parent and own atoms")
 return compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})[0]
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"complete supplied candidate before parent recovery")
 parent=inputs[PARENT]
 tail=b"".join(inputs[HERE/"added"/(name+".hepta")]for name in CONFIG["added"])
 need(candidate.endswith(tail),"exact complete six-body addition")
 restored=candidate[:-len(tail)]
 for name in reversed(CONFIG["changed"]):
  after=inputs[HERE/"after"/(name+".hepta")];before=inputs[HERE/"before"/(name+".hepta")]
  need(restored.count(after)==1,"one complete changed body");restored=restored.replace(after,before,1)
 need(restored==parent,"complete original1487 bytes")
 return restored
def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"one stable whole input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.tensor-rankn-fill163.source-contract.v1","own exact source contract")
 for field in("source_sha256","source_bytes","functions","parent_source_sha256","parent_source_bytes","parent_functions","parent_project_sha256","parent_contract_sha256"):
  need(contract[field]==CONFIG[field],"whole contract field "+field)
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"exact command replacement plus six additions")
 need(contract["semantic_reference_frozen"]is False and CONFIG["semantic_reference_frozen"]is False,"fill163 semantic observations remain pending; SOURCE only")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(contract[key]is False,"source-only flag "+key)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"entire source modes")
 for name,pin in contract["local_inputs"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"strict relative input")
  capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact source mode")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"entire own source census")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole self module")
 for name,pin in CONFIG["atoms"].items():need(sha(captured[HERE/name])==pin,"whole fixed HIA atom")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["functions"]==1487,"whole actual1487 source contract")
 previous_raw=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 need(previous_raw==captured[HERE/"history/parent1487/project.py"],"complete parent project retained")
 need(set(parent_contract["local_inputs"])==set(parent_contract["local_modes"])and len(parent_contract["local_inputs"])==155,"entire actual parent source denominator")
 for name,pin in parent_contract["local_inputs"].items():
  copy=HERE/"history/parent1487"/name
  need(copy in captured and captured[copy]==capture(PARENT_DIRECTORY/name,pin),"all155 original parent sources retained byte for byte")
  need(contract["local_modes"]["history/parent1487/"+name]==parent_contract["local_modes"][name],"all155 original parent source modes retained")
 previous=module(previous_raw,PARENT_DIRECTORY/"project.py","fill1493_complete_frozen1487_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete inherited dependency")
 source=capture(PARENT,CONFIG["parent_source_sha256"])
 need(len(source)==CONFIG["parent_source_bytes"]and previous._construct(inherited)==source,"complete unchanged parent source construction")
 old=functions(source)
 helpers={path:raw for path,raw in captured.items()if path.parent==HERE/"history/inactive1493/origins"and path.suffix==".hepta"}
 need(len(helpers)==25,"all25 complete frozen fill dependencies")
 for path,raw in helpers.items():need(old[path.stem]==raw,"whole old fill dependency "+path.stem)
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all inputs stable after ancestor admission")
 return captured,previous,capture
def verify_inputs(bind=None):return _collect(bind)[0]
def recover_parent(candidate,bind=None):
 inputs,previous,capture=_collect(bind)
 return _recover(candidate,inputs)
def verify_source(candidate,bind=None):
 inputs,previous,capture=_collect(bind);parent=inputs[PARENT]
 constructed,proof=compose_static(parent,{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 need(type(candidate)is bytes and candidate==constructed,"complete supplied candidate")
 inherited=previous.verify_source(parent,bind=capture)
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1487,"complete original1487 verifier")
 for key in("complete_parent_inverse","complete_public_entry_unchanged","complete_dispatcher_unchanged","complete_conversion_helpers_unchanged"):
  need(inherited[key]is True,"whole inherited1487 predicate "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(inherited[key]is False,"no transferred parent qualification "+key)
 need(inherited["parent_functions"]==1486 and inherited["unchanged_parent_functions"]==1484,"complete original1487 ancestry denominator")
 need(inherited["parent_proof"]["functions"]==1486 and inherited["parent_proof"]["parent_proof"]["functions"]==1475,"complete original1486 and1475 ancestry")
 need(inherited["parent_original_fixed48_characterization"]["cases"]==48 and inherited["parent_original_fixed48_characterization"]["successes"]==45,"all original where48 observations remain historical")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"all inputs stable after full unchanged verifier")
 proof["parent_proof"]=inherited
 proof["parent_original_fixed48_characterization"]=inherited["parent_original_fixed48_characterization"]
 proof["new_numerical_qualification_transferred"]=False
 proof["fill163_semantic_observations_pending"]=True
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof
def compose():
 inputs,previous,capture=_collect()
 candidate,unused=compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 return candidate,verify_source(candidate)
