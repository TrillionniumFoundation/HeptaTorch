#!/usr/bin/env python3
"""Pure restoration of every original record; no numerical observations."""
import sys
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("no Torch in restoration")
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("no process in restoration")
sys.addaudithook(audit)
import argparse,base64,hashlib,json,re,shutil,stat,zlib
from pathlib import Path,PurePosixPath
INDEX={"bytes":792343,"sha256":"b5ec0bcddab1da18b7d16677fbc6bbb3051a4cc1a7cbf806dd0d1524b591d2cf"}
GZIP={"bytes":42492110,"sha256":"27e07d13e4052b59c30fd7ba1d5a2fabdb532d86ab04f447829c60b250aaaef8"}
RAW={"bytes":302912962,"sha256":"3ce778b4e98e6deeefdcec70726f7285f01ee0a391668c2c91d58cd0926941c5"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None,mode=0o644):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==mode,"regular single-link exact-mode file "+str(p))
 raw=p.read_bytes();need(ident(a)==ident(p.lstat()) and len(raw)==a.st_size,"whole stable file")
 if want is not None:need(pin(raw)==want,"whole exact pin "+str(p))
 return raw
def safe(name):
 need(type(name) is str and name and "\\" not in name,"relative normalized path")
 p=PurePosixPath(name);need(not p.is_absolute() and p.as_posix()==name and all(x not in ("",".","..") for x in p.parts),"closed relative path");return p
