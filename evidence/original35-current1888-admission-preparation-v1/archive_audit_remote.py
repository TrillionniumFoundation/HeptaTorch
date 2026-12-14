import hashlib,json,os,pathlib,stat,sys,tarfile,time
from compression import zstd
src=pathlib.Path("/home/qq/heptatorch-work/20261212-d6378243294f/kernels-original35-v10/original35-prepared.tar.zst")
out=pathlib.Path("/home/qq/heptatorch-work/20261213-7806b6816f33/original35-archive-audit-v1")
out.mkdir(parents=True,exist_ok=False)
start=time.time()
def enc(v): return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def dump(n,v): (out/n).write_bytes(enc(v))
meta={"schema":"heptatorch.original35-current1888.archive-audit.v1","status":"RUNNING","archive":str(src),"source_stat":list(src.stat()),"native_executed":False,"Torch_executed":False,"current1888_qualified":False}
dump("report.json",meta)
h=hashlib.sha256()
with src.open("rb") as f:
 while raw:=f.read(1024*1024): h.update(raw)
meta["archive_sha256"]=h.hexdigest();meta["archive_bytes"]=src.stat().st_size
wanted={"rankn-preparation.json","actual-profile.json","run-config.json","derivations.json","rankn-source-chain.json","rankn-source-proof.json","rankn-partition-proof.json"}
selected=[];count=0;size=0;types={};roots=set();jsonsummaries={}
try:
 with (out/"members.jsonl").open("wb") as log, zstd.ZstdFile(src,"rb") as stream, tarfile.open(fileobj=stream,mode="r|") as ar:
  for member in ar:
   count+=1;size+=member.size;types[member.type.decode("ascii","replace")]=types.get(member.type.decode("ascii","replace"),0)+1
   p=pathlib.PurePosixPath(member.name);roots.add(p.parts[0] if p.parts else "")
   row={"name":member.name,"size":member.size,"mode":member.mode,"type":member.type.decode("ascii","replace"),"linkname":member.linkname}
   if member.isfile() and p.name in wanted and member.size<=32*1024*1024:
    data=ar.extractfile(member).read()
    assert len(data)==member.size
    digest=hashlib.sha256(data).hexdigest()
    target="selected-%03d-%s"%(len(selected),p.name)
    with (out/target).open("xb") as f:f.write(data)
    os.chmod(out/target,member.mode)
    item=dict(row,sha256=digest,extracted=target)
    selected.append(item)
    obj=json.loads(data)
    scalar={k:v for k,v in obj.items() if not isinstance(v,(dict,list))} if isinstance(obj,dict) else {}
    structure={k:len(v) for k,v in obj.items() if isinstance(v,(dict,list))} if isinstance(obj,dict) else {"length":len(obj)}
    jsonsummaries[member.name]={"scalar":scalar,"structure":structure}
   log.write((json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode())
 meta.update(status="PASS_COMPLETE_ARCHIVE_HEADER_SCAN",members=count,logical_bytes=size,member_types=types,roots=sorted(roots),selected=selected,selected_summaries=jsonsummaries,elapsed_seconds=time.time()-start)
 inv=(out/"members.jsonl")
 hi=hashlib.sha256()
 with inv.open("rb") as f:
  while b:=f.read(1024*1024):hi.update(b)
 meta["members_jsonl"]={"bytes":inv.stat().st_size,"sha256":hi.hexdigest()}
except BaseException as e:
 meta.update(status="FAIL_ARCHIVE_HEADER_SCAN",error=repr(e),members_seen=count,elapsed_seconds=time.time()-start)
 dump("report.json",meta);raise
dump("report.json",meta)
print(json.dumps(meta,sort_keys=True,separators=(",",":")))
