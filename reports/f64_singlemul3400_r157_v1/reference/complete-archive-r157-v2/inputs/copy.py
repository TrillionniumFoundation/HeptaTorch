#!/usr/bin/env python3
"""Archive only existing completed reference files; never run the reference."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile,traceback,zlib
from pathlib import Path

AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event.startswith("subprocess.") or event in ("os.system","os.fork","os.forkpty","os.posix_spawn","os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("copy-only process execution refused")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("copy-only network refused")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("copy-only Torch import refused")
sys.addaudithook(audit)
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def state(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular unlinked source")
 return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns]
def read(path):
 a=state(path);need(a[2]<=64*1024*1024,"bounded whole file")
 with path.open("rb") as f:raw=f.read(a[2]+1);need(f.read(1)==b"","whole EOF")
 need(len(raw)==a[2] and state(path)==a,"stable complete file")
 return raw,a
def census(root):
 directories=[];files=[]
 for current,dirs,names in os.walk(root,followlinks=False):
  here=Path(current)
  need(here.resolve()==here.absolute() and not here.is_symlink(),"plain original directory")
  directories.append(str(here.relative_to(root)))
  for name in dirs:need(not (here/name).is_symlink(),"no directory links")
  for name in names:
   p=here/name;need(p.resolve()==p.absolute() and not p.is_symlink(),"plain original file")
   files.append(str(p.relative_to(root)))
 need(len(files)<=128,"bounded original reference census")
 return sorted(directories),sorted(files)
def write(path,raw):
 with path.open("xb") as f:f.write(raw)
 back,_=read(path);need(back==raw,"complete output readback")
 return pin(raw)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 raw,_=read(a.config);need(pin(raw)["sha256"]==a.sha256,"whole frozen config")
 C=json.loads(raw);root=Path(C["source_root"]);out=Path(C["output_root"])
 need(root.is_absolute() and out.is_absolute() and root!=out and root not in out.parents,"separate output tree")
 out.mkdir(mode=0o700,exist_ok=False)
 own,_=read(Path(__file__));need(pin(own)==C["copier"],"whole frozen copier")
 before_dirs,before_names=census(root);need(set(C["expected_files"])<=set(before_names),"all57 fixed source/result files present")
 data={};rows=[];total=0
 for name in before_names:
  value,identity=read(root/name);total+=len(value);need(total<=256*1024*1024,"bounded complete reference tree")
  actual=pin(value)
  if name in C["expected_files"]:need(actual==C["expected_files"][name],"fixed original whole file "+name)
  data[name]=value;rows.append(dict(path=name,**actual,mode=stat.S_IMODE(identity[3]),original_identity=identity))
 need(len(C["expected_files"])==57,"46 complete sources plus11 actual result files")
 outer=json.loads(data["actual/report.json"])
 need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY" and outer["cases"]==80 and outer["process"]["exit_code"]==0,"completed original80 recorded result")
 need(outer["all_inputs_unchanged"] is True and outer["lock_released_before_join"] is True,"recorded original locks and inputs")
 before=data["actual/complete-private-before.json"];after=data["actual/complete-private-after.json"]
 need(before==after and pin(before)==C["expected_files"]["actual/complete-private-before.json"],"every byte of both original complete custody files equal")
 numeric=data["actual/actual-provenance/native-reference.json"]
 need(pin(numeric)==outer["actual_native_reference"],"whole recorded original numeric file")
 manifest=dict(schema="heptatorch.singlemul80.complete-reference-file-manifest.r157.v1",source_root=str(root),original_reference_job=C["original_reference_job"],directories=before_dirs,files=rows,file_count=len(rows),total_file_bytes=total)
 manifest_raw=encode(manifest);manifest_pin=write(out/"manifest.json",manifest_raw)
 manifest_gzip=gzip.compress(manifest_raw,compresslevel=9,mtime=0);manifest_gzip_pin=write(out/"manifest.json.gz",manifest_gzip)
 big={"actual/actual-provenance/native-reference.json","actual/complete-private-before.json","actual/complete-private-after.json"}
 small={r["path"]:dict(bytes=r["bytes"],sha256=r["sha256"],mode=r["mode"],data_base64=base64.b64encode(data[r["path"]]).decode("ascii")) for r in rows if r["path"] not in big}
 small_raw=encode(dict(schema="heptatorch.complete-reference-small-file-bundle.r157.v1",source_root=str(root),files=small))
 small_gz=gzip.compress(small_raw,compresslevel=9,mtime=0);small_pin=write(out/"small-files.json.gz",small_gz)
 numeric_gz=gzip.compress(numeric,compresslevel=9,mtime=0);numeric_pin=write(out/"numeric.json.gz",numeric_gz)
 custody_gz=gzip.compress(before,compresslevel=9,mtime=0);custody_pin=write(out/"complete-private-custody.json.gz",custody_gz)
 target=out/"complete-reference.tar.gz"
 with target.open("xb") as destination:
  with gzip.GzipFile(fileobj=destination,mode="wb",filename="",mtime=0,compresslevel=9) as compressed:
   with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as archive:
    for row in rows:
     name=row["path"];info=tarfile.TarInfo(name);info.size=row["bytes"];info.mode=row["mode"];info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
     archive.addfile(info,io.BytesIO(data[name]))
 packed,_=read(target)
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw_tar=decoder.decompress(packed,257*1024*1024)
 need(len(raw_tar)<=256*1024*1024 and not decoder.unconsumed_tail,"bounded complete tar expansion")
 raw_tar+=decoder.flush();need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"whole original tar gzip CRC/EOF")
 with tarfile.open(fileobj=io.BytesIO(raw_tar),mode="r:") as archive:
  members=archive.getmembers();need([m.name for m in members]==before_names,"all tar members exactly once")
  for member,row in zip(members,rows):
   need(member.isfile() and not member.issym() and not member.islnk() and member.size==row["bytes"] and member.mode==row["mode"],"tar original whole member metadata")
   with archive.extractfile(member) as stream:contents=stream.read();need(stream.read(1)==b"","complete tar member EOF")
   need(contents==data[member.name],"every original file byte recovered from tar")
 need(census(root)==(before_dirs,before_names),"complete original directory/file census unchanged")
 for row in rows:
  value,identity=read(root/row["path"])
  need(value==data[row["path"]] and identity==row["original_identity"],"every complete input unchanged after archive")
 need(all(v==0 for v in AUDIT.values()),"no subject/process/network/Torch attempted")
 report=dict(schema="heptatorch.singlemul80.complete-reference-data-archive.r157.v1",status="PASS_COMPLETE_ORIGINAL_REFERENCE_FILES_ARCHIVED_AND_REREAD",original_reference_job=C["original_reference_job"],source_root=str(root),files=len(rows),file_bytes=total,expected_bound_files=57,source_files=46,actual_result_files=11,manifest=dict(raw=manifest_pin,gzip=manifest_gzip_pin),small_files=dict(files=len(small),raw=pin(small_raw),gzip=small_pin),numeric=dict(raw=pin(numeric),gzip=numeric_pin),complete_private_custody=dict(raw=pin(before),gzip=custody_pin,both_original_files_entirely_read_and_equal=True),archive=dict(gzip=pin(packed),raw_tar=pin(raw_tar)),every_original_tar_file_and_mode_reread=True,complete_original_input_tree_unchanged=True,original_numeric_json_reserialized=False,native_or_Torch_or_observer_executed_here=False,new_numeric_qualification=False,audit=AUDIT,all_files=rows)
 report_raw=encode(report);report_pin=write(out/"report.json",report_raw)
 print(json.dumps(dict(status=report["status"],files=len(rows),file_bytes=total,report=report_pin,manifest=report["manifest"],small_files=report["small_files"],numeric=report["numeric"],custody=report["complete_private_custody"],archive=report["archive"]),sort_keys=True))
if __name__=="__main__":
 raise SystemExit(main())
