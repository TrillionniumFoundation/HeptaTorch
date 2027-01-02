#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==9492 and hashlib.sha256(_RAW).hexdigest()=='433a0f7f2bde9abcb799ae375d32212087752f81134e8d091bc540c8d8e3c0d3'
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

import zlib
def stage_result(a,stage):
 base=a.root/stage
 sr,row=read(base/"CI_STAGE_REPORT.json");s=parse(sr)
 need(s["schema"]=="heptatorch.integrated240d4341.full65-ci.actual-aggregate-stage.v1"and s["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and s["stage"]==stage and s["head"]==a.head and s["run_id"]==a.run_id and s["attempt"]==1 and s["exit_code"]==0,"same actual aggregate stage terminal")
 need(s["aggregate_MemoryMax_verified"]is True and s["all_final_inputs_unchanged"]is True and s["elapsed_seconds"]<=600 and s["native_application_executed"]is False,"entire original stage resource and scope")
 same(s["original14_limits"],LIMITS,"whole original14 caps")
 request=parse(read(base/"REQUEST.json")[0]);before=parse(read(base/"CGROUP_BEFORE.json")[0]);after=parse(read(base/"CGROUP_AFTER.json")[0])
 same(s["actual_cgroup_before"],before,"complete actual initial cgroup");same(s["actual_cgroup_after"],after,"complete actual final cgroup")
 unit="heptatorch-integrated240d4341-"+stage+"-"+a.run_id+"-1"
 need(s["unit"]==request["unit"]==unit and before["root"]==after["root"]and before["root"].endswith("/"+unit+".service")and before["pid"]==after["pid"],"one real independent stage cgroup")
 for cg in(before,after):
  need(cg["raw_values"]["memory.max"].strip()=="4294967296"and int(cg["raw_values"]["memory.peak"])<=4294967296 and int(cg["raw_values"]["memory.current"])<=4294967296 and cg["raw_values"]["cpu.max"].split()[0]=="max","same complete original actual aggregate limits")
  need([int(x)for x in cg["raw_values"]["cgroup.procs"].split()]==[cg["pid"]],"actual parent-only endpoints")
 for k in("max","oom","oom_kill","oom_group_kill"):need(before["events"].get(k,0)==after["events"].get(k,0),"no original aggregate memory event")
 same(request["source"],SOURCE,"same exact stage source");same(request["profile"],PROFILE,"same exact stage profile")
 same(request["limits"],{"wall":600,"per_native_tool_wall":120,"MemoryMax":4294967296,"RLIMIT_AS":4294967296,"RLIMIT_CPU":None,"nice":0 if stage=="native"else 19},"unchanged original complete stage policy")
 log=a.root/"launch-log"
 need(read(log/(stage+".exit-code"))[0]==b"0\n"and not read(log/(stage+".stderr"))[0],"actual systemd wait zero exit and stderr")
 output=read(log/(stage+".stdout"))[0];lines=output.splitlines();need(len(lines)==2 and all(lines),"complete original observer and actual wrapper stdout")
 original_summary,wrapper_summary=[parse(x)for x in lines]
 need(wrapper_summary["stage"]==stage and wrapper_summary["status"]==s["status"],"actual wrapper stdout stage status")
 same(wrapper_summary["report"],pin(sr),"actual wrapper report stdout pin")
 rp=a.root/"native/result/REPORT.json"if stage=="native"else a.root/"machine-controls/result/REPORT.json"
 ob,op=read(rp);o=parse(ob);same(s["original_report"],pin(ob),"complete unchanged original observer report")
 need(short(original_summary["report"])==short(op)and original_summary["status"]==o["status"],"complete actual original observer stdout")
 need(o["elapsed_seconds"]<=600,"original whole stage wall")
 return s,o,pin(sr),pin(ob)
def main():
 a=args(("run-id","attempt"));need(a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one original first-push result")
 bounded(90,120,2147483648);start=time.monotonic();cpu=time.process_time()
 out=a.root/"final";out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.integrated240d4341.full65-ci.final.v1","status":"FAIL","head":a.head,"run_id":a.run_id,"attempt":1,"native_application_executed":False,"runtime_qualified":False,"full_PyTorch_rewrite_complete":False,"historical_execution_inherited":False}
 try:
  manifest,mh=checkout(a);entry,context,_=package(a)
  general=["--repo",str(a.repo),"--root",str(a.root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head]
  checks={}
  checks["preflight"]=preceding_process(a,"preflight-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"CHECK_PREFLIGHT.py"),*general],60,90,536870912,"PASS_COMPLETE_INPUTS_PYTHON_BASH_AND_CONTROL_INVERSES")
  checks["source_restore"]=preceding_process(a,"source-restore-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"frozen/RESTORE_CURRENT_SOURCE.py"),"--capsule",str(a.repo/PREFIX/"source-capsule"),"--index",str(a.repo/PREFIX/"frozen/SOURCE_CAPSULE_INDEX.json"),"--index-bytes",str(FIXED["SOURCE_CAPSULE_INDEX.json"]["bytes"]),"--index-sha256",FIXED["SOURCE_CAPSULE_INDEX.json"]["sha256"],"--output",str(a.root/"source")],60,90,536870912,"PASS_COMPLETE113_SOURCE_AND_ENTRY_BYTE_EXACT")
  checks["tools"]=preceding_process(a,"tool-restore-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"frozen/RESTORE_FIXED_TOOL_INPUTS.py"),"--capsule",str(a.repo/PREFIX/"tool-capsule"),"--index",str(a.repo/PREFIX/"frozen/TOOL_INPUTS_INDEX.json"),"--index-bytes",str(FIXED["TOOL_INPUTS_INDEX.json"]["bytes"]),"--index-sha256",FIXED["TOOL_INPUTS_INDEX.json"]["sha256"],"--output",str(a.root/"tool-restore")],60,90,536870912,"PASS_FIVE_FIXED_TOOL_AND_HEADER_INPUTS_BYTE_EXACT")
  checks["source"]=preceding_process(a,"source-process",["/usr/bin/python3","-I","-S","-B",str(a.root/"source/ENTRY.py"),"--package",str(a.root/"source/package"),"check"],10,15,268435456,"PASS_COMPLETE110_SOURCE_ONLY")
  restores={}
  for name,path,status in(("source_restore","source/RESTORE_REPORT.json","PASS_COMPLETE113_SOURCE_AND_ENTRY_BYTE_EXACT"),("tools","tool-restore/RESTORE_REPORT.json","PASS_FIVE_FIXED_TOOL_AND_HEADER_INPUTS_BYTE_EXACT")):
   b,row=read(a.root/path);need(parse(b)["status"]==status,"actual entire restore report");restores[name]=row
  ns,no,np,nop=stage_result(a,"native");ms,mo,mp,mop=stage_result(a,"machine")
  need(no["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and no["exit_code"]==0 and no["stdout_EOF"]is True and no["stderr_EOF"]is True and no["whole_inputs_after_equal"]is True and not no["cleanup_actions"],"actual complete original native observer")
  need(mo["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and mo["units_decoded"]==64 and mo["all_inputs_unchanged"]is True and mo["all14_limits_unchanged"]is True and mo["all64_machine_frames_decoded"]is True and mo["all64_call_matrices_recomputed"]is True and mo["whole_stack_longest_path_recomputed"]is True and mo["complete_actual_header_HIA_model_replayed"]is True,"all original entire machine gates")
  cold=a.root/"native/result/cold";br,_=read(cold/"build.json",no["build"]);b=parse(br);ib,ip=read(cold/"heptatorch",no["products"]["image"])
  need(len(ib)<=LIMITS["image_bytes"]and b["objects_reused"]is False and b["all_inputs_unchanged"]is True and len(b["units"])==64 and len(b["processes"])==65,"fresh complete64 plus one link and image cap")
  same(b["limits"],LIMITS,"unchanged original build limits")
  same(short(ip),EXPECTED_IMAGE,"entire deterministic240d fresh image")
  need(all(b[k]==v for k,v in COUNTS.items())and b["complete_core_bodies_matched"]==4671 and b["source_sha256"]==SOURCE["sha256"],"all exact original source population")
  same(b["processes"],no["products"]["actual_tool_processes"],"every original compiler/linker process record")
  for process in b["processes"]:need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True and not process.get("timed_out",False)and process["elapsed_seconds"]<=120 and process["stderr_bytes"]==0,"every actual original120second process terminal")
  need(short(mo["native"])==short(ip)and short(mo["original65"])==short(pin(br))and short(mo["actual_local65_report"])==short(nop),"native entire machine original role join")
  proofpath=a.root/"machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib"
  packed,pp=read(proofpath,mo["complete_machine_proof"]["compressed"])
  decoded_cap=134217728;need(mo["complete_machine_proof"]["decoded"]["bytes"]<=decoded_cap,"original complete machine proof bounded decode")
  d=zlib.decompressobj();raw=d.decompress(packed,decoded_cap+1)
  need(len(raw)<=decoded_cap and d.eof and not d.unused_data and not d.unconsumed_tail,"entire original machine proof zlib checksum EOF")
  same(short(pin(raw)),short(mo["complete_machine_proof"]["decoded"]),"entire original proof byte identity")
  proof=parse(raw)
  need(len(proof["units"])==64 and proof["all64_call_matrices_recomputed"]is True and proof["all64_machine_frames_decoded"]is True,"all64 full machine proof")
  same(proof["original_processes"],b["processes"],"all65 exact proof process records");same(proof["original_limits"],LIMITS,"all14 exact proof limits")
  need(short(proof["native"])==short(ip)and short(proof["original_build"])==short(pin(br)),"whole proof and actual image/build")
  cp,cr=read(a.root/"machine-controls/COMPLETE_IMPORTED_CALL_CENSUS.json");census=parse(cp)
  need(len(census["all64"])==64 and census["counts"]==mo["expected_source_counts"]and sum(x["imported_call_occurrences"]for x in census["all64"])==mo["imported_call_occurrences"],"complete source-owned imported-call population")
  same(mo["original_limits"],LIMITS,"complete machine original caps")
  need(mo["imported_call_occurrences"]==EXPECTED_IMPORTED_CALLS,"all27476 actual imported calls")
  need(mo["stack"]["required_stack_bytes"]<=LIMITS["stack_bytes"],"actual entire original call-path stack")
  entry.recheck(context);recheck();used=time.process_time()-cpu;elapsed=time.monotonic()-start
  need(used<=90 and elapsed<=120,"whole final readback original independent budget")
  report.update(status="PASS_NEW_COMPLETE64_PLUS_LINK_AND_ORIGINAL_MACHINE64_WITH_ACTUAL_CGROUPS",manifest=mh,source=SOURCE,profile=PROFILE,source_counts=COUNTS,original14_limits=LIMITS,preceding_processes=checks,restore_reports=restores,native_stage=np,machine_stage=mp,original_native_report=nop,original_machine_report=mop,build=pin(br),image=ip,complete_machine_proof={"compressed":pp,"decoded":pin(raw)},import_census=cr,compiled_objects=64,linked_images=1,decoded_objects=64,actual_all65_terminal_EOF_verified=True,complete_original_header_and_stack_proof=True,all_final_whole_inputs_unchanged=True,CPU_seconds=used,wall_seconds=elapsed)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 finally:put(out/"REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
