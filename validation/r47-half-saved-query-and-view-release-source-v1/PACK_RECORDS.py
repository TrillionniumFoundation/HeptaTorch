"""Preserve exact completed source controls and actual receipts; never rerun a gate."""
import base64,hashlib,json,os,pathlib,stat,sys,time,traceback,zlib
P=pathlib.Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=P(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular");b=f.read();c=os.fstat(f.fileno())
 d=p.stat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 if expected is not None:need(pin(b)==ident(expected),"complete expected bytes "+str(p))
 return b
def put(path,b):
 if not isinstance(b,bytes):b=enc(b)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)==b,"whole write readback");return dict(path=str(path),**pin(b))
q=json.loads(read(P(sys.argv[1])));out=P(q["output"]);need(not out.exists(),"new archive output");out.mkdir()
R={"schema":"r47.case397400.source-record-archive.actual.v1","started_ns":time.time_ns(),"source_gate_reexecuted":False,"compiler_executed":False,"native_executed":False}
try:
 raw_members={}
 for name,e in q["files"].items():
  p=P(name);need(not p.is_absolute()and".."not in p.parts and str(p)==name,"record member")
  raw_members[name]=read(e["path"],e)
 before=json.loads(raw_members["source/PARENT_SOURCE_INDEX.json"]);after=json.loads(raw_members["source/STATIC_SOURCE_INDEX.json"])
 ix=q["external_complete110_inverse"];compressed=read(ix["file"]["path"],ix["file"]);decoded=zlib.decompress(compressed);need(pin(decoded)==ix["decoded"],"full external inverse decoded bytes")
 inverse=json.loads(decoded);need(inverse["before_index"]==before and inverse["after_index"]==after,"complete original and final indices")
 checked=0
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(set(inverse["groups"][group])==set(before[group])==set(after[group])and len(after[group])==count,"all110 inverse keys")
  for n,e in inverse["groups"][group].items():
   b=e["before_utf8"].encode();a=e["after_utf8"].encode()
   need(pin(b)==e["before"]==ident(before[group][n])and pin(a)==e["after"]==ident(after[group][n]),"whole inverse endpoints")
   need(read(before[group][n]["path"],before[group][n])==b and read(after[group][n]["path"],after[group][n])==a,"complete current original and candidate bytes")
   checked+=1
 need(checked==110,"all110")
 members={n:dict(original_path=q["files"][n]["path"],**pin(b),encoding="base64",data_base64=base64.b64encode(b).decode())for n,b in sorted(raw_members.items())}
 payload=enc({"schema":"r47.case397400.complete-records.lossless-base64.v1","members":members})
 packed=zlib.compress(payload,9);need(zlib.decompress(packed)==payload,"whole packed payload")
 roundtrip=json.loads(zlib.decompress(packed));need(set(roundtrip["members"])==set(raw_members),"all record members")
 for n,e in roundtrip["members"].items():need(base64.b64decode(e["data_base64"],validate=True)==raw_members[n],"every exact archived member")
 p=put(out/"RECORDS.json.zlib.b64",base64.b64encode(packed))
 idx={"schema":"r47.case397400.complete-record-index.v1","count":len(members),"bytes":sum(len(b)for b in raw_members.values()),"payload":{"codec":"base64+zlib","file":p,"compressed":pin(packed),"decoded":pin(payload)},"members":{n:{k:e[k]for k in("original_path","bytes","sha256")}for n,e in members.items()},"external_complete110_inverse":ix,"all110_current_endpoints_and_whole_inverse_verified":True,"scope":q["scope"]}
 ip=put(out/"RECORD_INDEX.json",idx)
 for n,e in q["files"].items():need(read(e["path"],e)==raw_members[n],"original record unchanged")
 R.update(status="PASS_COMPLETE_SOURCE_RECORD_CUSTODY_ONLY",record_index=ip,payload=p,archived_members=len(members),all110_inverse_and_current_files_checked=True,large_inverse_embedded=False,large_inverse_external=ix,source_handoff=q["source_handoff"])
except BaseException as e:R.update(status="FAIL_SOURCE_RECORD_ARCHIVE",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
R["finished_ns"]=time.time_ns();rp=put(out/"REPORT.json",R)
hp=put(out/"HANDOFF.json",{"status":R["status"],"report":rp,"record_index":R.get("record_index"),"payload":R.get("payload"),"source_gate_reexecuted":False,"compiler_executed":False,"native_executed":False})
print(json.dumps({"status":R["status"],"handoff":hp},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_SOURCE_RECORD_CUSTODY_ONLY"else 1)
