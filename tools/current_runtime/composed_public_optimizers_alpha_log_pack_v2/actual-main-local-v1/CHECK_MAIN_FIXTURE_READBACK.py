#!/usr/bin/env python3
"""Compare all decoded original files from the new full emitter CLI execution."""
import hashlib,json,pathlib,time
D=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/root-log-emitter-main-v2")
R=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/root-ci53202693692-original-v1/decoded-log-v2/originals")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
start,cpu=time.monotonic(),time.process_time();request=json.loads((D/"PREPARED_FIXTURE.json").read_bytes());checked=[]
for row in request["files"]:
 n=row["path"];original=(R/n).read_bytes();fixture=(D/"original-result-fixture-v1"/n).read_bytes();decoded=(D/"decoded-main-v1/originals"/n).read_bytes()
 need(original==fixture==decoded and pin(original)==row["content"],"complete original/fixture/decoded join "+n);checked.append(row)
census=(D/"original-result-fixture-v1/log-transport/CENSUS.json").read_bytes()
need(census==(D/"decoded-main-v1/originals/log-transport/CENSUS.json").read_bytes(),"whole new local census")
c=json.loads(census);need(c["present_count"]==66 and c["missing"]==[]and c["decoded_original_bytes"]==2260936 and c["native_reexecuted"]is False,"actual complete66 capture")
need(c["checkout_manifest"]==request["manifest"]and c["controller"]==request["emitter"],"new exact controller and manifest")
terminals={}
for role in("emitter","reader"):
 raw=(D/(role+"-main-process-v1")/"TERMINAL.json").read_bytes();t=json.loads(raw)
 need(t["status"]=="PASS"and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["actual_resources_pass"]and not t["native_started"],"actual bounded "+role)
 terminals[role]=dict(terminal=pin(raw),CPU_seconds=t["total_child_CPU_seconds"],wall_seconds=t["elapsed_seconds"],stdout=t["stdout"])
scope=dict(schema="heptatorch_full_log_emitter_main_offline_readback_v1",status="PASS_COMPLETE_EMITTER_MAIN_AND_INDEPENDENT_READER_ALL66_ORIGINALS_PLUS_NEW_CENSUS",actual_terminals=terminals,original_file_count=len(checked),original_bytes=2260936,new_local_census=pin(census),packed_stdout=pin((D/"emitter-main-process-v1/stdout").read_bytes()),inner_stdout=pin((D/"decoded-main-v1/INNER_STDOUT.bin").read_bytes()),original_files=checked,old_CI_reexecuted=False,old_manifest_or_TRIGGER_changed=False,native_executed=False,GitHub_cat_retested=False,original_CI_result="failure",new_local_census_is_original_CI_census=False,physical_identity_inherited=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
out=D/"WHOLE_MAIN_READBACK.json";raw=(json.dumps(scope,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with out.open("xb")as f:need(f.write(raw)==len(raw),"whole create")
need(out.read_bytes()==raw,"whole readback")
print(json.dumps({k:scope[k]for k in("status","original_file_count","original_bytes","packed_stdout","CPU_seconds","wall_seconds","old_CI_reexecuted","GitHub_cat_retested")},sort_keys=True))
