#!/usr/bin/env python3
"""Strict complete source/build/reference admission for original2268 rankN core cases."""
from pathlib import Path
import hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];B=ROOT.parent;T=ROOT/"tools/current_runtime"
S=B/"tensor-rankn-geometry-draft-v1/source-v2";D=B/"tensor-rankn-geometry-draft-v1/native-build-v2"
SOURCE_SHA="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
PROJECT_SHA="d80b5a23317b74058e9dd5d72228af9d8efa51eb03d7cb6b6b0802e5821afcbd"
CONTRACT_SHA="6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9"
NATIVE_SHA="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
BUILD_SHA="3fc2972dfeab616675634434fe9d171e6894509b247e734533357774e24c1d73"
CASES_SHA="1c494960d5743f0d346459b938215bb4503d1aa3a4431ab811a835dacd5bb0a2"
REFERENCE=B/"rankn-geometry-alias-fixed-reference-v2"
REFERENCE_SHA="bc595f7dc2ad3848df4fa2de7b343d3ae4b706c4e51fa6d8d2530fbf626cee4d"
REFERENCE_REPORT_SHA="08296b1b69dd7f246e6e97d3d7a4b30a403aee8ca015d99dd81cbb4a455a3b13"
REF_Q=T/"tensor_rankn_geometry_alias_reference_v1"
REF_CONTRACT_SHA="8eea6f0ce3cda138f6a1734a155fef07a0f377f1477ef121971f5ab980f4456f"
COMMON_PATH=T/"nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
ORIGINAL_SUPPORT=T/"tensor_memory_format_clone_qualification_1317_v1/support.py"
ORIGINAL_SUPPORT_SHA="592a0d06c87848aee2da4f5b78a9f7cd8dd2e59c03a7de5538779c0712e9fcc2"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def original():
 raw=ORIGINAL_SUPPORT.read_bytes();need(sha(raw)==ORIGINAL_SUPPORT_SHA,"whole original unchanged transport/source helper")
 sp=importlib.util.spec_from_file_location("rankn_original_clone1317_support",ORIGINAL_SUPPORT);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m
 exec(compile(raw,str(ORIGINAL_SUPPORT),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
ORIGINAL=original()
read=ORIGINAL.read;dump=ORIGINAL.dump;unpack_tool=ORIGINAL.unpack_tool;load=ORIGINAL.load
def helpers(bind=read):
 bind(ORIGINAL_SUPPORT,ORIGINAL_SUPPORT_SHA);return ORIGINAL.helpers(bind)
def replay_custody(directory,custody,bind):return ORIGINAL.replay_custody(directory,custody,bind)
def contract(expected,bind=read):
 c=json.loads(bind(HERE/"source-contract.json",expected))
 need(c["schema"]=="heptatorch.rankn.original2268.qualification-source.v1"and c["source_sha256"]==SOURCE_SHA and c["functions"]==1347
  and c["native_sha256"]==NATIVE_SHA and c["build_sha256"]==BUILD_SHA and c["reference_sha256"]==REFERENCE_SHA
  and c["native_launch_enabled"] is True and c["qualification_transferred"] is False,"complete explicit qualification binding")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 derivation=json.loads(bind(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]))
 old=HERE.parent/"tensor_rankn_geometry_core_qualification_v1"
 need(derivation["original_directory"]==str(old),"explicit unchanged source framework origin")
 oc=json.loads(bind(old/"source-contract.json","e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de"))
 for name,h in oc["local_inputs"].items():bind(old/name,h)
 for name,row in derivation["mechanical"].items():
  text=bind(old/name,row["old_sha256"]).decode()
  need(text==row["original"],"complete unmodified original framework module")
  for edit in row["edits"]:
   need(text.count(edit["before"])==edit["count"],"exact complete-module transformation multiplicity")
   text=text.replace(edit["before"],edit["after"])
  need(text.encode()==bind(HERE/name,row["sha256"]),"complete mechanical framework inverse")
 for name,h in derivation["unchanged"].items():need(bind(HERE/name,h)==bind(old/name,h),"entire physical decoder/observer/source controls unchanged")
 need(c["cases"]==2268 and c["original_alias_roles"]==6804 and c["original_query_roles"]==27216 and c["original_zero_Storage_copy_roles"]==216
  and c["original_Version_mutations"]==2268 and c["original_release_events"]==9072 and c["noAD_only"]is True,"complete explicit original alias corpus roles")
 return c
def validate_authority(a,completion):
 need(a["job_id"]=="1a268369b3f-10ced-b8f1","actual unique independent cold")
 st,out=unpack_tool(a["status"]),unpack_tool(a["output"])
 need(st["job_id"]==out["job_id"]==a["job_id"]and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"] is st["output_durable"] is st["terminal_publication_confirmed"] is True and st["cancelled"] is st["timed_out"] is False,"actual successful durable H terminal")
 for k in("stdout","stderr"):
  r=out[k];raw=bytes.fromhex(r["bytes_hex"])
  need(r["offset"]==0 and r["eof"]is True and r["next_offset"]==r["size"]==len(raw)and r["text"].encode()==raw,"complete original H stream bytes")
  need(st["log_bytes"][k]==dict(seen=len(raw),stored=len(raw)) and st["log_synced"][k]is True and st["log_truncated"][k]is False and st["log_errors"][k]is None,"complete durable H logs")
 need(out["stderr"]["size"]==0 and json.loads(out["stdout"]["text"].splitlines()[-1])==completion,"whole successful emitted cold report")
def admit(expected,bind=read):
 c=contract(expected,bind)
 completion=json.loads(bind(D/"report.json","0741f20b643415853159c0dcd02de5487770a7756da28407dd224a7ee0f2e3f4"))
 need(completion["status"]=="PASS_RANKN1347_DRAFT_OWN_COLD_ONLY"and completion["functions"]==1347 and completion["units"]==26
  and completion["all_actual_compiler_linker_processes_passed"] is completion["whole_original_parent_admission"] is completion["whole_previous1317_byte_inverse"] is completion["all_inputs_unchanged"] is True
  and completion["runtime_executed"] is completion["parent_native_qualification_transferred"] is completion["objects_reused"] is False,"complete SOURCE_BUILD_ONLY completion")
 validate_authority(json.loads(bind(D/"actual-authority-raw-v1.json","d11286e3d57479e29e643c4c89c7cfc36caee8644775f7d89947d6f75c61f4e3")),completion)
 bind(B/"continuation-inputs/run-rankn1347-own-draft-cold-v2.py","4b2a4bdd03ad0feb3270183b8a00272d6984a1e0089dee31dd9fd413082d87f2")
 inventory=json.loads(bind(D/"input-inventory.json","db4b773492a0e74346cd206cb925efb312f278b943cbed9784480a02e221428b"))
 need(len(inventory)==254,"complete executed cold input census")
 for path,row in inventory.items():need(len(bind(Path(path),row["sha256"]))==row["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"all physical cold input bytes and modes")
 build=json.loads(bind(D/"cold/build.json",BUILD_SHA))
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==build["complete_core_bodies_matched"]==1347 and build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA
  and build["units_planned"]==len(build["units"])==26 and build["link_exit"]==0 and build["all_inputs_unchanged"]is True
  and build["objects_reused"] is build["result_executable_executed"] is build["runtime_qualified"] is False,"entire actual own native build")
 for path,row in build["inputs"].items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"entire actual compiler inputs")
 need(bind(D/"cold/manifest.json",build["manifest_sha256"])==bind(D/"partition/manifest.json",build["manifest_sha256"]),"whole actual partition identity")
 need(bind(D/"cold/runtime.hepta",SOURCE_SHA)==bind(S/"aggregate.hepta",SOURCE_SHA),"entire compiled source")
 need(len(bind(D/"cold/heptatorch",NATIVE_SHA))==build["native_bytes"]==5795840,"whole actual executable")
 for u in build["units"]:
  need(u["compiler_exit"]==u["compiler_stderr_bytes"]==0,"all26 actual compilers passed")
  bind(D/"cold"/(u["name"]+".hepta"),u["source_sha256"]);need(len(bind(D/"cold"/(u["name"]+".o"),u["object_sha256"]))==u["object_bytes"],"whole compiled objects")
 need(len(build["processes"])==27 and {p["name"]for p in build["processes"]}=={u["name"]for u in build["units"]}|{"link"},"all actual compiler/linker processes")
 for p in build["processes"]:
  need(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"] is p["stderr_EOF"] is True and p["stderr_bytes"]==0,"tool process success and both EOF")
  need(len(bind(D/"cold"/("heptatorch"if p["name"]=="link"else p["name"]+".o"),p["stdout_sha256"]))==p["stdout_bytes"],"every complete tool stdout")
  need(bind(D/"cold"/(p["name"]+".stderr"),p["stderr_sha256"])==b"","every complete stderr")
 link=build["processes"][-1];need(link["name"]=="link"and len(bind(D/"cold/link.request.bin",link["input_sha256"]))==link["input_bytes"],"complete link request")

 project=load(S/"project.py","rankn_core_source_project",PROJECT_SHA,bind)
 sc=json.loads(bind(S/"source-contract.json",CONTRACT_SHA))
 need(sc["native_executed"] is sc["native_qualification_transferred"] is False,"explicit source-only contract")
 candidate=bind(S/"aggregate.hepta",SOURCE_SHA);proof=project.verify_source(candidate,bind)
 need(proof==json.loads(bind(D/"complete-source-admission.json","1f5a391605f6a48981f0a3d9acb5ca51ea469bac89f03cb31022d3162516f648"))and proof["source_sha256"]==SOURCE_SHA and proof["functions"]==1347 and proof["source_contract_sha256"]==CONTRACT_SHA,"whole source proof equals actual cold")
 need(proof["previous_functions"]==1317 and proof["whole_previous_parent_byte_inverse"]is True and proof["all1308_other_previous_functions_unchanged"]is True and len(proof["changed_previous_functions"])==9 and len(proof["added_previous_functions"])==30 and proof["native_qualification_transferred"] is proof["rankn_autograd_qualified"] is False,"complete rankN source inverse and explicit unqualified domains")
 previous=project.recover_previous(candidate)
 prior=load(B/"is-set-to1317-draft-v1/source-v1/project.py","rankn_core_original1317","1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26",bind)
 need(previous==bind(B/"is-set-to1317-draft-v1/source-v1/aggregate.hepta","f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"),"whole previous1317 actual source")
 admitter=load(B/"continuation-inputs/admit-retaintrue-math1300-source-v1.py","rankn_core_complete_original1300","d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb",bind)
 parent,pp=admitter.admit(bind)
 need(parent==prior.recover_parent(previous)and pp==json.loads(bind(D/"complete-parent-admission.json","4192b268d99aa643cd4adabe08de69ae8216b664e027f0970bb005d45bb0a78d")),"fresh complete original1300 admission")

 rc=json.loads(bind(REF_Q/"reference-contract.json",REF_CONTRACT_SHA))
 for name,h in rc["local_inputs"].items():bind(REF_Q/name,h)
 rr=json.loads(bind(REFERENCE/"report.json",REFERENCE_REPORT_SHA));obs=bind(REFERENCE/"observations.jsonl",REFERENCE_SHA)
 need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["cases"]==2268 and rr["counts"]==dict(success=2268,rejected=0,query_calls=27216,copy_calls=216,alias_calls=6804,version_mutations=2268,release_events=9072)and rr["native_executed"] is rr["candidate_executed"] is False and rr["observations"]==dict(bytes=len(obs),sha256=REFERENCE_SHA),"whole independently executed reference")
 need(obs.endswith(b"\n"),"complete reference JSONL");rows=[json.loads(x)for x in obs.splitlines()]
 cases=load(REF_Q/"cases.py","rankn_core_frozen_cases",rc["local_inputs"]["cases.py"],bind);specs=cases.rows()
 need([r["spec"]for r in rows]==specs and len(rows)==2268 and cases.digest(specs)==rc["cases_sha256"],"every original case and order")
 need(all(r["status"]=="SUCCESS"and len(r["observations"])==12 and len(r["aliases"])==3 and len(r["releases"])==4 and len(r["copies"])==(1 if r["spec"]["storage_elements"]==0 else 0) for r in rows),"all original alias/query/mutation/copy/release roles")
 return c,rows,proof
