#!/usr/bin/env python3
"""Delete only complete, already-published, non-input restore duplicates."""
import argparse,hashlib,json,os,stat
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175/source")
CASES=[
("adam-lowp-rankn-d42bfcd2-native65-machine64-v1","54ba4b07168d1f8e08e594a314400b7ea37dd25a",616961,"87627199ffe547a97a596db0d32192ae46dedeb6c75b5de53085b743708283ad",24279721,"ed4ed84f7188ab2997f639445dd254f8f5580598f09b9ea08b740f8abe8c805a",375),
("adam-lowp-rankn-fb49ad9f-native65-machine64-v1","ec446fa6492b913c0719b3f36087039b3f3d2ec7",629567,"6ed1e008b5d9b54cf74d8f66dc55c82ac019732827192df099daff19d216ffc3",24010816,"7ab7cba98ab3ac85f4213c6be47f0a2cdd53336b9532e5160b6010cfcefb7928",387)]
F=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,w=None):
 assert p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents))
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert [getattr(s,k)for k in F]==[getattr(p.lstat(),k)for k in F]and len(b)==s.st_size;h=pin(b)
 if w is not None:assert all(h[k]==w[k]for k in("bytes","sha256"))
 return b,dict(path=str(p),**h,physical=[str(getattr(s,k))for k in F],allocated_bytes=s.st_blocks*512)
def write(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return pin(b)
def free():
 s=os.statvfs(B);return s.f_bavail*s.f_frsize
def plan(out):
 targets=[];retained=[];cases=[]
 for name,ledger,rb,rh,zb,zh,count in CASES:
  root=B/name;rr=root/"restored-custody-v1";dest=rr/"restored"
  report,reportrow=read(rr/"REPORT.json",dict(bytes=rb,sha256=rh));r=json.loads(report)
  assert r["member_count"]==count and len(r["all_original_and_metadata_files"])==count and r["all_CRC_SHA256_GitSHA_DEFLATE_EOF_original_modes"]is True
  original,zrow=read(root/"custody-v1/COMPLETE_ORIGINALS.zip",dict(bytes=zb,sha256=zh));dup,drow=read(rr/"COMPLETE_ORIGINALS.zip",dict(bytes=zb,sha256=zh));assert original==dup;del original,dup
  tb,trow=read(root/"custody-v1/TRANSPORT.json");t=json.loads(tb);parts=[]
  for p in t["parts"]:
   q=Path(p["name"]);assert not q.is_absolute()and ".."not in q.parts
   _,pinfo=read(root/"custody-v1"/q,p["encoded"]);assert pinfo["git_blob_sha"]==p["encoded_git_blob_sha"];parts.append(pinfo)
  expected=set()
  for item in r["all_original_and_metadata_files"]:
   member=item["original_member"];rel=Path(member["name"]);assert not rel.is_absolute()and ".."not in rel.parts
   path=dest/rel;assert str(path)==item["new_restored"]["path"];body,row=read(path,member)
   assert pin(body)["git_blob_sha"]==member["git_blob_sha"] and stat.S_IMODE(int(row["physical"][2]))==member["mode"];expected.add(rel.as_posix());targets.append(row)
  found=set()
  for path in dest.rglob("*"):
   assert not path.is_symlink()
   if path.is_file():found.add(path.relative_to(dest).as_posix())
   else:assert path.is_dir()
  assert found==expected
  targets.append(drow);retained.extend([reportrow,zrow,trow,*parts]);cases.append(dict(root=str(root),published_delivery=ledger,whole_restored_members=count,retained_archive=zrow,retained_parts=len(parts)))
 p=dict(schema="heptatorch-verified-owned-duplicate-reclaim-plan-v1",status="PASS_COMPLETE_HASH_MODE_AND_CENSUS",cases=cases,targets=targets,retained=retained,allocated_bytes=sum(x["allocated_bytes"]for x in targets),free_bytes=free(),deletion_started=False)
 return write(out/"PLAN.json",p)
def apply(out,source,want):
 raw,_=read(source);assert hashlib.sha256(raw).hexdigest()==want;p=json.loads(raw);assert p["deletion_started"]is False and len(p["targets"])==764
 allowed=[str(B/x[0]/"restored-custody-v1")for x in CASES]
 for row in p["retained"]:assert read(Path(row["path"]),row)[1]==row
 for row in p["targets"]:
  q=row["path"];assert any(q==a+"/COMPLETE_ORIGINALS.zip"or q.startswith(a+"/restored/")for a in allowed);assert read(Path(q),row)[1]==row
 result=dict(schema="heptatorch-verified-owned-duplicate-reclaim-actual-v1",status="STARTED",plan=pin(raw),deleted=[],free_bytes_before=free())
 try:
  for row in p["targets"]:
   q=Path(row["path"]);assert [str(getattr(q.lstat(),k))for k in F]==row["physical"];q.unlink();assert not q.exists();result["deleted"].append(row)
  for name,*_ in CASES:
   root=B/name/"restored-custody-v1/restored"
   for q in sorted(root.rglob("*"),key=lambda x:len(x.parts),reverse=True):assert q.is_dir()and not q.is_symlink();q.rmdir()
   root.rmdir()
  for row in p["retained"]:assert read(Path(row["path"]),row)[1]==row
  result.update(status="PASS_ONLY_VERIFIED_UNUSED_DUPLICATES_REMOVED",all_retained_originals_and_parts_unchanged=True)
 except BaseException as ex:result.update(status="FAIL_OR_PARTIAL",error_type=type(ex).__name__,error=str(ex));raise
 finally:
  result.update(free_bytes_after=free(),deleted_files=len(result["deleted"]),deleted_allocated_bytes=sum(x["allocated_bytes"]for x in result["deleted"]),native_or_model_executed=False,original_cold_source_tools_and_execution_records_modified=False);write(out/"REPORT.json",result)
 return pin((out/"REPORT.json").read_bytes())
def main():
 a=argparse.ArgumentParser();a.add_argument("--mode",choices=["plan","apply"],required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--plan",type=Path);a.add_argument("--plan-sha256");v=a.parse_args();v.output.mkdir(parents=True,exist_ok=False)
 p=plan(v.output)if v.mode=="plan"else apply(v.output,v.plan,v.plan_sha256);print(json.dumps(dict(status="PASS",mode=v.mode,result=p),sort_keys=True))
if __name__=="__main__":main()
