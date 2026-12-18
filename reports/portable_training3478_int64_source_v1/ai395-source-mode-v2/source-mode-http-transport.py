import hashlib,json,os,shutil,stat,time,urllib.request
from pathlib import Path
MANIFEST=json.loads("{\"new\":[{\"name\":\"common.py\",\"bytes\":12164,\"sha256\":\"03a9648848f924eab56c189dbd779c0981e92e4ffb5a9a3c83b08ef8041099e4\",\"git_sha\":\"6f2d714aecdb6d85718bc5939878dee15b4f474d\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/cb56622c2fca278e0c48aaf8364703fffe07f8f6/reports/portable_training3478_int64_source_v1/creation-umask-v1/inputs/candidate/common.py\"},{\"name\":\"source.py\",\"bytes\":28519,\"sha256\":\"b445f3e6fc38c324fa9b3c87be55dc1ff26846edba00c02aaa307e87eeb08a2b\",\"git_sha\":\"5f68f44b8a372479a0871c523a8d2bf68325c0da\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/cb56622c2fca278e0c48aaf8364703fffe07f8f6/reports/portable_training3478_int64_source_v1/creation-umask-v1/inputs/candidate/source.py\"},{\"name\":\"inputs.json\",\"bytes\":1025,\"sha256\":\"2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828\",\"git_sha\":\"e06ebf4590c852558fce66bd52590d11a74b9912\",\"url\":\"https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/cb56622c2fca278e0c48aaf8364703fffe07f8f6/reports/portable_training3478_int64_source_v1/creation-umask-v1/inputs/candidate/inputs.json\"}],\"unchanged\":[{\"name\":\"support.py\",\"bytes\":8558,\"sha256\":\"284734feb42bb50742a2666ba5cc9572b964f2347e0765e1a01a1631225d7f62\",\"from\":\"/tmp/heptatorch-e891-ai395-source-inputs-http-c10d-v2/repository/tools/current_runtime/portable_training3478_int64_source_v1/support.py\"},{\"name\":\"producer-inputs.json\",\"bytes\":4156,\"sha256\":\"2410e21ad9f8051104052cb6ed35bb7b96378abbf1980d2b3a59b4faa8690a44\",\"from\":\"/tmp/heptatorch-e891-ai395-source-inputs-http-c10d-v2/repository/tools/current_runtime/portable_training3478_int64_source_v1/producer-inputs.json\"}]}")
OUT=Path("/tmp/heptatorch-e891-ai395-source-mode-consumer-c10d-v1")
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def physical(p):
 s=p.lstat();return {n:getattr(s,n) for n in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 need(p.resolve(strict=True)==p,"canonical source file")
 before=physical(p);need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"]==1,"regular single-link source")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd);need((s.st_dev,s.st_ino)==(before["st_dev"],before["st_ino"]),"opened original source")
  with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read(131073)
 finally:os.close(fd)
 need(len(raw)<=131072 and len(raw)==before["st_size"] and physical(p)==before,"whole unchanged source")
 return raw,before
def save(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:
  os.fchmod(fd,0o644)
  with os.fdopen(fd,"wb",closefd=False) as f:f.write(raw);f.flush();os.fsync(fd)
 finally:os.close(fd)
 actual,record=read(p);need(actual==raw and stat.S_IMODE(record["st_mode"])==0o644,"entire fresh exact644 file")
 return {"path":str(p),**pin(actual),"physical":record}
need(not OUT.exists() and not OUT.is_symlink() and OUT.parent.resolve(strict=True)==OUT.parent,"fresh consumer staging")
free=shutil.disk_usage(OUT.parent).free;need(free>=21*(1<<30),"original initial disk reserve")
OUT.mkdir(mode=0o700);(OUT/"consumer").mkdir(mode=0o700)
rows=[];originals=[]
for group in ("new","unchanged"):
 for row in MANIFEST[group]:
  if group=="new":
   with urllib.request.urlopen(row["url"],timeout=30) as response:raw=response.read(131073)
  else:
   raw,original=read(Path(row["from"]));need(stat.S_IMODE(original["st_mode"])==0o644,"unchanged original source mode")
   originals.append({"path":row["from"],"physical":original,"pin":pin(raw)})
  need(pin(raw)=={n:row[n] for n in ("bytes","sha256")},"complete immutable source pin")
  if "git_sha" in row:need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_sha"],"complete immutable Git object")
  rows.append({"origin":row,**save(OUT/"consumer"/row["name"],raw)})
need(len(rows)==5 and {p.name for p in (OUT/"consumer").iterdir()}=={r["name"] for g in MANIFEST.values() for r in g},"complete fresh five-file source consumer")
for item in originals:
 raw,current=read(Path(item["path"]));need(current==item["physical"] and pin(raw)==item["pin"],"original input unchanged")
free_after=shutil.disk_usage(OUT).free;need(free_after>=20*(1<<30),"original continuing disk floor")
report={"schema":"heptatorch.e891.source-mode.fresh-consumer-transport.v1","status":"PASS_FIVE_COMPLETE_MODE_FIXED_CONSUMER_FILES_ONLY","files":rows,"unchanged_original_sources":originals,"new_source_consumer_lock_sha256":"2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828","free_before":free,"free_after":free_after,"existing_failed_tree_modified":False,"restored_source_code_executed":False,"compiler_executed":False,"Torch_executed":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();saved=save(OUT/"report.json",raw)
print(json.dumps({"status":report["status"],"files":len(rows),"report":saved},sort_keys=True),flush=True)
