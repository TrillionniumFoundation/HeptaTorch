#!/usr/bin/env python3
"""Archive already completed execution directories without rerunning or reclassifying a gate."""
import hashlib,io,json,os,stat,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
NATIVE="672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289"
D=B/"integrated-activation1083/complete-mixed-evidence-v1"
GROUPS=(
 ("original1092",B/"integrated-activation1083/mixed-qualification-v3/strict1092",
  B/"integrated-activation1083/mixed-qualification-v3/readback1092",
  "75101904f0ceca3ed8fd4a2eed5b9765f8abd91f017eba4f008c2097873fdd3d",
  "6442bf9e10d70141af404d92d05c553be67706437724f1f35dcf19bad0544273",1092,137,155817,40023),
 ("additional844",B/"integrated-activation1083/additional-mixed-v1/actual",
  B/"integrated-activation1083/additional-mixed-v1/readback-v2",
  "9ede79aea1c9bc1f8874e571e7a6540fb1c6e010470e9f323dd8d288ef6bcdfe",
  "a24c59680b9ec9065b5014dffccd656b8c239706dd312865ecc22c9c8d62587b",844,106,109634,28170),
)
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,v):
 with p.open("xb") as f:f.write(data(v))
def stamp(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode),s.st_nlink)
def regular(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"regular private evidence "+str(p));return s
def digest_file(p):
 a=regular(p);h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b);n+=len(b)
 need(stamp(a)==stamp(p.lstat()) and n==a.st_size,"stable complete evidence bytes "+str(p))
 return h.hexdigest(),n,stat.S_IMODE(a.st_mode)
def census(root,prefix):
 need(root.resolve(strict=True)==root and root.is_dir(),"fixed canonical completed evidence directory")
 rows=[]
 for p in sorted(root.rglob("*")):
  s=p.lstat();need(not p.is_symlink(),"no evidence symlinks")
  if stat.S_ISDIR(s.st_mode):continue
  regular(p)
  rows.append((str(Path(prefix)/p.relative_to(root)),p,stamp(s)))
 return rows
class HashingReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
def add_bytes(t,name,b,mode=0o444):
 info=tarfile.TarInfo(name);info.size=len(b);info.mode=mode;info.uid=info.gid=0;info.mtime=0
 t.addfile(info,io.BytesIO(b))
