"""Read and losslessly archive one already completed matching344 report; no workload execution."""
import base64,hashlib,json,os,pathlib,resource,stat,sys,time,zlib
P=pathlib.Path
G=P("/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1")
O=G/"matching-report-transport-v1"
EXPECTED={"bytes":3301719,"sha256":"d7cbd03e1a1493016bd838b3bdce15a86457a49088fe913bc0a0a40c312b9842"}
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 p=P(path);assert p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
 return {"path":str(p),**pin(b)}
def guard(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record transport forbids workload and network")
sys.addaudithook(guard)
started=time.monotonic();assert not O.exists();O.mkdir()
p=G/"native-v1/matching/REPORT.json";raw=read(p);assert pin(raw)==EXPECTED
r=json.loads(raw);assert r["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"
assert r["counts"]=={"cases":344,"errors":224,"fields":224,"matched":120,"mismatched":224,"observed":344,"values":120}
assert len(r["batches"])==3 and len(r["actual_children"])==6
assert all(x["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for x in r["batches"])
compressed=zlib.compress(raw,9);assert zlib.decompress(compressed)==raw
b64=base64.b64encode(compressed).decode();parts=[]
for at in range(0,len(b64),880000):
 name="report-"+str(len(parts)).zfill(3)+".zlib.b64"
 parts.append({"name":name,"base64_offset":at,**put(name,(b64[at:at+880000]+"\n").encode())})
restored=base64.b64decode("".join(read(e["path"]).decode().strip()for e in parts),validate=True)
assert restored==compressed and zlib.decompress(restored)==raw and read(p)==raw
idx=put("INDEX.json",{"schema":"r47.real344.matching-full-report-transport.v1","original":{"path":str(p),**EXPECTED},"codec":"base64-parts-of-single-zlib-stream-of-exact-report-utf8","compressed":pin(compressed),"decoded":pin(raw),"parts":parts,"status":r["status"],"counts":r["counts"],"all_raw_artifact_paths_and_pins_retained":True,"raw_owner_wire_in_archive":False,"native_executed":False,"compiler_executed":False})
rep=put("TRANSPORT_REPORT.json",{"status":"PASS_EXACT_MATCHING_REPORT_TRANSPORT_RECORDS_ONLY","index":idx,"elapsed_seconds":time.monotonic()-started,"input_fully_read":True,"whole_roundtrip_verified":True,"original_files_modified":False,"native_executed":False,"compiler_executed":False,"new_qualification":None})
h=put("HANDOFF.json",{"index":idx,"report":rep,"parts":parts,"original":{"path":str(p),**EXPECTED},"status":"PASS_EXACT_MATCHING_REPORT_TRANSPORT_RECORDS_ONLY"})
print(json.dumps({"handoff":h,"report":rep,"index":idx,"parts":parts},sort_keys=True),flush=True)
