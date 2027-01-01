#!/usr/bin/env python3
"""Preserve complete metadata-v8 source, package, proof and ended valid-call evidence."""
import argparse,base64,gzip,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
DIRS=["actual-source-v8","actual-package-v8","actual-metadata-source-proof-v1","actual-public-valid-v8"]
FILES=["actual-source-v5/source/runtime.hepta","actual-numeric-closure-v5/result/COMPLETE_HIA_CLOSURE.json","public-plan-v1/PREDECLARED_CASES.json","actual-public-reference-v1/result/REPORT.json","controls/RUN_BOUNDED.py","controls/LOWP_HIA_SOURCE.v8.py","controls/PREPARE_SOURCE.v8.py","controls/LOWP_V8_CONTROLS_FULL_INVERSE.json","controls/CONSTRUCT_PACKAGE.v8.py","controls/CONSTRUCT_PACKAGE.v8_FULL_INVERSE.json","controls/CHECK_LOCAL_METADATA_RELATION.v1.py","controls/CHECK_PUBLIC_VALID.v8.py","controls/CHECK_PUBLIC_VALID.v8_FULL_INVERSE.json","controls/CHECK_PUBLIC_VALID.v8_1.py","controls/CHECK_PUBLIC_VALID.v8_1_FULL_INVERSE.json"]
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--root",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 need(not a.output.exists(),"new custody identity");a.output.mkdir(parents=True)
 need(os.statvfs(a.output).f_bavail*os.statvfs(a.output).f_frsize>=67108864,"64 MiB custody space preflight")
 paths=sorted([p for d in DIRS for p in(a.root/d).rglob("*")if p.is_file()]+[a.root/n for n in FILES])
 need(len(paths)==len(set(paths))and all(p.exists()for p in paths),"full chosen population");need(sum(p.stat().st_size for p in paths)<268435456,"complete decoded custody bounded at256MiB")
 census=[];zpath=a.output/"complete.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in paths:
   need(not p.is_symlink(),"no symlink input");st=physical(p.lstat());need(stat.S_ISREG(st["st_mode"]),"regular input");raw=p.read_bytes();need(physical(p.lstat())==st and len(raw)==st["st_size"],"whole stable input");name=p.relative_to(a.root).as_posix()
   z.writestr(name,raw);census.append(dict(path=name,content=pin(raw),physical=st))
 need(zpath.stat().st_size<=33554432,"32MiB archive cap")
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[x["path"]for x in census]and z.testzip()is None,"complete ZIP order, duplicate and CRC check")
  for row in census:
   raw=z.read(row["path"]);need(pin(raw)==row["content"],"every full member matches")
   p=a.root/row["path"];need(physical(p.lstat())==row["physical"]and pin(p.read_bytes())==row["content"],"all original bytes and physical versions after")
 packed=zpath.read_bytes();parts=[];chunk=524288
 for i in range(0,len(packed),chunk):
  body=packed[i:i+chunk];part=dict(schema="heptatorch.complete-binary-transport.part.v1",offset=i,whole=pin(packed),part=pin(body),base64=base64.b64encode(body).decode());raw=enc(part);name="part-"+str(i//chunk).zfill(3)+".json";(a.output/name).write_bytes(raw);need((a.output/name).read_bytes()==raw,"part full readback");parts.append(dict(path=name,content=pin(raw),offset=i,decoded=pin(body)))
 recovered=b"".join(base64.b64decode(json.loads((a.output/r["path"]).read_bytes())["base64"],validate=True)for r in parts);need(recovered==packed,"all transport parts complete inverse")
 index=dict(schema="heptatorch.lowprecision-v5.metadata-v8-complete-custody.v1",archive=pin(packed),parts=parts,members=census,members_count=len(census),decoded_bytes=sum(x["content"]["bytes"]for x in census),all_member_CRC_SHA_Git_and_EOF=True,excluded_binary_roles=dict(exact_wheels_and_installed_site="retained read-only; every byte hashed in full wheel and installed RECORD manifests; not embedded in this custody ZIP"),all_old_failure_outputs_preserved=True)
 (a.output/"INDEX.json").write_bytes(enc(index));report=dict(status="PASS_COMPLETE_WHOLE_CUSTODY_ONLY",archive=pin(packed),index=pin(enc(index)),members=len(census),parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,source_VM_reexecuted=False,Torch_reexecuted=False,native_HIA_executed=False,resource_qualification=False)
 (a.output/"REPORT.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

