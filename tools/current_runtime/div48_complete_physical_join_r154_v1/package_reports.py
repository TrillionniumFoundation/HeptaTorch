"""Package complete already-finished offline physical-readback reports."""
import base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-owner-div48-physical-r154-v1")
SOURCE=ROOT/"actual-v1"
OUTPUT=ROOT/"report-archive-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def main():
 need(not OUTPUT.exists(),"fresh output archive directory")
 files={}
 for p in sorted(SOURCE.iterdir()):
  st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"all actual reports regular and single-link")
  raw=p.read_bytes();need(len(raw)==st.st_size,"whole actual report bytes")
  files[p.name]=dict(**pin(raw),mode=stat.S_IMODE(st.st_mode))
 need(len(files)==51 and sum(v["bytes"] for v in files.values())==9767039,"whole completed output population")
 need(files["report.json"]["sha256"]=="70f43c8ee55c6353e9548d57cc171c742036e46430bc704c8471707c3f48bee3","actual full completed report")
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT) as tf:
  for name,row in files.items():
   raw=(SOURCE/name).read_bytes();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole input reread")
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=row["mode"];info.mtime=0
   tf.addfile(info,io.BytesIO(raw))
 tar=stream.getvalue();packed=gzip.compress(tar,compresslevel=9,mtime=0)
 need(gzip.decompress(packed)==tar,"complete gzip roundtrip")
 OUTPUT.mkdir();(OUTPUT/"parts").mkdir()
 (OUTPUT/"complete-physical-reports.tar.gz").write_bytes(packed)
 encoded=base64.b64encode(packed).decode()
 parts=[]
 for offset in range(0,len(encoded),240000):
  name="parts/report-part-%03d.b64"%(offset//240000)
  raw=(encoded[offset:offset+240000]+"\n").encode();(OUTPUT/name).write_bytes(raw)
  parts.append(dict(path=name,**pin(raw),base64_offset=offset))
 manifest=dict(schema="heptatorch.div48.complete-physical-report-archive.r154.v1",
               complete_tar=pin(tar),complete_gzip=pin(packed),files=files,
               output_files=51,output_bytes=9767039,parts=parts,
               original_runtime_or_reference_or_replay_rerun=False,
               actual_report_pin={k:files["report.json"][k] for k in ("bytes","sha256")})
 (OUTPUT/"portable-manifest.json").write_bytes(encode(manifest))
 recovered=base64.b64decode("".join((OUTPUT/p["path"]).read_text().strip() for p in parts),validate=True)
 need(recovered==packed,"all published fragments reconstruct complete gzip")
 restored={}
 with tarfile.open(fileobj=io.BytesIO(gzip.decompress(recovered)),mode="r:") as tf:
  for item in tf:
   need(item.isfile() and item.name in files and item.name not in restored,"only every exact original report")
   raw=tf.extractfile(item).read();need(raw==(SOURCE/item.name).read_bytes(),"whole complete output and tar bytes equal")
   restored[item.name]=dict(**pin(raw),mode=item.mode)
 need(restored==files,"entire original report corpus and modes roundtrip")
 for name,row in files.items():
  need(dict(**pin((SOURCE/name).read_bytes()),mode=stat.S_IMODE((SOURCE/name).lstat().st_mode))==row,"every original output reread")
 print(json.dumps(dict(status="PASS_ALL51_COMPLETE_PHYSICAL_REPORTS_ARCHIVED",manifest=pin((OUTPUT/"portable-manifest.json").read_bytes()),tar=pin(tar),gzip=pin(packed),parts=len(parts)),sort_keys=True))
if __name__=="__main__":main()
