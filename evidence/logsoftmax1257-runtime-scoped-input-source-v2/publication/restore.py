#!/usr/bin/env python3
"""Restore explicit1257 scoped-input source evidence; execute no restored artifact."""
import argparse,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath
SCHEMA="heptatorch.logsoftmax1257.scoped-input-source-evidence.v2"
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();z=path.lstat()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(s)==key(z) and len(raw)==s.st_size,"whole stable input")
 if pin is not None:need(sha(raw)==pin,"complete expected SHA")
 return raw
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def canonical(name):
 need(type(name) is str and name and "\\" not in name and "\x00" not in name,"canonical string")
 p=PurePosixPath(name)
 need(not p.is_absolute() and str(p)==name and all(x not in ("",".","..") for x in p.parts),"canonical relative path")
 return p
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"pure unoptimized restoration")
 catraw=read(a.catalog,a.expected_catalog_sha256);cat=json.loads(catraw)
 indexraw=read(a.index,a.expected_index_sha256);index=json.loads(indexraw)
 need(cat["schema"]==SCHEMA and index["schema"]==SCHEMA+".archive-index","exact schema")
 need(cat["native_qualification_transferred"] is False and cat["physical_source_inputs_archive_included"] is False and cat["complete_source_input_identities_included"] is True and cat["actual_runtime_source_gate_completed"] is True and cat["physical_source_inputs_listed"]==1795 and cat["original_physical_input_identities"]==1758 and cat["source_recomputations"]==2 and cat["old_runtime_deadline_seconds"]==1800 and cat["reference_deadline_seconds"]==300 and cat["control_fixture_bytes_archive_included"] is False and cat["complete_runtime_executed_by_this_package"] is False and cat["owner_protocol_qualified"] is False and cat["autograd_qualified"] is False,"explicit completed SOURCE and pending runtime boundary")
 rows=cat["files"];need(len(rows)==cat["files_count"] and len({r["path"] for r in rows})==len(rows),"complete unique original census")
 need(sum(r["bytes"] for r in rows)==cat["original_bytes"] and index["catalog_sha256"]==sha(catraw),"whole original domain")
 names=[r["path"] for r in rows]
 for r in rows:
  canonical(r["path"]);need(type(r["bytes"]) is int and r["bytes"]>=0 and type(r["mode"]) is int and 0<=r["mode"]<=0o777 and len(r["sha256"])==64,"complete file metadata")
 parts=[]
 for row in index["parts"]:
  p=canonical(row["path"]);need(p.parts[0]=="parts" and len(p.parts)==2,"exact part domain")
  raw=read(a.index.parent.joinpath(*p.parts),row["sha256"])
  need(len(raw)==row["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"],"complete compressed part identity")
  parts.append(raw)
 compressed=b"".join(parts)
 need(len(compressed)==index["archive_bytes"] and sha(compressed)==index["archive_sha256"],"whole compressed archive")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);rawtar=dec.decompress(compressed,max_length=index["tar_bytes"]+1)
 need(dec.eof and not dec.unused_data and len(rawtar)==index["tar_bytes"] and sha(rawtar)==index["tar_sha256"],"single complete bounded tar")
 out=a.output.absolute();need(not out.exists() and not out.is_symlink() and out.parent.is_dir(),"fresh restore directory")
 need(all(not p.is_symlink() for p in (out.parent,*out.parents)),"non-symlink output ancestors")
 verified=[]
 with tarfile.open(fileobj=io.BytesIO(rawtar),mode="r:") as archive:
  members=archive.getmembers();need([m.name for m in members]==names+["MANIFEST.json"],"all exact ordered members plus one catalog")
  for m,row in zip(members,rows+[dict(path="MANIFEST.json",bytes=len(catraw),mode=0o600,sha256=sha(catraw))]):
   need(m.type==tarfile.REGTYPE and not m.linkname and not m.pax_headers and m.uid==m.gid==0 and m.uname==m.gname=="" and m.mtime==0 and m.mode==row["mode"] and m.size==row["bytes"],"complete canonical regular member metadata")
   stream=archive.extractfile(m);need(stream is not None,"whole member stream")
   raw=stream.read();need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"complete original bytes")
   verified.append((row,raw))
 out.mkdir(mode=0o700)
 for row,raw in verified:
  path=out.joinpath(*canonical(row["path"]).parts);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
  fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,"wb") as f:f.write(raw)
  path.chmod(row["mode"]);need(read(path)==raw and stat.S_IMODE(path.lstat().st_mode)==row["mode"],"physical complete restored bytes and mode")
 need(sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())==sorted(names+["MANIFEST.json"]),"no extra or missing restored files")
 report=dict(status="RESTORED_COMPLETE_DECLARED_SCOPED_INPUT_SOURCE_EVIDENCE_ONLY",files=len(rows),tar_members=len(verified),original_bytes=cat["original_bytes"],catalog_sha256=sha(catraw),index_sha256=sha(indexraw),archive_sha256=sha(compressed),all_original_modes_and_bytes_equal=True,physical_source_inputs_listed=cat["physical_source_inputs_listed"],physical_source_inputs_archive_included=False,native_executed=False,Torch_executed=False)
 raw=enc(report)
 with a.report.open("xb") as f:f.write(raw)
 need(read(a.report)==raw,"complete report readback")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for n in ("catalog","index","output","report"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("catalog","index"):p.add_argument("--expected-"+n+"-sha256",required=True)
 main(p.parse_args())
