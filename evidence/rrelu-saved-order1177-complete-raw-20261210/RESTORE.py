#!/usr/bin/env python3
"""Restore every complete original file and mode from a pinned closed evidence CAS archive."""
import argparse,hashlib,json,os,shutil,stat,tarfile
from pathlib import Path,PurePosixPath
SCHEMA="heptatorch.rrelu-saved-order1177.complete-raw-evidence-cas.v1"
CHUNK=1048576
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(value):
 return isinstance(value,str) and len(value)==64 and all(c in "0123456789abcdef" for c in value)
def relative(name):
 need(isinstance(name,str),"text path");p=PurePosixPath(name)
 need(str(p)==name and not p.is_absolute() and p.parts and not {"",".",".."}&set(p.parts)
  and "\\" not in name and "\x00" not in name,"canonical confined path")
 return p
def pairs(items):
 out={}
 for key,value in items:
  need(key not in out,"duplicate JSON key");out[key]=value
 return out
def invalid_constant(value):raise ValueError("non-finite JSON constant "+value)
def decode(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid_constant)
def canonical(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical_key(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def file_hash(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link file")
 h=hashlib.sha256();n=0
 with path.open("rb") as stream:
  need(physical_key(os.fstat(stream.fileno()))==physical_key(a),"same opened physical file")
  while True:
   raw=stream.read(CHUNK)
   if not raw:break
   h.update(raw);n+=len(raw)
  need(physical_key(os.fstat(stream.fileno()))==physical_key(a),"stable opened entire file")
 need(physical_key(path.lstat())==physical_key(a) and n==a.st_size,"stable complete path")
 return n,h.hexdigest()
def root_catalog(root,files,dirs):
 prefix=root.rstrip("/")+"/";members=[];nf=nb=nd=0
 for row in dirs:
  if row["path"]==root or row["path"].startswith(prefix):
   members.append(dict(path=row["path"][len(prefix):] if row["path"]!=root else ".",kind="directory",mode=row["mode"]));nd+=1
 for row in files:
  if row["path"].startswith(prefix):
   members.append(dict(path=row["path"][len(prefix):],kind="file",mode=row["mode"],bytes=row["bytes"],sha256=row["sha256"]));nf+=1;nb+=row["bytes"]
 members.sort(key=lambda r:(r["path"],r["kind"]))
 return dict(files=nf,directories=nd,bytes=nb,census_sha256=sha(canonical(members)))
def restore(archive,expected_archive_sha256,destination,expected_manifest_sha256):
 archive=Path(archive);destination=Path(destination)
 need(pin(expected_archive_sha256) and pin(expected_manifest_sha256),"explicit complete archive and catalog pins")
 need(archive.is_absolute() and archive.resolve(strict=True)==archive,"canonical archive")
 size,archive_sha=file_hash(archive);need(archive_sha==expected_archive_sha256,"complete archive SHA")
 need(destination.is_absolute() and destination.parent.resolve(strict=True)==destination.parent and not destination.exists(),"new canonical output")
 destination.mkdir(mode=0o700);objects=destination/"_objects";objects.mkdir(mode=0o700)
 seen=set();object_rows={};manifest_raw=restore_raw=None
 with tarfile.open(archive,mode="r|xz") as tf:
  for member in tf:
   need(member.type==tarfile.REGTYPE and member.name not in seen and member.mode==0o444
    and member.uid==member.gid==0 and member.uname==member.gname==""
    and not member.linkname and member.mtime==0 and not member.pax_headers,"unique regular canonical tar member")
   relative(member.name);seen.add(member.name);stream=tf.extractfile(member);need(stream is not None,"complete member stream")
   if member.name in ("MANIFEST.json","RESTORE.py"):
    need(0<=member.size<=268435456,"bounded complete metadata");raw=stream.read();need(len(raw)==member.size,"whole metadata member")
    if member.name=="MANIFEST.json":manifest_raw=raw
    else:restore_raw=raw
    continue
   pieces=member.name.split("/")
   need(len(pieces)==3 and pieces[:2]==["objects","sha256"] and pin(pieces[2]),"exact CAS object name")
   key=pieces[2];target=objects/key;h=hashlib.sha256();n=0
   with target.open("xb") as output:
    while True:
     raw=stream.read(CHUNK)
     if not raw:break
     output.write(raw);h.update(raw);n+=len(raw)
   need(n==member.size and h.hexdigest()==key,"complete object bytes")
   target.chmod(0o400);object_rows[key]=n
 need(manifest_raw is not None and restore_raw is not None,"manifest and executing restorer are present")
 need(restore_raw==Path(__file__).read_bytes(),"embedded complete executing restorer")
 need(sha(manifest_raw)==expected_manifest_sha256,"complete catalog SHA")
 value=decode(manifest_raw)
 need(isinstance(value,dict) and set(value)=={"schema","roots","files","directories","qualification_basis","source_scripts","scope","counts"}
  and value["schema"]==SCHEMA and canonical(value)==manifest_raw,"canonical complete catalog schema")
 files,dirs=value["files"],value["directories"]
 need(isinstance(files,list) and isinstance(dirs,list),"complete file and directory catalogs")
 need(files==sorted(files,key=lambda r:r["path"]) and dirs==sorted(dirs,key=lambda r:(len(PurePosixPath(r["path"]).parts),r["path"])),"deterministic full catalog order")
 dirnames=set()
 for row in dirs:
  need(set(row)=={"path","original_path","mode"},"complete directory metadata");relative(row["path"])
  need(row["path"] not in dirnames and row["original_path"]=="/"+row["path"]
   and type(row["mode"]) is int and 0<=row["mode"]<=0o7777,"directory identity and mode")
  parent=str(PurePosixPath(row["path"]).parent)
  need(parent=="." or parent in dirnames,"every original directory parent is declared")
  dirnames.add(row["path"])
 filenames=set();pins=set();total_bytes=0
 for row in files:
  need(set(row)=={"path","original_path","bytes","sha256","mode"},"complete file metadata");relative(row["path"])
  need(row["path"] not in dirnames and row["path"] not in filenames and row["original_path"]=="/"+row["path"],"unique original file identity")
  need(type(row["bytes"]) is int and row["bytes"]>=0 and pin(row["sha256"])
   and type(row["mode"]) is int and 0<=row["mode"]<=0o7777,"exact file size SHA and mode")
  need(str(PurePosixPath(row["path"]).parent) in dirnames,"declared file parent")
  key=row["sha256"];need(key in object_rows and object_rows[key]==row["bytes"],"complete referenced CAS object")
  filenames.add(row["path"]);pins.add(key);total_bytes+=row["bytes"]
 need(pins==set(object_rows),"every and only referenced object")
 need(seen=={"MANIFEST.json","RESTORE.py"}|{"objects/sha256/"+key for key in pins},"entire physical tar member set")
 need(value["counts"]==dict(original_files=len(files),original_directories=len(dirs),original_bytes=total_bytes,
  unique_objects=len(pins),unique_object_bytes=sum(object_rows.values())),"all complete original denominators")
 root_names=set()
 for row in value["roots"]:
  need(set(row)=={"name","original_path","archive_path","mode","files","directories","bytes","census_sha256"},"complete declared closed root")
  need(row["name"] not in root_names and row["original_path"]=="/"+row["archive_path"] and row["archive_path"] in dirnames,"closed original root identity")
  root_names.add(row["name"]);found=next(x for x in dirs if x["path"]==row["archive_path"])
  need(row["mode"]==found["mode"],"closed root original mode")
  need(root_catalog(row["archive_path"],files,dirs)=={k:row[k] for k in ("files","directories","bytes","census_sha256")},"every closed root complete census")
 content=destination/"restored";content.mkdir(mode=0o700)
 for row in dirs:(content/row["path"]).mkdir(mode=0o700)
 for row in files:
  target=content/row["path"]
  with (objects/row["sha256"]).open("rb") as src,target.open("xb") as dst:shutil.copyfileobj(src,dst,CHUNK)
  need(file_hash(target)==(row["bytes"],row["sha256"]),"all restored full original bytes")
  target.chmod(row["mode"]);need(stat.S_IMODE(target.lstat().st_mode)==row["mode"],"all original file modes")
 for row in reversed(dirs):
  path=content/row["path"];path.chmod(row["mode"]);need(stat.S_IMODE(path.lstat().st_mode)==row["mode"],"all original directory modes")
 result=dict(status="PASS_COMPLETE_ORIGINAL_FILES_BYTES_AND_MODES_RESTORED",archive_sha256=archive_sha,
  archive_bytes=size,manifest_sha256=sha(manifest_raw),restorer_sha256=sha(restore_raw),**value["counts"],
  physical_archive_members=len(seen),closed_roots=len(value["roots"]),
  every_original_file_restored_regular_single_link=True,all_file_modes_preserved=True,
  all_directory_modes_preserved=True,complete_closed_root_censuses_verified=True,
  source_originals_modified=False,native_or_Torch_executed=False)
 with (destination/"restore-report.json").open("xb") as stream:stream.write(canonical(result))
 return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--archive",type=Path,required=True);p.add_argument("--expected-archive-sha256",required=True)
 p.add_argument("--destination",type=Path,required=True);p.add_argument("--expected-manifest-sha256",required=True)
 a=p.parse_args();print(json.dumps(restore(a.archive,a.expected_archive_sha256,a.destination,a.expected_manifest_sha256),sort_keys=True))
if __name__=="__main__":main()
