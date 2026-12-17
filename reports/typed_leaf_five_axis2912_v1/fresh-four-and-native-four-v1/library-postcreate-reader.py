#!/usr/bin/env python3
import argparse,gzip,hashlib,json,os,tarfile,zipfile
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def hfile(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(f):
 h=hashlib.sha256();n=0
 for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
 return {"bytes":n,"sha256":h.hexdigest()}
p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--receipt",type=Path,required=True);p.add_argument("--expected-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
d=json.loads(a.receipt.read_text())["structuredContent"];need(d["status"]=="succeeded","actual Library create")
need(a.archive.stat().st_size==d["file_size_bytes"] and hfile(a.archive)==a.expected_sha256,"whole saved archive identity")
attrs={r["name"]:r["value"] for r in d.get("xattrs",[])}
attrs["user.library-file-id"]=d["library_file_id"]
for k,v in attrs.items():
 try: old=os.getxattr(a.archive,k).decode()
 except OSError:old=None
 need(old in (None,v),"never overwrite a different Library identity")
 os.setxattr(a.archive,k,v.encode())
need({k:os.getxattr(a.archive,k).decode() for k in attrs}==attrs,"all official xattrs read back")
with zipfile.ZipFile(a.archive) as z:
 names=z.namelist();need(len(set(names))==len(names),"unique ZIP names")
 members={}
 for name in names:
  need(not name.startswith("/") and ".." not in Path(name).parts,"safe ZIP")
  with z.open(name) as f:members[name]=read(f)
 manifests=[n for n in names if n.endswith(".manifest.jsonl.gz")];tars=[n for n in names if n.endswith(".tar.gz")]
 need(len(manifests)==len(tars)==1,"one complete manifest and original gzip")
 rows=[json.loads(x) for x in gzip.decompress(z.read(manifests[0])).splitlines()];need(len({r["path"] for r in rows})==len(rows),"unique tar names")
 count=0;raw=0
 with z.open(tars[0]) as compressed:
  with gzip.GzipFile(fileobj=compressed,mode="rb") as gz:
   with tarfile.open(fileobj=gz,mode="r|") as tf:
    for ti in tf:
     need(count<len(rows),"no extra tar member");r=rows[count]
     need(ti.name==r["path"] and ti.mode==r["mode"],"original tar name/mode")
     if r["type"]=="file":
      need(ti.isfile() and ti.size==r["bytes"],"file type and bytes")
      actual=read(tf.extractfile(ti));need(actual=={k:r[k] for k in ("bytes","sha256")},"all original file bytes")
      raw+=actual["bytes"]
     elif r["type"]=="directory":need(ti.isdir(),"directory type")
     else:need(ti.issym() and ti.linkname==r["target"],"exact symlink")
     count+=1
   need(count==len(rows),"all manifest members")
   while gz.read(1048576):pass
 need(z.testzip() is None,"all ZIP CRC")
need(hfile(a.archive)==a.expected_sha256,"whole saved archive unchanged after complete read")
report={"status":"PASS_LIBRARY_CREATE_AND_COMPLETE_ORIGINAL_MEMBER_POSTCREATE_READBACK",
 "archive":str(a.archive),"bytes":a.archive.stat().st_size,"sha256":a.expected_sha256,
 "library_file_id":d["library_file_id"],"file_id":d["file_id"],"version":d["current_version_number"],
 "all_official_xattrs_applied_and_read_back":attrs,"zip_members":members,
 "tar_entries":len(rows),"tar_files":sum(r["type"]=="file" for r in rows),"raw_file_bytes":raw,
 "all_member_bytes_modes_types_links_sha256":True,"ZIP_and_gzip_CRC_EOF":True,
 "independent_remote_redownload_claimed":False,
 "scope":"complete original archive readback on the exact local file after successful official Library create; no new native/Torch execution"}
a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps({k:report[k] for k in ("status","bytes","sha256","library_file_id","tar_entries","tar_files","raw_file_bytes")}))
