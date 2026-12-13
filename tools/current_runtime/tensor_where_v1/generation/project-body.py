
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
 proof["inputs"]={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()}
 return proof

def compose():
 inputs,previous,capture=_collect()
 candidate,unused=compose_static(inputs[PARENT],{name:inputs[HERE/name]for name in CONFIG["atoms"]})
 return candidate,verify_source(candidate)
