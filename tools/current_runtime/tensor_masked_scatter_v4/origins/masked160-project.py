#!/usr/bin/env python3
"""Masked_select160 complete source; unchanged1457 verifier and all ancestor inverses."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero-operations1457-draft-v1/source-v1/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_zero_operations1457_v1","parent_source_sha256":"b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5","parent_source_bytes":4751736,"parent_functions":1457,"parent_project_sha256":"27a28cf2207734877a3f118349d21c7dbd13113b27aee3168a98f22bd6ec1de4","parent_contract_sha256":"9c1198b77467f24695904fd4d6d301838148d5e9f3730501c2d9fb58eaf458e7","source_sha256":"3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b","source_bytes":4786676,"functions":1467,"changed":["command"],"added":["rankn_masked_select_admit","rankn_masked_select_cache","rankn_masked_select_count","rankn_masked_select_output","rankn_masked_select_output_valid","rankn_masked_select_fill","rankn_masked_select_tensor","rankn_masked_select_command","rankn_masked_select_previous_command","rankn_masked_select_emit_response"],"atoms":{"before/command.hepta":"cd0553d381928bb4d5dc12c29955b59355973ef97c282e53254b77b8e0f20766","after/command.hepta":"067416d601609b096472b61dc2bdd293a8801a38d8138d7665f99de6f1df2bf9","added/rankn_masked_select_admit.hepta":"9b819f4c3d79be797a60e2425acf8be61df1ff4e99d594f084892a7185e6992d","added/rankn_masked_select_cache.hepta":"d0f38d3918223b0e1c5db66cb549e3e637806a03af649f419b87a79613ed8725","added/rankn_masked_select_count.hepta":"79c3e8adecd22e2a59ef21de633e47cb44ffb97f6b7ddcd5a52c30353fc4c2cc","added/rankn_masked_select_output.hepta":"fbe45699fd6a44df729a3d7ab72ae1e42faee985820ab47861cdf9e7edd77769","added/rankn_masked_select_output_valid.hepta":"14fde3316fdb6b90e1812655b2109b31eaedaaa03575bd6a30a805cb66818906","added/rankn_masked_select_fill.hepta":"4e982f23c7c152c168a12a04819220ede773bf62e5154ebf932db3b50f5dac60","added/rankn_masked_select_tensor.hepta":"4d581ee30687027f931ea82f8b04550a523bdd19f8016fd133a7a21a1984756a","added/rankn_masked_select_command.hepta":"8859f93f62ee3d17a41fd07333b1b862676ff9fa2881a05862f9e67d2afd4cfd","added/rankn_masked_select_previous_command.hepta":"904046b1d9bd22a14b8944bed2ea7575c3e6aa28cdd9dbb0736b17916437980c","added/rankn_masked_select_emit_response.hepta":"c7d68d6d52e21a2a11cc3d345fcaf26ef7e347327c3b3dc3c0ac2e88224fae31","unchanged/entry.hepta":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b"},"entry_sha256":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b","reference_characterization_inputs":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select160-fixed-reference-v1/report.json","bytes":8428,"sha256":"836c0c31f8223421eee003276fcecdb3f9f0418e5d64ee089bc9dd55fc78d5bb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select160-fixed20640-reference10342-actual-authority-raw-v1.json","bytes":30614,"sha256":"4e267b60d26322bec7f9713c16ba0cbd1f901774c7a0e421098c241fddf75f91"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select160-reference-census-v1/report.json","bytes":7766,"sha256":"08e203b72a61bc2ff799e990094b6d96f81ae661c82eb25631f17a42e354558c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select160-reference-census103f1-actual-authority-raw-v1.json","bytes":29942,"sha256":"f398b9e65a5c4e9851bada133e94d06a231f870aa51c10320510ece371706fcd"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select160-reference-census-v1/raw-bool-complete-observations.json","bytes":627560,"sha256":"401d809fb5868f42e19b656d2393fe4cf789ca57c9416404363e3ddc7d87bf93"}]}''')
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
  if bind is not None:need(bind(path,pin)==raw,"explicit complete caller binding")
  need(path not in captured or captured[path]==raw,"one complete stable source input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.tensor-masked-select160.source-contract.v1","exact own source contract")
 need(contract["source_sha256"]==CONFIG["source_sha256"]and contract["source_bytes"]==CONFIG["source_bytes"]and contract["functions"]==1467,"entire own candidate identity")
 need(contract["parent_source_sha256"]==CONFIG["parent_source_sha256"]and contract["parent_project_sha256"]==CONFIG["parent_project_sha256"]and contract["parent_contract_sha256"]==CONFIG["parent_contract_sha256"],"entire frozen1457 parent")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"only whole command change and ten disjoint additions")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(contract[key]is False,"source-only contract: "+key)
 need(set(contract["local_inputs"])==set(contract["local_modes"]),"complete input/mode denominator")
 for name,pin in contract["local_inputs"].items():
  path=Path(name);need(not path.is_absolute()and".."not in path.parts and path.as_posix()==name,"strict relative source input")
  capture(HERE/name,pin);need(stat.S_IMODE((HERE/name).lstat().st_mode)==contract["local_modes"][name],"exact actual local source mode")
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"entire current project module")
 need({path.relative_to(HERE).as_posix()for path in HERE.rglob("*")if path.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"complete own source directory census")
 for name,pin in CONFIG["atoms"].items():need(sha(captured[HERE/name])==pin,"entire fixed HIA body")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==CONFIG["parent_source_bytes"]and parent_contract["functions"]==1457,"actual whole1457 source contract")
 previous_raw=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 need(previous_raw==captured[HERE/"origins/zero1457-project.py"],"full unchanged parent project retained locally")
 previous=module(previous_raw,PARENT_DIRECTORY/"project.py","masked160_frozen_whole1457_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete parent source dependency bytes")
 source=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(source)==CONFIG["parent_source_bytes"],"complete1457 aggregate extent")
 for item in CONFIG["reference_characterization_inputs"]:
  raw=capture(Path(item["path"]),item["sha256"]);need(len(raw)==item["bytes"],"complete physically bound actual reference characterization")
 characterization=json.loads(captured[Path(CONFIG["reference_characterization_inputs"][2]["path"])])
 need(characterization["counts"]=={"empty_outputs":7400,"normal_rows":20586,"raw_bool_characterization_rows":54,"raw_bool_draft_rule_matches":36,"raw_bool_draft_rule_mismatches":18,"rejected":5100,"rows":20640,"success":15540},"entire actual census denominator preserved")
 need(characterization["observed_initial_output_versions"]=={"0":15540}and characterization["controls"]=={"positive":2,"refusals":24},"original measured Version and census controls")
 need(characterization["raw_bool_hypothesis_is_not_qualification"]is True and characterization["HIA_interpreted"]is False and characterization["native_executed"]is False,"no semantic qualification transferred")
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all source inputs stable after full ancestor admission")
 return captured,previous,{},capture
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 parent=inputs[PARENT];before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"whole common dispatcher")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"entire integrated candidate")
 return candidate
def _recover_components(parent,inputs):
 previous=module(inputs[PARENT_DIRECTORY/"project.py"],PARENT_DIRECTORY/"project.py","masked160_whole1457_recovery")
 return {"1445":previous.recover_parent(parent),"158":previous.recover_component(parent,"158"),"159":previous.recover_component(parent,"159")}
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"exact entire supplied candidate")
 suffix=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(suffix and candidate.endswith(suffix),"complete ordered ten-function suffix")
 prefix=candidate[:-len(suffix)];need(prefix.count(after)==1,"one whole new dispatcher")
 parent=prefix.replace(after,before,1);need(parent==inputs[PARENT]and sha(parent)==CONFIG["parent_source_sha256"]and len(parent)==CONFIG["parent_source_bytes"],"complete byte-for-byte1457 inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==1457 and len(new)==1467 and len(CONFIG["added"])==len(set(CONFIG["added"]))==10 and set(new)-set(old)==set(CONFIG["added"]),"complete exact old/new function sets")
 need([name for name in old if old[name]!=new[name]]==["command"],"all1456 non-dispatch parent bodies unchanged")
 need(new["entry"]==old["entry"]==inputs[HERE/"unchanged/entry.hepta"]and sha(new["entry"])==CONFIG["entry_sha256"],"entire public entry unchanged")
 need(new["rankn_masked_select_previous_command"]==before.replace(b"fn command(",b"fn rankn_masked_select_previous_command(",1),"full original command alias with one name change")
 emitter=old["rankn_i64_nonzero_emit_response"]
 need(emitter.count(b"fn rankn_i64_nonzero_emit_response(")==1 and emitter.count(b'{"value":159}')==1,"complete original emitter exact edit occurrences")
 expected_emitter=emitter.replace(b"fn rankn_i64_nonzero_emit_response(",b"fn rankn_masked_select_emit_response(",1).replace(b'{"value":159}',b'{"value":160}',1)
 need(new["rankn_masked_select_emit_response"]==expected_emitter,"full emitter name/opcode inverse")
 proof=json.loads(inputs[HERE/"whole-source-inverse.json"])
 need(proof["parent"]["sha256"]==sha(parent)and proof["candidate"]["sha256"]==sha(candidate)and proof["added"]==CONFIG["added"]and proof["changed"]==["command"],"complete frozen construction proof endpoints")
 need(proof["before"]["sha256"]==sha(before)and proof["after"]["sha256"]==sha(after)and proof["suffix"]["sha256"]==sha(suffix),"whole before/after/suffix proof")
 targets=set()
 for name in CONFIG["added"]+["command"]:targets.update(x.decode()for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name]))
 need(targets<=set(new),"all new HIA calls resolve to complete candidate bodies")
 normalization=json.loads(inputs[HERE/"bool-normalization-derivation.json"])
 before_fill=inputs[HERE/"origins/inactive1467-fill.hepta"];after_fill=new["rankn_masked_select_fill"]
 need(normalization["before_complete_text"].encode()==before_fill and normalization["after_complete_text"].encode()==after_fill,"complete original and corrected Bool fill bodies")
 need(normalization["original_body"]["sha256"]==sha(before_fill)and normalization["derived_body"]["sha256"]==sha(after_fill),"whole exact Bool body endpoints")
 restored_fill=after_fill
 for edit in reversed(normalization["edits"]):
  old=edit["before"].encode();revised=edit["after"].encode();need(edit["count"]==1 and restored_fill.count(revised)==1,"exact complete Bool edit inverse");restored_fill=restored_fill.replace(revised,old,1)
 need(restored_fill==before_fill and candidate.count(after_fill)==1,"whole original Bool body restored")
 old_candidate=candidate.replace(after_fill,before_fill,1)
 need(sha(old_candidate)==normalization["original_source"]["sha256"]and len(old_candidate)==normalization["original_source"]["bytes"]and normalization["derived_source"]["sha256"]==sha(candidate),"complete original inactive1467 aggregate inverse")
 old_proof=json.loads(inputs[HERE/"origins/inactive1467-whole-source-inverse.json"])
 old_suffix=b"".join(old_proof["complete_added_bodies"][name].encode()for name in old_proof["added"])
 old_before=old_proof["old_command_complete_text"].encode();old_after=old_proof["new_command_complete_text"].encode()
 need(parent.count(old_before)==1 and parent.replace(old_before,old_after,1)+old_suffix==old_candidate,"entire original inactive1467 independently reconstructed from actual1457 and full old atoms")
 need(old_proof["candidate"]["sha256"]==sha(old_candidate)and old_proof["parent"]["sha256"]==sha(parent),"complete original inactive proof endpoints")
 old_functions=functions(old_candidate);need(len(old_functions)==1467 and [name for name in old_functions if old_functions[name]!=new[name]]==["rankn_masked_select_fill"],"all1466 other inactive candidate bodies unchanged")
 return parent
def recover_parent(candidate,bind=None):
 inputs,previous,components,capture=_collect(bind);return _recover(candidate,inputs)
def recover_previous(candidate,bind=None):return recover_parent(candidate,bind)
def recover_component(candidate,label,bind=None):
 need(label in("1445","158","159"),"one exact ancestor source label")
 inputs,previous,unused,capture=_collect(bind);parent=_recover(candidate,inputs)
 return previous.recover_parent(parent,capture)if label=="1445"else previous.recover_component(parent,label,capture)
def verify_source(candidate,bind=None):
 inputs,previous,unused,capture=_collect(bind);parent=_recover(candidate,inputs)
 inherited=previous.verify_source(parent,bind=capture)
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1457,"entire actual1457 verifier binding")
 for key in("complete_parent_inverse","complete_component158_inverse","complete_component159_inverse","all12_component_bodies_unchanged","complete_public_entry_unchanged","both_previous_command_aliases_complete"):
  need(inherited[key]is True,"complete inherited1457 proof: "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","combined_runtime_qualified"):
  need(inherited[key]is False,"no parent qualification transfer: "+key)
 need(inherited["parent_functions"]==1445 and inherited["unchanged_parent_functions"]==1444 and set(inherited["component_proofs"])=={"158","159"},"complete three-parent source proof retained")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"complete input map stable after full unchanged parent verifier")
 return dict(schema="heptatorch.masked-select160.whole-source-proof.v1",status="SOURCE_IDENTITIES_AND_COMPLETE_ANCESTOR_INVERSES_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1467,parent_source_sha256=sha(parent),parent_functions=1457,unchanged_parent_functions=1456,changed_parent_functions=["command"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_previous_dispatcher_alias=True,complete_response_emitter_inverse=True,parent_proof=inherited,native_qualification_transferred=False,native_executed=False,compiler_executed=False,reference_executed=False,HIA_interpreted=False,full_upstream_contract_qualified=False,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
def compose():
 inputs,previous,components,capture=_collect();candidate=_construct(inputs);return candidate,verify_source(candidate)
