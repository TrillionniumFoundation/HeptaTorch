import base64,hashlib,json,os,resource,signal,time
from pathlib import Path
D=Path("/workspace/library-files/heptatorch-execution-cp175/precision/composed-alpha-full65-ci-v1")
PREFIX=b"HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 "
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)));signal.alarm(15)
start=time.monotonic();cpu=time.process_time()
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def load(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"no duplicate field");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
raw=(D/"actual-log-v1-process/stdout").read_bytes();need(raw.endswith(b"\n"),"complete final newline")
records=[]
for line in raw.splitlines():
 need(line.startswith(PREFIX),"exact transport record prefix");records.append(load(line[len(PREFIX):]))
begin=records.pop(0);end=records.pop();need(begin["record"]=="TRANSPORT_BEGIN"and end["record"]=="TRANSPORT_END"and end["transport_complete"]is True,"complete outer transport ends")
files={};i=0;chunks=0
while i<len(records):
 b=records[i];i+=1;need(b["record"]=="FILE_BEGIN"and b["path"]not in files,"unique complete file begin")
 data=bytearray();count=b["chunk_count"]
 for j in range(count):
  q=records[i];i+=1;need(q["record"]=="FILE_CHUNK"and q["path"]==b["path"]and q["sequence"]==j and q["offset"]==len(data),"ordered complete chunk")
  z=base64.b64decode(q["base64"],validate=True);need(base64.b64encode(z).decode()==q["base64"]and all(pin(z)[k]==q[k]for k in pin(z)),"exact full chunk identity")
  need(len(z)<=24576 and len(data)+len(z)<=8388608,"original chunk and aggregate caps");data.extend(z);chunks+=1
 e=records[i];i+=1;data=bytes(data);need(e["record"]=="FILE_END"and e["path"]==b["path"]and e["chunk_count"]==count and e["EOF"]is True,"complete file terminal")
 need(all(pin(data)[k]==b[k]==e[k]for k in pin(data)),"entire decoded file all hashes");files[b["path"]]=data
c=files.pop("log-transport/CENSUS.json");census=load(c);need(pin(c)==begin["census"]==end["census"],"same full census all endpoints")
need(census["present_count"]==len(files)==begin["original_file_count"]==end["original_file_count"],"all file populations")
need(sum(map(len,files.values()))==begin["decoded_original_bytes"]==end["decoded_original_bytes"]==census["decoded_original_bytes"],"all actual byte sums")
need(sum(map(len,files.values()))+len(c)==begin["decoded_total_with_census"]==end["decoded_total_with_census"]<=8388608,"entire transport bound includes census")
need(set(files)=={r["path"]for r in census["files"]}and set(files).isdisjoint(census["missing"])and set(files)|set(census["missing"])==set(census["allowlist"]),"complete allowlisted present and explicitly missing set")
for row in census["files"]:
 p=D/"actual-preflight-v2"/row["path"];b=p.read_bytes();need(b==files[row["path"]]and all(pin(b)[k]==row[k]for k in pin(b)),"complete actual original same bytes")
 st=p.stat();need([str(x)for x in(st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)]==row["physical_decimal_strings"],"exact decimal strings actual physical identity")
need(begin["head"]==end["head"]==census["head"]and begin["run_id"]==end["run_id"]=="0","actual local fixture identity, no CI job")
report={"status":"PASS_COMPLETE_ACTUAL_LOCAL_LOG_TRANSPORT_AND_ORIGINAL_BYTES","original_files":len(files),"records":len(records)+2,"chunks":chunks,"decoded_original_bytes":sum(map(len,files.values())),"census":pin(c),"complete_log":pin(raw),"actual_original_pins":[{"path":p,**pin(b)}for p,b in files.items()],"missing":census["missing"],"missing_roles_are_not_success":True,"GitHub_execution_claimed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
signal.alarm(0);(D/"LOCAL_LOG_READBACK_REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps({k:v for k,v in report.items()if k not in("missing","actual_original_pins")},sort_keys=True))
