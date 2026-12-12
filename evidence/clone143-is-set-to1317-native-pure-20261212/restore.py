#!/usr/bin/env python3
"""Restore every explicitly selected metadata/source original with complete hash/mode checks."""
from pathlib import Path
import argparse,hashlib,json,os,tarfile
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def restore(archive,catalog_path,output,expected_archive,expected_catalog):
 packed=archive.read_bytes();catraw=catalog_path.read_bytes()
 need(sha(packed)==expected_archive and sha(catraw)==expected_catalog,"whole archive and catalog externally pinned")
 c=json.loads(catraw);output.mkdir(parents=True,exist_ok=False)
 need(len({r["member"]for r in c["files"]})==len(c["files"]),"unique entire member names")
 expected={r["member"]:r for r in c["files"]}
 with tarfile.open(archive,"r:xz")as tar:
  members=tar.getmembers();need(len(members)==len(expected)+1 and len({m.name for m in members})==len(members),"exact archive member count and uniqueness")
  need({m.name for m in members}==set(expected)|{"MANIFEST.json"},"all and only selected original members")
  for m in members:
   need(m.isfile()and not m.issym()and not m.islnk(),"regular tar member")
   raw=tar.extractfile(m).read();need(len(raw)==m.size,"entire member extent")
   if m.name=="MANIFEST.json":
    need(raw==catraw and m.mode==0o644,"whole embedded catalog");continue
   r=expected[m.name];need(m.size==r["bytes"]and m.mode==r["mode"]and sha(raw)==r["sha256"],"all selected original bytes and modes")
   path=Path(m.name);need(not path.is_absolute()and all(x not in(".","..","")for x in path.parts),"safe relative member")
   dest=output/path;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open("xb")as f:f.write(raw)
   dest.chmod(m.mode);need(sha(dest.read_bytes())==r["sha256"]and dest.stat().st_mode&0o7777==r["mode"]and dest.stat().st_nlink==1,"whole restored single-link bytes and mode")
 return dict(status="PASS_ALL_SELECTED_ORIGINALS_RESTORED",members=len(expected),bytes=sum(r["bytes"]for r in expected.values()),whole_native_Owner_archive=False)
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("archive","catalog","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-archive-sha256","expected-catalog-sha256"):p.add_argument("--"+n,required=True)
 a=p.parse_args();print(json.dumps(restore(a.archive,a.catalog,a.output,a.expected_archive_sha256,a.expected_catalog_sha256),sort_keys=True))
