#!/usr/bin/env python3
"""Losslessly package completed resource v4 execution and the unchanged failed v3."""
import hashlib,io,json,os,stat,tarfile,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";C=B/"integrated-activation1083/mixed-qualification-v3"
D=B/"integrated-activation1083/resource-complete-evidence-v4"
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
NATIVE="672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,v):
 with p.open("xb") as f:f.write(data(v))
def stamp(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode),s.st_nlink)
def regular(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"regular private evidence "+str(p));return s
def read(p,pin):
 a=regular(p);b=p.read_bytes()
 need(stamp(a)==stamp(p.lstat()) and len(b)==a.st_size and sha(b)==pin,"complete fixed evidence "+str(p));return b
def digest_file(p):
 a=regular(p);h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b);n+=len(b)
 need(stamp(a)==stamp(p.lstat()) and n==a.st_size,"stable complete bytes "+str(p))
 return h.hexdigest(),n,stat.S_IMODE(a.st_mode)
def census(root,prefix,recursive=True):
 need(root.resolve(strict=True)==root and root.is_dir(),"canonical evidence directory")
 rows=[]
 for p in sorted(root.rglob("*") if recursive else root.iterdir()):
  s=p.lstat();need(not p.is_symlink(),"no evidence symlink")
  if stat.S_ISDIR(s.st_mode):continue
  regular(p);rows.append((str(Path(prefix)/p.relative_to(root)),p,stamp(s)))
 return rows
class HashingReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
def add_bytes(t,name,b):
 info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o444;info.uid=info.gid=0;info.mtime=0
 t.addfile(info,io.BytesIO(b))
