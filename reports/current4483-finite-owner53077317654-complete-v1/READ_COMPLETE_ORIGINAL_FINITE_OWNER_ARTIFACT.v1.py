#!/usr/bin/env python3
"""Read one completed original finite-Owner artifact; never execute its model."""
import ast,base64,binascii,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-finite-owner53077317654-whole-read-v1")
ZIP=Path("/workspace/scratch/d5c0a953b5f8/source-finite-owner53077317654-custody-v1/current4483-fixed-finite-owner-complete-53077317654-1.zip")
EXPECTED={"bytes":15186730,"sha256":"f1c5186a9c385343a65de025039ae39efa011e961269cbf0294a674308946486"}
SOURCE_ZIP={"bytes":11902703,"sha256":"e0ec76fffad7ba766e978e5aa7c9b1c9781dc04aa87ab7cdf93e0c470dded490"}
PACKAGE={"bytes":32557,"sha256":"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747"}
ACTION_CONTROLLER={"bytes":22142,"sha256":"4166dd1f04b82176b3bc97a5e26b4409ce0d8165b4520ab028c7bcee4dbbd2e6"}
CAPTURE={"bytes":11033,"sha256":"58b2990adc5ab492e8c8ad8941abd81f407e4c20359a09e2312c8a42bd252476"}
RUNTIME={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
RUN="53077317654";HEAD="f73a8615bad75b65dc6015b078ecaee2f55d4c03"
UNIT="heptatorch-current4483-finite-owner-"+RUN+"-1.service"
PREFIX="preparation/composition/package/"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 out={}
 for k,v in rows:need(k not in out,"unique JSON key");out[k]=v
 return out
def doc(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite JSON")))
def entity(s):return {"device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"bytes":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
def emit(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 a=path.lstat();again=path.read_bytes();b=path.lstat()
 need(entity(a)==entity(b)and again==raw and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"entire new independent ordinary output")
 return {"path":str(path),**pin(raw),"git_blob_sha":gid(raw),"entity":entity(a),"whole_EOF":True}
def archive(raw,expected_count,expected_total,emit_body):
 need(raw[-22:-18]==b"PK\x05\x06","one exact final ZIP EOCD without suffix")
 disk,cd_disk,n_disk,n_total,cd_size,cd_offset,comment=struct.unpack_from("<4H2LH",raw,len(raw)-18)
 need((disk,cd_disk,n_disk,n_total,comment)==(0,0,expected_count,expected_count,0)
      and cd_offset+cd_size==len(raw)-22,"complete single-disk central directory")
 rows=[];ranges=[];total=0
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  infos=z.infolist();need(len(infos)==expected_count and len({i.filename for i in infos})==expected_count,"all original member identities")
  for info in infos:
   p=Path(info.filename)
   need(not p.is_absolute()and str(p)==info.filename and all(s not in ("",".","..")for s in p.parts)
        and "\\"not in info.filename and "\0"not in info.filename and not info.is_dir(),"normalized ordinary relative ZIP member")
   need(not info.flag_bits&1 and info.compress_type in(0,8)and not stat.S_ISLNK(info.external_attr>>16),"no encrypted or symlink members")
   h=info.header_offset
   need(raw[h:h+4]==b"PK\x03\x04","complete local ZIP header")
   flags,method=struct.unpack_from("<HH",raw,h+6)
   need(flags==info.flag_bits and method==info.compress_type,"local/central method and flags")
   name_len,extra_len=struct.unpack_from("<HH",raw,h+26)
   start=h+30+name_len+extra_len;end=start+info.compress_size
   need(0<=h<start<=end<=cd_offset and 0<=info.file_size<=expected_total,"bounded complete member")
   name=raw[h+30:h+30+name_len].decode("utf-8"if flags&0x800 else "cp437")
   need(name==info.filename,"complete local/central path equality")
   compressed=raw[start:end]
   if method==8:
    d=zlib.decompressobj(-15);body=d.decompress(compressed,info.file_size+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete sole raw-deflate stream")
   else:body=compressed
   need(len(body)==info.file_size and binascii.crc32(body)&0xffffffff==info.CRC and z.read(info)==body,"entire member size/CRC and independent ZIP reader")
   rows.append({"name":name,**pin(body),"git_blob_sha":gid(body),"CRC32":format(info.CRC,"08x"),
                "compressed_bytes":info.compress_size,"local_header_offset":h,"body_offset":start,"body_end":end,"whole_EOF":True})
   ranges.append((h,end));total+=len(body);need(total<=expected_total,"complete decoded byte bound")
   emit_body(name,body)
 need(total==expected_total and all(a[1]<=b[0]for a,b in zip(sorted(ranges),sorted(ranges)[1:])),"all complete bytes and nonoverlapping member bodies")
 return rows
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90)
 started=time.monotonic();cpu=time.process_time();out=ROOT/"actual-whole-read-v1";out.mkdir(mode=0o700,parents=True,exist_ok=False)
 before=ZIP.lstat();raw=ZIP.read_bytes();after=ZIP.lstat()
 need(entity(before)==entity(after)and stat.S_ISREG(after.st_mode)and after.st_nlink==1 and pin(raw)==EXPECTED,"whole original artifact and current observed entity")
 bodies={};local={}
 def save(name,body):
  bodies[name]=body;local[name]=emit(out/"members"/name,body)
 rows=archive(raw,40,31463493,save)
 inventory=doc(bodies["COMPLETE_OUTPUT_INVENTORY.json"])
 need(inventory["file_count"]==39 and inventory["total_bytes"]==31447983
      and inventory["inventory_self_excluded_to_avoid_circular_hash"]is True
      and inventory["all_files_complete_EOF_and_SHA256"]is True
      and inventory["capture_status"]=="CAPTURED_COMPLETE_SUCCESSFUL_FINITE_OWNER_COMPONENT","entire original successful capture census")
 observed={r["name"]:r for r in inventory["files"]}
 need(len(observed)==39 and set(observed)==set(bodies)-{"COMPLETE_OUTPUT_INVENTORY.json"},"every original captured role")
 for name,r in observed.items():
  need(r["whole_EOF"]is True and pin(bodies[name])=={k:r[k]for k in("bytes","sha256")}
       and type(r["nine_fields"])is list and len(r["nine_fields"])==9 and r["nine_fields"][6]==len(bodies[name]),
       "whole original member bytes/pin and nine-field record")
 request=doc(bodies["UNIT_REQUEST.json"]);wait=doc(bodies["UNIT_WAIT.json"]);terminal=doc(bodies["TERMINAL_CAPTURE.json"])
 summary=doc(bodies["actual/REPORT.json"]);component=doc(bodies["actual/component/REPORT.json"]);model=doc(bodies["actual/component/model/REPORT.json"])
 need(pin(bodies["actual/inputs/EXECUTED_ACTIONS_CONTROLLER.py"])==ACTION_CONTROLLER and summary["controller"]==ACTION_CONTROLLER
      and pin(bodies["EXECUTED_COMPLETE_CAPTURE.py"])==CAPTURE,"entire published Actions and v4 capture controllers")
 capture_source=bodies["EXECUTED_COMPLETE_CAPTURE.py"].decode();tree=ast.parse(capture_source)
 selected=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="bind_actual_roles"]
 need(len(selected)==1,"one full original pure role binder")
 binder_raw=(ast.get_source_segment(capture_source,selected[0])+"\n").encode()
 pure={"json":json,"need":need,"FIXED_CONTROLLER":ACTION_CONTROLLER};exec(compile(binder_raw,"original_capture.bind_actual_roles","exec"),pure)
 message=doc(bodies["UNIT.stdout"]);original_root=Path(message["report"]["path"]).parent.parent
 repo=request["argv"][request["argv"].index("--repo")+1]
 report_row={k:observed["actual/REPORT.json"][k]for k in("bytes","sha256","nine_fields","whole_EOF")}
 binding=pure["bind_actual_roles"](original_root,UNIT,request,wait,bodies["UNIT.stdout"],bodies["UNIT.stderr"],summary,report_row,
  {"GITHUB_RUN_ID":RUN,"GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":HEAD,"GITHUB_WORKSPACE":repo})
 need(terminal["complete_role_binding"]==binding and terminal["wait"]==wait
      and terminal["status"]=="CAPTURED_COMPLETE_SUCCESSFUL_FINITE_OWNER_COMPONENT"
      and terminal["unit"]==UNIT and terminal["manager_exit_code"]==0 and terminal["manager_error"]is None,"entire original terminal role binding")
 for role,name in(("request_pin","UNIT_REQUEST.json"),("wait_pin","UNIT_WAIT.json"),("unit_stdout_pin","UNIT.stdout"),("unit_stderr_pin","UNIT.stderr")):
  need(terminal[role]=={k:observed[name][k]for k in("bytes","sha256","nine_fields","whole_EOF")},"complete terminal original entity role "+role)
 need(terminal["unit_stdout_EOF_after_wait"]is True and terminal["unit_stderr_EOF_after_wait"]is True,
      "actual successful wait followed by both EOF observations")
 observations=summary["actual_cgroup_observations"]
 need(len(observations)==2 and observations[0]["pid"]==observations[1]["pid"] and observations[0]["uid"]==observations[1]["uid"]==1001,
      "two actual same-process/source-user observations")
 usage=[];peaks=[]
 for observation in observations:
  path="/system.slice/"+UNIT;props=observation["properties"];kernel=observation["kernel_files"]
  need(observation["unit"]==UNIT and observation["path"]==path and observation["proc_self_cgroup"]=="0::"+path+"\n"
       and observation["manager_exit"]==0 and observation["manager_stderr"]=="","actual own unified cgroup and manager observation")
  need(dict(line.split("=",1)for line in observation["manager_stdout"].splitlines())==props,"whole actual systemd properties")
  for k,v in {"RuntimeMaxUSec":"2min","MemoryMax":"2147483648","LimitCPU":"90","LimitAS":"2147483648","User":"runner","KillMode":"control-group","ControlGroup":path,"MainPID":str(observation["pid"]),"ExecMainPID":str(observation["pid"]),"MemoryAccounting":"yes","ActiveState":"active","SubState":"running"}.items():
   need(props[k]==v,"original actual resource property "+k)
  need(props["InvocationID"]==observations[0]["properties"]["InvocationID"]and len(props["InvocationID"])==32,"same actual invocation")
  need(kernel["memory.max"]=="2147483648\n"and kernel["pids.current"]=="1\n","kernel aggregate limit and one live process")
  events=dict(line.split()for line in kernel["memory.events"].splitlines());need(events["oom"]==events["oom_kill"]=="0","no actual aggregate OOM")
  peak=int(kernel["memory.peak"]);current=int(kernel["memory.current"])
  need(0<=current<=peak<=2147483648,"actual aggregate memory stays within original limit");peaks.append(peak)
  stats=dict(line.split()for line in kernel["cpu.stat"].splitlines());use=int(stats["usage_usec"]);need(use<=90000000,"actual aggregate CPU usage within original90s");usage.append(use)
  for ancestor in observation["ancestors"]:
   if ancestor["cpu.max"]is not None:need(ancestor["cpu.max"]=="max 100000\n","complete observed ancestor CPU limit")
 need(usage[0]<=usage[1]and peaks[0]<=peaks[1],"ordered actual CPU and memory observations")
 need(0<summary["actual_CPU_seconds_including_observation_children"]<=90 and 0<summary["actual_elapsed_seconds"]<=120,
      "measured complete actual CPU and wall")
 need(summary["actual_new_ci_aggregate_cgroup_observed_and_bound"]is True and summary["component_main_executed_once"]is True
      and summary["original_component_aggregate_admission_field_retained_false"]is True,"new wrapper records its own actual cgroup without rewriting component scope")
 clean=terminal["actual_original_cgroup_cleanup"]
 need(clean["kind"]=="original_cgroup_observed_absent_after_successful_wait"and clean["path"]==observations[0]["path"]
      and clean["explicit_directory_lstat_not_found"]is True and clean["manager_retired"]is True
      and terminal["manager_properties"]["LoadState"]=="not-found"and terminal["manager_properties"]["ActiveState"]=="inactive",
      "original actual cgroup retirement observed after exact wait")
 for value in(summary,component,terminal):
  for field in("Core_gate_grant_issued","native_executed","runtime_qualified"):need(value[field]is False,"original finite-only boundary "+field)
  need(value["full_SOURCE_admission"]is None,"original SOURCE admission stays null")
 need(component["status"]=="PASS_NEW_LOCAL_CURRENT4483_FINITE_OWNER_COMPONENT"and component["aggregate_cgroup_admission"]is False
      and component["historical_current64_physical_identity_inherited"]is False and component["missing_eight_historical_guard_outputs_used"]is False
      and component["current64_guard_main_executed"]is False and component["bridge_main_executed"]is False,"original component boundary unchanged")
 need(component["limits"]["actual_RLIMIT_CPU"]==[90,90]and component["limits"]["actual_RLIMIT_AS"]==[2147483648,2147483648]
      and component["CPU_seconds"]<=90 and component["elapsed_seconds"]<=120,"original finite component resource records")
 need(component["original_model_report"]==model and doc(bodies["actual/component/MODEL.stdout"])==model
      and bodies["actual/component/MODEL.stderr"]==bodies["actual/FINITE_COMPONENT.stderr"]==b"","complete actual finite result and streams")
 pop=summary["original_model_populations"]
 need({k:pop[k]for k in("entries","headers","truncated_prefixes","actual_mutants","normal","adversarial","maximum_aliases","pages","descriptor_words","journal_bytes")}==
      dict(entries=52,headers=7,truncated_prefixes=96,actual_mutants=2,normal=48,adversarial=4,maximum_aliases=65536,pages=256,descriptor_words=65535,journal_bytes=529472),"all original finite populations")
 need(model["status"]=="PASS_EXPLICIT_SOURCE_AND_CUT_MODELS"and model["entry_cases"]==52 and model["header_admitted_edge_cases"]==7
      and model["truncated_prefixes"]==96 and model["actual_mutants_rejected"]==2 and model["whole_wrapper_cases"]==48
      and model["adversarial_scratch_cases"]==4,"all actual original model results")
 packed=bodies["actual/component/model/COMPLETE_PROOF.json.zlib"];want=model["proof"]
 need(pin(packed)==want["compressed"]and 0<want["decoded"]["bytes"]<=134217728,"entire original bounded proof descriptor")
 d=zlib.decompressobj();decoded=d.decompress(packed,want["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""and pin(decoded)==want["decoded"]==component["complete_proof_inverse"],"whole original proof inverse and EOF")
 proof=doc(decoded);need(len(proof["entry_cases"])==52 and len(proof["header_cases"])==7 and len(proof["truncated_prefixes"])==96
  and len(proof["mutants"])==2 and all(x["detected"]is True for x in proof["mutants"]),"whole original proof population and both actual mutants")
 need(proof["maximum"]==model["maximum"]and proof["maximum"]["all_three_buffers_restore_exactly"]is True
      and proof["maximum"]["interpreted_steps"]==2097934,"entire actual maximum restoration proof")
 need(proof["modeled_word_primitives"]==pop["word_primitives"]and len(proof["modeled_word_primitives"])==7
      and proof["explicit_query_root_cuts"]==pop["Query_root_cuts"]and len(proof["explicit_query_root_cuts"])==4,"all explicit seven word and four Query cut boundaries")
 for key,name in(("runtime","actual/inputs/runtime.hepta"),("new","actual/component/inputs/owners-current.hepta"),("old","actual/component/inputs/owners-canonical.hepta")):
  need(pin(bodies[name])==proof["inputs"][key],"entire actual original model source input "+key)
 need(proof["inputs"]["runtime"]==RUNTIME,"exact917d input remains separate from later source candidates")
 derivation=component["original_model_derivation"];old=bodies["actual/inputs/controls/ORIGINAL_QUERY_JOURNAL_BULK_IO.py"];new=bodies["actual/inputs/controls/CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py"]
 need(pin(old)==derivation["before"]and pin(new)==derivation["after"]and len(derivation["exact_edits"])==2,"complete original two-edit model derivation")
 forward=old
 for e in derivation["exact_edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode()
  need(forward.count(a)==1 and forward.index(a)==e["offset"],"unique full original exact model edit")
  forward=forward.replace(a,b,1)
 need(forward==new,"all actual model bytes forward")
 for e in reversed(derivation["exact_edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(forward.count(b)==1,"unique model inverse");forward=forward.replace(b,a,1)
 need(forward==old,"all original cases and VM bytes restored by complete two-edit inverse")
 scope=doc(bodies["actual/component/COMPLETE_FINITE_MODEL_BODY_SCOPE.json"])
 need(scope["modeled_word_primitives"]==proof["modeled_word_primitives"]and scope["explicit_query_root_cuts"]==proof["explicit_query_root_cuts"]
      and scope["full_SOURCE_admission"]is None and scope["whole_Owner_semantic_equivalence"]is None,"unchanged finite body scope")
 body_rows=scope["complete_body_rows"]
 for row in body_rows:
  body=row["whole_utf8"].encode();need(pin(body)==row["source"],"whole finite-scope body pin")
  need(any(source.count(body)==1 for source in(bodies["actual/inputs/runtime.hepta"],bodies["actual/component/inputs/owners-current.hepta"],bodies["actual/component/inputs/owners-canonical.hepta"])),"finite body comes from an entire actually used source")
 proof_row=emit(out/"COMPLETE_ORIGINAL_FINITE_MODEL_PROOF.json",decoded)
 inventory_raw=(ROOT/"EXPECTED_COMPLETE_PACKAGE.json").read_bytes();need(pin(inventory_raw)==PACKAGE,"entire fixed current112 inventory")
 package=doc(inventory_raw);expected={r["path"]:r for r in package["files"]}
 need(len(expected)==112 and package["logical_file_count"]==112,"all exact source package roles")
 nested=bodies["actual/inputs/ORIGINAL_FRESH_ORIGIN_ARTIFACT.zip"];need(pin(nested)==SOURCE_ZIP,"entire original source artifact")
 restored={}
 def restore(name,body):
  if name.startswith(PREFIX):
   relative=name[len(PREFIX):];need(relative in expected and pin(body)=={k:expected[relative][k]for k in("bytes","sha256")},"exact whole nested current112 member")
   restored[relative]=emit(out/"restored-package112"/relative,body)
 nested_rows=archive(nested,263,68798769,restore)
 need(set(restored)==set(expected),"all112 actual new independent source copies")
 runtime_name="source82/tools/current_runtime/source/runtime.hepta"
 need({k:restored[runtime_name][k]for k in("bytes","sha256")}==RUNTIME
      and (out/"restored-package112"/runtime_name).read_bytes()==bodies["actual/inputs/runtime.hepta"],"entire fresh artifact and actually modeled runtime identical")
 report={"schema":"heptatorch.finite-owner53077317654.complete-original-audit.v1",
  "status":"PASS_ALL40_ORIGINAL_FILES_AND_ACTUAL_ORIGINAL_FINITE_OWNER_MODEL_PROOF",
  "run_id":RUN,"head":HEAD,"attempt":"1","job_id":164358634615,"artifact_id":18377921573,
  "original_zip":pin(raw),"current_archive_read_entity":entity(after),"all40_member_CRC_SHA256_EOF":True,
  "original_members":rows,"original_inventory_files":39,"original_inventory_bytes":31447983,"original_total_member_bytes":31463493,
  "exact_original_role_binder":pin(binder_raw),"actual_role_binder_replayed_without_capture_main":binding,
  "original_actual_report":summary,"original_component_report":component,"original_model_report":model,"original_terminal":terminal,
  "model_proof_inverse":proof_row,"finite_source_body_rows_read":len(body_rows),
  "finite_normal_case_executed_body_pins":len(proof["complete_executed_body_pins"]),"body_inventory_scope":scope["inventory_scope"],
  "all_actual_original_two_model_edits_forward_inverse":True,"all_original_52_7_96_2_populations_rechecked":True,
  "original_cgroup_memory_peak_bytes":peaks[-1],"original_cgroup_CPU_usage_usec":usage[-1],
  "original_actual_wall_seconds":summary["actual_elapsed_seconds"],"original_actual_CPU_seconds":summary["actual_CPU_seconds_including_observation_children"],
  "same_UID_user_bus_SOURCE_qualification":False,"actual_finite_component_only":True,
  "nested_original_source_ZIP":SOURCE_ZIP,"nested263_members":nested_rows,"nested_original_complete_bytes":68798769,
  "all112_restored_source_members":restored,"restoration_is_new_physical_identity":True,
  "Core_gate_grant_issued":False,"strict_bridge_admission":False,"current64_admission":False,"full_SOURCE_admission":None,
  "native_reexecuted":False,"model_reexecuted":False,"full_pytorch_rewrite_complete":False,
  "elapsed_seconds":time.monotonic()-started,"CPU_seconds":time.process_time()-cpu}
 report_raw=enc(report);rp=emit(out/"REPORT.json",report_raw)
 encoded=base64.b64encode(raw);transport=out/"zip-transport";transport.mkdir();parts=[]
 for i,start in enumerate(range(0,len(encoded),524288)):
  part=encoded[start:start+524288];name="part-"+str(i).zfill(3)+".base64";row=emit(transport/name,part)
  parts.append({"name":name,"offset":start,**{k:row[k]for k in("bytes","sha256","git_blob_sha")}})
 tp=emit(transport/"TRANSPORT.json",enc({"schema":"heptatorch.complete-original-ZIP.canonical-base64.v1","artifact":pin(raw),"canonical_base64":pin(encoded),"parts":parts,"decoded_members":40,"decoded_member_bytes":31463493,"all_original_proof_bytes_preserved":True}))
 signal.alarm(0)
 print(json.dumps({"status":report["status"],"report":{k:rp[k]for k in("bytes","sha256","git_blob_sha")},"transport":{k:tp[k]for k in("bytes","sha256","git_blob_sha")},"parts":len(parts),"original_model":model["status"],"old_execution_wall":summary["actual_elapsed_seconds"],"old_execution_CPU":summary["actual_CPU_seconds_including_observation_children"],"audit_elapsed":report["elapsed_seconds"],"model_reexecuted":False},sort_keys=True))
if __name__=="__main__":main()
