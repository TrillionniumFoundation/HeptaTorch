#!/usr/bin/env python3
"""Copy every completed sub36 artifact and verify every original Owner image without rerunning native or Torch."""
import argparse,base64,gzip,hashlib,io,json,lzma,os,re,stat,sys,tarfile
from pathlib import Path
ROOT=Path("/data/heptatorch-ng6-sub36-native-r153-v2")
OUT=Path("/data/heptatorch-ng6-sub36-complete-transport-r153-v2")
OUTER=dict(bytes=95679,sha256="6684779c65812e08f74291c699a9205f59bb8bc49aff7bd6580c9b4c814e9b8c")
SOURCE=dict(bytes=11133315,sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")
NATIVE=dict(bytes=12541952,sha256="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819")
AUDIT=dict(process_attempts=0,network_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and path.resolve()==path,"ordinary complete source")
 b=path.read_bytes();z=path.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source")
 return b
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 need(read(path)==raw,"whole output reread");return pin(raw)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("archive copy cannot execute child processes")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("archive copy cannot access network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete data copy")
 sys.addaudithook(audit);raw=read(ROOT/"report.json");need(pin(raw)==OUTER,"whole frozen terminal outer report")
 outer=json.loads(raw);need(outer["status"]=="PASS_ALL36_ACTUAL_SUBTRACTION_AND_FULL_ORIGINAL_RAW_REPLAY" and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["all72_individual_case_reports_reread"],"complete original terminal verdict")
 need((outer["cases"],outer["events"],outer["backwards"],outer["frames"],outer["owner_reads"])==(36,114,108,6987,19275),"entire actual original population")
 OUT.mkdir(parents=True,exist_ok=False)
 raw_native=read(ROOT/"native36/execution/report.json");raw_pure=read(ROOT/"pure36/execution/report.json")
 need(pin(raw_native)==outer["native_report"] and pin(raw_pure)==outer["pure_report"],"both entire original reports")
 n=json.loads(raw_native);p=json.loads(raw_pure)
 need(n["results"]==p["results"] and n["failed_cases"]==p["failed_cases"]==0,"whole original results equal")
 individual={}
 for phase,report in (("native36",n),("pure36",p)):
  need(len(report["results"])==report["sessions"]==report["cases"]==36,"all original independent cases")
  for i,row in enumerate(report["results"]):
   name=phase+"/execution/result-%03d.json"%i;b=read(ROOT/name);need(json.loads(b)==row,"entire original individual equals aggregate");individual[name]=pin(b)
 for name,b in (("native-report.json.gz",raw_native),("pure-report.json.gz",raw_pure)):
  data=gzip.compress(b,compresslevel=9,mtime=0)
  with (OUT/name).open("xb") as f:f.write(data)
  need(gzip.decompress(read(OUT/name))==b,"whole original report gzip")
 paths=sorted(p for p in ROOT.rglob("*") if p.is_file() or p.is_symlink())
 need(0<len(paths)<=65536,"complete bounded file census")
 total=sum(x.lstat().st_size for x in paths);need(total<=1024**3 and all(x.lstat().st_size<=64*1024**2 for x in paths),"bounded entire artifact population")
 census={};owners={};raw_owner_bytes=0
 archive=OUT/"complete-runtime.tar.gz"
 with archive.open("xb") as file:
  with gzip.GzipFile(filename="",mode="wb",fileobj=file,compresslevel=9,mtime=0) as compressed:
   with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for path in paths:
     name=path.relative_to(ROOT).as_posix();b=read(path);mode=stat.S_IMODE(path.stat().st_mode)
     need(name not in census and not Path(name).is_absolute() and ".." not in Path(name).parts,"unique bounded member")
     census[name]=dict(**pin(b),mode=mode)
     if name.endswith(".owner.xz"):
      sha=path.name[:-len(".owner.xz")];need(re.fullmatch("[0-9a-f]{64}",sha) is not None,"original Owner filename")
      d=lzma.LZMADecompressor();owner=d.decompress(b,max_length=16*1024**2+1)
      need(d.eof and not d.unused_data and len(owner)<=16*1024**2 and hashlib.sha256(owner).hexdigest()==sha,"entire original decompressed Owner bytes")
      owners[name]=pin(owner);raw_owner_bytes+=len(owner)
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=mode;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
     tar.addfile(info,io.BytesIO(b))
 need(raw_owner_bytes<=64*1024**3,"bounded complete logical Owner population")
 got={}
 with tarfile.open(archive,"r|gz") as tar:
  for member in tar:
   need(member.isfile() and member.name not in got,"ordinary unique complete archive member")
   b=tar.extractfile(member).read();got[member.name]=dict(**pin(b),mode=member.mode)
 need(got==census,"all complete archive bytes and modes equal originals")
 for name,want in census.items():
  need(dict(**pin(read(ROOT/name)),mode=stat.S_IMODE((ROOT/name).stat().st_mode))==want,"every original artifact reread unchanged")
 need(sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() or p.is_symlink())==list(census),"no original artifact added or removed")
 need(AUDIT==dict(process_attempts=0,network_attempts=0),"no native Torch or network in transport")
 manifest=dict(schema="heptatorch.sub36.complete-all-artifacts-transport.r153.v2",root=str(ROOT),source=SOURCE,native=NATIVE,
  outer_report=OUTER,files=census,individual_reports=individual,owners=owners,all_inputs_reread_unchanged=True,
  artifact_files=len(census),artifact_bytes=total,unique_owner_files=len(owners),logical_owner_bytes=raw_owner_bytes)
 manifest_pin=save(OUT/"manifest.json",manifest)
 manifest_raw=read(OUT/"manifest.json")
 with (OUT/"manifest.json.gz").open("xb") as f:f.write(gzip.compress(manifest_raw,compresslevel=9,mtime=0))
 outputs={name:pin(read(OUT/name)) for name in ("complete-runtime.tar.gz","manifest.json.gz","native-report.json.gz","pure-report.json.gz")}
 report=dict(schema="heptatorch.sub36.complete-all-artifacts-transport-result.r153.v2",status="PASS_ALL_ORIGINAL_ARTIFACTS_AND_COMPLETE_OWNER_BYTES_ARCHIVED",
  root=str(ROOT),source=SOURCE,native=NATIVE,outer_report=OUTER,native_report=pin(raw_native),pure_report=pin(raw_pure),
  manifest=manifest_pin,outputs=outputs,artifact_files=len(census),artifact_bytes=total,unique_owner_files=len(owners),logical_owner_bytes=raw_owner_bytes,
  cases=36,events=114,backwards=108,frames=6987,owner_reads=19275,all72_individual_reports_equal_aggregates=True,
  original_numeric_and_whole_frame_replay_processes_not_reexecuted=True,all_original_files_reread_unchanged=True,
  full_archive_bytes_modes_and_all_complete_Owner_images_verified=True,audit=AUDIT,native_executed=False,Torch_executed=False)
 save(OUT/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
