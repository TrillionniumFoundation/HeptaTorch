#!/usr/bin/env python3
"""Whole read-only custody for one ended public source case, including failures."""
import argparse,base64,gzip,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("input","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();need(a.input.is_absolute()and a.output.is_absolute()and a.input!=a.output,"separate absolute roles")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 need(not a.output.exists(),"new custody directory");a.output.mkdir(parents=True)
 need(os.statvfs(a.output).f_bavail*os.statvfs(a.output).f_frsize>=67108864,"64MiB custody disk preflight")
 terminal=json.loads((a.input/"TERMINAL.json").read_bytes());need(terminal["reaped"]is True and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True,"ended actual process with both EOFs")
 paths=sorted(p for p in a.input.rglob("*")if not p.is_dir());need(paths and len(paths)==len(set(paths)),"complete unique population")
 need(sum(p.lstat().st_size for p in paths)<=268435456,"complete stored input cap256MiB")
 census=[];zpath=a.output/"complete.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=1)as z:
  for p in paths:
   before=physical(p);need(stat.S_ISREG(before["st_mode"])and not p.is_symlink(),"regular immutable source")
   raw=p.read_bytes();need(len(raw)==before["st_size"]and physical(p)==before,"stable complete source read")
   row=dict(path=p.relative_to(a.input).as_posix(),content=pin(raw),physical=before)
   if p.name.endswith(".gz"):
    size=0;sha=hashlib.sha256()
    try:
     with gzip.GzipFile(fileobj=io.BytesIO(raw),mode="rb")as g:
      while True:
       chunk=g.read(65536)
       if not chunk:break
       size+=len(chunk);need(size<=268435456,"per-gzip decoded cap256MiB");sha.update(chunk)
     row["complete_gzip_readback"]=dict(bytes=size,sha256=sha.hexdigest(),CRC_and_EOF=True)
    except (EOFError,OSError)as e:
     row["incomplete_gzip_readback"]=dict(decoded_prefix_bytes=size,decoded_prefix_sha256=sha.hexdigest(),CRC_and_EOF=False,error_type=type(e).__name__,error=str(e),raw_encoded_input_preserved_completely=True)
   z.writestr(row["path"],raw);census.append(row)
 need(zpath.stat().st_size<=67108864,"whole ZIP cap64MiB")
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[r["path"]for r in census],"whole names order and duplicates")
  for row in census:
   raw=z.read(row["path"]);need(pin(raw)==row["content"],"every member full CRC SHA Git EOF")
   p=a.input/row["path"];need(physical(p)==row["physical"]and pin(p.read_bytes())==row["content"],"final exact original physical and content identity")
 need(sorted(p.relative_to(a.input).as_posix()for p in a.input.rglob("*")if not p.is_dir())==[r["path"]for r in census],"no new or missing original files")
 packed=zpath.read_bytes();whole=pin(packed);parts=[]
 for offset in range(0,len(packed),524288):
  block=packed[offset:offset+524288];name="part-"+str(offset//524288).zfill(3)+".json";raw=enc(dict(schema="heptatorch.complete-binary-transport.part.v1",offset=offset,whole=whole,part=pin(block),base64=base64.b64encode(block).decode()))
  (a.output/name).write_bytes(raw);need((a.output/name).read_bytes()==raw,"whole part write/readback");parts.append(dict(path=name,offset=offset,content=pin(raw),decoded=pin(block)))
 recovered=b"".join(base64.b64decode(json.loads((a.output/r["path"]).read_bytes())["base64"],validate=True)for r in parts);need(recovered==packed,"complete transport inverse")
 index=dict(schema="heptatorch.lowprecision-SGD.public-case-custody.v1",source_root=str(a.input),terminal=pin((a.input/"TERMINAL.json").read_bytes()),actual_terminal_status=terminal,archive=whole,members=census,parts=parts,members_count=len(census),stored_bytes=sum(r["content"]["bytes"]for r in census),whole_CRC_SHA_Git_EOF=True,source_VM_reexecuted=False,Torch_reexecuted=False,native_executed=False,new_qualification=False)
 ib=enc(index);(a.output/"INDEX.json").write_bytes(ib)
 report=dict(status="PASS_COMPLETE_ENDED_CASE_CUSTODY_ONLY",input=str(a.input),archive=whole,index=pin(ib),members=len(census),parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,source_VM_reexecuted=False,Torch_reexecuted=False,native_executed=False)
 rb=enc(report);(a.output/"REPORT.json").write_bytes(rb);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
