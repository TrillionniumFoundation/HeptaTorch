#!/usr/bin/env python3
"""Verify all protocol19 evidence volumes, or restore independent regular files."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
PINS={
 "protocol19-observations.tar.xz":(3038544,"8cbd4affef329cfeabfe068ce7cdefc10c680add490456ada5b1ce098c6e625d",266,"2234eac577bb721af24a0ce0b0cd0c4992bcee8fa722cf7902a0793faa968541"),
 "protocol19-oracle-python.tar.xz":(8152152,"d4ba0853b53fa8bb46bac6d541a5c4c54c24a6b963f627b839209ee73cd9a106",5,"1c0b6c92834077f6b709e267b0f766c5d3f069189930e3843f7d8f2f37f40e34"),
 "protocol19-supervisor-python.tar.xz":(8978472,"df76797810628f7e5be5de97ea51b8f1d2b03971ca8ca2f0ddefba8f6df65147",2,"960c86bdce4f1c522fe36b4c327a4b3d367066ba7c68ef0dd5c9dab2648c81e2"),
}
def need(v,m):
 if not v:raise ValueError(m)
def digest(path):
 h=hashlib.sha256();size=0
 with path.open("rb")as f:
  while b:=f.read(1048576):h.update(b);size+=len(b)
 return size,h.hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--evidence",type=Path,default=Path(__file__).resolve().parent/"evidence")
 group=ap.add_mutually_exclusive_group(required=True);group.add_argument("--verify-only",action="store_true");group.add_argument("--output",type=Path)
 args=ap.parse_args();source=args.evidence.resolve(strict=True);output=args.output.absolute()if args.output else None
 if output:output.mkdir(parents=True,exist_ok=False)
 all_names=set();total=0;volumes=[]
 for name,(size,pin,count,index_pin)in PINS.items():
  p=source/name;need(p.is_file()and not p.is_symlink(),"ordinary volume")
  need(digest(p)==(size,pin),"complete fixed archive bytes/SHA")
  with tarfile.open(p,"r:xz")as t:
   headers=t.getmembers();need(len(headers)==count+1 and len({x.name for x in headers})==len(headers),"complete unique member census")
   im=t.getmember("INDEX.json");need(im.isfile(),"ordinary internal index")
   ib=t.extractfile(im).read();need(hashlib.sha256(ib).hexdigest()==index_pin,"fixed complete internal member index")
   index=json.loads(ib);need(index["count"]==len(index["members"])==count,"complete declared original payloads")
   seen={}
   for row in index["members"]:
    rel=PurePosixPath(row["path"]);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==row["path"],"normalized relative path")
    need(row["path"]not in all_names,"no cross-volume overwrite");all_names.add(row["path"])
    m=t.getmember(row["path"]);need(m.mode==row["mode"],"exact original ordinary mode")
    need(stat.S_IMODE(m.mode)==m.mode and not(m.mode&0o7000),"no special mode")
    if row["archive_kind"]=="regular":need(m.isfile()and row["archive_link"]is None,"regular payload")
    else:
     need(row["archive_kind"]=="hardlink"and m.islnk()and m.linkname==row["archive_link"]and m.linkname in seen,"earlier in-volume alias only")
     prior=seen[m.linkname];need(prior["archive_kind"]=="regular"and all(prior[k]==row[k]for k in("bytes","sha256","mode")),"exact duplicate content identity")
    dest=None;stream=None
    if output:
     dest=output.joinpath(*rel.parts);dest.parent.mkdir(parents=True,exist_ok=True)
     need(all(not p.is_symlink()for p in [dest.parent,*dest.parents]if p.is_relative_to(output)),"fresh regular destination hierarchy")
     stream=dest.open("xb")
    h=hashlib.sha256();n=0
    try:
     with t.extractfile(m)as f:
      while b:=f.read(1048576):
       h.update(b);n+=len(b)
       if stream:stream.write(b)
    finally:
     if stream:stream.close()
    need((n,h.hexdigest())==(row["bytes"],row["sha256"]),"every complete original payload byte")
    if dest:
     os.chmod(dest,row["mode"]);s=dest.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"],"independent regular restored entity")
    seen[row["path"]]=row;total+=n
   need(set(seen)=={m.name for m in headers if m.name!="INDEX.json"},"no hidden archive members")
  volumes.append(dict(name=name,bytes=size,sha256=pin,members=count))
 need(len(all_names)==273 and total==315412335,"complete original three-volume population")
 print(json.dumps(dict(status="PASS_ALL_273_ORIGINAL_PAYLOADS",mode="verify-only"if output is None else"restored-independent-regular-files",
  volumes=volumes,original_payload_bytes=total,original_physical9_is_recorded_historical_evidence=True,
  fresh_restore_does_not_claim_original_inodes=True,source33_admitted=False),sort_keys=True))
if __name__=="__main__":main()
