#!/usr/bin/env python3
"""Bounded complete extra preparation and new native byte transport; no native execution or admission."""
import argparse,base64,gzip,hashlib,json,os,stat,zlib
from pathlib import Path
RAW_BUDGET=67108864
LOG_BUDGET=25165824
PART_BYTES=12288
FIXED=("download/REPORT.json","candidate-preparation/REPORT.json","candidate-preparation/formal/COMPLETE_CONTROL_RELATION.json","candidate-preparation/restore9d/REPORT.json","candidate-preparation/construct_c9a/REPORT.json","candidate-preparation/construct_af72/REPORT.json","native/result/cold/heptatorch","native/result/cold/build.json","machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib","native22-preparation/PREPARATION_REPORT.json","native22-preparation/PROTOCOL_REPORT.json","native22-preparation/RENDERED_WORKER_RELATION.json","native22/REPORT.json","native22/WORKER_PROCESS.json","native22/stdout.bin","native22/stderr.bin","native22/INDEPENDENT_COMPLETE_WIRE_AND_OWNER_REVIEW.json","native22/worker/REPORT.json",)
PHASES=("restore9d","construct_c9a","construct_af72")
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,maximum):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary complete transport path")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 with os.fdopen(fd,"rb")as stream:
  before=os.fstat(stream.fileno())
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and 0<=before.st_size<=maximum,"bounded single-link regular input")
  raw=stream.read(maximum+1);need(stream.read(1)==b"","actual complete file EOF");after=os.fstat(stream.fileno())
 need(version(before)==version(after)==version(path.lstat())and len(raw)==before.st_size,"whole stable transport input")
 return raw,list(version(after))
def encode(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);args=ap.parse_args()
 root=args.root.absolute();need(not any(p.is_symlink()for p in(root,*root.parents)),"ordinary isolated root")
 names=list(FIXED)
 for phase in PHASES:
  for name in("REQUEST.json","STARTED.json","TERMINAL.json","stdout.bin","stderr.bin"):names.append("candidate-preparation/phase-processes/"+phase+"/"+name)
 cases=sorted((root/"native22/worker").glob("case-*"))
 need(len(cases)<=22 and all(p.is_dir()and p.name=="case-%02d"%i for i,p in enumerate(cases)),"complete observed fixed22 prefix")
 owner_archives=[]
 for case in cases:
  for name in("REPORT.json","frames.json","NATIVE_PIPE_CAPTURE.json","raw/transport.json","raw/requests.frames.bin","raw/responses.frames.bin","native-io/stdin.bin","native-io/stdout.bin","native-io/stderr.bin"):
   names.append((case/name).relative_to(root).as_posix())
  owner_archives.extend(sorted((case/"owners").glob("*.gz")))
 need(len(owner_archives)<=1284 and all(p.is_file()for p in owner_archives),"at most all1284 complete fixed Owner endpoint carriers")
 names.extend(p.relative_to(root).as_posix()for p in owner_archives)
 cold=root/"native/result/cold"
 objects=sorted(cold.glob("*.o"))if cold.is_dir()else[]
 need(len(objects)<=64 and all(p.parent==cold for p in objects),"at most complete64 original flat object population")
 names += [p.relative_to(root).as_posix()for p in objects]
 need(len(set(names))==len(names),"unique complete transport paths")
 missing=[];files=[];payloads=[];raw_total=0;compressed_total=0
 for name in names:
  path=root/name
  try:raw,stamp=read(path,16777216 if name.endswith("/heptatorch")else RAW_BUDGET)
  except FileNotFoundError:
   missing.append(name);continue
  raw_total+=len(raw);need(raw_total<=RAW_BUDGET,"complete raw transport byte budget")
  compressed=gzip.compress(raw,compresslevel=1,mtime=0)
  decoder=zlib.decompressobj(wbits=31);restored=decoder.decompress(compressed)+decoder.flush()
  need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==raw,"whole gzip CRC ISIZE EOF inverse")
  compressed_total+=len(compressed);parts=[]
  for offset in range(0,len(compressed),PART_BYTES):
   block=compressed[offset:offset+PART_BYTES]
   parts.append(dict(index=len(parts),offset=offset,**pin(block)))
  row=dict(name=name,file=pin(raw),gzip=pin(compressed),parts=parts,version=stamp)
  files.append(row);payloads.append((row,compressed))
 summary=dict(schema="heptatorch.af72-native22.complete-extra-log.v1",files=files,missing_files=missing,
     missing_files_are_not_passes=True,complete_file_count=len(files),object_files_observed=len(objects),raw_bytes=raw_total,
     gzip_bytes=compressed_total,raw_byte_cap=RAW_BUDGET,stdout_byte_cap=LOG_BUDGET,part_bytes=PART_BYTES,
     native_tools_executed_during_readback=False,runtime_qualified=False,fresh65_qualified=False,full_SOURCE_admission=False,Core_gate_grant_issued=False)
 lines=[]
 for row,compressed in payloads:
  for part in row["parts"]:
   block=compressed[part["offset"]:part["offset"]+part["bytes"]]
   record=dict(schema="heptatorch.af72-native22.complete-extra-part.v1",name=row["name"],file=row["file"],gzip=row["gzip"],
       index=part["index"],part_count=len(row["parts"]),offset=part["offset"],part=pin(block),base64=base64.b64encode(block).decode())
   lines.append("AF72_NATIVE22_PART "+encode(record)+"\n")
 summary["stdout_bytes_without_manifest"]=sum(len(line.encode())for line in lines)
 manifest="AF72_NATIVE22_MANIFEST "+encode(summary)+"\n"
 total=summary["stdout_bytes_without_manifest"]+len(manifest.encode())
 need(total<=LOG_BUDGET,"complete bounded stdout transport; never truncate")
 if root.is_dir():
  report=root/"EXTRA_READBACK_MANIFEST.json"
  need(not report.exists(),"create-only extra transport manifest")
  raw=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  with report.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
  observed,_=read(report,len(raw));need(observed==raw,"whole retained manifest")
 for line in lines:print(line,end="",flush=True)
 print(manifest,end="",flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
