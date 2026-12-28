"""Read the completed retained93 source records without executing source or native code."""
import hashlib,json,pathlib,stat,sys,time,zlib,traceback
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=P(e["path"]);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 q=json.loads(P(sys.argv[1]).read_bytes());out=P(q["output"]);assert not out.exists();out.mkdir(parents=True)
 R=dict(schema="r47.retained93.completed-source-readback.v1",status="STARTING",read_only_existing_source_records=True,new_source_gate=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 try:
  fixed={k:read(e)for k,e in q["fixed"].items()};r=json.loads(fixed["source_report"]);i=json.loads(fixed["source_index"]);h=json.loads(fixed["source_handoff"])
  assert r["status"]==h["status"]==i["status"]=="PASS_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY"
  assert r["actual_cold"] is None and r["actual_native"] is None and r["all_inputs_unchanged"]
  assert r["changed_functions"]==["retained_enable","normalization_cast_assign_r46_v1","normalization_cast_add_into_r46_v1"]
  inputs={p:pin(read(dict(path=p,**e)))for p,e in r["all_inputs"].items()}
  inverse=r["full_source_inverse"];packed=read(inverse["file"]);raw=zlib.decompress(packed);assert pin(raw)==inverse["decoded"];iv=json.loads(raw)
  assert iv["after_index"]==i and iv["whole_forward_inverse"] is True
  roles={}
  for role,count in (("source82",82),("client14",14),("canonical_client14",14)):
   assert len(i[role])==count and set(i[role])==set(iv["groups"][role])==set(iv["before_index"][role])
   rows={}
   for name,e in i[role].items():
    b=read(e);v=iv["groups"][role][name];old=v["before_utf8"].encode();new=v["after_utf8"].encode()
    assert pin(old)==v["before"]=={k:iv["before_index"][role][name][k]for k in("bytes","sha256")}
    assert pin(new)==v["after"]==pin(b) and b==new
    if role!="source82":assert old==new
    rows[name]=dict(before=pin(old),after=pin(new))
   roles[role]=rows
  ps={}
  for name in ("native_ssa_proof","declaration_uniqueness_proof"):
   e=r[name];b=read(e["file"]);raw=zlib.decompress(b);assert pin(raw)==e["decoded"];p=json.loads(raw);ps[name]=dict(compressed=pin(b),decoded=pin(raw),status=p.get("status"))
   if name=="native_ssa_proof":assert p["candidate"]["maximum_highest_slot"]<=2047 and p["candidate"]["aggregate_functions"]==4455 and p["candidate"]["unit_function_instances"]==4483
   else:assert p["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS" and p["aggregate_functions"]==4455 and p["unit_function_instances"]==4483
  unit=json.loads(read(r["unit_proof"]));assert len(unit["units"])==64 and len(unit["limits"])==14
  assert read(r["independent_proof"])==fixed["expected_independent"] and read(r["bounded_model"])==fixed["expected_model"]
  receipt=json.loads(fixed["receipt"]);request=json.loads(fixed["request"]);obs=json.loads(fixed["observer"])
  assert receipt["exit_code"]==0 and receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648 and receipt["output_complete"] and not receipt["supervisor_timeout"]
  assert obs["memory_max"]=="2147483648" and obs["runtime_max_seconds"]==180 and obs["actual_command"]==receipt["command"]
  assert obs["systemd_properties"]["MemoryMax"]=="2147483648" and obs["systemd_properties"]["CPUQuotaPerSecUSec"]=="infinity" and obs["systemd_properties"]["Nice"]=="0"
  assert pin(fixed["request"])==obs["request"]
  for key in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr"):
   e=receipt[key];assert read(e)==fixed[{"observed_cgroup":"observer"}.get(key,key)]
  assert len(fixed["stdout"])==487 and not fixed["stderr"]
  R.update(status="PASS_COMPLETE_RETAINED93_SOURCE_RECORD_READBACK",all_inputs_read=len(inputs),all_input_bytes=sum(x["bytes"]for x in inputs.values()),original_inputs=inputs,all110_read=True,full110_inverse_verified=True,roles=roles,proofs=ps,counts=i and r["counts_after"],source_index=q["fixed"]["source_index"],source_report=q["fixed"]["source_report"],source_handoff=q["fixed"]["source_handoff"],actual_receipt=q["fixed"]["receipt"],full_source_inverse=inverse,all_models_byte_identical=True,original64_and14_recorded=True,elapsed_seconds=receipt["elapsed_seconds"])
 except BaseException as e:R.update(status="FAIL_COMPLETE_RETAINED93_SOURCE_RECORD_READBACK",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 rb=enc(R);(out/"REPORT.json").write_bytes(rb);print(json.dumps(dict(status=R["status"],report=dict(path=str(out/"REPORT.json"),**pin(rb))),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
