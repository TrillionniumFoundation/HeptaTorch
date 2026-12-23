#!/usr/bin/env python3
"""Restore the exact published F64 execution evidence; host-only members stay explicit."""
import argparse,base64,hashlib,io,json,lzma,os,pathlib,stat,tarfile
HERE=pathlib.Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular independent input "+str(p))
 return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
def read(p,e=None):
 a=ident(p);b=p.read_bytes();need(ident(p)==a,"input changed "+str(p))
 if e:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"input pin "+str(p))
 return b
def safe(s):
 p=pathlib.PurePosixPath(s);need(isinstance(s,str)and not p.is_absolute()and str(p)==s and s not in(".","")and all(x not in("..",".","")for x in p.parts)and "\\"not in s,"unsafe member");return p
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=pathlib.Path,required=True);a.add_argument("--report",type=pathlib.Path,required=True);a.add_argument("--inputs-sha256",required=True);args=a.parse_args()
 out=args.output.absolute();rp=args.report.absolute();need(not out.exists()and not rp.exists()and not rp.is_relative_to(out),"new output and external report required")
 ib=read(HERE/"INPUTS.json");need(hashlib.sha256(ib).hexdigest()==args.inputs_sha256,"inputs digest");inputs=json.loads(ib)
 files_index={}
 for part in inputs["file_pages"]:
  safe(part["path"]);page=json.loads(read(HERE/part["path"],part))
  for name,e in page["files"].items():need(name not in files_index,"unique input path");files_index[name]=e
 extra={p["path"]:{k:p[k]for k in("bytes","sha256")}for p in inputs["file_pages"]};need(set(files_index).isdisjoint(extra),"file page collision");files_index.update(extra)
 names=sorted(files_index);need(sorted(p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file())==sorted(names+["INPUTS.json"]),"evidence membership")
 before={}
 for name,e in files_index.items():safe(name);read(HERE/name,e);before[name]=ident(HERE/name)
 indexraw=b"".join(read(HERE/part["path"],part)for part in inputs["index"]["parts"]);need(pin(indexraw)=={k:inputs["index"][k]for k in("bytes","sha256")},"complete archive index");index=json.loads(indexraw)
 def decode(spec):
  chunks=[]
  for part in spec["parts"]:
   b=read(HERE/part["path"],part);need(b.endswith(b"\n")and len(b)<=65536,"base64 shape");chunks.append(base64.b64decode(b[:-1],validate=True))
  data=b"".join(chunks);need(pin(data)==spec["compressed"],"compressed archive digest");return data
 def manifest(spec):
  b=lzma.decompress(decode(spec));need(pin(b)==spec["uncompressed"],"manifest digest");return json.loads(b)
 public=manifest(index["public_members"]);custody=manifest(index["complete_custody"]);excluded=manifest(index["excluded"])
 files=public["files"];by={f["path"]:f for f in files};allby={f["path"]:f for f in custody["files"]};xb={f["path"]:f for f in excluded["files"]}
 need(len(by)==len(files)and len(allby)==len(custody["files"])and len(xb)==len(excluded["files"]),"unique manifest members")
 need(set(by).isdisjoint(xb)and set(by)|set(xb)==set(allby),"complete public/host partition")
 for name,f in by.items():need(f==allby[name]and f["public_evidence"]is True,"public custody equality")
 for name,f in xb.items():need(f==allby[name]and f["public_evidence"]is False and f.get("host_only_reason"),"host-only custody equality")
 need(public["archive_storage"]=="sha256_blobs"and index["archive_storage"]=="sha256_blobs","archive storage")
 archive=decode(index["archive"]);out.mkdir(parents=True,mode=0o700);seen=set();total=0;blob_files={}
 for f in files:blob_files.setdefault(f["sha256"],[]).append(f)
 seen_blobs=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as t:
  for m in t:
   need(m.isfile()and m.name.startswith("blobs/")and m.mode==0o644,"blob member");digest=m.name[6:];need(len(digest)==64 and digest in blob_files and digest not in seen_blobs,"unique expected blob")
   b=t.extractfile(m).read();need(hashlib.sha256(b).hexdigest()==digest and len(b)==m.size,"blob digest and size")
   for f in blob_files[digest]:
    safe(f["path"]);need(f["path"]not in seen and pin(b)=={k:f[k]for k in("bytes","sha256")},"member identity")
    p=out/f["path"];p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as w:w.write(b)
    os.chmod(p,f["mode"]);need(read(p)==b,"restored bytes");seen.add(f["path"]);total+=len(b)
   seen_blobs.add(digest)
 need(seen==set(by)and seen_blobs==set(blob_files),"exact archive member set")
 need(sorted(p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file())==sorted(by),"output membership")
 for name,e in files_index.items():need(ident(HERE/name)==before[name],"input physical identity changed");read(HERE/name,e)
 need(read(HERE/"INPUTS.json")==ib,"index unchanged")
 report={"schema":"heptatorch.f64-partition.evidence-restore.r43.v1","status":"PASS_FULL_PUBLIC_MEMBERS_BYTES_MODES_AND_CUSTODY","public_files":len(by),"public_bytes":total,"complete_host_member_count":len(allby),"host_only_member_count":len(xb),"host_archive_downloaded":False,"all_input_bytes_and_nine_fields_unchanged":True,"complete_public_member_set":True,"archive":index["archive"]["compressed"],"members":index["public_members"]["uncompressed"]}
 rp.parent.mkdir(parents=True,exist_ok=True)
 with rp.open("xb")as w:w.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(report),flush=True)
if __name__=="__main__":main()
