import hashlib,json,os,stat,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),str(p)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def main():
 q=json.loads(sys.argv[1]);role=q["role"];assert role in("canonical","matching")
 actual=json.loads(read(q["preparation_actual"]));assert actual["exit_code"]==0 and actual["output_complete"]and not actual["timed_out"]and actual["error"]is None
 for e in actual["streams"].values():read(e)
 assert read(actual["streams"]["stderr.log"])==b""
 H=json.loads(read(q["preparation_handoff"]));R=json.loads(read(H["report"]))
 assert H["status"]==R["status"]=="PASS_ORIGINAL196_CONTROLS_AND_FULL_PREFIX_ONLY"
 assert R["native_executed"]is False and R["compiler_executed"]is False and R["Torch_executed"]is False
 assert R["original14functions_unchanged"]is True and R["all_inputs_unchanged"]is True
 assert R["source"]==q["source_index"]and R["native"]==q["native"]
 for e in R["files"].values():read(e)
 read(R["selected_population"]);read(R["selection_proof"]);read(q["native"])
 for e in R["full_prefix_preflights"]:
  row=json.loads(read(e));assert row["status"]=="PASS_COMPLETE_ORIGINAL196_PREFIX_ONLY"and row["cases"]==196 and row["native_executed"]is False
  read(row["binding"])
 jobs=[j for j in R["jobs"]if j["role"]==role];assert len(jobs)==1;j=jobs[0]
 assert j==[x for x in H["jobs"]if x["role"]==role][0]
 launch=json.loads(read(j["launch"]));ex=json.loads(read(j["request"]));assert launch["stdin"].encode()==read(j["request"])
 assert ex["client_kind"]==role and ex["schema"]=="r47.high-half-release-original196-native-request.v1"
 assert ex["original196_selection"]==R["selected_population"]and ex["current_binding"]==R["binding"]and ex["endpoint"]==R["endpoint"]
 assert ex["original_resources"]=={"timeout_seconds":1200,"memory_max_bytes":4294967296,"cwd":"/home/qq/HeptaTorch-work","env":{"PYTHONHASHSEED":"0"},"batch_size":128,"native_timeout_seconds":30,"replay_timeout_seconds":10}
 assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={"PYTHONHASHSEED":"0"}
 assert launch["executable"]==q["python"]["path"]and pin(read(q["python"]))=={"bytes":31062600,"sha256":"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"}
 argv=j["argv"];assert argv[0:4]==["/usr/bin/python3","-I","-S","-B"]and argv[-1]=="--execute"and argv[argv.index("--task-kind")+1]=="native196"
 assert argv[4]==q["operator"]["path"]and argv[argv.index("--controller")+1]==R["controller"]["path"]
 read(q["operator"]);read(R["controller"])
 prepare=json.loads(read(j["prepare_report"]));assert prepare["status"]=="PREPARED_ORIGINAL_TASK_NOT_EXECUTED"and prepare["actual_receipt"]is None
 assert not Path(argv[argv.index("--output")+1]).exists()and not Path(ex["output"]).exists()
 if role=="matching":
  cr=json.loads(read(q["canonical_receipt"]));assert cr["output_complete"]and not cr["supervisor_timeout"]and cr["error"]is None and cr["observed_cgroup"]is not None
  so=read(cr["stdout"]);assert not read(cr["stderr"])
  end=json.loads(so.splitlines()[-1]);nr=json.loads(read(end["report"]))
  assert nr["counts"]["observed"]==nr["counts"]["cases"]==196 and len(nr["batches"])==2 and len(nr["actual_children"])==4
  assert all(x["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for x in nr["batches"])
  assert nr["native"]==q["native"]and nr["source_index"]==q["source_index"]and nr["client_kind"]=="canonical"
 path=Path(q["dispatch_record"]);b=(json.dumps(dict(schema="r47.original196.explicit-dispatch.v1",role=role,argv=argv,source_index=q["source_index"],native=q["native"],prepared=j,preparation_actual=q["preparation_actual"],original_limits_unchanged=True,old_native_qualification_inherited=False),sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==b
 print("DISPATCH_ORIGINAL196_"+role.upper()+"_"+q["native"]["sha256"][:8],flush=True)
 os.execve(argv[0],argv,{"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"})
if __name__=="__main__":main()