def save(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(mode);need(read(p,pin(raw),mode)==raw,"complete saved bytes")
def decoded(row):
 need(set(row)=={"bytes","encoding","content"} and row["encoding"] in ("utf-8","base64"),"complete blob schema")
 if row["encoding"]=="utf-8":return row["content"].encode()
 raw=base64.b64decode(row["content"],validate=True);need(base64.b64encode(raw).decode()==row["content"],"canonical original binary");return raw
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated restoration")
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in ("index","parts","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();iraw=read(a.index,INDEX);index=json.loads(iraw)
 need(index["schema"]=="heptatorch.complete-core3708-native-reference-readback.v1" and index["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_AND_LIVE_INPUT_REREAD","actual complete original index")
 need(index["archive_raw"]==RAW and index["archive_gzip"]==GZIP and index["records"]==len(index["files"])==763 and index["unique_blobs"]==430 and index["materialized_original_bytes"]==745870154 and index["unique_original_bytes"]==285482627,"complete exact population")
 need(index["physical_inputs_reread"]==1872 and index["audit"]==AUDIT and not index["Torch_executed_here"] and not index["compiler_linker_or_native_executed_here"] and not index["new_numerical_qualification_granted"],"original read-only scope")
 need(len(index["parts"])==945 and {p.name for p in a.parts.iterdir()}=={f"part-{i:04d}.b64" for i in range(945)},"exact945 parts")
 need(not a.output.exists() and not a.output.is_symlink(),"independent absent output")
 need(shutil.disk_usage(a.output.parent).free>GZIP["bytes"]+RAW["bytes"]+745870154+104857600,"complete restoration space")
 a.output.mkdir();gz=a.output/"complete-originals.json.gz";rp=a.output/"complete-originals.json"
 gh=hashlib.sha256();offset=0
 with gz.open("xb") as f:
  for i,row in enumerate(index["parts"]):
   need(row["path"]==f"part-{i:04d}.b64" and row["offset"]==offset and row["decoded"]["bytes"]==(45000 if i<944 else 12110),"ordered contiguous complete parts")
   text=read(a.parts/row["path"],row["text"]);need(text.endswith(b"\n") and b"\n" not in text[:-1],"single base64 line")
   raw=base64.b64decode(text[:-1],validate=True);need(pin(raw)==row["decoded"] and base64.b64encode(raw)+b"\n"==text,"full decoded chunk")
   f.write(raw);gh.update(raw);offset+=len(raw)
 gz.chmod(0o644);need(dict(bytes=offset,sha256=gh.hexdigest())==GZIP,"entire original gzip")
 z=zlib.decompressobj(wbits=31);rh=hashlib.sha256();size=0
 with gz.open("rb") as f,rp.open("xb") as o:
  while True:
   b=f.read(1048576)
   if not b:break
   raw=z.decompress(b);need(not z.unused_data and not z.unconsumed_tail,"no trailing compressed data")
   o.write(raw);rh.update(raw);size+=len(raw);need(size<=RAW["bytes"],"raw bound")
  raw=z.flush();o.write(raw);rh.update(raw);size+=len(raw)
 rp.chmod(0o644);need(z.eof and not z.unused_data and not z.unconsumed_tail and dict(bytes=size,sha256=rh.hexdigest())==RAW,"CRC/EOF/whole raw identity")
 with rp.open(encoding="utf-8") as f:archive=json.load(f)
 need(set(archive)=={"schema","records","blobs"} and archive["schema"]=="heptatorch.complete-core3708-native-reference-archive.v1" and archive["records"]==index["files"],"all original records, paths and integer identities preserved")
 records=archive["records"];blobs=archive["blobs"];unique=0
 need(len(blobs)==430 and set(blobs)=={r["sha256"] for r in records},"full unique blob map")
 for digest,row in blobs.items():
  need(re.fullmatch("[a-f0-9]{64}",digest) and pin(decoded(row))==dict(bytes=row["bytes"],sha256=digest),"complete original blob")
  unique+=row["bytes"]
 need(unique==285482627,"unique original bytes")
 population=set();restored=[];groups={};total=0
 for row in records:
  need(set(row)=={"group","path","original_path","bytes","sha256","mode","nlink","identity"},"entire record schema")
  group=safe(row["group"]);safe(row["path"]);need(len(group.parts)==1 and Path(row["original_path"]).is_absolute(),"original absolute path retained")
  key=(row["group"],row["path"]);need(key not in population,"unique complete output");population.add(key)
  old=row["identity"]
  need(len(old)==6 and all(type(x) is int for x in old) and old[2]==row["bytes"] and stat.S_ISREG(old[3]) and stat.S_IMODE(old[3])==row["mode"] and row["nlink"]==1 and type(row["mode"]) is int and 0<=row["mode"]<=0o777,"full historical physical record")
  raw=decoded(blobs[row["sha256"]]);need(pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole record blob")
  save(a.output/"original"/row["group"]/row["path"],raw,row["mode"])
  total+=len(raw);groups[row["group"]]=groups.get(row["group"],0)+1
  restored.append({k:row[k] for k in ("group","path","bytes","sha256","mode")})
 need(total==745870154 and len(restored)==763,"entire materialized bytes")
 need({(p.relative_to(a.output/"original").parts[0],"/".join(p.relative_to(a.output/"original").parts[1:])) for p in (a.output/"original").rglob("*") if p.is_file()}==population,"entire output population")
 for row in restored:read(a.output/"original"/row["group"]/row["path"],dict(bytes=row["bytes"],sha256=row["sha256"]),row["mode"])
 need(read(a.index,INDEX)==iraw and AUDIT=={"process_attempts":0,"Torch_import_attempts":0},"final input and audit")
 report=dict(schema="heptatorch.complete-core3708-originals-restoration.v1",status="PASS_COMPLETE_ORIGINALS_REASSEMBLED_AND_RESTORED",index=INDEX,archive_gzip=GZIP,archive_raw=RAW,parts=945,records=763,unique_blobs=430,unique_original_bytes=unique,materialized_original_bytes=total,groups=groups,restored=restored,gzip_crc_eof_and_no_trailing_data=True,all_original_records_exact=True,all_original_modes_preserved=True,historical_identity_fields_preserved_without_claiming_new_inodes_equal=True,source=index["source"],native=index["native"],output_root=str(a.output),audit=AUDIT,producer_executed=False,Torch_executed=False,native_executed=False,new_numeric_qualification_granted=False)
 save(a.output/"report.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 print(json.dumps({k:report[k] for k in ("status","parts","records","unique_blobs","materialized_original_bytes","groups","audit")}),flush=True)
if __name__=="__main__":main()
