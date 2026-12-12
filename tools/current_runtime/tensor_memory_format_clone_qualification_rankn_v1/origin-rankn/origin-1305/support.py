#!/usr/bin/env python3
"""Complete physical source/build/reference admission for clone143."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
Q=ROOT/"tools/current_runtime/tensor_memory_format_clone_v2"
BUILD=B/"tensor-memory-format-clone1305-fixed-build-v2"
REFERENCE=B/"tensor-memory-format-clone1305-reference-v1"
VIEW_REFERENCE=B/"tensor-memory-format-clone1305-view-fields-reference-v1"
VIEW_REFERENCE_Q=ROOT/"tools/current_runtime/tensor_memory_format_clone_view_fields_reference_v1"
VIEW_REFERENCE_SHA="3de9191b26c227e799bbf7f7068705a63ea660a5ea006c01c34ab2555a9f7c77"
VIEW_REFERENCE_REPORT_SHA="7b13cc63e7f8ec7410ed972a4e98500a1ded1979f59669cd6d2cb4821355fb8f"
VIEW_REFERENCE_AUTHORITY_SHA="d33634f71ca99806013d9ea9e9c2521aa4fbe4b1fd0c762c9a850288b3f9c1ae"
VIEW_REFERENCE_CONTRACT_SHA="f865c66b5748c3af51f34a137c1b50a1f0ee5402b9b60dd490eea71f3cb69d87"
SOURCE=B/"tensor-memory-format-clone1305-draft-v2/aggregate.hepta"
SOURCE_SHA="57f7a4258627e27c4f78bcd15e3cc86068da43cace452e430206cfa35b08ec69"
NATIVE_SHA="86557777e1c4e7de9995d3b9938b1c1eecd11191bb1f599f114d9fc6d68694b8"
BUILD_SHA="90eef0da61e8607929b9a10fc3f2d3c85c237649ff61f613340f3911a0df4b42"
REPORT_SHA="c13111f323167c7d345692d08247151afce693d6cf11ce13e6b0679b6ff89618"
AUTHORITY_SHA="a46bfe60ff81b387e94db385e60d612da8ae22cc92c28e12c535f4ae13d47a23"
REFERENCE_SHA="954e995b1f16ad32873a6ba7da3245f7005eb03cafd1154b0071b9240b596a3b"
REFERENCE_REPORT_SHA="d5c62f5f49730aaf6246fc491c02d1788eb5254480c03d921640809e5abbb01e"
CASES_SHA="982e8f179fb236dc3d6fba94f1365869dcf3ce3c75cbe3444d1cb9010594428a"
PROJECT_SHA="cd3ab672ed548dc95184404a2ce5810d632f1e1d0463d17e3a30b5eddcdb6c9c"
SOURCE_CONTRACT_SHA="f587b77fe0567ccb45a51f9839bf2da905961780d753a611138de7b4554575fe"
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
 need(envelope["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1" and envelope["job_id"]=="1a26788f93d-10ced-b181","exact original fresh build job")
 t=unpack_tool(envelope["terminal"]);o=unpack_tool(envelope["output"])
 need(t["job_id"]==o["job_id"]==envelope["job_id"] and t["state"]=="succeeded" and t["exit_code"]==0
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["cancelled"] is t["timed_out"] is False,"actual authoritative successful fresh build")
 for ch,n in (("stdout",476),("stderr",0)):
  need(t["log_bytes"][ch]==dict(seen=n,stored=n) and t["log_synced"][ch] is True
   and t["log_truncated"][ch] is False and t["log_errors"][ch] is None,"complete durable original build logs")
  r=o[ch];need(r["offset"]==0 and r["next_offset"]==r["size"]==n and r["eof"] is True,"complete original build stream extent")
  raw=bytes.fromhex(r["bytes_hex"]);need(len(raw)==n and raw.decode()==r["text"],"exact original build log encoding")
 lines=o["stdout"]["text"].splitlines();need(len(lines)==2,"all original build log records")
 last=json.loads(lines[-1]);need(last["status"]=="PASS_CLONE1305_COMPLETE_SOURCE_AND_SINGLE_FRESH_BUILD_ONLY"
  and last["source_controls"]==26 and last["functions"]==1305 and last["units"]==26
  and last["native_sha256"]==NATIVE_SHA and last["build_sha256"]==BUILD_SHA,"actual emitted completion binds this image")
 return t
def contract(expected,bind=read):
 raw=bind(HERE/"source-contract.json",expected);c=json.loads(raw)
 need(c["schema"]=="heptatorch.clone143-native-qualification-source.v1"
  and c["source_sha256"]==SOURCE_SHA and c["functions"]==1305 and c["native_sha256"]==NATIVE_SHA
  and c["build_sha256"]==BUILD_SHA and c["reference_sha256"]==REFERENCE_SHA
  and c["cases_sha256"]==CASES_SHA and c["cases"]==1190 and c["success"]==840 and c["rejected"]==350
  and c["backward_calls"]==240 and c["single_fresh_build"] is True
  and c["two_cold_build_claimed"] is c["other_candidate_qualification_transferred"] is False
  and c["view_reference_sha256"]==VIEW_REFERENCE_SHA and c["view_reference_contract_sha256"]==VIEW_REFERENCE_CONTRACT_SHA
  and c["native_launch_enabled"] is False and c["native_hold_reason"]=="typed-detach-19-dtypes-4-5-6-refuse-in-frozen57f","exact qualification identity and scope")
 actual={str(x.relative_to(HERE))for x in HERE.rglob("*")if x.is_file()}
 need(actual==set(c["local_inputs"])|{"source-contract.json"},"complete local source census")
 for n,h in c["local_inputs"].items():bind(HERE/n,h)
 original=bind(HERE/"origin/replay.py","fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea")
 derived=bind(HERE/"physical_replay.py",c["local_inputs"]["physical_replay.py"])
 before=b'NATIVE="cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"'
 after=('NATIVE="'+NATIVE_SHA+'"').encode()
 need(original.count(before)==derived.count(after)==1 and derived.replace(after,before,1)==original,"entire original replay module identity-only inverse")
 gate=bind(HERE/"gate.py",c["local_inputs"]["gate.py"])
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
 need(completion["status"]=="PASS_CLONE1305_COMPLETE_SOURCE_AND_SINGLE_FRESH_BUILD_ONLY"
  and completion["functions"]==1305 and completion["units"]==26 and completion["source_controls"]==26
  and completion["production_refusals"]==52 and completion["whole_parent_inverse"] is True
  and completion["native_runtime_executed"] is completion["Torch_executed"] is completion["objects_reused"] is False,"full build/source-only completion")
 validate_build_authority(json.loads(bind(BUILD/"actual-terminal-and-output.json",AUTHORITY_SHA)))
 for path,row in completion["inputs"].items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"every complete executed input")
 build=json.loads(bind(BUILD/"native/build.json",BUILD_SHA))
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==1305 and build["units_planned"]==len(build["units"])==26
  and build["complete_core_bodies_matched"]==1305 and build["all_inputs_unchanged"] is True
  and build["objects_reused"] is build["result_executable_executed"] is build["runtime_qualified"] is False
  and build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA and build["link_exit"]==0,"complete fresh native build identity")
 for path,row in build["inputs"].items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"every compiler input physically reread")
 manifest=bind(BUILD/"native/manifest.json",build["manifest_sha256"])
 need(manifest==bind(BUILD/"partition/manifest.json",build["manifest_sha256"]),"exact actual partition copied into build")
 need(bind(BUILD/"native/runtime.hepta",SOURCE_SHA)==bind(SOURCE,SOURCE_SHA),"entire compiled runtime source")
 need(len(bind(BUILD/"native/heptatorch",NATIVE_SHA))==build["native_bytes"],"entire native image")
 for unit in build["units"]:
  need(unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0,"all native units actually succeeded")
  bind(BUILD/"native"/(unit["name"]+".hepta"),unit["source_sha256"])
  need(len(bind(BUILD/"native"/(unit["name"]+".o"),unit["object_sha256"]))==unit["object_bytes"],"complete original object")
 need(len(build["processes"])==27 and {r["name"]for r in build["processes"]}=={u["name"]for u in build["units"]}|{"link"},"26 compiler plus exact linker process")
 for row in build["processes"]:
  need(row["started"] is True and row["exit_code"]==0 and row["stdout_EOF"] is row["stderr_EOF"] is True and row["stderr_bytes"]==0,"actual tool process EOF and success")
  name=row["name"];path=BUILD/"native"/("heptatorch"if name=="link"else name+".o")
  need(len(bind(path,row["stdout_sha256"]))==row["stdout_bytes"],"all tool stdout whole bytes")
  need(len(bind(BUILD/"native"/(name+".stderr"),row["stderr_sha256"]))==0,"all original empty stderr")
 if "link" in {r["name"]for r in build["processes"]}:
  row=build["processes"][-1];need(row["name"]=="link" and len(bind(BUILD/"native/link.request.bin",row["input_sha256"]))==row["input_bytes"],"entire original link request")
 project=load(Q/"project.py","clone143_source_project",PROJECT_SHA,bind)
 bind(Q/"source-contract.json",SOURCE_CONTRACT_SHA)
 proof=project.verify_source(bind(SOURCE,SOURCE_SHA),bind=bind)
 need(proof["source_sha256"]==SOURCE_SHA and proof["functions"]==1305 and proof["whole_parent_byte_inverse"] is True
  and proof["native_execution_performed"] is proof["native_qualification_transferred"] is False,"full unchanged parent reconstruction")
 rr=json.loads(bind(REFERENCE/"report.json",REFERENCE_REPORT_SHA))
 need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY" and rr["cases"]==1190 and rr["counts"]==dict(success=840,rejected=350,backward=240)
  and rr["native_executed"] is rr["candidate_executed"] is False and rr["observations"]["sha256"]==REFERENCE_SHA,"frozen independently measured original reference")
 reference=bind(REFERENCE/"observations.jsonl",REFERENCE_SHA)
 need(len(reference)==rr["observations"]["bytes"] and reference.endswith(b"\n"),"all original observation bytes")
 rows=[json.loads(x)for x in reference.splitlines()]
 cases=load(Q/"cases.py","clone143_frozen_case_generation","46a93322c8d0f72e4d8b0bdabf60e7b988cce34e87690876a2cc6699ddfe2631",bind)
 need([r["spec"]for r in rows]==cases.rows() and cases.digest(cases.rows())==CASES_SHA,"complete frozen1190 ordered premeasurement matrix")
 need(sum(r["status"]=="SUCCESS"for r in rows)==840 and sum(r["status"]=="REJECTED"for r in rows)==350
  and sum("gradient_second"in r for r in rows)==120,"complete original branch counts")
 return c,admit_view_reference(rows,bind),proof
def require_native_launch(c):
 need(c["native_launch_enabled"] is True,"SOURCE_ONLY: full1190 awaits separately qualified typed-detach layer and new explicit source/build binding")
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
