function(original,config) {
 const edits=[];let after=original;
 function replaceOnce(before,revised,label){if(before===revised||after.split(before).length!==2)throw new Error("project exact "+label);after=after.replace(before,revised);edits.push({label,before,after:revised,count:1});}
 function fn(name,revised){const re=new RegExp("^def "+name+"\\([^\\n]*\\n[\\s\\S]*?(?=^def |$(?![\\s\\S]))","m");const m=after.match(re);if(!m)throw new Error("missing function "+name);replaceOnce(m[0],revised,name);}
 replaceOnce('"""Masked_select160 complete source; unchanged1457 verifier and all ancestor inverses."""','"""Functional masked_scatter161 source over the unchanged full masked_select1467 verifier."""',"module-doc");
 const cm=after.match(/^CONFIG=json\.loads\(r'''[\s\S]*?'''\)\n/m);if(!cm)throw new Error("configuration");replaceOnce(cm[0],"CONFIG=json.loads(r'''"+JSON.stringify(config)+"''')\n","complete-configuration");
 fn("_collect",String.raw`def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"explicit complete caller binding")
  need(path not in captured or captured[path]==raw,"one complete stable source input");captured[path]=raw;return raw
 contract=json.loads(capture(HERE/"source-contract.json"))
 need(contract["schema"]=="heptatorch.tensor-masked-scatter161.source-contract.v1","exact own source contract")
 need(contract["source_sha256"]==CONFIG["source_sha256"]and contract["source_bytes"]==CONFIG["source_bytes"]and contract["functions"]==1475,"entire own candidate identity")
 need(contract["parent_source_sha256"]==CONFIG["parent_source_sha256"]and contract["parent_project_sha256"]==CONFIG["parent_project_sha256"]and contract["parent_contract_sha256"]==CONFIG["parent_contract_sha256"],"entire frozen1467 parent")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"one whole command change and eight disjoint additions")
 need(CONFIG["semantic_reference_frozen"]is True and contract["semantic_reference_frozen"]is True,"independent161 reference must freeze provisional Bool and Version semantics")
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
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==CONFIG["parent_source_bytes"]and parent_contract["functions"]==1467,"actual whole1467 source contract")
 previous_raw=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 need(previous_raw==captured[HERE/"origins/masked160-project.py"],"full unchanged parent project retained locally")
 previous=module(previous_raw,PARENT_DIRECTORY/"project.py","masked161_frozen_whole1467_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"complete parent source dependency bytes")
 source=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(source)==CONFIG["parent_source_bytes"],"complete1467 aggregate extent")
 need(type(CONFIG["reference_characterization_inputs"])is list and len(CONFIG["reference_characterization_inputs"])>=3,"entire actual independent reference/report/census bindings")
 for item in CONFIG["reference_characterization_inputs"]:
  raw=capture(Path(item["path"]),item["sha256"]);need(len(raw)==item["bytes"],"complete physically bound actual161 reference characterization")
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all source inputs stable after full ancestor admission")
 return captured,previous,{},capture
`);
 fn("_construct",String.raw`def _construct(inputs):
 parent=inputs[PARENT];before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"whole frozen1467 dispatcher")
 tail=b"".join(b"\n"+inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"entire integrated candidate")
 return candidate
`);
 fn("_recover_components",String.raw`def _recover_components(parent,inputs):
 previous=module(inputs[PARENT_DIRECTORY/"project.py"],PARENT_DIRECTORY/"project.py","masked161_whole1467_recovery")
 return {"1457":previous.recover_parent(parent),"1445":previous.recover_component(parent,"1445"),"158":previous.recover_component(parent,"158"),"159":previous.recover_component(parent,"159")}
`);
 fn("_recover",String.raw`def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"exact entire supplied candidate")
 suffix=b"".join(b"\n"+inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(suffix and candidate.endswith(suffix),"complete ordered eight-function suffix")
 prefix=candidate[:-len(suffix)];need(prefix.count(after)==1,"one whole new dispatcher")
 parent=prefix.replace(after,before,1);need(parent==inputs[PARENT]and sha(parent)==CONFIG["parent_source_sha256"]and len(parent)==CONFIG["parent_source_bytes"],"complete byte-for-byte1467 inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==1467 and len(new)==1475 and len(CONFIG["added"])==len(set(CONFIG["added"]))==8 and set(new)-set(old)==set(CONFIG["added"]),"complete exact old/new function sets")
 need([name for name in old if old[name]!=new[name]]==["command"],"all1466 non-dispatch parent bodies unchanged")
 need(new["entry"]==old["entry"]==inputs[HERE/"unchanged/entry.hepta"]and sha(new["entry"])==CONFIG["entry_sha256"],"entire public entry unchanged")
 need(new["rankn_masked_scatter_previous_command"]==before.replace(b"fn command(",b"fn rankn_masked_scatter_previous_command(",1),"full original command alias with one name change")
 emitter=old["rankn_masked_select_emit_response"]
 need(emitter.count(b"fn rankn_masked_select_emit_response(")==1 and emitter.count(b'{"value":160}')==1,"complete original emitter exact edit occurrences")
 expected_emitter=emitter.replace(b"fn rankn_masked_select_emit_response(",b"fn rankn_masked_scatter_emit_response(",1).replace(b'{"value":160}',b'{"value":161}',1)
 need(new["rankn_masked_scatter_emit_response"]==expected_emitter,"full emitter name/opcode inverse")
 proof=json.loads(inputs[HERE/"whole-source-inverse.json"])
 need(proof["parent"]["sha256"]==sha(parent)and proof["candidate"]["sha256"]==sha(candidate)and proof["added"]==CONFIG["added"]and proof["changed"]==["command"],"complete frozen construction proof endpoints")
 need(proof["before"]["sha256"]==sha(before)and proof["after"]["sha256"]==sha(after)and proof["suffix"]["sha256"]==sha(suffix),"whole before/after/suffix proof")
 need(proof["old_command_complete_text"].encode()==before and proof["new_command_complete_text"].encode()==after,"complete dispatcher proof bytes")
 need(set(proof["complete_added_bodies"])==set(CONFIG["added"])and all(proof["complete_added_bodies"][name].encode()==new[name]for name in CONFIG["added"]),"all eight complete added-body proof bytes")
 targets=set()
 for name in CONFIG["added"]+["command"]:targets.update(x.decode()for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name]))
 need(targets<=set(new),"all new HIA calls resolve to complete candidate bodies")
 return parent
`);
 fn("recover_component",String.raw`def recover_component(candidate,label,bind=None):
 need(label in("1457","1445","158","159"),"one exact ancestor source label")
 inputs,previous,unused,capture=_collect(bind);parent=_recover(candidate,inputs)
 return previous.recover_parent(parent,capture)if label=="1457"else previous.recover_component(parent,label,capture)
`);
 fn("verify_source",String.raw`def verify_source(candidate,bind=None):
 inputs,previous,unused,capture=_collect(bind);parent=_recover(candidate,inputs)
 inherited=previous.verify_source(parent,bind=capture)
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1467,"entire actual1467 verifier binding")
 for key in("complete_parent_inverse","complete_public_entry_unchanged","complete_previous_dispatcher_alias","complete_response_emitter_inverse"):
  need(inherited[key]is True,"complete inherited1467 proof: "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(inherited[key]is False,"no parent qualification transfer: "+key)
 need(inherited["parent_functions"]==1457 and inherited["unchanged_parent_functions"]==1456 and inherited["parent_proof"]["functions"]==1457,"complete parent source proof retained")
 ancestor=inherited["parent_proof"]
 for key in("complete_parent_inverse","complete_component158_inverse","complete_component159_inverse","all12_component_bodies_unchanged","complete_public_entry_unchanged","both_previous_command_aliases_complete"):
  need(ancestor[key]is True,"all complete unchanged1457 ancestor predicates")
 need(ancestor["parent_functions"]==1445 and ancestor["unchanged_parent_functions"]==1444 and set(ancestor["component_proofs"])=={"158","159"},"complete common parent and component denominators")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"complete input map stable after full unchanged parent verifier")
 return dict(schema="heptatorch.masked-scatter161.whole-source-proof.v1",status="SOURCE_IDENTITIES_AND_COMPLETE_ANCESTOR_INVERSES_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1475,parent_source_sha256=sha(parent),parent_functions=1467,unchanged_parent_functions=1466,changed_parent_functions=["command"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_previous_dispatcher_alias=True,complete_response_emitter_inverse=True,parent_proof=inherited,native_qualification_transferred=False,native_executed=False,compiler_executed=False,reference_executed=False,HIA_interpreted=False,full_upstream_contract_qualified=False,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
`);
 let back=after;for(const e of [...edits].reverse()){if(back.split(e.after).length!==2)throw new Error("inversecount "+e.label);back=back.replace(e.after,e.before);}if(back!==original)throw new Error("whole project inverse");
 return {text:after,edits};
}
