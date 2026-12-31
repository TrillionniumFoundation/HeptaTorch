#!/usr/bin/env python3
"""Freeze every non-Git, non-derived source used by the observed 648-body recovery."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,resource,signal,stat,tarfile,time,zlib
R=Path(__file__).resolve().parent
OUT=R/"portable-origins-v2"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gs(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new local readback")
 return dict(name=str(p.relative_to(OUT)),**pin(b),git_blob_sha=gs(b))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120);start=time.monotonic();OUT.mkdir(exist_ok=False)
 raw=(R/"PREVIOUS_V2_REPORT.json").read_bytes();need(pin(raw)==dict(bytes=2046621,sha256="de925e2b3ca085d247fdb982edd07bd8592d0702de471b40352db72e244d8f75"),"whole actual previous recovery report");report=json.loads(raw)
 sources={}
 for row in report["recovered"]:
  source=row["origin"][0];p=source["source"];want=source["pin"]
  if p in sources:need(sources[p]["pin"]==want,"same complete source for repeated origin")
  else:sources[p]=dict(pin=want)
 need(len(sources)==568 and sum(x["pin"]["bytes"]for x in sources.values())==75080969,"complete exact selected source population")
 local=[];generated=[];git=[]
 for p,row in sorted(sources.items()):
  if "/git-donors-v1/blobs/"in p or"/history-carriers/"in p:
   sha=p.rsplit("/",1)[1];need(len(sha)==40 and all(c in"0123456789abcdef"for c in sha),"exact immutable Git source address");row.update(route="Git",git_blob_sha=sha);git.append(p)
  elif p.startswith(str(R)+"/derived-values/")or p.startswith(str(R)+"/original-values/")or p=="/workspace/heptatorch-source147-v14-frozen-recovery/standalone-stage-v1/derived-values/stage/CORE_GROUP_TASK_CURRENT.py":
   rel="derived-values/stage/CORE_GROUP_TASK_CURRENT.py"if p.startswith("/workspace/")else str(Path(p).relative_to(R));need(".."not in Path(rel).parts,"bounded reconstructed source path");need(pin((R/rel).read_bytes())==row["pin"],"entire fresh original reconstruction equals origin bytes");row.update(route="original-v14-reconstruction",relative_path=rel);generated.append(p)
  else:
   need(p.startswith("/workspace/heptatorch"),"only original task-owned retained source");row.update(route="complete-local-capsule",member="origins/%06d.bin"%len(local));local.append(p)
 need((len(git),len(generated),len(local))==(452,4,112),"all selected routes preserved")
 observations=[]
 with tarfile.open(OUT/"COMPLETE_LOCAL_ORIGINS.tar",mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for p in local:
   path=Path(p);need(path.is_file()and not path.is_symlink(),"ordinary retained origin")
   with path.open("rb")as f:
    before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
   before=[getattr(before,k)for k in FIELDS];after=[getattr(after,k)for k in FIELDS]
   need(before==after==[getattr(path.stat(),k)for k in FIELDS]and stat.S_ISREG(before[2]),"stable original nine-field observation");need(pin(b)==sources[p]["pin"],"entire previously observed original source")
   item=tarfile.TarInfo(sources[p]["member"]);item.size=len(b);item.mode=0o444;item.uid=item.gid=item.mtime=0;archive.addfile(item,io.BytesIO(b));observations.append(dict(original_source=p,member=item.name,**pin(b),actual_before=before,actual_after=after))
 with (OUT/"COMPLETE_LOCAL_ORIGINS.tar").open("rb")as f:tar=f.read()
 compressed=gzip.compress(tar,compresslevel=9,mtime=0);d=zlib.decompressobj(31);inverse=d.decompress(compressed,len(tar)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and inverse==tar,"one entire bounded gzip inverse")
 with tarfile.open(fileobj=io.BytesIO(inverse),mode="r:")as archive:
  members=archive.getmembers();need(len(members)==112 and all(x.isfile()for x in members),"whole original capsule member population")
  expected={x["member"]:x for x in observations}
  for m in members:need(m.name in expected and pin(archive.extractfile(m).read())=={k:expected[m.name][k]for k in("bytes","sha256")},"each complete capsule member inverse")
 for row in observations:need([getattr(Path(row["original_source"]).stat(),k)for k in FIELDS]==row["actual_after"],"all original physical sources unchanged")
 parts=[]
 for offset in range(0,len(compressed),393216):
  b=compressed[offset:offset+393216];part=dict(schema="heptatorch.source147.local-origin-capsule-part.v1",index=len(parts),offset=offset,raw=pin(b),data_base64=base64.b64encode(b).decode());parts.append(put(OUT/"parts"/("PART%03d.json"%len(parts)),enc(part)))
 manifest=dict(schema="heptatorch.source147.complete-selected-origin-capsule.v1",status="PASS_ALL112_ORIGINAL_SOURCE_BYTES_AND_WHOLE_CAPSULE_INVERSE",source_report=pin(raw),source_report_carrier_git="265771db2a868dd3948c8a64d7f631733f70f0a5",selected_sources=sources,source_count=568,Git_sources=452,reconstructed_sources=4,local_sources=112,local_bytes=sum(x["bytes"]for x in observations),observations=observations,archive=pin(tar),compressed=pin(compressed),parts=parts,elapsed_seconds=time.monotonic()-start,resource=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1073741824),originals_unchanged=True,historical_entities_recreated=False,SOURCE_executed=False,full_SOURCE_admission=None)
 put(OUT/"MANIFEST.json",enc(manifest));print(json.dumps({k:manifest[k]for k in("schema","status","source_count","local_sources","local_bytes","archive","compressed","elapsed_seconds","full_SOURCE_admission")},sort_keys=True))
if __name__=="__main__":main()
