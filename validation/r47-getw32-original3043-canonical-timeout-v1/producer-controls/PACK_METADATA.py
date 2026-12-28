"""Lossless metadata package for one original timeout; large raw artifacts remain pinned."""
import base64,hashlib,json,os,stat,subprocess,sys,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert phys(s)==phys(z)==phys(p.stat())and pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
assert len(sys.argv)==4
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
assert q["schema"]=="r47.original3043.timeout-metadata-pack-inputs.v1"and q["raw610MB_offline_archived"]is False
out=Path(sys.argv[3]);assert str(out)==q["output"]and not out.exists();out.mkdir(parents=True)
files={}
for e in q["files"]:
 name=e["name"];assert not Path(name).is_absolute()and ".."not in Path(name).parts and name not in files
 b=read(e);files[name]=dict(source_path=e["path"],**pin(b),whole_utf8=b.decode("utf8"))
for name,s in q["generated"].items():
 assert name not in files
 b=s.encode();files[name]=dict(source_path=None,**pin(b),whole_utf8=s)
plan=json.loads(read(q["plan"]));assert len(plan["cases"])==3043
r=json.loads(files["readonly/REPORT.json"]["whole_utf8"]);last=r["batches"][-1]
owner=r["selected_stop_owner"][-1]["record"];cid=int(owner["label"].split("-")[1]);assert cid==623
v=dict(schema="r47.original3043.timeout-exact-last-case.v1",plan=q["plan"],stop_case=plan["cases"][cid],last_capture_case=plan["cases"][639],pending_frame=last["streams"]["replay"]["requests"]["last_complete_frames"][-1],last_complete_response=last["streams"]["replay"]["responses"]["last_complete_frames"][-1],last_original_owner_checkpoint=owner,comparison_count_confirmed=512,full3043_qualification=False)
b=enc(v);files["readonly/EXACT_LAST_CASE.json"]=dict(source_path=None,**pin(b),whole_utf8=b.decode())
archive=enc(dict(schema="r47.original3043.timeout-lossless-metadata-archive.v1",files=files,original_behavior_result="TIMEOUT",raw610MB_offline_archived=False))
packed=zlib.compress(archive,9);d=zlib.decompressobj();assert d.decompress(packed)+d.flush()==archive and d.eof and not d.unused_data and not d.unconsumed_tail
text=base64.b64encode(packed).decode();parts=[]
for i in range(0,len(text),240000):
 name="ORIGINAL_METADATA.part%03d.zlib.b64"%(i//240000)
 b=(text[i:i+240000]+"\n").encode();put(out/name,b);parts.append(dict(file=name,**pin(b)))
manifest=dict(schema="r47.original3043.timeout-metadata-manifest.v1",archive=pin(archive),compressed=pin(packed),parts=parts,files={n:{k:v[k]for k in("source_path","bytes","sha256")}for n,v in files.items()},logical_files=len(files),retained_original_files=r["retained_file_count"],retained_original_bytes=r["retained_file_bytes"],raw610MB_offline_archived=False,scope="Complete metadata and selected stop raw bytes; all 610018790 original artifact bytes are fully pinned by the original readonly actual but are not embedded.")
mp=put(out/"MANIFEST.json",manifest)
verify=r'''"""Strict default metadata reader. No native execution and no behavior qualification."""
import base64,hashlib,json,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 root=Path(__file__).resolve().parent
 lock=json.loads((root/"LOCK.json").read_bytes())
 raw=(root/"MANIFEST.json").read_bytes();assert pin(raw)==lock["manifest"];m=json.loads(raw)
 chunks=[]
 for p in m["parts"]:
  b=(root/p["file"]).read_bytes();assert pin(b)=={k:p[k]for k in("bytes","sha256")};assert b.endswith(b"\n");chunks.append(b[:-1])
 packed=base64.b64decode(b"".join(chunks),validate=True);assert pin(packed)==m["compressed"]
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==m["archive"]
 a=json.loads(raw);assert a["schema"]=="r47.original3043.timeout-lossless-metadata-archive.v1"and a["raw610MB_offline_archived"]is False
 assert set(a["files"])==set(m["files"])and len(a["files"])==m["logical_files"]
 for n,v in a["files"].items():
  assert pin(v["whole_utf8"].encode())=={k:m["files"][n][k]for k in("bytes","sha256")}=={k:v[k]for k in("bytes","sha256")}
 def obj(n):return json.loads(a["files"][n]["whole_utf8"])
 R=obj("readonly/REPORT.json");idx=obj("readonly/ALL_RETAINED_FILES.json")
 assert len(idx["files"])==11630 and sum(v["bytes"]for v in idx["files"].values())==610018790
 assert R["comparisons_confirmed_only_from_stdout"]==512 and R["full_population"]==3043 and R["matching_started"]is False
 assert len([n for n in a["files"]if n.startswith("operator/")])==16 and"operator/RECORD_VERIFICATION.json"not in a["files"]
 ua=obj("operator/UNIT_AFTER.json");assert"Result=timeout\n"in ua["stdout"]and"ExecMainStatus=15\n"in ua["stdout"]
 rr=obj("operator/RECEIPT.json");assert rr["timeout_seconds"]==1200 and rr["memory_max_bytes"]==4294967296 and rr["observation_check"]
 for batch in R["batches"]:
  for side in("native","replay"):
   for role in("requests","responses"):
    w=batch["streams"][side][role];assert {k:w[k]for k in("bytes","sha256")}=={k:idx["files"][w["path"]][k]for k in("bytes","sha256")}
    for frame in w["last_complete_frames"]:
     b=bytes.fromhex(frame["whole_packet_hex"]);assert pin(b)=={k:frame[k]for k in("bytes","sha256")}
 assert R["batches"][-1]["streams"]["replay"]["requests"]["complete_frames"]==79634 and R["batches"][-1]["streams"]["replay"]["responses"]["complete_frames"]==79633
 assert obj("readonly/EXACT_LAST_CASE.json")["stop_case"]["id"]==623
 result=dict(status="PASS_LOSSLESS_TIMEOUT_METADATA_ONLY",logical_files=len(a["files"]),decoded=pin(raw),retained_files=11630,retained_bytes=610018790,original_behavior_result="TIMEOUT",full3043_qualification=False,raw610MB_offline_archived=False,source_only_or_native_execution=False)
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
'''
vp=put(out/"VERIFY.py",verify.encode());put(out/"LOCK.json",dict(manifest={k:mp[k]for k in("bytes","sha256")},reader={k:vp[k]for k in("bytes","sha256")}))
start=time.monotonic();command=[sys.executable,"-I","-S","-B",str(out/"VERIFY.py")]
p=subprocess.run(command,capture_output=True,timeout=60)
so=put(out/"READER.stdout.log",p.stdout);se=put(out/"READER.stderr.log",p.stderr)
ap=put(out/"READER_ACTUAL.json",dict(command=command,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=so,stderr=se,native_executed=False,scope="child metadata reader under outer600s/4GiB; 60s child wall bound"))
assert p.returncode==0 and p.stderr==b""
report=dict(schema="r47.original3043.timeout-metadata-package.v1",status="PASS_LOSSLESS_METADATA_PACKAGE_ONLY",manifest=mp,reader=vp,reader_actual=ap,logical_files=len(files),decoded=pin(archive),compressed=pin(packed),parts=parts,full3043_qualification=False,raw610MB_offline_archived=False,original_inputs={e["name"]:{k:e[k]for k in("path","bytes","sha256")}for e in q["files"]},originals_reserialized=False)
rp=put(out/"REPORT.json",report);hp=put(out/"HANDOFF.json",dict(status=report["status"],report=rp,manifest=mp,reader=vp,reader_actual=ap,parts=parts))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp,decoded=pin(archive),compressed=pin(packed),parts=len(parts)),sort_keys=True),flush=True)
