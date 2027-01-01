#!/usr/bin/env python3
"""Join completed case reports and their complete carriers, without rerunning native."""
import hashlib,json,resource,signal,time
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-sgd28-49ca-local-v2")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(60);start=time.monotonic()
 code=(R/"RUN_NATIVE_CASE.v4.py").read_bytes();rows=[]
 for i in range(28):
  name="case-00-v3"if i==0 else"case-%02d-v1"%i;d=R/name;rb=(d/"result/REPORT.json").read_bytes();r=json.loads(rb);tb=(d/"process/TERMINAL.json").read_bytes();t=json.loads(tb);ib=(R/"carriers"/name/"INDEX.json").read_bytes();idx=json.loads(ib)
  need(r["case"]==i and r["status"]=="PASS_ORIGINAL28_CASE_ACTUAL_NATIVE_AND_COMPLETE_OWNER"and r["controller"]==pin(code),"exact successful fixed worker and case")
  need(t["exit_code"]==0 and t["child_reaped"]and t["stdout_eof"]and t["stderr_eof"]and t["process_group_gone"]and not t["timed_out"]and t["retry_count"]==0 and t["elapsed_seconds"]<=150,"complete original outer terminal")
  need(len(r["observations"])==16 and len(r["comparisons"])==112 and all(x["equal"]for x in r["comparisons"]),"complete16 actions and112 comparisons")
  need(r["whole_old_new_v3_equal"]is True and (i<24 or r["whole_lowrank_v4_v3_Owner_equal"]is True),"whole actual native compatibility")
  need(r["measured_resource_gate"]is True and r["wall_seconds"]<=120 and r["CPU_seconds_parent_plus_reaped_children"]<=90,"original measured bounds")
  need(r["resource_observed"]["CPU"]==[90,90]and r["resource_observed"]["AS"]==[2147483648,2147483648]and r["resource_observed"]["nice"]==19 and r["resource_observed"]["children"]==[],"original configured case limits")
  need(len(r["episodes"])==7,"complete7 actual native episodes")
  for e in r["episodes"]:
   need(e["status"]=="PASS_ACTUAL_NATIVE_PUBLIC_ACTIONS_AND_COMPLETE_OWNER"and e["original_terminal_verified"]is True and e["native_exit_code"]==0 and e["stdout_EOF"]is True and e["stderr_EOF"]is True and not e["forced_cleanup"],"all complete unforced native terminals")
   need(e["final_lifetime"]["counts"]==[0,1,0,0,0,1,0,0],"all8 exact final tables")
  need(r["frames"]==sum(e["frames"]for e in r["episodes"])and r["complete_Owner_endpoints"]==2*r["frames"],"all actual frame counts")
  need(idx["whole_CRC_SHA_Git_EOF_inverse"]is True and len(idx["members"])==idx["member_count"],"complete sealed carrier")
  members={x["path"]:x for x in idx["members"]};need(all(members["result/REPORT.json"][k]==v for k,v in pin(rb).items())and all(members["process/TERMINAL.json"][k]==v for k,v in pin(tb).items()),"whole carrier report and terminal bindings")
  rows.append(dict(case=i,directory=name,REPORT=pin(rb),TERMINAL=pin(tb),carrier_INDEX=pin(ib),ZIP=idx["ZIP"],members=idx["member_count"],decoded_file_bytes=idx["decoded_file_bytes"],native_processes=7,frames=r["frames"],Owner_endpoints=r["complete_Owner_endpoints"],Owner_adjacent_joins=sum(e["adjacent_Owner_joins"]for e in r["episodes"]),comparisons=112,CPU_seconds=r["CPU_seconds_parent_plus_reaped_children"],wall_seconds=r["wall_seconds"],old_new_v3_whole_equal=True,lowrank_v4_v3_whole_equal=i>=24))
 out=dict(schema="heptatorch.current49.nativeSGD28.complete-cohort-summary.v1",status="PASS_ALL28_COMPLETED_ACTUAL_NATIVE_CASES",cases=rows,case_count=28,native_processes=196,semantic_actions=448,original_Torch_comparisons=3136,mismatches=0,executed_worker=pin(code),subsequent_cleanup_v5_native_executed=False,source_VM_or_Torch_executed=False,independent_whole_Owner_replay_completed=False,hard_resource_qualification=False,aggregate_cgroup_qualification=False,fullSOURCE_qualification=False,global_qualification=False,scope="28 fixed finite native public SGD cases; all original failed executions preserved separately",elapsed_seconds=time.monotonic()-start)
 for name,key in(("frames","frames"),("Owner_endpoints","Owner_endpoints"),("Owner_adjacent_joins","Owner_adjacent_joins"),("complete_success_members","members"),("complete_success_decoded_bytes","decoded_file_bytes"),("sum_case_CPU","CPU_seconds"),("sum_case_wall_not_concurrent_wall","wall_seconds")):out[name]=sum(x[key]for x in rows)
 out.update(max_case_CPU=max(x["CPU_seconds"]for x in rows),max_case_wall=max(x["wall_seconds"]for x in rows),complete_success_ZIP_bytes=sum(x["ZIP"]["bytes"]for x in rows))
 raw=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();p=R/"COMPLETE_COHORT_SUMMARY.json";p.write_bytes(raw);need(p.read_bytes()==raw,"whole summary readback");signal.alarm(0);print(json.dumps({k:v for k,v in out.items()if k!="cases"}|{"report":pin(raw)},sort_keys=True))
if __name__=="__main__":main()
