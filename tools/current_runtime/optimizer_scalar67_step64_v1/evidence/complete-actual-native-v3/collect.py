#!/usr/bin/env python3
"""Preserve all actual scalar67 build files and inputs without re-execution."""
import base64,gzip,hashlib,json,os,stat,struct,zlib
from pathlib import Path
R=Path("/run/heptatorch-optimizer-step64-workbench-v1")
B=Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base")
OUT=R/"complete-native-archive-v1"
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
def identity(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link complete original")
 b=p.read_bytes();c=p.lstat()
 need(all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable complete original")
 return b,dict(dev=a.st_dev,ino=a.st_ino,mode=stat.S_IMODE(a.st_mode),nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,**pin(b))
def main():
 os.umask(0o022);OUT.mkdir(exist_ok=False)
 roots={"actual/native-v2":R/"native-v2","source/source-v3":R/"source-v3","actual/plan-preflight-v3":R/"plan-preflight-v3","basis/package":B/"package","historical/native-v1":R/"native-v1","historical/effect-diagnostic-v1":R/"effect-diagnostic-v1"}
 selected={};populations={}
 for alias,d in roots.items():
  paths=list(d.rglob("*"));need(all(not p.is_symlink() for p in paths),"closed regular input trees")
  files={p.relative_to(d).as_posix() for p in paths if p.is_file()};populations[str(d)]=sorted(files)
  for name in files:selected[alias+"/"+name]=d/name
 extras={"basis/parent-source.hepta":Path("/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta"),
 "basis/parent-paired.json":Path("/run/heptatorch-scalar66-powcompat3811-v1/build-v2/paired.json"),
 "basis/toolchain/stack-module-compiler":B/"inputs/toolchain/stack-module-compiler","basis/toolchain/stack-linker-session":B/"inputs/toolchain/stack-linker-session"}
 for name in ["compose-v3.py","compose-v2.py","build-v2.py","build_guard-v2.py","plan_preflight-v3.py","basis-process.py"]:
  extras["controllers/"+name]=R/name
 selected.update(extras);rows=[];blobs={};by_path={};raw_cache={}
 for alias,p in sorted(selected.items()):
  b,i=identity(p);row=dict(path=alias,original_path=str(p),**i);rows.append(row);by_path[str(p)]=row;raw_cache[str(p)]=b
  key=i["sha256"]
  if key in blobs:need(base64.b64decode(blobs[key],validate=True)==b,"same hash means full identical blob")
  else:blobs[key]=base64.b64encode(b).decode()
 def raw(p,want=None):
  need(str(p) in by_path,"every used input explicitly preserved")
  b=raw_cache[str(p)]
  if want is not None:need(pin(b)==want,"complete saved actual pin")
  return b
 def obj(p,want=None):return json.loads(raw(p,want))
 outer=obj(R/"native-v2/report.json")
 need(outer["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY" and outer["all_inputs_unchanged"] and outer["outer_timeout_seconds"]==3600 and outer["child_phase_timeout_seconds"]==1200,"original supervised successful paired build")
 receipt=obj(R/"native-v2/control/runner.json");need(receipt==outer["process"] and receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not any(receipt.get(k) for k in BAD),"whole original zero exit receipt")
 for ch in ("stdout","stderr"):raw(R/"native-v2/control"/("runner."+ch),dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]))
 need(receipt["stderr_bytes"]==0,"complete empty outer stderr")
 pair=obj(R/"native-v2/build/paired.json",outer["paired_report"])
 need(pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY" and pair["products_count"]==len(pair["products"])==66 and pair["all_products_whole_bytes_and_modes_identical"],"all66 real paired products")
 need(pair["source"]==outer["source"]==dict(bytes=12532492,sha256="bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406"),"exact source")
 need(pair["native"]==outer["native"]==dict(bytes=13320192,sha256="0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd"),"exact image")
 raw(R/"source-v3/aggregate.hepta",pair["source"]);raw(R/"native-v2/build/reachable/aggregate.hepta",pair["projected_source"])
 raw(extras["basis/parent-source.hepta"],dict(bytes=12464498,sha256="73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859"))
 for row in pair["products"]:
  a=R/"native-v2/build/native-first"/row["path"];b=R/"native-v2/build/native-second"/row["path"];want={k:row[k] for k in ("bytes","sha256")}
  need(raw(a,want)==raw(b,want) and by_path[str(a)]["mode"]==by_path[str(b)]["mode"]==row["mode"],"complete products and modes identical")
 reports=[outer,pair];processes=0
 limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
 for row in pair["build_reports"]:
  report=obj(R/"native-v2/build"/row["path"],{k:row[k] for k in ("bytes","sha256")});reports.append(report)
  need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["link_exit"]==0 and report["all_inputs_unchanged"] and not report["objects_reused"] and report["units_planned"]==len(report["units"])==31 and report["limits"]==limits,"original complete build and bounds")
  need(report["native_bytes"]==pair["native"]["bytes"] and report["native_sha256"]==pair["native"]["sha256"],"actual linked image")
  need(len(report["processes"])==32,"31compilers and1linker")
  for process in report["processes"]:
   need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0,"every original native process complete")
   processes+=1
  for unit in report["units"]:
   need(unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0 and unit["object_bytes"]<=1048576 and unit["instructions"]<=8192 and unit["blocks"]<=2560 and unit["functions"]<=256,"original unit bounds")
 for report in reports:
  for path,want in report["inputs"].items():raw(Path(path),want)
 partition=obj(R/"native-v2/build/partition/partition.json");capacity=partition["partition_capacity"]
 need(capacity["external_call_sites"]==31355 and capacity["global_patch_capacity"]==32768 and capacity["conservative_instruction_ceiling"]==7000 and capacity["all_original_unit_limits_preserved"],"original capacity preserved")
 for p,row in by_path.items():
  b,i=identity(Path(p));need(i=={k:row[k] for k in i} and b==raw_cache[p],"whole input reread and physical identity unchanged")
 for d,pop in populations.items():need(sorted(p.relative_to(d).as_posix() for p in Path(d).rglob("*") if p.is_file())==pop,"closed original population unchanged")
 archive=dict(schema="heptatorch.complete-original-deduplicated-files.v1",files=rows,blobs=blobs)
 payload=enc(archive);compressed=gzip.compress(payload,compresslevel=6,mtime=0)
 d=zlib.decompressobj(16+zlib.MAX_WBITS);decoded=d.decompress(compressed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==payload,"complete gzip CRC/EOF and whole raw bytes")
 write(OUT/"complete-originals.json.gz",compressed)
 parts=[]
 for i,start in enumerate(range(0,len(compressed),524288)):
  chunk=compressed[start:start+524288];name=f"parts/{i:03d}.base64";encoded=base64.b64encode(chunk)+b"\n";write(OUT/name,encoded);parts.append(dict(path=name,offset=start,raw=pin(chunk),encoded=pin(encoded)))
 index=dict(schema="heptatorch.complete-original-archive-index.v1",archive=pin(compressed),uncompressed=pin(payload),file_count=len(rows),blob_count=len(blobs),materialized_bytes=sum(r["bytes"] for r in rows),files=rows,parts=parts)
 write(OUT/"archive-index.json",enc(index))
 report=dict(schema="heptatorch.scalar67.complete-actual-native-archive.v1",status="PASS_COMPLETE_ORIGINAL_NATIVE_BUILD_ARCHIVE",source=pair["source"],native=pair["native"],archive=pin(compressed),uncompressed=pin(payload),files=len(rows),blobs=len(blobs),parts=len(parts),native_processes=processes,units=31,paired_products=66,external_call_sites=31355,global_patch_capacity=32768,outer_timeout_seconds=3600,phase_timeout_seconds=1200,full_original_inputs_reread=True,all_original_physical_identities_unchanged=True,complete_gzip_crc_eof_and_raw_bytes=True,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,physical_identities_are_historical_not_restore_identity=True)
 write(OUT/"report.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
