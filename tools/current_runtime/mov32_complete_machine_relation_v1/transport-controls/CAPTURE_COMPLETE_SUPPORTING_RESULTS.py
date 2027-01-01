#!/usr/bin/env python3
"""Capture all completed machine-relation reports; full proof is a separate pinned transport."""
import argparse,hashlib,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
FILES=("REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log","result/REPORT.json","result/COMPLETE_LINKED_IMAGES.json","result/COMPLETE_HEADER_RELATION.json","result/COMPLETE_SOURCE_PAIR_BINDING.json","result/COMPLETE_ALL64_FUNCTION_RELATIONS.json")
PROOF="result/COMPLETE_INSTRUCTION_RELATION.jsonl.gz"
def need(v,m):
 if not v:raise AssertionError(m)
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular exact input, no symlink")
 return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns")}
def whole(p):
 ph=physical(p);h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(ph["size"]).encode()+b"\0");n=0
 with p.open("rb")as f:
  while True:
   b=f.read(262144)
   if not b:break
   n+=len(b);h.update(b);g.update(b)
 need(n==ph["size"]and physical(p)==ph,"complete EOF and unchanged physical source")
 return dict(path=str(p),physical=ph,content=dict(bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest()))
def write(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write");f.flush()
 need(p.read_bytes()==b,"whole written byte inverse")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--actual",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));t,c=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False)
 actual=sorted(str(p.relative_to(a.actual))for p in a.actual.rglob("*")if p.is_file())
 need(actual==sorted(FILES+(PROOF,)),"entire completed ten-file result set")
 originals={name:whole(a.actual/name)for name in FILES+(PROOF,)}
 report=json.loads((a.actual/"result/REPORT.json").read_bytes());terminal=json.loads((a.actual/"TERMINAL.json").read_bytes())
 need(report["status"]=="PASS_COMPLETE_PAIRED_MOV32_OBJECT_AND_IMAGE_RELATION_ONLY"and report["completed_units"]==64,"exact actual source/object/image relation report")
 need(originals[PROOF]["content"]==report["complete_proof"],"same whole actual proof, no replacement")
 for name,key in (("result/COMPLETE_LINKED_IMAGES.json","full_linked_image_relations"),("result/COMPLETE_HEADER_RELATION.json","full_header_relation"),("result/COMPLETE_SOURCE_PAIR_BINDING.json","full_source_relation"),("result/COMPLETE_ALL64_FUNCTION_RELATIONS.json","full_function_relations")):
  need(originals[name]["content"]==report[key],"original report binds whole relation "+name)
 need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"],"actual terminal with both EOF")
 archive=a.output/"COMPLETE_SUPPORTING_RESULTS.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for name in sorted(FILES):
   zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16
   with(a.actual/name).open("rb")as f,z.open(zi,"w",force_zip64=True)as out:
    while True:
     b=f.read(262144)
     if not b:break
     need(out.write(b)==len(b),"complete zip member write")
 rows=[]
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need([x.filename for x in infos]==sorted(FILES)and len({x.filename for x in infos})==len(FILES),"complete normalized unique member set")
  for info in infos:
   want=originals[info.filename]["content"];h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(want["bytes"]).encode()+b"\0");n=crc=0
   with z.open(info)as f:
    while True:
     b=f.read(262144)
     if not b:break
     n+=len(b);h.update(b);g.update(b);crc=zlib.crc32(b,crc)
   got=dict(bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest())
   need(got==want and n==info.file_size and(crc&0xffffffff)==info.CRC,"complete decoded member CRC/SHA/GitSHA/EOF")
   rows.append(dict(name=info.filename,content=got,crc32=info.CRC,compressed_bytes=info.compress_size,source=originals[info.filename]))
 for name,old in originals.items():need(whole(a.actual/name)==old,"all original inputs unchanged after full capture")
 doc=dict(schema="heptatorch.mov32.supporting-complete-result-custody.v1",status="PASS_ALL_NINE_SUPPORTING_FILES_AND_SEPARATE_WHOLE_PROOF",archive=whole(archive),members=rows,external_complete_proof=originals[PROOF],decoded_proof=report["proof_decoded"],exact_actual_terminal_source=originals["TERMINAL.json"],limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19),CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,native_execution=False,qualification_inherited=False)
 need(doc["CPU_seconds"]<=30 and doc["wall_seconds"]<=45,"original capture resource gate");write(a.output/"MANIFEST.json",encode(doc));signal.alarm(0);print(json.dumps({k:doc[k]for k in("status","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
