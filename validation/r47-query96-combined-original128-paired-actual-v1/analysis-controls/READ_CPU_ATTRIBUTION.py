"""Read only sealed diagnostic frames, Owner captures and CPU timing events."""
import hashlib,json,lzma,os,stat,struct,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
checked={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p);checked[str(p)]={k:e[k]for k in("bytes","sha256")};return b
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def commands(body):
 count=struct.unpack_from("<Q",body,8)[0];assert 0<count<=256 and 32+64*count<=len(body)
 v=[struct.unpack_from("<8Q",body,32+64*i)for i in range(count)]
 return("96/7/2"if len(v)==1 and v[0][0]==96 and v[0][2:4]==(7,2)else"other",[[x[0],x[2],x[3]]if x[0]==96 else[x[0]]for x in v])
assert len(sys.argv)==4
qb=Path(sys.argv[1]).read_bytes();assert pin(qb)["sha256"]==sys.argv[2];q=json.loads(qb)
out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
R=dict(schema="r47.original128.complete-frame-cpu-attribution.v1",status="CHECKING",native_executed=False,
 scope="Independent readback of completed diagnostic; no new numerical qualification",full3043_qualification=False)
try:
 rb=read(q["report"]);r=json.loads(rb);receipt=json.loads(read(q["receipt"]))
 assert receipt["exit_code"]==0 and not receipt["supervisor_timeout"]and receipt["observation_check"]and receipt["output_complete"]
 assert receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["task_kind"]=="diagnostic128"
 assert r["status"]=="PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY"and r["counts"]["matched"]==r["counts"]["observed"]==128 and r["counts"]["fields"]==r["counts"]["mismatched"]==0
 assert r["selected_original_case_ids"]==list(range(512,640))and r["full3043_qualification"]is False
 assert len(r["batches"])==1 and len(r["actual_children"])==2
 mraw=read(r["diagnostic_measurement"]);m=json.loads(mraw)
 assert m["status"]=="PASS_DIAGNOSTIC_MEASUREMENT_COLLECTION_ONLY"and not m["errors"]and m["clock_ticks"]==100
 assert m["complete_original_fifth_batch_wire_equal"]and m["original_methods_restored"]and m["native_commands_added"]==0
 observations=json.loads(read(r["observations"]));assert [x["case_id"]for x in observations]==list(range(512,640))
 assert json.loads(read(r["differences"]))==[]
 for e in r["artifacts"].values():read(e)
 batch=r["batches"][0];assert batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
 root=Path(batch["root"]);native_pid=batch["native_terminal"]["pid"];replay_pid=batch["replay"]["terminal"]["pid"]
 assert native_pid!=replay_pid and batch["replay"]["all_wire_bytes_equal"]and batch["replay"]["owner"]["status"]=="PASS"
 assert batch["owner_summary"]["only_descriptor_pages_remain"]and batch["owner_summary"]["all_eight_tables_checked"]
 observed=json.loads(read(receipt["observed_cgroup"]));assert observed["memory_max"]=="4294967296"and observed["runtime_max_seconds"]==1200
 groups={};frame_rows={"native":{},"replay":{}};owner_events=[];replay_events=[];sync_events=0;nonflat=[]
 events_raw=read(m["events"]);assert events_raw.endswith(b"\n");event_lines=events_raw.splitlines();assert len(event_lines)==m["rows"]+1
 per_case={};phase_groups={}
 for rownum,line in enumerate(event_lines):
  row=json.loads(line);kind=row["event"]
  if kind=="base_exchange":
   side,pidtext=row["session"].split(":");pid=int(pidtext);assert pid==(native_pid if side=="native"else replay_pid)
   assert row["pid"]==pid and row["before_ticks"]["pid"]==row["after_ticks"]["pid"]==pid
   assert row["before_ticks"]["ppid"]==row["after_ticks"]["ppid"]==observed["pid"]
   identity=m["pid_identity"][pidtext];assert row["before_ticks"]["starttime"]==row["after_ticks"]["starttime"]==identity["starttime"]
   du=row["after_ticks"]["utime"]-row["before_ticks"]["utime"];ds=row["after_ticks"]["stime"]-row["before_ticks"]["stime"]
   assert du==row["user_ticks"]>=0 and ds==row["system_ticks"]>=0
   if row["frame"]!=row["frame_before"]+1 or row["completed_after"]!=row["completed_before"]+1:nonflat.append(dict(row=rownum,frame=row["frame"],before=row["frame_before"],side=side))
   assert row["frame"]not in frame_rows[side];frame_rows[side][row["frame"]]=row
   key=row["session"]+"/"+row["group"];v=groups.setdefault(key,dict(frames=0,user_ticks=0,system_ticks=0,measured_frames=0,underlying_wall_ns=0,underlying_parent_cpu_ns=0,pre_observer_wall_ns=0,pre_observer_parent_cpu_ns=0,post_observer_before_emit_wall_ns=0,post_observer_before_emit_parent_cpu_ns=0))
   v["frames"]+=1;v["measured_frames"]+=1;v["user_ticks"]+=du;v["system_ticks"]+=ds
   for k in("underlying_wall_ns","underlying_parent_cpu_ns","pre_observer_wall_ns","pre_observer_parent_cpu_ns","post_observer_before_emit_wall_ns","post_observer_before_emit_parent_cpu_ns"):v[k]+=row[k]
   phase=row["phase"]
   if isinstance(phase,str)and phase.startswith("case-"):
    parts=phase.split("-",2);case=int(parts[1]);label=parts[2]
    for target,key2 in((per_case,(side,case,row["group"])),(phase_groups,(side,label,row["group"]))):
     v2=target.setdefault(key2,dict(frames=0,user_ticks=0,system_ticks=0,word8_min=None,word8_max=None))
     v2["frames"]+=1;v2["user_ticks"]+=du;v2["system_ticks"]+=ds
     bound=row["preceding_owner_word8"]
     if bound is not None:
      v2["word8_min"]=bound if v2["word8_min"]is None else min(v2["word8_min"],bound)
      v2["word8_max"]=bound if v2["word8_max"]is None else max(v2["word8_max"],bound)
  elif kind=="owner_capture":owner_events.append(row)
  elif kind=="owner_replay_exchange":replay_events.append(row)
  elif kind=="graph_sync":sync_events+=1
  elif kind=="header":assert rownum==0 and row["parent_pid"]==observed["pid"]and row["clock_ticks"]==100
  elif kind=="measurement_end":assert rownum==len(event_lines)-1 and row["errors"]==0
  else:raise AssertionError("unknown event")
 assert groups==m["frames"],"CPU aggregates must equal every raw row"
 assert not nonflat,"no nested or multiple frame CPU spans accepted"
 wire={}
 for side in("native","replay"):
  raw_request=(root/side/"requests.frames.bin").read_bytes();raw_response=(root/side/"responses.frames.bin").read_bytes()
  trace_rows=[json.loads(x)for x in(root/side/"frames.jsonl").read_bytes().splitlines()]
  reqat=respat=0;assert len(trace_rows)==len(frame_rows[side])==91692
  for ordinal,event in enumerate(trace_rows,1):
   assert event["frame"]==ordinal
   length=struct.unpack_from("<Q",raw_request,reqat+8)[0];assert raw_request[reqat:reqat+8]==b"HTOWNR01"
   request=raw_request[reqat:reqat+16+length];assert len(request)==16+length and pin(request)==event["request"];reqat+=16+length
   length=struct.unpack_from("<Q",raw_response,respat+8)[0];assert raw_response[respat:respat+8]==b"HTOWNS01"
   response=raw_response[respat:respat+16+length];assert len(response)==16+length and pin(response)==event["response"];respat+=16+length
   group,cmds=commands(request[16:]);row=frame_rows[side][ordinal];assert row["group"]==group and row["commands"]==cmds
   exception=row["original_exception"];assert event["status"]==(0 if exception is None else exception["status"])
   assert row["completed_before"]==ordinal-1 and row["completed_after"]==ordinal
  assert reqat==len(raw_request)and respat==len(raw_response)
  wire[side]=dict(frames=len(trace_rows),requests=pin(raw_request),responses=pin(raw_response))
  for name,value in(("requests.frames.bin",raw_request),("responses.frames.bin",raw_response)):assert value==read(m["original_wire"][name])
 owner_rows=json.loads((root/"native"/"owners"/"index.json").read_bytes());assert len(owner_rows)==len(owner_events)==1282
 owner_bounds=[]
 for original,event in zip(owner_rows,owner_events):
  assert original==event["owner_record"]and event["pid"]==native_pid
  cp=root/"native"/"owners"/original["census"]["path"];cr=cp.read_bytes();assert pin(cr)=={k:original["census"][k]for k in("bytes","sha256")}
  census=json.loads(cr);packed=(cp.parent/original["raw"]).read_bytes()
  decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed)
  assert decoder.eof and not decoder.unused_data and len(raw)==original["length"]and hashlib.sha256(raw).hexdigest()==original["sha256"]
  word8=struct.unpack_from("<Q",raw,8)[0];assert word8==census["next_node"]==event["word8"]
  owner_bounds.append(dict(frame=census["frame"],label=census["label"],word8=word8,live_descriptors=len(census["all_live_descriptors84"]),live_counts=census["live_counts"],parent_cpu_ns=event["underlying_parent_cpu_ns"],wall_ns=event["underlying_wall_ns"],raw_sha256=original["sha256"]))
 assert len(replay_events)==91692 and sum(x["owners_verified"]for x in replay_events)==1282
 aggregate={}
 for side,pid in(("native",native_pid),("replay",replay_pid)):
  v={group:groups[side+":"+str(pid)+"/"+group]for group in("96/7/2","other")}
  total=sum(x["user_ticks"]+x["system_ticks"]for x in v.values());query=v["96/7/2"]["user_ticks"]+v["96/7/2"]["system_ticks"]
  ordered=[frame_rows[side][i]for i in range(1,91693)]
  total_interval=sum(ordered[-1]["after_ticks"][x]-ordered[0]["before_ticks"][x]for x in("utime","stime"));assert total_interval>=total
  aggregate[side]=dict(groups=v,total_measured_child_cpu_seconds=total/100,query_child_cpu_seconds=query/100,query_fraction_of_measured_child_cpu=query/total,entire_sampled_child_tick_interval=total_interval,between_frame_unattributed_ticks=total_interval-total,frame_count=91692,pid=pid,query_frame_fraction=v["96/7/2"]["frames"]/91692)
 cases=[dict(side=side,case_id=case,group=group,**v)for(side,case,group),v in sorted(per_case.items())]
 phases=[dict(side=side,phase=phase,group=group,**v)for(side,phase,group),v in sorted(phase_groups.items())]
 cp=put(out/"PER_CASE_CPU.json",cases);pp=put(out/"PER_PHASE_CPU.json",phases);op=put(out/"OWNER_HIGH_WATER.json",owner_bounds)
 chk=put(out/"ALL_CHECKED_FILES.json",dict(files=checked,file_count=len(checked),bytes=sum(x["bytes"]for x in checked.values())))
 R.update(status="PASS_COMPLETE_RAW_TIMING_AND_FRAME_ATTRIBUTION_ONLY",original_report=q["report"],original_receipt=q["receipt"],measurements=r["diagnostic_measurement"],raw_events=m["events"],event_rows=len(event_lines),
  normal_original128_comparison=dict(matched=128,mismatched=0),full_original_owner_and_replay_preserved=True,all_native_artifact_sha_checked=True,all183384_frame_packet_identities_and_classes_checked=True,no_nested_or_multi_frame_cpu_spans=True,
  aggregate=aggregate,wire=wire,owner_captures=len(owner_bounds),all_owner_raw_word8_hash_checked=True,per_case=cp,per_phase=pp,owner_high_water=op,checked_files=chk,
  parent_owner_capture_cpu_seconds=sum(x["underlying_parent_cpu_ns"]for x in owner_events)/1e9,parent_owner_capture_wall_seconds=sum(x["underlying_wall_ns"]for x in owner_events)/1e9,
  parent_replay_wrapper_cpu_seconds=sum(x["whole_parent_cpu_ns"]for x in replay_events)/1e9,parent_replay_wrapper_wall_seconds=sum(x["whole_wall_ns"]for x in replay_events)/1e9,
  observer_logging_parent_cpu_seconds=m["logging_parent_cpu_ns"]/1e9,observer_logging_wall_seconds=m["logging_wall_ns"]/1e9,
  measured_base_observer_cpu_seconds=sum(v["pre_observer_parent_cpu_ns"]+v["post_observer_before_emit_parent_cpu_ns"]for v in groups.values())/1e9,
  observer_total_parent_cpu_seconds=m["parent_cpu_ns"]/1e9,observer_total_wall_seconds=m["wall_ns"]/1e9,nested_timings_not_additive=True,
  overhead_parts_are_not_a_complete_counterfactual_overhead_estimate=True,cpu_tick_resolution_seconds=0.01,individual_zero_tick_frame_not_free=True,
  no_specific_HIA_function_pc_sampling=True,original_full3043_result_still="TIMEOUT",matching_full3043_started=False)
except BaseException as exc:R.update(status="FAIL_READONLY_TIMING_ATTRIBUTION",error=dict(type=type(exc).__name__,text=str(exc),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-start
rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,aggregate=R.get("aggregate"),error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_RAW_TIMING_AND_FRAME_ATTRIBUTION_ONLY"else 1)
