#!/usr/bin/env python3
"""Whole integrated158/159 source and complete1445/158/159 inverses. SOURCE identity only."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/source-v1/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_copy1445_v1","parent_source_sha256":"a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08","parent_source_bytes":4707552,"parent_functions":1445,"parent_project_sha256":"558291721faf16e7a3624dd7f79f44bd96c4aa53406cd263cf456fde1d6d4707","parent_contract_sha256":"94a714904b340c4013b9b1e7246b6d30fe50632a9eb665db07f3de8b5afe8853","source_sha256":"b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5","source_bytes":4751736,"functions":1457,"changed":["command"],"added":["rankn_i64_count_nonzero_command","rankn_i64_count_nonzero_emit_response","rankn_i64_count_nonzero_output_index","rankn_i64_count_nonzero_tensor","rankn_i64_count_nonzero_fill","rankn_i64_count_nonzero_previous_command","rankn_i64_nonzero_previous_command","rankn_i64_nonzero_emit_response","rankn_i64_nonzero_count","rankn_i64_nonzero_fill","rankn_i64_nonzero_tensor","rankn_i64_nonzero_command"],"atoms":{"before/command.hepta":"edf6a2c77217382e41437ec7e6eac06ee9837d1f3a4dd7af4ad3e74cb0f2eba5","after/command.hepta":"cd0553d381928bb4d5dc12c29955b59355973ef97c282e53254b77b8e0f20766","origins/158-command.hepta":"86799170adf05d1b4ca8249aaec2d3cd90afd7c4b9311922216bcf879965cf8a","origins/159-command.hepta":"ea2aae218b60fc3e87d893b4b5c192324197fc344b6c5a5f5bc13d0450260629","unchanged/entry.hepta":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b","added/rankn_i64_count_nonzero_command.hepta":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","added/rankn_i64_count_nonzero_emit_response.hepta":"d2b6d9903c2bef0036ec3ad46575e31e43760b74391b640b4e81dc980384fdc7","added/rankn_i64_count_nonzero_output_index.hepta":"26b086d669435d8a5a5901209d25ed18c07a2814f486a49228ae4a49be36d15d","added/rankn_i64_count_nonzero_tensor.hepta":"1f47fce1289363d2aa7c289df4437997f46626a63d645e168e37c90f8ab5f74f","added/rankn_i64_count_nonzero_fill.hepta":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","added/rankn_i64_count_nonzero_previous_command.hepta":"cc565912d0eb2120d66c9a8021e243ee41978db644d1ff8f7f6e8a7ae408ecf3","added/rankn_i64_nonzero_previous_command.hepta":"1b7887783dcf9e03e85b284548cc0d9c108928264437a19ef109294d03e19742","added/rankn_i64_nonzero_emit_response.hepta":"f5a8891231e52e1e1fd18467fcfeb74455f5a7a79d4cb17c2a94691fc53a9202","added/rankn_i64_nonzero_count.hepta":"7aaf1b5d62edd931f8163a992e1b56e35e1c3ddf9199e252b6c473d4989cc41a","added/rankn_i64_nonzero_fill.hepta":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","added/rankn_i64_nonzero_tensor.hepta":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","added/rankn_i64_nonzero_command.hepta":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98"},"seed_literal159_function":"exha_amd_seed_group_2","seed_literal159_sha256":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6","entry_sha256":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b","components":{"158":{"directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_v2","source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero-draft-v1/source-v2/aggregate.hepta","source_bytes":4735518,"source_sha256":"fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621","functions":1451,"contract_sha256":"f93c59b248d85169c1276f22492fcf70c9574bbf18f628be9a858a815d77d874","project_sha256":"e84d4eeccdb888b292da11a4fc2752a5936dd7d11e8735bf2c9b4b613f1111bd","added":["rankn_i64_count_nonzero_command","rankn_i64_count_nonzero_emit_response","rankn_i64_count_nonzero_output_index","rankn_i64_count_nonzero_tensor","rankn_i64_count_nonzero_fill","rankn_i64_count_nonzero_previous_command"],"command_path":"origins/158-command.hepta"},"159":{"directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_nonzero_v1","source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-nonzero159-draft-v1/source-v1/aggregate.hepta","source_bytes":4723265,"source_sha256":"8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d","functions":1451,"contract_sha256":"f2351adf1dbbc5ecbfa54555fa4b70ff7ab51eec006ff619b021fee146a7cd09","project_sha256":"e112ee6112077c233fdae31cfa80fab88adbe50c5cec0e2a6e456f2f44537614","added":["rankn_i64_nonzero_previous_command","rankn_i64_nonzero_emit_response","rankn_i64_nonzero_count","rankn_i64_nonzero_fill","rankn_i64_nonzero_tensor","rankn_i64_nonzero_command"],"command_path":"origins/159-command.hepta"}}}''')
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
def literal159(raw):
 return[name for name,body in functions(raw).items()if re.search(rb"(?<![A-Za-z0-9_])(?:159|0[xX]0*9[fF])(?![A-Za-z0-9_])",body)]
def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"explicit whole caller binding")
  need(path not in captured or captured[path]==raw,"one stable complete input");captured[path]=raw;return raw
 contract_raw=capture(HERE/"source-contract.json");contract=json.loads(contract_raw)
 need(contract["schema"]=="heptatorch.rankn-i64-zero-operations1457.source-contract.v1","exact combined source contract schema")
 need(contract["source_sha256"]==CONFIG["source_sha256"]and contract["source_bytes"]==CONFIG["source_bytes"]and contract["functions"]==1457,"complete combined candidate contract")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"exact changed and added functions")
 need(contract["parent_source_sha256"]==CONFIG["parent_source_sha256"]and contract["parent_contract_sha256"]==CONFIG["parent_contract_sha256"]
   and contract["parent_project_sha256"]==CONFIG["parent_project_sha256"],"fixed complete common parent")
 need(contract["component_source_sha256"]=={k:v["source_sha256"]for k,v in CONFIG["components"].items()}
   and contract["component_contract_sha256"]=={k:v["contract_sha256"]for k,v in CONFIG["components"].items()},"both exact independent components")
 need(contract["native_qualification_transferred"]is False and contract["native_executed"]is False
   and contract["compiler_executed"]is False,"source-only contract")
 for name,pin in contract["local_inputs"].items():
  path=Path(name);need(not path.is_absolute()and ".."not in path.parts and path.as_posix()==name,"bounded exact source input")
  capture(HERE/name,pin)
  need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact local source mode")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"whole current project module")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"complete new local source census")
 for name,pin in CONFIG["atoms"].items():need(sha(captured[HERE/name])==pin,"entire fixed HIA body")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["functions"]==1445,"whole actual1445 contract")
 for name,pin in parent_contract["local_inputs"].items():capture(PARENT_DIRECTORY/name,pin)
 parent_source=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(parent_source)==CONFIG["parent_source_bytes"],"whole common parent extent")
 previous=module(capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"]),PARENT_DIRECTORY/"project.py","zero1457_actual_previous1445")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete inherited physical source")
 components={}
 for label,row in CONFIG["components"].items():
  directory=Path(row["directory"]);component_contract=json.loads(capture(directory/"source-contract.json",row["contract_sha256"]))
  need(component_contract["source_sha256"]==row["source_sha256"]and component_contract["source_bytes"]==row["source_bytes"]
    and component_contract["functions"]==1451 and component_contract["parent_source_sha256"]==CONFIG["parent_source_sha256"],"entire independent component contract")
  need(component_contract["changed_parent_functions"]==["command"]and component_contract["added_functions"]==row["added"],"component exact complete HIA difference")
  for name,pin in component_contract["local_inputs"].items():
   capture(directory/name,pin)
   need(stat.S_IMODE((directory/name).lstat().st_mode)==component_contract["local_modes"][name],"component physical source mode")
  whole=capture(Path(row["source_path"]),row["source_sha256"]);need(len(whole)==row["source_bytes"],"entire independent component source")
  component=module(capture(directory/"project.py",row["project_sha256"]),directory/"project.py","zero1457_complete_component_"+label)
  component_inputs=component.verify_inputs(capture)
  for path,raw in component_inputs.items():need(capture(path,sha(raw))==raw,"all original component prerequisites")
  components[label]=component
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all complete captured inputs unchanged")
 return captured,previous,components,capture
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 parent=inputs[PARENT];before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"whole common dispatcher")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"entire integrated candidate")
 return candidate
def _recover_components(parent,inputs):
 before=inputs[HERE/"before/command.hepta"];restored={}
 for label,row in CONFIG["components"].items():
  command=inputs[HERE/row["command_path"]]
  tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in row["added"])
  candidate=parent.replace(before,command,1)+tail
  actual=inputs[Path(row["source_path"])]
  need(candidate==actual and len(candidate)==row["source_bytes"]and sha(candidate)==row["source_sha256"],"whole actual independent component recovered "+label)
  old=functions(parent);new=functions(candidate)
  need(len(new)==1451 and set(new)-set(old)==set(row["added"])
    and [name for name in old if old[name]!=new[name]]==["command"],"all original component bodies and exact function census")
  restored[label]=candidate
 return restored
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"exact whole supplied integrated candidate")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(tail and candidate.endswith(tail),"entire twelve-function suffix")
 prefix=candidate[:-len(tail)];need(prefix.count(after)==1,"one whole integrated dispatcher")
 parent=prefix.replace(after,before,1);need(parent==inputs[PARENT],"whole original1445 byte inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==1445 and len(new)==1457 and set(new)-set(old)==set(CONFIG["added"])
   and len(CONFIG["added"])==len(set(CONFIG["added"]))==12,"exact twelve disjoint additions")
 need([name for name in old if old[name]!=new[name]]==["command"],"all1444 non-dispatch functions unchanged")
 need(new["entry"]==old["entry"]==inputs[HERE/"unchanged/entry.hepta"]
   and sha(new["entry"])==CONFIG["entry_sha256"],"complete public entry unchanged")
 for label,prefix_name in(("158","rankn_i64_count_nonzero"),("159","rankn_i64_nonzero")):
  need(new[prefix_name+"_previous_command"]==before.replace(b"fn command(",("fn "+prefix_name+"_previous_command(").encode(),1),
    "complete original dispatcher retained in each component alias")
 restored=_recover_components(parent,inputs)
 derivation=json.loads(inputs[HERE/"whole-source-derivation.json"])
 need(derivation["sha256"]==sha(candidate)and derivation["bytes"]==len(candidate)and derivation["functions"]==1457
   and derivation["parent"]["sha256"]==sha(parent),"complete static whole-byte derivation endpoints")
 need(derivation["added_158"]==CONFIG["components"]["158"]["added"]
   and derivation["added_159"]==CONFIG["components"]["159"]["added"],"both original append orders")
 for name,pin in derivation["complete_body_pins"].items():
  raw=inputs[HERE/name];need(len(raw)==pin["bytes"]and sha(raw)==pin["sha256"],"each entire body in original static derivation")
 edit=derivation["only_dispatcher_edit_from159"];origin=inputs[HERE/"origins/159-command.hepta"]
 need(edit["count"]==1 and origin.count(edit["before"].encode())==1
   and origin.replace(edit["before"].encode(),edit["after"].encode(),1)==after,"one complete dispatcher integration edit")
 need(after.count(edit["after"].encode())==1
   and after.replace(edit["after"].encode(),edit["before"].encode(),1)==origin,"whole159 dispatcher independently restored")
 targets=set()
 for name in CONFIG["added"]+["command"]:
  targets.update(x.decode()for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name]))
 need(targets<=set(new),"complete added/dispatcher HIA call closure")
 for label,row in CONFIG["components"].items():
  body_map=functions(restored[label])
  need(all(new[n]==body_map[n]for n in row["added"]),"every component added body unchanged")
 return parent
def recover_parent(candidate,bind=None):
 inputs,previous,components,capture=_collect(bind);return _recover(candidate,inputs)
def recover_previous(candidate,bind=None):return recover_parent(candidate,bind)
def recover_component(candidate,label,bind=None):
 need(label in CONFIG["components"],"one exact component name")
 inputs,previous,components,capture=_collect(bind);parent=_recover(candidate,inputs)
 return _recover_components(parent,inputs)[label]
def verify_source(candidate,bind=None):
 inputs,previous,components,capture=_collect(bind);parent=_recover(candidate,inputs)
 parent_proof=previous.verify_source(parent,bind=capture)
 need(parent_proof["source_sha256"]==CONFIG["parent_source_sha256"]and parent_proof["source_bytes"]==CONFIG["parent_source_bytes"]
   and parent_proof["functions"]==1445 and parent_proof["complete_parent_inverse"]is True
   and parent_proof["complete_original1433_projection"]is True and parent_proof["complete_original1411_projection"]is True
   and parent_proof["native_qualification_transferred"]is False,"all original common1445 predicates executed")
 recovered=_recover_components(parent,inputs);proofs={}
 for label,component in components.items():
  proof=component.verify_source(recovered[label],bind=capture);row=CONFIG["components"][label]
  need(proof["source_sha256"]==row["source_sha256"]and proof["source_bytes"]==row["source_bytes"]
    and proof["functions"]==1451 and proof["complete_parent_inverse"]is True
    and proof["native_qualification_transferred"]is False and proof["native_executed"]is False
    and proof["compiler_executed"]is False,"complete original component source verifier "+label)
  need(component.recover_parent(recovered[label],bind=capture)==parent,"each original component whole common-parent inverse")
  proofs[label]=proof
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"whole input map remains stable after all original verifiers")
 return dict(schema="heptatorch.zero-operations1457.whole-source-proof.v1",status="SOURCE_IDENTITY_THREE_WHOLE_INVERSES_ONLY",
   source_sha256=sha(candidate),source_bytes=len(candidate),functions=1457,parent_source_sha256=sha(parent),
   parent_functions=1445,unchanged_parent_functions=1444,changed_parent_functions=["command"],added_functions=CONFIG["added"],
   complete_parent_inverse=True,complete_component158_inverse=True,complete_component159_inverse=True,
   all12_component_bodies_unchanged=True,complete_public_entry_unchanged=True,both_previous_command_aliases_complete=True,
   parent_proof=parent_proof,component_proofs=proofs,native_qualification_transferred=False,native_executed=False,
   compiler_executed=False,reference_executed=False,HIA_interpreted=False,combined_runtime_qualified=False,
   inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
def compose():
 inputs,previous,components,capture=_collect();candidate=_construct(inputs);return candidate,verify_source(candidate)
