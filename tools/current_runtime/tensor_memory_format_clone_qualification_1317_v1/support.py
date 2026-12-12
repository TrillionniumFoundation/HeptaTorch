#!/usr/bin/env python3
"""Complete physical source/build/reference admission for clone143."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
Q=B/"is-set-to1317-draft-v1/source-v1"
CASE_Q=ROOT/"tools/current_runtime/tensor_memory_format_clone_v2"
BUILD=B/"is-set-to1317-draft-v1/native-build-v1"
COLD=BUILD/"cold"
COLD_JOB="1a267e30b09-10ced-b554"
COLD_CONTROLLER=B/"continuation-inputs/run-is-set-to1317-own-cold-v1.py"
COLD_CONTROLLER_SHA="0765af0cb76948ae51300910b217b1d339933d8892d88ace37bea00ac5fbe591"
COLD_INVENTORY_SHA="3180b7babca10ae7dd4da1fc2f12bb95f6e34f3a399663d52ce25b37dcb3cd93"
COLD_PROOF_SHA="3dae92c68fbcb671370325a7a2e2d240b06dc86380a4d389b7c7dc3af7ea30d2"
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
SOURCE_SHA="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
NATIVE_SHA="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"
BUILD_SHA="a01be4e4f363e06a54d8259d11795fb482412f5c5e76be1f5c1183d04dc5fe46"
REPORT_SHA="0a77a896fd41967580af65c2942c83f3e5270cfaa33ed23b7ad94c879492c777"
AUTHORITY_SHA="e8d9abd6e78777c6c0de0adde6d561279fabe5cc125bb9bf7e12772862e21e73"
REFERENCE_SHA="954e995b1f16ad32873a6ba7da3245f7005eb03cafd1154b0071b9240b596a3b"
REFERENCE_REPORT_SHA="d5c62f5f49730aaf6246fc491c02d1788eb5254480c03d921640809e5abbb01e"
CASES_SHA="982e8f179fb236dc3d6fba94f1365869dcf3ce3c75cbe3444d1cb9010594428a"
PROJECT_SHA="1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26"
SOURCE_CONTRACT_SHA="69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a"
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
 need(envelope["schema"]=="heptatorch.actual-cold-process-authority-v1","exact is-set-to1317 own-cold authority schema")
 t=unpack_tool(envelope["status"]);o=unpack_tool(envelope["output"]);launch=unpack_tool(envelope["launch"])
 need(t["job_id"]==o["job_id"]==launch["job"]["id"]==COLD_JOB and t["state"]=="succeeded" and t["exit_code"]==0
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["cancelled"] is t["timed_out"] is False,"actual authoritative successful fresh build")
 need(len(read(COLD_CONTROLLER,COLD_CONTROLLER_SHA))==11882,"complete actual own-cold controller")
 request=json.loads(read(HERE/"actual-cold-request.json","de9677bac4a1be5cdb7229a39abc59627045d7f2f12511b0e6a9aa476330ce1e"))
 need(request["job_id"]==COLD_JOB,"actual request job")
 need(request["executable"]==str(B/"native-activation-oracle-v1/python-base/bin/python3.12")
  and request["cwd"]==str(ROOT) and request["timeout_seconds"]==3600
  and request["args"]==["-I","-S","-B",str(COLD_CONTROLLER)]
  and request["env"]==dict(MKL_NUM_THREADS="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
  and launch["job"]["host"]=="ai395" and launch["job"]["idempotency_key"]=="heptatorch-root-is-set-to1317-cold-v1-0765af0c"
  and request["args"]==launch["job"]["args"] and launch["job"]["executable"]==request["executable"]
  and launch["job"]["cwd"]==request["cwd"] and launch["job"]["request_digest"]==request["request_digest"]
  and request["launch_nonce"]==t["launch_nonce"]
  and launch["job"]["launch_state"]=="launched" and launch["job"]["launch_error"] is None,"original explicit launch identity and unchanged budget")
 for ch,n in (("stdout",1948),("stderr",0)):
  need(t["log_bytes"][ch]==dict(seen=n,stored=n) and t["log_synced"][ch] is True
   and t["log_truncated"][ch] is False and t["log_errors"][ch] is None,"complete durable original build logs")
  r=o[ch];need(r["offset"]==0 and r["next_offset"]==r["size"]==n and r["eof"] is True,"complete original build stream extent")
  raw=bytes.fromhex(r["bytes_hex"]);need(len(raw)==n and raw.decode()==r["text"],"exact original build log encoding")
 lines=o["stdout"]["text"].splitlines();need(len(lines)==3,"all original build log records")
 first,middle,last=[json.loads(x)for x in lines]
 need(first==dict(stage="is-set-to1317-own-cold",source_sha256=SOURCE_SHA,units=26),"exact first build stage")
 need(middle==dict(status="PASS_NATIVE_BUILD_ONLY",source_sha256=SOURCE_SHA,functions=1317,units_planned=26,native_sha256=NATIVE_SHA,runtime_qualified=False),"entire actual native build completion")
 need(last==json.loads(read(BUILD/"report.json",REPORT_SHA))
  and last["status"]=="PASS_IS_SET_TO1317_OWN_COLD_ONLY" and last["functions"]==1317 and last["units"]==26
  and last["source_sha256"]==SOURCE_SHA and last["project_sha256"]==PROJECT_SHA
  and last["source_contract_sha256"]==SOURCE_CONTRACT_SHA and last["native_sha256"]==NATIVE_SHA
  and last["build_report_sha256"]==BUILD_SHA and last["whole_previous1313_byte_inverse"] is True,"whole actual emitted completion binds this image")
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
 d=json.loads(bind(HERE/"binding-derivation.json",c["local_inputs"]["binding-derivation.json"]))
 previous=ROOT/"tools/current_runtime/tensor_memory_format_clone_qualification_1313_v1"
 need(d["schema"]=="heptatorch.clone143-is-set-to1317-entire-qualification-inverse.v1"
  and d["original_directory"]==str(previous) and d["original_contract_sha256"]=="65ddf23a8b8e7a778e363fb2d928e508a20c3b9233382e0844abd85e969102bb"
  and d["case_or_numerical_predicate_changes"] is False,"explicit entire previous qualification")
 old_raw=bind(HERE/"origin-1313/source-contract.json",d["original_contract_sha256"]);old=json.loads(old_raw)
 need(old_raw==bind(previous/"source-contract.json",d["original_contract_sha256"]),"whole actual original contract")
 need(set(d["files"])==set(old["local_inputs"]),"every original qualification source file")
 for name,row in d["files"].items():
  original=bind(HERE/"origin-1313"/name,old["local_inputs"][name])
  need(original==bind(previous/name,old["local_inputs"][name])and row["before_sha256"]==sha(original),"complete frozen original source")
  restored=bind(HERE/name,row["after_sha256"])
  for e in reversed(row["edits"]):
   a=e["after"].encode();b=e["before"].encode();need(restored.count(a)==e["count"],"exact complete identity inverse anchor");restored=restored.replace(a,b,e["count"])
  need(restored==original,"whole original module inverse "+name)
 projected=dict(c);projected["local_inputs"]=old["local_inputs"]
 for key,row in d["contract_changes"].items():
  need(projected[key]==row["after"],"declared exact candidate identity field");projected[key]=row["before"]
 for key,value in d["added_contract_fields"].items():
  need(projected[key]==value,"declared additional qualifier boundary");del projected[key]
 need(projected==old,"all original matrix/counts/reference/budget fields unchanged")
 original_support=load(previous/"support.py","clone143_whole_previous_support",old["local_inputs"]["support.py"],bind)
 original_support.qualification_inverse(old,bind)
 protocol_gate_inverse(c,bind)
 history=json.loads(bind(Path(d["historical_failure"]["authority_path"]),d["historical_failure"]["authority_sha256"]))
 terminal=unpack_tool(history["terminal"])
 need(terminal["job_id"]=="1a267b8c209-10ced-b40b"and terminal["state"]=="failed"and terminal["exit_code"]==1,"original historical1313 job remains failed")
 return d
def validate_extension_proof(proof,prior):
 need(proof["source_sha256"]==SOURCE_SHA and proof["source_contract_sha256"]==SOURCE_CONTRACT_SHA and proof["functions"]==1317,"actual1317 proof identity")
 need(proof["previous_source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
  and proof["previous_functions"]==1313 and proof["changed_previous_functions"]==["command"]
  and proof["added_previous_functions"]==["native_tensor_is_set_to_offset","native_tensor_is_set_to","native_tensor_is_set_to_command","is_set_to_previous_command"]
  and proof["whole_previous_parent_byte_inverse"] is proof["all1312_other_previous_functions_unchanged"] is True
  and proof["native_qualification_transferred"] is False,"complete narrow extension and no transferred qualification")
 restored=dict(proof)
 for k in("previous_source_sha256","previous_functions","changed_previous_functions","added_previous_functions","whole_previous_parent_byte_inverse","all1312_other_previous_functions_unchanged"):del restored[k]
 need(restored["added"]==prior["added"]+proof["added_previous_functions"],"exact new additions and unchanged parent additions")
 restored.update(source_sha256=prior["source_sha256"],source_contract_sha256=prior["source_contract_sha256"],functions=1313,added=prior["added"])
 need(restored==prior and prior["source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
  and prior["source_contract_sha256"]=="4334726dbf4fe585890db6965ac1ff4fe685a3189c9111b4f2f100bdc2abe8a3"and prior["functions"]==1313,"entire previous source proof restored")
 return True
def contract(expected,bind=read):
 raw=bind(HERE/"source-contract.json",expected);c=json.loads(raw)
 need(c["schema"]=="heptatorch.clone143-is-set-to1317-qualification-source.v1"
  and c["source_sha256"]==SOURCE_SHA and c["functions"]==1317 and c["native_sha256"]==NATIVE_SHA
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
 c=contract(expected,bind);completion=json.loads(bind(BUILD/"report.json",REPORT_SHA))
 need(completion["status"]=="PASS_IS_SET_TO1317_OWN_COLD_ONLY"
  and completion["functions"]==1317 and completion["units"]==26 and completion["whole_original_parent_admission"] is True
  and completion["all_three_independent_candidate_byte_inverses"] is True and completion["all_inputs_unchanged"] is True
  and completion["whole_previous1313_byte_inverse"] is True
  and completion["all_actual_compiler_linker_processes_passed"] is True
  and completion["runtime_executed"] is completion["parent_native_qualification_transferred"] is completion["objects_reused"] is False,"full combined build/source-only completion")
 bind(COLD_CONTROLLER,COLD_CONTROLLER_SHA)
 validate_build_authority(json.loads(bind(BUILD/"actual-authority-raw-v1.json",AUTHORITY_SHA)))
 inventory=json.loads(bind(BUILD/"input-inventory.json",COLD_INVENTORY_SHA))
 need(len(inventory)==200,"complete actual cold input inventory")
 for path,row in inventory.items():
  need(len(bind(Path(path),row["sha256"]))==row["bytes"] and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"every complete executed source input and mode")
 build=json.loads(bind(COLD/"build.json",BUILD_SHA))
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==1317 and build["units_planned"]==len(build["units"])==26
  and build["complete_core_bodies_matched"]==1317 and build["all_inputs_unchanged"] is True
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
 project=load(Q/"project.py","clone143_source_project",PROJECT_SHA,bind)
 source_contract=json.loads(bind(Q/"source-contract.json",SOURCE_CONTRACT_SHA))
 need(source_contract["native_executed"] is source_contract["native_qualification_transferred"] is False,"explicit new source-only contract fields")
 candidate=bind(SOURCE,SOURCE_SHA);proof=project.verify_source(candidate,bind=bind)
 need(proof==json.loads(bind(BUILD/"complete-source-admission.json",COLD_PROOF_SHA))
  and proof["source_sha256"]==SOURCE_SHA and proof["functions"]==1317
  and proof["source_contract_sha256"]==SOURCE_CONTRACT_SHA and proof["changed"]==["command","command_argument"]
  and proof["whole_original_parent_byte_inverse"] is proof["whole_typed_parent_byte_inverse"] is proof["all_kernel_complete_bytes_preserved"] is True
  and proof["native_qualification_transferred"] is proof["full_upstream_contract_qualified"] is False,"whole combined source and both parent reconstructions")
 need([r["opcode"]for r in proof["all_three_independent_candidates_reconstructed"]]==[143,144,145]
  and all(r["exact"] is True for r in proof["all_three_independent_candidates_reconstructed"]),"all independent complete candidate inverses")
 previous_directory=B/"integrated-memory-formats1313-draft-v1/source-v1"
 previous=project.recover_previous(candidate)
 need(previous==bind(previous_directory/"aggregate.hepta","95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"),"entire compiled candidate inverse to prior1313")
 previous_project=load(previous_directory/"project.py","clone143_exact_previous_project","21d96b98fb8b520114415e0b81504d8b43076aaaecac02fe2af1c6b1f44a42bb",bind)
 prior=previous_project.verify_source(previous,bind=bind)
 validate_extension_proof(proof,prior)
 parent_admitter=load(B/"continuation-inputs/admit-retaintrue-math1300-source-v1.py","clone143_complete_original_parent","d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb",bind)
 parent,parent_proof=parent_admitter.admit(bind)
 need(parent==project.recover_parent(candidate) and sha(parent)==proof["parent_source_sha256"]
  and parent_proof==json.loads(bind(BUILD/"complete-parent-admission.json",COLD_PARENT_PROOF_SHA))
  and sha(project.recover_typed_parent(candidate))==proof["typed_parent_source_sha256"],"fresh full original1300 admission and typed inverse exactly match actual cold")
 rr=json.loads(bind(REFERENCE/"report.json",REFERENCE_REPORT_SHA))
 need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==1190 and rr["counts"]==dict(success=840,rejected=350,backward=240)
  and rr["native_executed"] is rr["candidate_executed"] is False and rr["observations"]["sha256"]==REFERENCE_SHA,"frozen independently measured original reference")
 reference=bind(REFERENCE/"observations.jsonl",REFERENCE_SHA)
 need(len(reference)==rr["observations"]["bytes"] and reference.endswith(b"\n"),"all original observation bytes")
 rows=[json.loads(x)for x in reference.splitlines()]
 cases=load(CASE_Q/"cases.py","clone143_frozen_case_generation","46a93322c8d0f72e4d8b0bdabf60e7b988cce34e87690876a2cc6699ddfe2631",bind)
 need([r["spec"]for r in rows]==cases.rows() and cases.digest(cases.rows())==CASES_SHA,"complete frozen1190 ordered premeasurement matrix")
 need(sum(r["status"]=="SUCCESS"for r in rows)==840 and sum(r["status"]=="REJECTED"for r in rows)==350
  and sum("gradient_second"in r for r in rows)==120,"complete original branch counts")
 return c,admit_view_reference(rows,bind),proof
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
