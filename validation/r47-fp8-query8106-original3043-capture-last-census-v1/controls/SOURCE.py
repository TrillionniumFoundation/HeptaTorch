import hashlib,json,os,re,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
START=time.monotonic_ns();CPU=time.process_time_ns()
QRAW=sys.argv[1].encode();Q=json.loads(QRAW);CODE=sys.argv[2].encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(x,m):
 if not x:raise AssertionError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()
def stamp(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_size<=4194304,"bounded original regular input")
 b=p.read_bytes();z=p.lstat();need(stamp(a)==stamp(z),"stable original file")
 d=dict(path=str(p),**pin(b),stat={"device":z.st_dev,"inode":z.st_ino,"mtime_ns":z.st_mtime_ns,"ctime_ns":z.st_ctime_ns})
 if expected is not None:need({k:d[k]for k in("path","bytes","sha256")}==expected,"whole fixed proof")
 return b,d
need(pin(CODE)==Q["source"],"exact executed source")
packed,pd=whole(Q["proof"]["path"],Q["proof"]);dec=zlib.decompressobj();raw=dec.decompress(packed,10452071)
need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==Q["decoded"],"bounded complete existing proof")
P=json.loads(raw);plan_path=Q["plan_original_current_path"];plan_raw=P["all_original_small_file_utf8"][plan_path].encode()
need(pin(plan_raw)=={k:P["all_read_file_identities"][plan_path][k]for k in("bytes","sha256")},"embedded original complete plan")
plan=json.loads(plan_raw);need([c["id"]for c in plan["cases"]]==list(range(3043)),"original plan IDs")
results=[];proofs=[]
for i in [3,4,5]:
 t=P["tasks"][i];need(t["summary"]["ordinal"]==i and t["capture_terminal"]is None and t["replay"]is None,"exact incomplete capture task")
 owner=Path(Q["root"])/"native-v1/canonical/parallel-tasks"/("%04d"%i)/"batches/0000/native/owners"
 names=[];entries=0
 with os.scandir(owner)as it:
  for e in it:
   entries+=1;need(entries<=5000,"bounded exact Owner-directory metadata")
   m=re.fullmatch(r"census-([0-9]{4})\.json",e.name)
   if m:names.append((int(m.group(1)),e.name))
 names.sort();need(names and [n for n,_ in names]==list(range(len(names))),"persisted sequential census filenames")
 records=[]
 for number,name in names[-4:]:
  b,d=whole(owner/name)
  try:v=json.loads(b)
  except (UnicodeDecodeError,json.JSONDecodeError)as e:
   records.append({"ordinal":number,"file":d,"whole_utf8":b.decode("utf-8","surrogateescape"),"complete_json":False,"error":{"type":type(e).__name__,"text":str(e)}});continue
  need(set(v)=={"frame","label","slots","next_node","live_counts","all_eight_live_tables","all_live_descriptors84"},"original census schema")
  need(type(v["frame"])is int and v["frame"]<=t["capture"]["last_completed_frame"],"checkpoint precedes last completed capture frame")
  m=re.match(r"^case-([0-9]+)(?:-|$)",v["label"]);case=None if m is None else int(m.group(1))
  need(case is None or case in t["request"]["case_ids"],"original exact task case")
  records.append({"ordinal":number,"file":d,"whole_utf8":b.decode(),"complete_json":True,"frame":v["frame"],"label":v["label"],"case_id":case})
 valid=[r for r in records if r["complete_json"]]
 need(valid,"at least one complete last checkpoint")
 last=valid[-1];frame=t["capture"]["index"]["last_frame"];req=t["capture"]["requests"]["selected"][str(frame)]
 row={"task":i,"capture_last_frame":frame,"capture_last_completed_frame":t["capture"]["last_completed_frame"],"last_request":req,"last_index_record":t["capture"]["index"]["rows"][-1],"owner_directory_entries":entries,"census_files":len(names),"last_persisted_census":{k:last[k]for k in("ordinal","file","complete_json","frame","label","case_id")},"case":None if last["case_id"]is None else plan["cases"][last["case_id"]],"following_checkpoint_not_persisted":True,"capture_terminal_exists_in_original_proof":False,"replay_exists_in_original_proof":False,"scope":"Last complete persisted capture checkpoint only. It does not assert completion of the operation or any whole numerical case.","qualification":None}
 results.append(row);proofs.append({"result":row,"selected_last_four_census_files":records,"all_census_filenames":names})
out=Path(Q["output"]);need(not out.exists(),"new output");out.mkdir()
def put(name,b):
 p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new output readback")
 return dict(path=str(p),**pin(b))
sp=put("SOURCE.py",CODE);qp=put("INPUTS.raw.json",QRAW)
pr=enc({"inputs":Q,"source":sp,"original_existing_proof":pd,"tasks":proofs,"new_native_or_model_executed":False});cp=zlib.compress(pr,1)
need(zlib.decompress(cp)==pr,"whole census proof lossless")
pp=put("COMPLETE_CENSUS_PROOF.json.zlib",cp)
report={"schema":"r47.fp8-query8106.incomplete-capture-last-checkpoint.v1","status":"PASS_READONLY_CAPTURE_CHECKPOINT_LOCATION_ONLY","source":sp,"inputs":qp,"results":results,"proof":{"compressed":pp,"decoded":pin(pr)},"limits":{"cpu_seconds":15,"memory_bytes":536870912,"alarm_seconds":30},"resources":{"wall_ns":time.monotonic_ns()-START,"cpu_ns":time.process_time_ns()-CPU,"maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},"original_files_modified":False,"new_native_or_model_executed":False,"full3043_qualification":None}
rp=put("REPORT.json",enc(report));hp=put("HANDOFF.json",enc({"status":report["status"],"report":rp,"proof":report["proof"],"full3043_qualification":None}))
print(json.dumps({"status":report["status"],"report":rp,"handoff":hp,"locations":[{"task":r["task"],"frame":r["capture_last_frame"],"checkpoint":r["last_persisted_census"]["label"],"checkpoint_frame":r["last_persisted_census"]["frame"],"case_id":r["last_persisted_census"]["case_id"]}for r in results]},sort_keys=True),flush=True)
