#!/usr/bin/env python3
"""Functional masked_scatter161 source over the unchanged full masked_select1467 verifier."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-masked-select1467-draft-v1/source-v2/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_v2","parent_source_sha256":"3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b","parent_source_bytes":4786676,"parent_functions":1467,"parent_project_sha256":"159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc","parent_contract_sha256":"d6a8ca20df4d71aa2bae8da9c906ddce154d2d0df1ec92ab769fa3675d5c8efe","source_sha256":"a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a","source_bytes":4826361,"functions":1475,"changed":["command"],"added":["rankn_masked_scatter_count","rankn_masked_scatter_output","rankn_masked_scatter_output_valid","rankn_masked_scatter_fill","rankn_masked_scatter_tensor","rankn_masked_scatter_command","rankn_masked_scatter_previous_command","rankn_masked_scatter_emit_response"],"atoms":{"before/command.hepta":"067416d601609b096472b61dc2bdd293a8801a38d8138d7665f99de6f1df2bf9","after/command.hepta":"e53b07834cc398da7f4f6c69f2f53a20f2f472d1bdcb6cb05ac33d7a32f03390","added/rankn_masked_scatter_count.hepta":"5049801b1dc53b7bbda0128221f17bab01328e1a4878d04ebcbcc9cd9dff47e5","added/rankn_masked_scatter_output.hepta":"373b16d502b4adf0c6bc50413d00763ba3d89963de02441ce60b17b3536e77c3","added/rankn_masked_scatter_output_valid.hepta":"e717facad978ccd194167cff4bb160e2b71f45e0ec697e31aae179ba9469c442","added/rankn_masked_scatter_fill.hepta":"f029a29d38a6e25acb8d35db41537155e1c1b09ab079127e879f953d96ebf393","added/rankn_masked_scatter_tensor.hepta":"2287b8c4f8a12412e3a824af528f042ec9468d0ac22dc3435edde28771ebedb8","added/rankn_masked_scatter_command.hepta":"9eeef8632916d79f2ec188afa4b889193bd695cd2847074fb04dd96b08fdef8f","added/rankn_masked_scatter_previous_command.hepta":"e1b6449aeedbcc3fee39ea535deca54fbbb9ed8218a64e8f31b3bc423b4f7f01","added/rankn_masked_scatter_emit_response.hepta":"5ce793af0bf483c7128a1d316f995bdd8b558e90ac2c8292b3f09194f8c56ca4","unchanged/entry.hepta":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b","history/inactive-v1/added/rankn_masked_scatter_fill.hepta":"199795a84e9645fdb99f2f0c0d9ba4e34676947822fcf5e9159a79cfbb7e8275","history/inactive-v1/added/rankn_masked_scatter_tensor.hepta":"a711a40c1444b69cf3f81d185c1f5b10c92402e03170010faf9e607ea9d2820b"},"entry_sha256":"643fea4700382b744091b5fa04b9cef41ae82c562f3bfefa5333b1349646b45b","semantic_reference_frozen":true,"reference_characterization_inputs":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/report.json","bytes":42772,"sha256":"bdeafbfe4201402558ca65bfbdf267560e842b5799fb4d15717eae69703eb70b"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/observations.jsonl","bytes":805974,"sha256":"e9fe5682e33049f8c16a4093a3a6cef64df6d6ec8cfd3d78cae1eb7847390cba"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/oracle-provenance.json","bytes":5847,"sha256":"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/reference-inputs.json","bytes":17212,"sha256":"e2d71dae6908525ef79b413286d0048f11229cafa1ee1f143fe21e05f9cfe0a8"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/source-input-manifest.json","bytes":14771,"sha256":"8308023878c75cfe55e0b1aa89bdca86c5debd0c715452e1190562e6ad742e11"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/process-progress.jsonl","bytes":1049,"sha256":"ccc1d07ebeeef73f06ff0e703e74b11568cdfb5120e836315d7ff425a3b03b75"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/installed-before.maps","bytes":30886,"sha256":"3e0d90a99cff7a298fbf741210853def2311b208dcb3370403f5ff6bfe6d6936"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/installed-after.maps","bytes":30935,"sha256":"d68327a90e56d8679cc8968f13d57ccfc10e240642508bbade8491a8a9234193"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/torch-import.stdout","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/reference-capsule/torch-import.stderr","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-semantic-diagnostic-v1.py","bytes":16705,"sha256":"c1b153f9cd49badd32daa47a276caffaa2d0fac142ebe014091ff3e6c051afd2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-semantic-inputs-v1.json","bytes":89558,"sha256":"eb422ccaab2ec672cf59181181209db7995946fe5e16ef9d245ea22155e4eb27"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-semantic-diagnostic-v1-derivation.json","bytes":46669,"sha256":"164b545d48309804461c1d5498765be7feaf30e357f91550d28ad47ac515fb37"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-fixed48-semantic-diagnostic-intent-v1.json","bytes":3956,"sha256":"28dc71e5eb9bc7f4ebeb1a6c7b3eb8dfb6c4355250d41df547c76fd55c239b4b"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_v4/characterization/fixed48-actual-authority.json","bytes":110021,"sha256":"11abf0a2f56248e578f1b28d9b3326446e766332716dfac5c469925963dabee2"}],"reference_characterization":{"scope":"bounded fixed48 observations only; full qualifier and outer-gap rawBool geometry pending","job_id":"1a26da76b16-10ced-1150a","cases":48,"successes":40,"rejected":8,"inputs_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-semantic-inputs-v1.json","intent_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked-scatter161-fixed48-semantic-diagnostic-intent-v1.json","report_path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/report.json","observations_path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-scatter161-semantic-diagnostic-v1/observations.jsonl","authority_relative_path":"characterization/fixed48-actual-authority.json","rawBool65_indices":[18,19,20,21,22,23,24,25]}}''')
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
def _reference_facts(inputs):
 meta=CONFIG["reference_characterization"]
 fixed=json.loads(inputs[Path(meta["inputs_path"])])
 observed_raw=inputs[Path(meta["observations_path"])]
 rows=[json.loads(line)for line in observed_raw.splitlines()]
 report=json.loads(inputs[Path(meta["report_path"])])
 need(len(rows)==len(fixed["cases"])==meta["cases"]==48,"complete fixed48 observation denominator")
 need([row["spec"]for row in rows]==fixed["cases"]and[row["spec"]["index"]for row in rows]==list(range(48)),"exact complete fixed input specs and observation order")
 need(report["observations"]==dict(bytes=len(observed_raw),sha256=sha(observed_raw))and report["cases"]==48,"whole original observation/report binding")
 success=[row for row in rows if row["status"]=="SUCCESS"];rejected=[row for row in rows if row["status"]=="REJECTED"]
 need(len(success)==meta["successes"]==40 and len(rejected)==meta["rejected"]==8 and all(row["stage"]=="operator"for row in rows),"all exact40 successes/eight operator errors")
 need(all(row["error_type"]=="RuntimeError"for row in rejected)and all(row["inputs_unchanged_by_operation"]is True and row["before"]==row["input_after"]for row in rows),"all actual errors and unchanged inputs")
 fields={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
 need(all(set(row["output"])==fields and row["output"]["version"]==0 and row["output"]["requires_grad"]==0 and row["output"]["is_leaf"]is True and row["output"]["grad_fn"]is None and row["output"]["is_view"]is False and row["output"]["base_is_none"]is True for row in success),"all40 complete17 fields and actual zero initial Version")
 need(all(set(row["output_relationship"])=={"self","mask","source"}and all(item==dict(same_tensor=False,same_storage=False)for item in row["output_relationship"].values())for row in success),"all outputs distinct from all three input Tensor/Storage identities")
 need(all(len(row["input_version_witnesses"])==3 and row["fill_returns_same_alias"]is True and row["output_after_mutation"]["version"]==1 and row["output_alias_after_mutation"]["version"]==1 for row in success),"all120 actual input Version witnesses and output alias bump")
 for index in meta["rawBool65_indices"]:
  row=rows[index];need(row["status"]=="SUCCESS"and row["output"]["dtype"]=="torch.bool"and row["output"]["numel"]==65,"exact rawBool65 domain")
  need(set(bytes.fromhex(row["output"]["physical_hex"]))<={0,1},"all raw65 output bytes normalized")
  need(any(set(bytes.fromhex(row["before"][name]["logical_hex"]))-{0,1}for name in("self","source")),"actual noncanonical input words")
 authority=json.loads(inputs[HERE/meta["authority_relative_path"]]);intent=json.loads(inputs[Path(meta["intent_path"])])
 need(authority["schema"]=="heptatorch.original-H-authority.v1"and authority["request"]==intent["request"]and authority["job_id"]==meta["job_id"],"whole approved actual reference request")
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(launch["job"]["id"]==terminal["job_id"]==authority["job_id"]and launch["reused"]is False and launch["launch"]["ok"]is True,"unique successful reference launch binding")
 need(terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual complete reference terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()}
 for raw_page in authority["output_pages_raw"]:
  page=json.loads(raw_page);need(page["job_id"]==meta["job_id"],"every original reference page job")
  for name in("stdout","stderr"):
   part=page[name];raw=bytes.fromhex(part["bytes_hex"])
   need(raw==part["text"].encode()and part["offset"]==len(streams[name])and part["next_offset"]==part["offset"]+len(raw)and part["size"]==terminal["log_bytes"][name]["stored"],"complete ordered reference page bytes")
   need(part["eof"]is(part["next_offset"]==part["size"]),"exact reference page EOF");streams[name].extend(raw)
 for name in("stdout","stderr"):
  need(len(streams[name])==terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]and terminal["log_synced"][name]is True and terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None,"full durable reference streams")
 need(len(streams["stdout"])==31945 and not streams["stderr"]and json.loads(streams["stdout"].splitlines()[-1])==report,"actual complete reference stdout/report equality")
 custody=report["custody"];need(custody["installed_before_members"]==custody["installed_after_members"]==12567 and len(custody["original_eleven_checks"])==11 and all(value is True for value in custody["original_eleven_checks"].values()),"original11 and12567 custody assertions retained")
 return dict(job_id=meta["job_id"],cases=48,successes=40,rejected=8,initial_output_Version=0,raw_Bool65_cases=8,observations_sha256=sha(observed_raw),authority_sha256=sha(inputs[HERE/meta["authority_relative_path"]]),full_matrix_qualified=False,outer_gap_Bool_unobserved=True)
def _collect(bind=None):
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
 _reference_facts(captured)
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all source inputs stable after full ancestor admission")
 return captured,previous,{},capture
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 parent=inputs[PARENT];before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"whole frozen1467 dispatcher")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"entire integrated candidate")
 return candidate
def _recover_components(parent,inputs):
 previous=module(inputs[PARENT_DIRECTORY/"project.py"],PARENT_DIRECTORY/"project.py","masked161_whole1467_recovery")
 return {"1457":previous.recover_parent(parent),"1445":previous.recover_component(parent,"1445"),"158":previous.recover_component(parent,"158"),"159":previous.recover_component(parent,"159")}
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"exact entire supplied candidate")
 suffix=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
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
 separator=proof["separator_revision"]
 need(separator==json.loads(inputs[HERE/"separator-revision-v3.json"])and separator["removed_bytes"]==8 and separator["removed_exact_byte_hex"]=="0a"and separator["all1475_complete_function_bodies_byte_identical"]is True,"whole explicit eight-LF correction proof")
 failed_suffix=b"".join(b"\n"+inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 failed_source=prefix+failed_suffix
 need(len(failed_source)==4826369 and sha(failed_source)=="8bf0eb17a246b2ea8b0422b793be6d5822f3369e27f94b7afcbf564cf5043ab1","whole actual failed SOURCE v2 restored")
 failed_functions=functions(failed_source)
 need(list(failed_functions)==list(new)and all(failed_functions[name]==new[name]for name in new),"all1475 complete bodies and order unchanged by separator correction")
 restored=bytearray(candidate)
 for item in separator["removed_locations"]:
  at=item["old_LF_offset"];need(type(at)is int and 0<=at<=len(restored),"exact failed-source separator offset");restored[at:at]=b"\n"
 need(bytes(restored)==failed_source and len(separator["removed_locations"])==8,"whole failed source inverse by all eight explicit byte insertions")
 failed_proof=json.loads(inputs[HERE/"history/failed-v2/whole-source-inverse.json"])
 need(failed_proof["candidate"]["sha256"]==sha(failed_source)and failed_proof["candidate"]["bytes"]==len(failed_source)and failed_proof["suffix"]["sha256"]==sha(failed_suffix),"entire old failed construction proof retained")
 revision=proof["semantic_revision"]
 need(revision["changed_only"]==["rankn_masked_scatter_fill","rankn_masked_scatter_tensor"]and revision["all_other_1473_bodies_identical"]is True,"exact two-function semantic revision")
 historical=failed_source
 for name in reversed(revision["changed_only"]):
  old_body=inputs[HERE/revision["complete_before_body_paths"][name]]
  need(historical.count(new[name])==1 and old_body!=new[name],"whole semantic revision body inverse")
  historical=historical.replace(new[name],old_body,1)
 need(len(historical)==4825816 and sha(historical)=="caedcca614e7a8c9bb6cd2c84f0017dbb0524a9406405a866338b7349be7f8b1","entire original inactive1475 source restored")
 historical_functions=functions(historical)
 need(set(historical_functions)==set(new)and[name for name in new if new[name]!=historical_functions[name]]==revision["changed_only"],"all1473 other complete bodies byte-identical")
 targets=set()
 for name in CONFIG["added"]+["command"]:targets.update(x.decode()for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',new[name]))
 need(targets<=set(new),"all new HIA calls resolve to complete candidate bodies")
 return parent
def recover_parent(candidate,bind=None):
 inputs,previous,components,capture=_collect(bind);return _recover(candidate,inputs)
def recover_previous(candidate,bind=None):return recover_parent(candidate,bind)
def recover_component(candidate,label,bind=None):
 need(label in("1457","1445","158","159"),"one exact ancestor source label")
 inputs,previous,unused,capture=_collect(bind);parent=_recover(candidate,inputs)
 return previous.recover_parent(parent,capture)if label=="1457"else previous.recover_component(parent,label,capture)
def verify_source(candidate,bind=None):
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
 return dict(schema="heptatorch.masked-scatter161.whole-source-proof.v1",status="SOURCE_IDENTITIES_AND_COMPLETE_ANCESTOR_INVERSES_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1475,parent_source_sha256=sha(parent),parent_functions=1467,unchanged_parent_functions=1466,changed_parent_functions=["command"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_public_entry_unchanged=True,complete_previous_dispatcher_alias=True,complete_response_emitter_inverse=True,complete_failed_source_v2_inverse=True,separator_removed_bytes=8,all1475_complete_bodies_unchanged_by_separator_revision=True,complete_inactive161_inverse=True,semantic_revision_changed_functions=["rankn_masked_scatter_fill","rankn_masked_scatter_tensor"],bounded_fixed48_characterization=_reference_facts(inputs),parent_proof=inherited,native_qualification_transferred=False,native_executed=False,compiler_executed=False,reference_executed=False,HIA_interpreted=False,full_upstream_contract_qualified=False,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
def compose():
 inputs,previous,components,capture=_collect();candidate=_construct(inputs);return candidate,verify_source(candidate)
