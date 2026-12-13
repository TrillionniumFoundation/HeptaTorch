#!/usr/bin/env python3
"""Source-only where162 with whole retained48 evidence; no compiler or numeric qualification."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"opcode":162,"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-masked-scatter1475-draft-v1/source-v4/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_v4","parent_source_sha256":"a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a","parent_source_bytes":4826361,"parent_functions":1475,"parent_project_sha256":"df1bf09a3eff4ead7e97d71056ef0b68c90ae8005f9e871676157c3b3e69728d","parent_contract_sha256":"53855b6c0b12280248de7cd6c3cfe094287bdcecd671467f756b54a6a783880f","source_sha256":"d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a","source_bytes":4868484,"functions":1486,"changed":["command"],"added":["rankn_where_byte_stride","rankn_where_operand_compare","rankn_where_compare","rankn_where_permutation","rankn_where_permuted_strides","rankn_where_layout","rankn_where_fill","rankn_where_tensor","rankn_where_command","rankn_where_emit_response","rankn_where_previous_command"],"atoms":{"before/command.hepta":"e53b07834cc398da7f4f6c69f2f53a20f2f472d1bdcb6cb05ac33d7a32f03390","after/command.hepta":"a16b1397740b258a1b3cf8c6776f19227ea78bc61062b4ee6a7dd3acc3ff66d0","added/rankn_where_byte_stride.hepta":"5ac5115d5afd167f9b2750e4750224a61c540779a5ebdae48a74e661db22eadd","added/rankn_where_operand_compare.hepta":"db9f4de2877364ef09de953e71e677c15952b542f86db1e3d9f0862480382bc4","added/rankn_where_compare.hepta":"d5f83f1defedffda24af6b68d79c799f9507a9c1e76f43fefa4ca337f23d10d7","added/rankn_where_permutation.hepta":"f923da09731bf1d00c77c0184b74dd47c7c452bf699d83a9d992186f66882967","added/rankn_where_permuted_strides.hepta":"01d5902bd9cb594c24966fe6adc564cabf0cd7f702f3503fea5a7b725153c7fe","added/rankn_where_layout.hepta":"2924ac517c08ed42dbd75bbf13278a50b909b420992dd2c6c9cd50f6f89990be","added/rankn_where_fill.hepta":"90cbf1c53f07a0a86a79fe754782903b97240b23e7fe22669b13c93c122910f5","added/rankn_where_tensor.hepta":"cfadcb136c9bbcd02c466e69663879f039463d4dced540c8677ff9b6a3e65971","added/rankn_where_command.hepta":"e85083ba13f2c58972d6746c084accfd23036c956e2d1ea8f962a5f3b432e808","added/rankn_where_emit_response.hepta":"d1eb73324cfbefe4dec860de4e59e1c17e0d7a68d2bd1a752d3bc505078a405f","added/rankn_where_previous_command.hepta":"a66c8d61b0591d406396ff09f5372a501beb021efd8b8878cf0f5cbd05113c3c"},"semantic_reference_frozen":true,"reference_binding_sha256":"06d762003da44ecb75c73298eb696523f80ad926d4f16e2f96659afc78765886"}''')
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
 need(type(parent)is bytes and len(parent)==CONFIG["parent_source_bytes"]and sha(parent)==CONFIG["parent_source_sha256"],"whole frozen1475 parent")
 need(set(atoms)==set(CONFIG["atoms"]),"complete own HIA atom denominator")
 for name,pin in CONFIG["atoms"].items():
  need(type(atoms[name])is bytes and sha(atoms[name])==pin,"complete HIA atom "+name)
 before=atoms["before/command.hepta"];after=atoms["after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"unique whole parent dispatcher")
 tail=b"".join(atoms["added/"+name+".hepta"]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"whole candidate identity")
 restored=candidate[:-len(tail)].replace(after,before,1)
 need(candidate.endswith(tail)and candidate[:-len(tail)].count(after)==1 and restored==parent,"complete whole1475 inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==1475 and len(new)==1486 and len(CONFIG["added"])==11 and len(set(CONFIG["added"]))==11,"exact function counts")
 need(list(new)==list(old)+CONFIG["added"]and set(new)-set(old)==set(CONFIG["added"]),"complete function order and disjoint additions")
 need([name for name in old if old[name]!=new[name]]==["command"],"all1474 non-dispatch parent bodies unchanged")
 need(new["entry"]==old["entry"],"whole public transaction entry unchanged")
 need(new["rankn_where_previous_command"]==before.replace(b"fn command(",b"fn rankn_where_previous_command(",1),"complete old command alias")
 targets={name.decode()for body in [after]+[new[n]for n in CONFIG["added"]]for name in re.findall(rb'"function"\s*:\s*"([^"]+)"',body)}
 need(targets<=set(new),"every new call resolves to a complete candidate body")
 return candidate,dict(schema="heptatorch.where162.whole-source-static-proof.v1",qualification="SOURCE_TEXT_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1486,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1475,unchanged_parent_functions=1474,changed_parent_functions=["command"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_previous_dispatcher_alias=True,official_SOURCE_executed=False,compiler_executed=False,HIA_interpreted=False,reference_executed=False,native_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)


def _construct(inputs):
 need(type(inputs)is dict and PARENT in inputs,"complete captured parent and own atoms")
 return compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})[0]

def _recover(candidate,inputs):
 # Public entrypoints retain _collect; these controls use complete captured inputs.
 constructed=_construct(inputs)
 need(type(candidate)is bytes and candidate==constructed,"complete supplied candidate before whole parent recovery")
 parent=inputs[PARENT]
 tail=b"".join(inputs[HERE/"added"/(name+".hepta")]for name in CONFIG["added"])
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(candidate.endswith(tail)and candidate[:-len(tail)].count(after)==1,"exact whole appended functions and dispatcher")
 restored=candidate[:-len(tail)].replace(after,before,1)
 need(restored==parent and len(restored)==CONFIG["parent_source_bytes"]and sha(restored)==CONFIG["parent_source_sha256"],"full original1475 bytes")
 return restored

def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  need(path not in captured or captured[path]==raw,"one stable whole input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.tensor-where162.source-contract.v1","own exact contract")
 need(contract["source_sha256"]==CONFIG["source_sha256"]and contract["source_bytes"]==CONFIG["source_bytes"]and contract["functions"]==1486,"whole own source identity")
 need(contract["parent_source_sha256"]==CONFIG["parent_source_sha256"]and contract["parent_project_sha256"]==CONFIG["parent_project_sha256"]and contract["parent_contract_sha256"]==CONFIG["parent_contract_sha256"],"whole parent pins")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"exact one dispatcher plus11 additions")
 need(CONFIG["semantic_reference_frozen"]is True and contract["semantic_reference_frozen"]is True,"inactive draft: independent where162 reference has not frozen layout/opaque Bool/Version semantics")
 reference_raw=capture(HERE/"reference_binding.py",CONFIG["reference_binding_sha256"])
 reference=module(reference_raw,HERE/"reference_binding.py","where162_complete_fixed48_reference_binding")
 observed=reference.verify(capture)
 need(observed==contract["bounded_fixed48_characterization"],"complete retained actual48 records and explicit finite qualification boundary")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(contract[key]is False,"SOURCE-only flag "+key)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"all own input modes")
 for name,pin in contract["local_inputs"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"strict relative input")
  capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact source mode")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"entire own source census")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole self module")
 for name,pin in CONFIG["atoms"].items():need(sha(captured[HERE/name])==pin,"whole fixed HIA atom")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==CONFIG["parent_source_bytes"]and parent_contract["functions"]==1475,"whole actual1475 contract")
 previous_raw=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 need(previous_raw==captured[HERE/"origins/masked-scatter1475-project.py"],"complete parent project retained")
 previous=module(previous_raw,PARENT_DIRECTORY/"project.py","where162_complete_frozen1475_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete inherited source dependency")
 source=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(source)==CONFIG["parent_source_bytes"],"whole1475 aggregate extent")
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all inputs stable after ancestor admission")
 return captured,previous,capture

def verify_inputs(bind=None):return _collect(bind)[0]

def recover_parent(candidate,bind=None):
 inputs,previous,capture=_collect(bind)
 parent=inputs[PARENT];atoms={name:inputs[HERE/name]for name in CONFIG["atoms"]}
 constructed,proof=compose_static(parent,atoms)
 need(type(candidate)is bytes and candidate==constructed,"whole supplied candidate")
 return parent

def verify_source(candidate,bind=None):
 inputs,previous,capture=_collect(bind);parent=inputs[PARENT]
 constructed,proof=compose_static(parent,{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 need(type(candidate)is bytes and candidate==constructed,"complete supplied source")
 inherited=previous.verify_source(parent,bind=capture)
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1475,"complete parent verifier")
 for key in("complete_parent_inverse","complete_public_entry_unchanged","complete_previous_dispatcher_alias","complete_response_emitter_inverse","complete_failed_source_v2_inverse","all1475_complete_bodies_unchanged_by_separator_revision","complete_inactive161_inverse"):
  need(inherited[key]is True,"whole inherited1475 predicate "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(inherited[key]is False,"no transferred parent qualification "+key)
 need(inherited["parent_functions"]==1467 and inherited["unchanged_parent_functions"]==1466 and inherited["parent_proof"]["functions"]==1467,"complete original parent denominator")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"all inputs stable after full unchanged verifier")
 proof["parent_proof"]=inherited
 proof["bounded_fixed48_characterization"]=json.loads(inputs[HERE/"source-contract.json"])["bounded_fixed48_characterization"]
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof

def compose():
 inputs,previous,capture=_collect()
 candidate,unused=compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 return candidate,verify_source(candidate)
