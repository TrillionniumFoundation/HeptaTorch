#!/usr/bin/env python3
"""Inactive SOURCE layer for two where promotion pairs; no compiler or tensor execution."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-where1486-draft-v1/source-v1/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_where_source_v1","parent_source_sha256":"d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a","parent_source_bytes":4868484,"parent_functions":1486,"parent_project_sha256":"df724ac1e3836ca7bc4e1dd07e900e0bcc46ff337b22d68ae76a3e272534b715","parent_contract_sha256":"8d534fba73bdca1205e353b04005e0a08e234a4dbbd4205c0d56e9632735e52a","source_sha256":"9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1","source_bytes":4873464,"functions":1487,"changed":["rankn_where_tensor","rankn_where_fill"],"added":["rankn_where_promoted_dtype"],"atoms":{"before/rankn_where_tensor.hepta":"cfadcb136c9bbcd02c466e69663879f039463d4dced540c8677ff9b6a3e65971","after/rankn_where_tensor.hepta":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","before/rankn_where_fill.hepta":"90cbf1c53f07a0a86a79fe754782903b97240b23e7fe22669b13c93c122910f5","after/rankn_where_fill.hepta":"0fecaea44fc7df5399fab9b3df042f5eeab4b6f8671b9ac288801049e3d38a81","added/rankn_where_promoted_dtype.hepta":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d"},"reference_indices":[46,47],"original_reference_bytes":918723,"original_reference_sha256":"948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4"}''')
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
 need(type(parent)is bytes and len(parent)==CONFIG["parent_source_bytes"]and sha(parent)==CONFIG["parent_source_sha256"],"whole frozen1486 parent")
 need(set(atoms)==set(CONFIG["atoms"]),"complete promotion HIA atom denominator")
 for name,pin in CONFIG["atoms"].items():
  need(type(atoms[name])is bytes and sha(atoms[name])==pin,"complete HIA atom "+name)
 old=functions(parent);candidate=parent
 need(len(old)==1486,"exact old function count")
 for name in CONFIG["changed"]:
  before=atoms["before/"+name+".hepta"];after=atoms["after/"+name+".hepta"]
  need(old[name]==before and candidate.count(before)==1,"one complete old function "+name)
  candidate=candidate.replace(before,after,1)
 tail=b"".join(atoms["added/"+name+".hepta"]for name in CONFIG["added"]);candidate+=tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"complete own1487 bytes")
 new=functions(candidate)
 need(len(new)==1487 and list(new)==list(old)+CONFIG["added"],"complete old order and exactly one new function")
 need([n for n in old if old[n]!=new[n]]==[n for n in old if n in CONFIG["changed"]],"only two complete parent bodies change")
 need(new["command"]==old["command"]and new["entry"]==old["entry"],"complete dispatcher and public Owner entry unchanged")
 restored=candidate[:-len(tail)]
 for name in reversed(CONFIG["changed"]):
  after=atoms["after/"+name+".hepta"];before=atoms["before/"+name+".hepta"]
  need(restored.count(after)==1,"one complete after body inverse");restored=restored.replace(after,before,1)
 need(candidate.endswith(tail)and restored==parent,"whole original1486 inverse")
 for name in("half_mul_cast","half_mul_to_f32","integer_as_f32","integer_i64_to_f32","widen32","half_mul_result_dtype","rankn_i64_default_dense"):
  need(new[name]==old[name],"complete existing conversion/dense body "+name)
 targets={n.decode()for name in CONFIG["changed"]+CONFIG["added"]for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name])}
 need(targets<=set(new),"all changed direct calls resolve to complete bodies")
 return candidate,dict(schema="heptatorch.where1487.whole-source-proof.v1",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1487,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1486,unchanged_parent_functions=1484,changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_dispatcher_unchanged=True,complete_conversion_helpers_unchanged=True,official_SOURCE_executed=False,compiler_executed=False,HIA_interpreted=False,reference_executed=False,native_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)
def _construct(inputs):
 need(type(inputs)is dict and PARENT in inputs,"complete captured parent and own atoms")
 return compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})[0]
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"complete supplied candidate before parent recovery")
 parent=inputs[PARENT]
 tail=b"".join(inputs[HERE/"added"/(name+".hepta")]for name in CONFIG["added"])
 need(candidate.endswith(tail),"exact complete one-body addition")
 restored=candidate[:-len(tail)]
 for name in reversed(CONFIG["changed"]):
  after=inputs[HERE/"after"/(name+".hepta")];before=inputs[HERE/"before"/(name+".hepta")]
  need(restored.count(after)==1,"one complete changed body");restored=restored.replace(after,before,1)
 need(restored==parent,"complete original1486 bytes")
 return restored
def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"one stable whole input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.tensor-where1487-promotion.source-contract.v1","own exact source contract")
 for field in("source_sha256","source_bytes","functions","parent_source_sha256","parent_source_bytes","parent_functions","parent_project_sha256","parent_contract_sha256"):
  need(contract[field]==CONFIG[field],"whole contract field "+field)
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"exact two replacements plus one addition")
 need(contract["reference_indices"]==[46,47]and contract["original_reference_sha256"]==CONFIG["original_reference_sha256"],"unchanged original two reference indices")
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
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["functions"]==1486,"whole actual1486 source contract")
 previous_raw=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 need(previous_raw==captured[HERE/"origins/parent1486-project.py"],"complete parent project retained")
 previous=module(previous_raw,PARENT_DIRECTORY/"project.py","where1487_complete_frozen1486_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete inherited dependency")
 source=capture(PARENT,CONFIG["parent_source_sha256"])
 need(len(source)==CONFIG["parent_source_bytes"]and previous._construct(inherited)==source,"complete unchanged parent source construction")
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
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1486,"complete original1486 verifier")
 for key in("complete_parent_inverse","complete_public_entry_unchanged","complete_previous_dispatcher_alias"):
  need(inherited[key]is True,"whole inherited1486 predicate "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(inherited[key]is False,"no transferred parent qualification "+key)
 need(inherited["parent_functions"]==1475 and inherited["unchanged_parent_functions"]==1474,"complete original1486 ancestry denominator")
 need(inherited["parent_proof"]["functions"]==1475,"complete original1475 ancestry")
 need(inherited["bounded_fixed48_characterization"]["cases"]==48 and inherited["bounded_fixed48_characterization"]["successes"]==45,"all original48 observations remain")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"all inputs stable after full unchanged verifier")
 proof["parent_proof"]=inherited
 proof["parent_original_fixed48_characterization"]=inherited["bounded_fixed48_characterization"]
 proof["new_numerical_qualification_transferred"]=False
 proof["original_reference_indices"]=[46,47]
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof
def compose():
 inputs,previous,capture=_collect()
 candidate,unused=compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 return candidate,verify_source(candidate)