def one(group):
 name,actual,pure,native_pin,pure_pin,cases,children,frames,owners=group
 start=time.monotonic()
 native_raw=(actual/"report.json").read_bytes();pure_raw=(pure/"report.json").read_bytes()
 need(sha(native_raw)==native_pin and sha(pure_raw)==pure_pin,"original successful report identities")
 n=json.loads(native_raw);q=json.loads(pure_raw)
 for v in (n,q):need(v["source_sha256"]==SOURCE and v["native_sha256"]==NATIVE and v["cases"]==cases and v["native_processes"]==children,"same complete candidate and scope")
 need(q["frames"]==frames and q["physical_owner_files"]==owners and q["producer_numerical_counters_exactly_equal"],"complete successful pure frame and Owner scope")
 need(q["numerical_checks"]==n["numerical_checks"] and q["complete_execution_directory_verified"],"whole numerical counters and physical directory passed")
 items=census(actual,"actual")+census(pure,"readback")
 need(len({name for name,_,_ in items})==len(items),"unique complete archive names")
 raw_bytes=sum(s[2] for _,_,s in items)
 space=os.statvfs(D);free=space.f_bavail*space.f_frsize
 need(free>raw_bytes*2+64*1024*1024,"enough actual disk space for lossless archive and verification")
 out=D/name;out.mkdir()
 partial=out/"complete-native-evidence.tar.xz.partial"
 rows=[]
 print(json.dumps(dict(stage="archive-start",name=name,files=len(items),physical_bytes=raw_bytes,free_bytes=free)),flush=True)
 with partial.open("xb") as dest:
  with tarfile.open(fileobj=dest,mode="w:xz",format=tarfile.PAX_FORMAT,preset=6) as archive:
   for ordinal,(member,p,before) in enumerate(items):
    need(stamp(regular(p))==before,"unchanged member before archiving")
    info=tarfile.TarInfo(member);info.size=before[2];info.mode=before[5];info.uid=info.gid=0;info.mtime=0
    with p.open("rb") as f:
     stream=HashingReader(f);archive.addfile(info,stream)
     need(stream.n==before[2],"complete original file read")
     digest=stream.h.hexdigest()
    need(stamp(p.lstat())==before,"member unchanged while archiving")
    rows.append(dict(path=member,original_path=str(p),bytes=before[2],mode=before[5],sha256=digest))
    if (ordinal+1)%10000==0:print(json.dumps(dict(stage="archive-members",name=name,completed=ordinal+1,total=len(items))),flush=True)
   manifest=dict(schema="heptatorch.complete-native-raw-evidence.v1",source_sha256=SOURCE,native_sha256=NATIVE,
    cases=cases,native_processes=children,frames=frames,physical_Owner_files=owners,
    original_native_directory=str(actual),original_pure_directory=str(pure),
    native_report_sha256=native_pin,pure_report_sha256=pure_pin,
    all_actual_and_pure_directory_files_included=True,files=len(rows),original_bytes=raw_bytes,members=rows,
    original_cold_pair_and_shared_official_wheel_are_external_inputs=True,portable_requalification_claimed=False,
    numeric_qualification_reexecuted=False,full_pytorch_rewrite_complete=False)
   manifest_raw=data(manifest);add_bytes(archive,"complete-native-evidence-manifest.json",manifest_raw)
   recipe=Path(__file__).read_bytes();add_bytes(archive,"archive-recipe.py",recipe)
 with (out/"complete-native-evidence-manifest.json").open("xb") as f:f.write(manifest_raw)
 expected={r["path"]:r for r in rows};seen=set()
 with tarfile.open(partial,mode="r:xz") as archive:
  for info in archive:
   need(info.isfile() and not info.issym() and not info.islnk() and info.name not in seen,"unique regular archive member")
   seen.add(info.name);f=archive.extractfile(info);need(f is not None,"readable complete archive member")
   h=hashlib.sha256();count=0
   while True:
    b=f.read(1024*1024)
    if not b:break
    count+=len(b);h.update(b)
   if info.name in expected:
    row=expected[info.name];need(count==info.size==row["bytes"] and info.mode==row["mode"] and h.hexdigest()==row["sha256"],"full member bytes/mode/hash roundtrip")
   elif info.name=="complete-native-evidence-manifest.json":
    need(count==len(manifest_raw) and h.hexdigest()==sha(manifest_raw),"entire embedded member manifest")
   elif info.name=="archive-recipe.py":
    need(count==len(recipe) and h.hexdigest()==sha(recipe),"entire executed archive recipe")
   else:raise AssertionError("unexpected archive member")
 need(seen==set(expected)|{"complete-native-evidence-manifest.json","archive-recipe.py"},"all and only complete evidence members")
 need(census(actual,"actual")+census(pure,"readback")==items,"entire original directory census unchanged")
 for row in rows:
  got,size,mode=digest_file(Path(row["original_path"]))
  need(got==row["sha256"] and size==row["bytes"] and mode==row["mode"],"whole original evidence remains unchanged after archive roundtrip")
 digest,size,mode=digest_file(partial);final=out/"complete-native-evidence.tar.xz"
 need(not final.exists(),"unique completed archive")
 partial.rename(final)
 result=dict(schema="heptatorch.complete-native-evidence-package.v1",
  status="PASS_FULL_ARCHIVE_MEMBER_ROUNDTRIP_AND_ORIGINAL_RECHECK",scope=name,
  source_sha256=SOURCE,native_sha256=NATIVE,cases=cases,native_processes=children,frames=frames,
  physical_Owner_files=owners,original_files=len(rows),original_bytes=raw_bytes,
  archive=str(final),archive_bytes=size,archive_sha256=digest,
  complete_member_manifest=str(out/"complete-native-evidence-manifest.json"),manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),
  recipe_sha256=sha(recipe),seconds=time.monotonic()-start,all_original_evidence_unchanged=True,
  numeric_gate_not_rerun=True,whole_raw_archive_published_to_git=False)
 dump(out/"bundle.json",result);print(json.dumps(result,sort_keys=True),flush=True);return result
def main():
 need(not D.exists(),"one fresh full evidence archive job")
 D.mkdir(parents=True);done=[]
 try:
  for group in GROUPS:done.append(one(group))
  dump(D/"report.json",dict(status="PASS_BOTH_COMPLETE_NATIVE_EVIDENCE_ARCHIVES",packages=done,full_pytorch_rewrite_complete=False))
 except BaseException:
  dump(D/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),completed_packages=done,numeric_results_unchanged=True))
  raise
if __name__=="__main__":main()
