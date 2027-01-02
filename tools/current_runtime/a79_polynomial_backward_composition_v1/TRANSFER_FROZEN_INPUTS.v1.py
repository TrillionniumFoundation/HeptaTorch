import base64,hashlib,json,os,pathlib,resource,signal,stat
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(10)
ROOT=pathlib.Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main(raw):
 d=json.loads(raw);assert d["schema"]=="heptatorch.complete-frozen-source-transfer.v1"
 rows=[]
 for row in d["files"]:
  n=pathlib.PurePosixPath(row["name"]);assert not n.is_absolute()and str(n)==row["name"]and ".."not in n.parts
  p=ROOT/"frozen"/n;assert all(not x.is_symlink()for x in(p,*p.parents));b=row["raw"].encode();assert pin(b)==row["content"];p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():assert p.is_file()and p.read_bytes()==b
  else:
   with p.open("xb")as f:assert f.write(b)==len(b)
  assert p.read_bytes()==b;s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  rows.append(dict(path=str(p),content=pin(b),physical={k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")}))
 report=dict(schema="heptatorch.frozen-transfer.receipt.v1",status="PASS_COMPLETE_SOURCE_BYTES",index=d["index"],files=rows,no_native_model_or_reference_execution=True)
 out=ROOT/"transfer-receipts";out.mkdir(exist_ok=True);p=out/("part-%04d.json"%d["index"]);body=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:assert f.write(body)==len(body)
 assert p.read_bytes()==body
 print(json.dumps({"status":report["status"],"index":d["index"],"files":len(rows),"receipt":pin(body)},sort_keys=True),flush=True)
