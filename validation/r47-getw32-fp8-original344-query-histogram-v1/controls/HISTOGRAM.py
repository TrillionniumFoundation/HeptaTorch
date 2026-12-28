"""Bounded read-only attribution of an existing timed-out native run; no tensor, HIA, model, or native execution."""
import base64,bisect,collections,hashlib,json,os,re,resource,signal,stat,struct,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def meta(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
watched={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"exact regular path")
 with p.open("rb")as f:
  a=meta(os.fstat(f.fileno()));need(stat.S_ISREG(a["st_mode"])and a["st_nlink"]==1,"regular single-link file")
  b=f.read();need(a==meta(os.fstat(f.fileno()))==meta(p.stat()),"stable complete input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input identity "+str(p))
 if "physical"in e:need(a==e["physical"],"unchanged previously observed physical input")
 watched[str(p)]=dict(path=str(p),**pin(b),physical=a)
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if type(b)is not bytes:b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full durable output")
 return dict(path=str(p),**pin(b))
def readonly(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only record inspection")
sys.addaudithook(readonly)
raw=sys.argv[1].encode();Q=json.loads(raw);self_raw=sys.argv[2].encode()
need(pin(self_raw)==Q["source"],"complete executed controller identity")
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original Python isolation")
need(Path(sys.executable).resolve()==Path(Q["python"]["path"])and list(sys.version_info[:3])==[3,12,3]and sys.implementation.name=="cpython","exact current Python endpoint")
read(Q["python"])
out=Path(Q["output"]);need(not out.exists(),"fresh diagnostic directory")
out.mkdir(parents=True);t0=time.time_ns();mono=time.monotonic_ns();cpu=time.process_time_ns()
put(out/"SOURCE.py",self_raw);put(out/"INPUTS.raw.json",raw)
R0=json.loads(read(Q["partial_report"]))
index_raw=read(Q["complete_file_index"]);index=json.loads(index_raw)
need(index["all_existing_files_fully_hashed"]is True and index["files_count"]==len(index["files"])==2322,"fixed whole partial inventory")
by_path={e["path"]:e for e in index["files"]};need(len(by_path)==2322,"unique original inventory paths")
need(R0["complete_file_index"]==Q["complete_file_index"]and R0["native344_qualification"]is None,"same nonqualifying partial result")
need(len(R0["batches"])==1 and R0["batches"][0]["batch"]=="0000","one existing original batch")
batch=R0["batches"][0];root=Path(Q["native_output"]);need(str(root/"batches"/"0000"/"native"/"requests.frames.bin")==batch["sides"]["native"]["requests"]["artifact"]["path"],"same native root")
need(root not in out.parents and out not in root.parents,"never write inside native evidence")
def request_rows(e):
 b=read(e);at=0;rows=[]
 while at<len(b):
  need(at+16<=len(b),"complete container header")
  magic,n=struct.unpack_from("<8sQ",b,at);need(magic==b"HTOWNR01"and n<=len(b)-at-16,"complete request framing")
  payload=b[at+16:at+16+n];need(n>=40,"original protocol header")
  words=struct.unpack_from("<5Q",payload)
  inner=payload[:8].decode("ascii");opcode=words[4]
  action=selector=None
  if inner=="HTINSP01"and opcode==96:
   need(n>=64,"full graph inspection request");action,selector=struct.unpack_from("<QQ",payload,48)
  key=inner+"/op="+str(opcode)
  if action is not None:key+="/action="+str(action)+"/selector="+str(selector)
  rows.append(dict(ordinal=len(rows)+1,offset=at,container_bytes=16+n,payload=payload,key=key,opcode=opcode,action=action,selector=selector))
  at+=16+n
 need(at==len(b),"all request bytes consumed")
 return b,rows
def histogram(rows):
 all_keys=collections.Counter(r["key"]for r in rows)
 life=[r for r in rows if r["key"]=="HTINSP01/op=96/action=7/selector=2"]
 duplicate=collections.Counter(r["payload"]for r in life)
 longest=run=0;last=None
 for r in rows:
  if r["key"]=="HTINSP01/op=96/action=7/selector=2":
   run+=1;longest=max(longest,run)
  else:run=0
 most=[]
 for payload,count in duplicate.most_common(12):
  most.append(dict(payload=pin(payload),whole_hex=payload.hex(),count=count,u64_words_decimal=[str(x[0])for x in struct.iter_unpack("<Q",payload)]))
 return dict(frames=len(rows),histogram=dict(sorted(all_keys.items())),life_owner_requests=len(life),life_owner_distinct_payloads=len(duplicate),life_owner_repeated_requests=len(life)-len(duplicate),longest_consecutive_life_owner_requests=longest,most_repeated_life_owner_payloads=most)
native_bytes,native=request_rows(by_path[batch["sides"]["native"]["requests"]["artifact"]["path"]])
replay_bytes,replay=request_rows(by_path[batch["sides"]["replay"]["requests"]["artifact"]["path"]])
need(len(native)==92061 and len(replay)==31225 and replay_bytes==native_bytes[:len(replay_bytes)],"exact previously observed request prefix")
response_count=batch["sides"]["replay"]["responses"]["complete_frames"]
need(response_count==31224 and len(replay)==response_count+1,"one pending replay request")
pending=replay[-1]
need(pending["key"]=="HTINSP01/op=96/action=7/selector=2","actual pending life owner query")
census=[]
for path,e in sorted(by_path.items()):
 if str(root/"batches"/"0000"/"native"/"owners")+"/"not in path or re.fullmatch(r"census-[0-9]+\.json",Path(path).name)is None:continue
 v=json.loads(read(e));need(type(v["frame"])is int and type(v["next_node"])is int,"original census frame and descriptor bound")
 census.append(dict(file=e,label=v["label"],frame=v["frame"],next_node=v["next_node"]))
need(len(census)==1282 and [x["frame"]for x in census]==sorted(x["frame"]for x in census),"all existing chronological census anchors")
before=[x for x in census if x["frame"]<pending["ordinal"]][-1]
after=[x for x in census if x["frame"]>=pending["ordinal"]][0]
case_ranges=[];current=None
for c in census:
 m=re.fullmatch(r"case-([0-9]+)-(before|released)",c["label"])
 if not m:continue
 case_id=int(m[1])
 if m[2]=="before":
  need(current is None,"no overlapping case boundary");current=dict(case_id=case_id,before=c)
 else:
  need(current is not None and current["case_id"]==case_id,"paired complete case boundaries")
  current["released"]=c;case_ranges.append(current);current=None
need(current is None and len(case_ranges)==128,"complete observed release-boundary population")
case_rows=[]
for c in case_ranges:
 lo=c["before"]["frame"];hi=c["released"]["frame"];rr=native[lo:hi]
 case_rows.append(dict(case_id=c["case_id"],first_after_before_frame=lo+1,released_frame=hi,native_request_frames=len(rr),life_owner_requests=sum(r["key"]=="HTINSP01/op=96/action=7/selector=2"for r in rr),recorded_next_node_before=c["before"]["next_node"],recorded_next_node_after=c["released"]["next_node"]))
pending_cases=[r for r in case_rows if r["first_after_before_frame"]<=pending["ordinal"]<=r["released_frame"]]
need(len(pending_cases)==1,"pending replay request lies in one fully captured original case interval")
native_h=histogram(native);replay_h=histogram(replay)
client_index_raw=read(Q["source_index"]);I=json.loads(client_index_raw)
need(I["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and I["unit_count"]==64,"original successful source index only")
clients={}
for role in("client14","canonical_client14"):
 need(len(I[role])==14,"complete client role")
 clients[role]={}
 for rel,e in I[role].items():
  b=read(e);clients[role][rel]=dict(file=e,whole_utf8=b.decode("utf-8"))
bundle=enc(dict(schema="r47.original3043.static-batch-client-custody.v1",source_index=Q["source_index"],source_index_whole_utf8=client_index_raw.decode(),groups=clients,read_only=True,model_executed=False))
def compressed(name,b):
 packed=zlib.compress(b,9);coded=base64.b64encode(packed)+b"\n";e=put(out/name,coded)
 check=base64.b64decode(coded[:-1],validate=True);d=zlib.decompressobj();back=d.decompress(check)+d.flush()
 need(check==packed and d.eof and not d.unused_data and not d.unconsumed_tail and back==b,"complete archive roundtrip")
 return dict(file=e,packed=pin(packed),decoded=pin(b),encoding="single-line strict base64 of complete zlib stream")
inventory_transport=compressed("COMPLETE_EXISTING_FILE_INDEX.json.zlib.b64",index_raw)
client_transport=compressed("COMPLETE_CURRENT_CLIENT28.json.zlib.b64",bundle)
for e in list(watched.values()):
 with Path(e["path"]).open("rb")as f:
  need(meta(os.fstat(f.fileno()))==e["physical"],"all original identities remain stable")
R=dict(schema="r47.original344.timeout-query-histogram.v1",status="PASS_RECORD_ONLY_HISTOGRAM_AND_STATIC_CLIENT_CUSTODY",partial_report=Q["partial_report"],inventory=Q["complete_file_index"],all_existing_inventory_members=index["files_count"],whole_existing_inventory_bytes=index["bytes"],native_requests=native_h,replay_requests=replay_h,all_available_replay_requests_identical_to_native_prefix=True,pending_request=dict(ordinal=pending["ordinal"],offset=pending["offset"],container_bytes=pending["container_bytes"],payload=pin(pending["payload"]),whole_hex=pending["payload"].hex(),u64_words_decimal=[str(x[0])for x in struct.iter_unpack("<Q",pending["payload"])],key=pending["key"]),pending_case=pending_cases[0],previous_census=before,next_census=after,per_case_complete_capture_ranges=case_rows,census_count=len(census),first_census=census[0],last_census=census[-1],elapsed_file_timestamps_are_not_process_CPU=True,opcode_histogram_is_not_CPU_attribution=True,query_read_bound_between_census_not_assumed_exact=True,repeated_payloads_not_assumed_pure_or_cacheable=True,original344_numerical_qualification=None,matching_executed=False,native_executed=False,HIA_executed=False,models_executed=False,original_files_modified=False,full3043_parallel_execution=False,source_index=Q["source_index"],complete28=client_transport,inventory_transport=inventory_transport,resource=dict(cpu_seconds=30,address_space_bytes=1073741824,wall_alarm_seconds=60),started_ns=t0,finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-mono,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,watched_inputs=watched)
rp=put(out/"REPORT.json",R)
hp=put(out/"HANDOFF.json",dict(schema=R["schema"],report=rp,inventory_transport=inventory_transport,complete28=client_transport,original344_numerical_qualification=None))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,native_frames=len(native),replay_frames=len(replay),native_life_owner=native_h["life_owner_requests"],replay_life_owner=replay_h["life_owner_requests"],pending_case_id=pending_cases[0]["case_id"],elapsed_ns=R["elapsed_ns"],cpu_ns=R["cpu_ns"]),sort_keys=True),flush=True)
