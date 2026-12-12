#!/usr/bin/env python3
"""Restore only catalogued included originals; external snapshots stay explicit."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,re,stat,tarfile
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def safe_original(path):
 p=PurePosixPath(path);need(p.is_absolute()and str(p)==path and".."not in p.parts and len(p.parts)>1,"normalized absolute original")
 return Path("originals",*p.parts[1:])
def restore(archive,catalog_path,output,expected_catalog_sha256):
 catalog_raw=Path(catalog_path).read_bytes();need(sha(catalog_raw)==expected_catalog_sha256,"complete catalog SHA")
 catalog=json.loads(catalog_raw);need(catalog["schema"]=="heptatorch.singleton1433-finite99-selected-complete-catalog.v1","fixed catalog schema")
 entries=catalog["included"];need(len({x["original_path"]for x in entries})==len(entries),"unique originals")
 by_sha={}
 for row in entries:
  safe_original(row["original_path"]);need(re.fullmatch("[0-9a-f]{64}",row["sha256"])and type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int and 0<=row["mode"]<=0o777,"strict original metadata")
  previous=by_sha.setdefault(row["sha256"],row["bytes"]);need(previous==row["bytes"],"same content length")
 out=Path(output);out.mkdir(parents=True,exist_ok=False);cas=out/"cas";cas.mkdir()
 seen=set()
 with tarfile.open(archive,"r:xz")as tf:
  for member in tf:
   need(member.isfile()and re.fullmatch(r"cas/[0-9a-f]{64}",member.name)is not None,"only regular exact CAS entries")
   key=member.name[4:];need(key in by_sha and key not in seen and member.size==by_sha[key],"complete unique CAS inventory")
   stream=tf.extractfile(member);need(stream is not None,"regular archive payload")
   data=stream.read();need(len(data)==member.size and sha(data)==key,"whole archived bytes")
   with(cas/key).open("xb")as f:f.write(data)
   seen.add(key)
 need(seen==set(by_sha),"entire required CAS content present")
 for row in entries:
  target=out/safe_original(row["original_path"]);target.parent.mkdir(parents=True,exist_ok=True)
  data=(cas/row["sha256"]).read_bytes()
  with target.open("xb")as f:f.write(data)
  target.chmod(row["mode"]);need(target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==row["mode"],"whole restored file and mode")
 actual={str(p.relative_to(out/"originals"))for p in(out/"originals").rglob("*")if p.is_file()}
 expected={str(safe_original(x["original_path"]).relative_to("originals"))for x in entries};need(actual==expected,"complete restored original census")
 return dict(status="PASS_ALL_INCLUDED_ORIGINAL_BYTES_MODES_AND_CENSUS_RESTORED",files=len(entries),bytes=sum(x["bytes"]for x in entries),CAS_objects=len(by_sha),external_snapshot_files=len(catalog["external"]),external_snapshots_restored=False)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--archive",required=True);p.add_argument("--catalog",required=True);p.add_argument("--output",required=True);p.add_argument("--expected-catalog-sha256",required=True)
 a=p.parse_args();print(json.dumps(restore(a.archive,a.catalog,a.output,a.expected_catalog_sha256),sort_keys=True))