def main():
 need(not D.exists(),"one fresh archive, no overwrite");D.mkdir()
 started=time.monotonic()
 a=C/"additional-resource-v4";old=C/"additional-resource-v3"
 nr=read(a/"actual/report.json","1994c9c07b7047f85e703f83e2d0985b2e02e85df8e8c8ec62a879481947e85b")
 qr=read(a/"readback/report.json","ce61bb2c86aca65cb8944d0b3b1f7c50d94f7e5badd1d6a6af709a0b5277f215")
 chain=read(a/"report.json","b758d29cb60f3837adf9aa2213a3f14a66bfe18e673a8c3f12a2105025d68851")
 failed=read(old/"actual/failure.json","8e6ac06b09e37137bb5c85adfbf90902e54c019de7407044325f6e4b895bfd4a")
 n,q,z=json.loads(nr),json.loads(qr),json.loads(chain)
 need(n["status"]=="PASS_ACTUAL_MIXED_BACKWARD_OOM_ROLLBACK_AND_RECOVERY"
  and q["status"]=="PASS_ALL_ADDITIONAL_MIXED_RESOURCE_AND_ORIGINAL_NUMERIC_PREDICATES"
  and z["status"]=="PASS_RESOURCE2_ACTUAL_AND_COMPLETE_PURE_REPLAY","exact successful resource results")
 for v in (n,q,z):
  need(v["source_sha256"]==SOURCE and v["native_sha256"]==NATIVE and v["functions"]==1083
   and v["cases"]==2 and v["backward_successes"]==4 and v["real_allocation_refusals"]==6
   and v["native_processes"]==2,"exact same candidate and scope")
 need(q["frames"]==375 and q["physical_owner_files"]==115 and q["physical_owner_bytes"]==1073738784
  and q["numerical_checks"]==n["numerical_checks"] and q["producer_numerical_counters_exactly_equal"],"complete pure scope")
 roots=[(a,"completed-v4",True),(old,"failed-v3",True)]
 for version,pin in [(3,"c08ab5f6c90078aa0689d45a444e43b6c720603b06b71f6b575b21c150181294"),
                     (4,"0967314c36f88edb3ea11428e4918cbbaac8f7f3646f7029c378e30ba48c32f7")]:
  p=R/("tools/current_runtime/integrated_activation1083_mixed_resource_v"+str(version))
  own=json.loads(read(p/"source-contract.json",pin))
  for name,digest in own["inputs"].items():read(p/name,digest)
  roots.append((p,"source-v"+str(version),False))
 items=[row for root,prefix,recursive in roots for row in census(root,prefix,recursive)]
 need(len({name for name,_,_ in items})==len(items),"unique whole archive names")
 total=sum(s[2] for _,_,s in items);space=os.statvfs(D);free=space.f_bavail*space.f_frsize
 need(free>2*total+64*1024*1024,"enough storage for complete archive verification")
 print(json.dumps(dict(stage="archive-start",files=len(items),original_bytes=total,free_bytes=free)),flush=True)
 partial=D/"complete-resource-evidence.tar.xz.partial";rows=[]
 with partial.open("xb") as destination:
  with tarfile.open(fileobj=destination,mode="w:xz",format=tarfile.PAX_FORMAT,preset=6) as tar:
   for member,p,before in items:
    need(stamp(regular(p))==before,"unchanged original member")
    info=tarfile.TarInfo(member);info.size=before[2];info.mode=before[5];info.uid=info.gid=0;info.mtime=0
    with p.open("rb") as f:
     stream=HashingReader(f);tar.addfile(info,stream)
     need(stream.n==before[2],"entire original bytes");digest=stream.h.hexdigest()
    need(stamp(p.lstat())==before,"member unchanged during archive")
    rows.append(dict(path=member,original_path=str(p),bytes=before[2],mode=before[5],sha256=digest))
   manifest=dict(schema="heptatorch.complete-resource-evidence.v4",source_sha256=SOURCE,native_sha256=NATIVE,
    native_report_sha256=sha(nr),pure_report_sha256=sha(qr),chain_report_sha256=sha(chain),v3_failure_sha256=sha(failed),
    complete_passed_v4_output_tree_included=True,complete_failed_v3_output_tree_included=True,
    complete_v3_and_v4_top_level_source_files_included=True,
    source_evidence_subdirectories_included=False,
    original_directories=[dict(path=str(root),prefix=prefix,recursive=recursive) for root,prefix,recursive in roots],
    files=len(rows),original_bytes=total,members=rows,
    shared_cold_pair_reference_wheel_and_external_ancestors_are_external=True,
    numeric_qualification_rerun=False,portable_requalification_claimed=False,full_pytorch_rewrite_complete=False)
   manifest_bytes=data(manifest);recipe=Path(__file__).read_bytes()
   add_bytes(tar,"complete-resource-evidence-manifest.json",manifest_bytes);add_bytes(tar,"archive-recipe.py",recipe)
 with (D/"complete-resource-evidence-manifest.json").open("xb") as f:f.write(manifest_bytes)
 expected={r["path"]:r for r in rows};seen=set()
 with tarfile.open(partial,"r:xz") as tar:
  for info in tar:
   need(info.isfile() and not info.issym() and not info.islnk() and info.name not in seen,"unique regular archive member")
   seen.add(info.name);f=tar.extractfile(info);need(f is not None,"full member stream")
   h=hashlib.sha256();count=0
   while True:
    b=f.read(1024*1024)
    if not b:break
    h.update(b);count+=len(b)
   if info.name in expected:
    r=expected[info.name];need(count==info.size==r["bytes"] and info.mode==r["mode"] and h.hexdigest()==r["sha256"],"all member bytes/mode/SHA roundtrip")
   elif info.name=="complete-resource-evidence-manifest.json":
    need(count==len(manifest_bytes) and h.hexdigest()==sha(manifest_bytes),"whole embedded manifest")
   elif info.name=="archive-recipe.py":need(count==len(recipe) and h.hexdigest()==sha(recipe),"whole archive recipe")
   else:raise AssertionError("unexpected member")
 need(seen==set(expected)|{"complete-resource-evidence-manifest.json","archive-recipe.py"},"all and only archive members")
 after=[row for root,prefix,recursive in roots for row in census(root,prefix,recursive)]
 need(after==items,"entire original completed/failed directory census remains unchanged")
 for row in rows:
  digest,size,mode=digest_file(Path(row["original_path"]))
  need(digest==row["sha256"] and size==row["bytes"] and mode==row["mode"],"whole original file reread after roundtrip")
 digest,size,_=digest_file(partial);final=D/"complete-resource-evidence.tar.xz";need(not final.exists(),"fresh final archive");partial.rename(final)
 report=dict(schema="heptatorch.complete-resource-evidence-package.v4",status="PASS_ALL_RESOURCE_ARCHIVE_BYTES_MODES_HASHES_AND_ORIGINAL_RECHECK",
  source_sha256=SOURCE,native_sha256=NATIVE,successful_cases=2,successful_backwards=4,real_allocation_refusals=6,
  successful_native_children=2,replayed_frames=375,replayed_Owner_files=115,replayed_Owner_bytes=1073738784,
  original_failed_v3_preserved_without_reclassification=True,original_files=len(rows),original_bytes=total,
  archive=str(final),archive_bytes=size,archive_sha256=digest,
  manifest=str(D/"complete-resource-evidence-manifest.json"),manifest_bytes=len(manifest_bytes),manifest_sha256=sha(manifest_bytes),
  native_report_sha256=sha(nr),pure_report_sha256=sha(qr),chain_report_sha256=sha(chain),v3_failure_sha256=sha(failed),
  recipe_sha256=sha(recipe),seconds=time.monotonic()-started,complete_v3_v4_outputs_and_top_level_sources_included=True,
  full_archive_uploaded_to_GitHub=False,native_or_Torch_or_compiler_executed=False,full_pytorch_rewrite_complete=False)
 dump(D/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if D.exists() and not (D/"failure.json").exists():dump(D/"failure.json",dict(status="FAIL_ARCHIVE_ONLY",traceback=traceback.format_exc(),native_results_not_reclassified=True))
  raise
