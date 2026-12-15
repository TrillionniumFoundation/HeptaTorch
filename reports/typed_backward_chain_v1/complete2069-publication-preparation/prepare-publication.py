import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o077)
PUB=Path("/data/heptatorch-1b03-backward221-complete2069-publication-v1")
ARC=Path("/data/heptatorch-1b03-backward221-complete2069-archive-v1")
STAGE=Path("/data/heptatorch-1b03-backward221-complete2069-archive-source-v1")
CONTROL=Path("/data/heptatorch-1b03-backward221-complete2069-control-v1")
PREFIX="evidence/typed-backward221-complete2069/"
def need(v,m):
 if not v:raise ValueError(m)
def identity(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary input")
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))and n==a.st_size,"stable whole input")
 return dict(bytes=n,sha256=h.hexdigest())
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
def save(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
payload=json.loads(sys.stdin.buffer.read())
a=unpack(payload["archive_authority"]);streams=unpack(payload["archive_complete_streams"])
need(a["state"]=="succeeded"and a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and not a["timed_out"]and not a["cancelled"],"actual terminal archive process")
need(a["job_id"]==streams["job_id"]and a["terminal_publication_confirmed"],"matching archive process streams")
for c in("stdout","stderr"):
 s=streams[c];need(s["offset"]==s["next_offset"]==s["size"]==0 and s["eof"]and s["bytes_hex"]==s["text"]=="","complete zero outer streams")
 need(a["log_bytes"][c]["seen"]==a["log_bytes"][c]["stored"]==0 and a["log_synced"][c]and not a["log_truncated"][c]and a["log_errors"][c]is None,"complete durable archive output")
result=json.loads((ARC/"archive-readback.json").read_bytes())
need(result["status"]=="PASS_COMPLETE2069_ALL_NATIVE_AND_RAW_ARCHIVE_BYTE_REPLAY"and result["reference_cases"]==148 and result["inherited_reference_cases"]==136,"full numeric and physical archive")
need(result["source_sha256"]=="3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"and result["native_sha256"]=="346f56cb878cc55b3df5186b1bb732b91d50f8e10fb321aa2949eec1de8aacf1","exact2069")
need(not result["missing_inputs"]and result["every_member_compared_byte_for_byte_to_original"]and result["entire_gzip_stream_compared_byte_for_byte"]and result["entire_upload_parts_compared_byte_for_byte"],"complete original bytes")
need(identity(result["archive"]["path"])=={k:result["archive"][k]for k in("bytes","sha256")},"whole compressed archive stable")
publisher=PUB/"source/commit_backward221_complete2069_exact_files_data_v1.py"
need(identity(publisher)==dict(bytes=9929,sha256="4cbb8e65c8c76f58b72dae8f123b72ce8abee1d92f63d135b342708a3a4f6111"),"fixed scoped publisher")
out=PUB/"prepared-inputs-v1";out.mkdir(exist_ok=False)
save(out/"process-authorities.json",payload)
(out/"prepare.py").write_text(payload["preparation_source"])
metadata=[]
def add(relative,p):
 metadata.append(dict(path=PREFIX+relative,source=str(p),**identity(p)))
for name in("archive-readback.json","manifest.json","SHA256SUMS","COMPRESSED_SHA256SUMS"):add(name,ARC/name)
for name in("commit_backward221_complete2069_exact_files_data_v1.py","stage.json"):add("publisher/"+name,PUB/"source"/name)
for name in("archive_backward221_complete2069_v1.py","archive_evidence.py","stage.json"):add("archiver/"+name,STAGE/name)
for p in sorted((STAGE/"execution-v1").rglob("*")):
 if p.is_dir():continue
 add("archiver/execution/"+str(p.relative_to(STAGE/"execution-v1")),p)
for p in sorted((CONTROL/"process").rglob("*")):
 if p.is_dir():continue
 add("archiver/internal-process/"+str(p.relative_to(CONTROL/"process")),p)
add("publication-preparation/process-authorities.json",out/"process-authorities.json")
add("publication-preparation/prepare.py",out/"prepare.py")
parts=[]
position=0;digest=hashlib.sha256()
with Path(result["archive"]["path"]).open("rb")as original:
 for index,part in enumerate(result["upload_parts"]):
  need(part["index"]==index and part["offset"]==position,"ordered contiguous archive pieces")
  p=Path(part["path"]);need(p.parent==ARC,"exact archive directory")
  need(identity(p)=={k:part[k]for k in("bytes","sha256")},"whole immutable upload piece")
  with p.open("rb")as f:
   for b in iter(lambda:f.read(1<<20),b""):
    need(b==original.read(len(b)),"entire original compressed byte stream")
    digest.update(b);position+=len(b)
  parts.append(dict(path=PREFIX+p.name,source=str(p),**identity(p)))
 need(not original.read(1),"whole compressed stream consumed")
need(dict(bytes=position,sha256=digest.hexdigest())=={k:result["archive"][k]for k in("bytes","sha256")},"exact ordered reconstruction")
need(sum(f["bytes"]for f in metadata)<=80000000,"bounded metadata publication")
groups=[metadata]
for part in parts:
 if sum(f["bytes"]for f in groups[-1])+part["bytes"]<=80000000:groups[-1].append(part)
 else:groups.append([part])
batches=[]
for index,files in enumerate(groups):
 need(files and len({f["path"]for f in files})==len(files)and all(f["bytes"]<100000000 for f in files),"whole unique publish files")
 manifest=out/("manifest-%02d.json"%index);save(manifest,dict(files=files))
 batches.append(dict(index=index,manifest=str(manifest),manifest_identity=identity(manifest),files=len(files),bytes=sum(f["bytes"]for f in files),create_branch=index==0))
report=dict(schema="heptatorch.typed-backward221.complete2069-publication-plan.v1",status="PREPARED_ALL_EXACT_ARCHIVE_UPLOAD_BATCHES",branch="codex/hia-backward221-complete2069-20261214",first_parent=payload["first_parent"],batches=batches,archive=result["archive"],ordered_archive_parts=parts,members=result["members"],regular_files=result["regular_files"],archive_authority_job=a["job_id"],git_commands_executed=False,source_sha256=result["source_sha256"],native_sha256=result["native_sha256"])
save(out/"plan.json",report)
print(json.dumps(report,sort_keys=True))
