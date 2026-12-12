#!/usr/bin/env python3
"""Complete physical source/build/reference admission for clone143."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
Q=B/"tensor-rankn-geometry-draft-v1/source-v2"
CASE_Q=ROOT/"tools/current_runtime/tensor_memory_format_clone_v2"
BUILD=B/"tensor-rankn-geometry-draft-v1/native-build-v2"
COLD=BUILD/"cold"
COLD_JOB="1a268369b3f-10ced-b8f1"
COLD_CONTROLLER=B/"continuation-inputs/run-rankn1347-own-draft-cold-v2.py"
COLD_CONTROLLER_SHA="4b2a4bdd03ad0feb3270183b8a00272d6984a1e0089dee31dd9fd413082d87f2"
COLD_INVENTORY_SHA="db4b773492a0e74346cd206cb925efb312f278b943cbed9784480a02e221428b"
COLD_PROOF_SHA="1f5a391605f6a48981f0a3d9acb5ca51ea469bac89f03cb31022d3162516f648"
COLD_PARENT_PROOF_SHA="4192b268d99aa643cd4adabe08de69ae8216b664e027f0970bb005d45bb0a78d"
OLD_QUALIFICATION=ROOT/"tools/current_runtime/tensor_memory_format_clone_qualification_v1"
OLD_QUALIFICATION_CONTRACT="7ba6f7c2ae2ad9a85bd54da57042d1a8ff2f0ce221fc2dc8f11b14a765e478dc"
REFERENCE=B/"tensor-memory-format-clone1305-reference-v1"
VIEW_REFERENCE=B/"tensor-memory-format-clone1305-view-fields-reference-v1"
VIEW_REFERENCE_Q=ROOT/"tools/current_runtime/tensor_memory_format_clone_view_fields_reference_v1"
VIEW_REFERENCE_SHA="3de9191b26c227e799bbf7f7068705a63ea660a5ea006c01c34ab2555a9f7c77"
VIEW_REFERENCE_REPORT_SHA="7b13cc63e7f8ec7410ed972a4e98500a1ded1979f59669cd6d2cb4821355fb8f"
VIEW_REFERENCE_AUTHORITY_SHA="d33634f71ca99806013d9ea9e9c2521aa4fbe4b1fd0c762c9a850288b3f9c1ae"
VIEW_REFERENCE_CONTRACT_SHA="f865c66b5748c3af51f34a137c1b50a1f0ee5402b9b60dd490eea71f3cb69d87"
SOURCE=Q/"aggregate.hepta"
SOURCE_SHA="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
NATIVE_SHA="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
BUILD_SHA="3fc2972dfeab616675634434fe9d171e6894509b247e734533357774e24c1d73"
REPORT_SHA="0741f20b643415853159c0dcd02de5487770a7756da28407dd224a7ee0f2e3f4"
AUTHORITY_SHA="d11286e3d57479e29e643c4c89c7cfc36caee8644775f7d89947d6f75c61f4e3"
REFERENCE_SHA="954e995b1f16ad32873a6ba7da3245f7005eb03cafd1154b0071b9240b596a3b"
REFERENCE_REPORT_SHA="d5c62f5f49730aaf6246fc491c02d1788eb5254480c03d921640809e5abbb01e"
CASES_SHA="982e8f179fb236dc3d6fba94f1365869dcf3ce3c75cbe3444d1cb9010594428a"
PROJECT_SHA="d80b5a23317b74058e9dd5d72228af9d8efa51eb03d7cb6b6b0802e5821afcbd"
SOURCE_CONTRACT_SHA="6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
COMMON_PATH=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,expected=None):
 p=Path(path).absolute();need(p.resolve()==p and not p.is_symlink(),"no symbolic source/evidence path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source/evidence")
  chunks=[]
  while True:
   b=os.read(fd,1<<20)
   if not b:break
   chunks.append(b)
  z=os.fstat(fd)
 finally:os.close(fd)
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole read")
 raw=b"".join(chunks);need(len(raw)==a.st_size and(expected is None or sha(raw)==expected),"complete bytes and SHA: "+str(p));return raw
def load(path,name,pin,bind=read):
 raw=bind(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
 with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def unpack_tool(value):
 need(set(value)>={"content","isError"} and value["isError"] is False,"original successful H ToolResult")
 need(len(value["content"])==1 and value["content"][0]["type"]=="text","one complete original H JSON text")
 return json.loads(value["content"][0]["text"])
def validate_build_authority(envelope):
 need(envelope["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1","exact rankN1347 own-cold authority schema")
 t=unpack_tool(envelope["status"]);o=unpack_tool(envelope["output"]);launch=unpack_tool(envelope["launch"])
 need(t["job_id"]==o["job_id"]==launch["job"]["id"]==COLD_JOB and t["state"]=="succeeded" and t["exit_code"]==0
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["cancelled"] is t["timed_out"] is False,"actual authoritative successful fresh build")
 need(len(read(COLD_CONTROLLER,COLD_CONTROLLER_SHA))==11448,"complete actual own-cold controller")
 request=json.loads(read(HERE/"actual-cold-request.json","0c59abe5b3356318e37c18190fc0a32350f04faeecb6b5ee48392c1e9219d319"))
 need(request["job_id"]==COLD_JOB,"actual request job")
 need(request["executable"]==str(B/"native-activation-oracle-v1/python-base/bin/python3.12")
  and request["cwd"]==str(ROOT) and request["timeout_seconds"]==3600
  and request["args"]==["-I","-S","-B",str(COLD_CONTROLLER)]
  and request["env"]==dict(PYTHONDONTWRITEBYTECODE="1")
  and launch["job"]["host"]=="ai395" and launch["job"]["idempotency_key"]=="native-rankn1347-independent-draft-cold-v2-20261212"
  and request["args"]==launch["job"]["args"] and launch["job"]["executable"]==request["executable"]
  and launch["job"]["cwd"]==request["cwd"] and launch["job"]["request_digest"]==request["request_digest"]
  and request["launch_nonce"]==t["launch_nonce"]
  and launch["job"]["launch_state"]=="launched" and launch["job"]["launch_error"] is None,"original explicit launch identity and unchanged budget")
 for ch,n in (("stdout",1849),("stderr",0)):
  need(t["log_bytes"][ch]==dict(seen=n,stored=n) and t["log_synced"][ch] is True
   and t["log_truncated"][ch] is False and t["log_errors"][ch] is None,"complete durable original build logs")
  r=o[ch];need(r["offset"]==0 and r["next_offset"]==r["size"]==n and r["eof"] is True,"complete original build stream extent")
  raw=bytes.fromhex(r["bytes_hex"]);need(len(raw)==n and raw.decode()==r["text"],"exact original build log encoding")
 lines=o["stdout"]["text"].splitlines();need(len(lines)==3,"all original build log records")
 first,middle,last=[json.loads(x)for x in lines]
 need(first==dict(stage="rankn1347-own-cold",source_sha256=SOURCE_SHA,units=26),"exact first build stage")
 need(middle==dict(status="PASS_NATIVE_BUILD_ONLY",source_sha256=SOURCE_SHA,functions=1347,units_planned=26,native_sha256=NATIVE_SHA,runtime_qualified=False),"entire actual native build completion")
 need(last==json.loads(read(BUILD/"report.json",REPORT_SHA))
  and last["status"]=="PASS_RANKN1347_DRAFT_OWN_COLD_ONLY" and last["functions"]==1347 and last["units"]==26
  and last["source_sha256"]==SOURCE_SHA and last["project_sha256"]==PROJECT_SHA
  and last["source_contract_sha256"]==SOURCE_CONTRACT_SHA and last["native_sha256"]==NATIVE_SHA
  and last["build_report_sha256"]==BUILD_SHA and last["whole_previous1317_byte_inverse"] is True,"whole actual emitted completion binds this image")
 return t
def protocol_gate_inverse(c,bind=read):
 d=json.loads(bind(HERE/"binding-derivation.json",c["local_inputs"]["binding-derivation.json"]))
 gate=bind(HERE/"gate.py",c["local_inputs"]["gate.py"])
 need(gate==bind(Path(d["protocol_successor_directory"])/"gate.py",d["protocol_successor_gate_sha256"]),"entire previously corrected protocol gate")
 document=bind(Path(d["public_error_convention"]["path"]),d["public_error_convention"]["sha256"])
 need(b"| 7 | Invalid argument or incompatible owned-state format |"in document,"independent published invalid argument code")
 for e in reversed(d["protocol_edits"]):
  a=e["after"].encode();b=e["before"].encode();need(gate.count(a)==e["count"],"unique corrected protocol inverse");gate=gate.replace(a,b,e["count"])
 need(gate==bind(HERE/"origin-1313/gate.py","c3f13ada053f92a0b8f7b5123f7e5f91094d4041937bb4cb6a1915718670ff63"),"all1190 cases and350 refusals and240 backward unchanged")
 return gate
def qualification_inverse(c,bind):
 d=json.loads(bind(HERE/"rankn-binding-derivation.json",c["local_inputs"]["rankn-binding-derivation.json"]))
 previous=ROOT/"tools/current_runtime/tensor_memory_format_clone_qualification_1317_v1"
 need(d["schema"]=="heptatorch.clone143-rankn1347-entire-qualification-inverse.v1"and d["original_directory"]==str(previous)
  and d["original_contract_sha256"]=="5b77f7b8b973c9da140703eaa7998801f5f2631fd1ae54f5a24b58104a2ab60a"
  and d["case_or_numerical_predicate_changes"]is False,"whole independent rankN binding and unchanged original predicates")
 old_raw=bind(HERE/"origin-rankn/source-contract.json",d["original_contract_sha256"]);old=json.loads(old_raw)
 need(old_raw==bind(previous/"source-contract.json",d["original_contract_sha256"]),"whole immediate frozen1317 contract")
 need(set(d["files"])==set(old["local_inputs"]),"every complete immediate original source file")
 for name,row in d["files"].items():
  original=bind(HERE/"origin-rankn"/name,old["local_inputs"][name])
  need(original==bind(previous/name,old["local_inputs"][name])and row["before_sha256"]==sha(original),"all complete physical original sources")
  derived=bind(HERE/name,row["after_sha256"]);restored=derived
  for e in reversed(row["edits"]):
   a=e["after"].encode();b=e["before"].encode();need(restored.count(a)==e["count"],"whole exact inverse anchor "+name);restored=restored.replace(a,b,e["count"])
  need(restored==original,"whole immediate original module inverse "+name)
  forward=original
  for e in row["edits"]:
   a=e["before"].encode();b=e["after"].encode();need(forward.count(a)==e["count"],"whole exact forward anchor "+name);forward=forward.replace(a,b,e["count"])
  need(forward==derived,"whole forward derivation "+name)
 projected=dict(c);projected["local_inputs"]=old["local_inputs"]
 for key,row in d["contract_changes"].items():
  need(strict_json(projected[key])==strict_json(row["after"]),"exact declared current field including scalar types");projected[key]=row["before"]
 for key,value in d["added_contract_fields"].items():
  need(strict_json(projected[key])==strict_json(value),"exact declared new boundary");del projected[key]
 need(strict_json(projected)==strict_json(old),"every original scope/reference/budget field unchanged")
 prior=previous_support(bind);prior.contract(d["original_contract_sha256"],bind)
 need(bind(HERE/"gate.py",c["local_inputs"]["gate.py"])==bind(previous/"gate.py",old["local_inputs"]["gate.py"]),"whole original1190/protocol10 numerical and Owner gate")
 return d
def validate_extension_proof(proof,prior):
 expected=json.loads(read(BUILD/"complete-source-admission.json",COLD_PROOF_SHA))
 previous=json.loads(read(B/"is-set-to1317-draft-v1/native-build-v1/complete-source-admission.json","3dae92c68fbcb671370325a7a2e2d240b06dc86380a4d389b7c7dc3af7ea30d2"))
 need(strict_json(proof)==strict_json(expected)and strict_json(prior)==strict_json(previous),"entire actual rankN and previous1317 source proofs including exact scalar types")
 need(proof["source_sha256"]==SOURCE_SHA and proof["source_contract_sha256"]==SOURCE_CONTRACT_SHA and proof["functions"]==1347
  and proof["previous_source_sha256"]==previous["source_sha256"]and proof["previous_functions"]==1317
  and proof["whole_previous_parent_byte_inverse"]is proof["all1308_other_previous_functions_unchanged"]is proof["all_new_complete_bodies_pinned"]is True
  and proof["native_qualification_transferred"]is proof["rankn_autograd_qualified"]is proof["full_rewrite_complete"]is False,"complete actual new source boundary")
 need(len(proof["added_previous_functions"])==30 and len(proof["changed_previous_functions"])==9,"all actual rankN changed and added functions")
 return True
def contract(expected,bind=read):
 raw=bind(HERE/"source-contract.json",expected);c=json.loads(raw)
 need(c["schema"]=="heptatorch.clone143-rankn1347-qualification-source.v1"
  and c["source_sha256"]==SOURCE_SHA and c["functions"]==1347 and c["native_sha256"]==NATIVE_SHA
  and c["build_sha256"]==BUILD_SHA and c["reference_sha256"]==REFERENCE_SHA
  and c["cases_sha256"]==CASES_SHA and c["cases"]==1190 and c["success"]==840 and c["rejected"]==350
  and c["backward_calls"]==240 and c["single_fresh_build"] is True
  and c["two_cold_build_claimed"] is c["other_candidate_qualification_transferred"] is False
  and c["view_reference_sha256"]==VIEW_REFERENCE_SHA and c["view_reference_contract_sha256"]==VIEW_REFERENCE_CONTRACT_SHA
  and c["native_launch_enabled"] is True and c["native_hold_reason"] is None
  and c["candidate_directory"]==str(Q) and c["candidate_project_sha256"]==PROJECT_SHA
  and c["candidate_contract_sha256"]==SOURCE_CONTRACT_SHA and c["cold_job_id"]==COLD_JOB
  and c["cold_authority_sha256"]==AUTHORITY_SHA,"exact qualification identity and scope")
 actual={str(x.relative_to(HERE))for x in HERE.rglob("*")if x.is_file()}
 need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
 for n,h in c["local_inputs"].items():bind(HERE/n,h)
 qualification_inverse(c,bind)
 original=bind(HERE/"origin/replay.py","fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea")
 derived=bind(HERE/"physical_replay.py",c["local_inputs"]["physical_replay.py"])
 before=b'NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"'
 after=('NATIVE="'+NATIVE_SHA+'"').encode()
 need(original.count(before)==derived.count(after)==1 and derived.replace(after,before,1)==original,"entire original replay module identity-only inverse")
 gate=protocol_gate_inverse(c,bind)
 d=json.loads(bind(HERE/"view-fields-derivation.json",c["local_inputs"]["view-fields-derivation.json"]))
 need(sha(gate)==d["derived_sha256"],"appended owner-field gate identity")
 restored=gate
 for change in reversed(d["edits"]):
  a=change["after"].encode();b=change["before"].encode();need(restored.count(a)==1,"unique whole observation inverse");restored=restored.replace(a,b,1)
 prior=bind(HERE/"origin/gate-before-view-fields.py",d["parent_draft_sha256"])
 need(restored==prior,"all original gate comparisons retained")
 d=json.loads(bind(HERE/"fixture-derivation.json",c["local_inputs"]["fixture-derivation.json"]))
 need(sha(prior)==d["after_sha256"],"explicit detach fixture identity")
 for change in reversed(d["changes"]):
  a=change["after"].encode();b=change["before"].encode();need(prior.count(a)==1,"unique complete detach fixture inverse");prior=prior.replace(a,b,1)
 need(prior==bind(HERE/"origin/gate-before-explicit-detach.py",d["before_unexecuted_gate_sha256"]),"whole pre-detach unexecuted draft preserved")
 return c
def admit(expected,bind=read):
 c=contract(expected,bind);old=previous_support(bind)
 oldc,rows,prior=old.admit("5b77f7b8b973c9da140703eaa7998801f5f2631fd1ae54f5a24b58104a2ab60a",bind)
 completion=json.loads(bind(BUILD/"report.json",REPORT_SHA))
 need(completion["status"]=="PASS_RANKN1347_DRAFT_OWN_COLD_ONLY"
  and completion["functions"]==1347 and completion["units"]==26 and completion["whole_original_parent_admission"] is True
  and completion["all_inputs_unchanged"] is True and completion["full_rewrite_complete"] is False
  and completion["whole_previous1317_byte_inverse"] is True
  and completion["all_actual_compiler_linker_processes_passed"] is True
  and completion["runtime_executed"] is completion["parent_native_qualification_transferred"] is completion["objects_reused"] is False,"full combined build/source-only completion")
 bind(COLD_CONTROLLER,COLD_CONTROLLER_SHA)
 validate_build_authority(json.loads(bind(BUILD/"actual-authority-raw-v1.json",AUTHORITY_SHA)))
 inventory=json.loads(bind(BUILD/"input-inventory.json",COLD_INVENTORY_SHA))
 need(len(inventory)==254,"complete actual cold input inventory")
 for path,row in inventory.items():
  need(len(bind(Path(path),row["sha256"]))==row["bytes"] and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"every complete executed source input and mode")
 build=json.loads(bind(COLD/"build.json",BUILD_SHA))
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==1347 and build["units_planned"]==len(build["units"])==26
  and build["complete_core_bodies_matched"]==1347 and build["all_inputs_unchanged"] is True
  and build["objects_reused"] is build["result_executable_executed"] is build["runtime_qualified"] is False
  and build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA and build["link_exit"]==0,"complete fresh native build identity")
 for path,row in build["inputs"].items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"every compiler input physically reread")
 manifest=bind(COLD/"manifest.json",build["manifest_sha256"])
 need(manifest==bind(BUILD/"partition/manifest.json",build["manifest_sha256"]),"exact actual partition copied into build")
 need(bind(COLD/"runtime.hepta",SOURCE_SHA)==bind(SOURCE,SOURCE_SHA),"entire compiled runtime source")
 need(len(bind(COLD/"heptatorch",NATIVE_SHA))==build["native_bytes"],"entire native image")
 for unit in build["units"]:
  need(unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0,"all native units actually succeeded")
  bind(COLD/(unit["name"]+".hepta"),unit["source_sha256"])
  need(len(bind(COLD/(unit["name"]+".o"),unit["object_sha256"]))==unit["object_bytes"],"complete original object")
 need(len(build["processes"])==27 and {r["name"]for r in build["processes"]}=={u["name"]for u in build["units"]}|{"link"},"26 compiler plus exact linker process")
 for row in build["processes"]:
  need(row["started"] is True and row["exit_code"]==0 and row["stdout_EOF"] is row["stderr_EOF"] is True and row["stderr_bytes"]==0,"actual tool process EOF and success")
  name=row["name"];path=COLD/("heptatorch"if name=="link"else name+".o")
  need(len(bind(path,row["stdout_sha256"]))==row["stdout_bytes"],"all tool stdout whole bytes")
  need(len(bind(COLD/(name+".stderr"),row["stderr_sha256"]))==0,"all original empty stderr")
 if "link" in {r["name"]for r in build["processes"]}:
  row=build["processes"][-1];need(row["name"]=="link" and len(bind(COLD/"link.request.bin",row["input_sha256"]))==row["input_bytes"],"entire original link request")
 physical_module=load(HERE/"rankn_admit.py","clone143_rankn_complete_physical_admit",c["local_inputs"]["rankn_admit.py"],bind)
 candidate=json.loads(bind(HERE/"rankn-candidate.json",c["local_inputs"]["rankn-candidate.json"]))
 def module(path,pin,name):return load(path,name,pin,bind)
 profile=physical_module.admit(bind,module,HERE,candidate)
 need(profile["source_sha256"]==SOURCE_SHA and profile["native_sha256"]==NATIVE_SHA and profile["functions"]==1347
  and profile["build_sha256"]==BUILD_SHA and profile["independent_cold_builds"]==1 and profile["native_qualification_transferred"]is False,"whole new physical source/cold profile")
 proof=dict(profile["source_inverse"]);previous=proof.pop("complete_previous1317_source_proof")
 need(strict_json(previous)==strict_json(prior),"every original source predicate rerun on exact recovered predecessor")
 validate_extension_proof(proof,prior)
 need(bind(BUILD/"complete-parent-admission.json",COLD_PARENT_PROOF_SHA)==bind(old.BUILD/"complete-parent-admission.json",old.COLD_PARENT_PROOF_SHA),"complete original1300 parent admission bytes retained")
 return c,rows,profile
def require_native_launch(c):
 need(c["native_launch_enabled"] is True,"full1190 requires explicit fresh1317 source/build binding and native permission")
def validate_view_authority(envelope,report):
 need(envelope["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1" and envelope["job_id"]=="1a2679d3733-10ced-b2a8","exact independent view-field reference job")
 t=unpack_tool(envelope["terminal"]);o=unpack_tool(envelope["output"])
 need(t["job_id"]==o["job_id"]==envelope["job_id"] and t["state"]=="succeeded" and t["exit_code"]==0
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["cancelled"] is t["timed_out"] is False,"actual authoritative successful independent reference")
 for ch,n in (("stdout",2450),("stderr",530)):
  need(t["log_bytes"][ch]==dict(seen=n,stored=n) and t["log_synced"][ch] is True
   and t["log_truncated"][ch] is False and t["log_errors"][ch] is None,"complete durable original reference logs")
  r=o[ch];raw=bytes.fromhex(r["bytes_hex"])
  need(r["offset"]==0 and r["next_offset"]==r["size"]==n and r["eof"] is True and len(raw)==n and raw.decode()==r["text"],"entire original reference log encoding")
 need(json.loads(o["stdout"]["text"].splitlines()[-1])==report,"whole actual independently emitted reference report")
 return t
def admit_view_reference(old_rows,bind=read):
 raw=bind(VIEW_REFERENCE/"report.json",VIEW_REFERENCE_REPORT_SHA);r=json.loads(raw)
 need(r["status"]=="PASS_FIXED_REFERENCE_AND_TWO_ACTUAL_VIEW_FIELDS_ONLY" and r["cases"]==1190
  and r["counts"]==dict(success=840,rejected=350,backward=240) and r["appended_snapshots"]==4910
  and r["appended_fields"]==["base_is_none","is_view"] and r["original_thirteen_fields_equal"] is True
  and r["original_observations_sha256"]==REFERENCE_SHA and r["original_report_sha256"]==REFERENCE_REPORT_SHA
  and r["native_executed"] is r["candidate_executed"] is r["full_upstream_contract_qualified"] is False
  and r["observations"]["sha256"]==VIEW_REFERENCE_SHA and r["source_contract_sha256"]==VIEW_REFERENCE_CONTRACT_SHA,"independent original1190 plus two actual metadata observations")
 validate_view_authority(json.loads(bind(VIEW_REFERENCE/"actual-terminal-and-output.json",VIEW_REFERENCE_AUTHORITY_SHA)),r)
 c=json.loads(bind(VIEW_REFERENCE_Q/"reference-contract.json",VIEW_REFERENCE_CONTRACT_SHA))
 need({str(x.relative_to(VIEW_REFERENCE_Q))for x in VIEW_REFERENCE_Q.rglob("*")if x.is_file()}==set(c["local_inputs"])|{"reference-contract.json"},"entire appended-reference source census")
 for n,h in c["local_inputs"].items():bind(VIEW_REFERENCE_Q/n,h)
 observer=load(VIEW_REFERENCE_Q/"reference.py","clone143_actual_view_field_projection",c["local_inputs"]["reference.py"],bind)
 observer.original_module_inverse()
 observed=bind(VIEW_REFERENCE/"observations.jsonl",VIEW_REFERENCE_SHA)
 need(len(observed)==r["observations"]["bytes"] and observed.endswith(b"\n"),"complete independently measured appended observations")
 rows=[json.loads(x)for x in observed.splitlines()]
 need(len(rows)==len(old_rows)==1190 and sum(observer.original_row_check(row,old)for row,old in zip(rows,old_rows))==4910,"all original rows and all thirteen fields restored exactly")
 return rows
def helpers(bind=read):
 common=load(COMMON_PATH,"clone143_common",COMMON_SHA,bind)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","clone143_helpers",common.HELPERS,bind)
 ctx=q.helpers()
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","clone143_strict",common.STRICT,bind)
 custody=load(ROOT/"tests/pinned_reference_custody.py","clone143_custody",common.CUSTODY,bind)
 return dict(common=common,q=q,ctx=ctx,strict=strict,custody=custody)
def replay_custody(directory,custody,bind):
 capsule=directory/"reference-capsule"
 def cbind(path,expected=None):
  path=Path(path).absolute()
  shared=path==ROOT/custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT/custody.INSTALLED_PATH)
  if not shared:return bind(path,expected)
  raw,record=custody.stable_bytes(path);need(expected is None or sha(raw)==expected,"fixed shared custody whole bytes")
  return raw
 def rbind(relative,expected=None):
  if relative.startswith("pytorch76/"):path=capsule/relative.removeprefix("pytorch76/")
  elif relative=="inputs/runtime/python.bin":path=capsule/"reference-inputs/python.bin"
  elif relative.startswith("inputs/repository/"):path=ROOT/relative.removeprefix("inputs/repository/")
  else:raise AssertionError("unknown original reference role: "+relative)
  return cbind(path,expected)
 receipt=json.loads(cbind(capsule/"reference-inputs.json"));prov=json.loads(bind(directory/"oracle-provenance.json"))
 result=custody.read_reference(rbind,dict(oracle_provenance=prov,allow_unverified_local=False),
  dict(local_observed_oracle=False,paths=dict(repository=str(ROOT))),receipt["actual_process"])
 wheel=custody.read_wheel_entities(ROOT,capsule,cbind,receipt["actual_process"])
 return dict(reference=result,wheel=wheel)

def strict_json(value):return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
def previous_support(bind=read):
 p=ROOT/"tools/current_runtime/tensor_memory_format_clone_qualification_1317_v1/support.py"
 return load(p,"clone143_rankn_whole_previous_support","592a0d06c87848aee2da4f5b78a9f7cd8dd2e59c03a7de5538779c0712e9fcc2",bind)
