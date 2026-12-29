"""Package and restore all current R54 source bytes through the unchanged loader."""
import base64,collections,hashlib,io,json,lzma,os,resource,signal,sys,tarfile,time,types
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete create readback "+str(p))
 return dict(path=str(p),**pin(b))
def main(q):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=Path(q["output"])
 need(out.is_absolute()and not out.exists(),"fresh absolute package output")
 need(all(not p.is_symlink()for p in(out,*out.parents)),"ordinary output parents")
 out.mkdir(parents=True,exist_ok=False)
 loader_raw=q["loader_whole_utf8"].encode();need(pin(loader_raw)==q["loader"],"unchanged original loader")
 loader_path=out/"tools/current_runtime/r50.py";write(loader_path,loader_raw)
 M=types.ModuleType("_unchanged_portable_source_loader");M.__file__=str(loader_path);exec(compile(loader_raw,str(loader_path),"exec"),M.__dict__)
 reads={}
 def read(row):
  p=Path(row["path"]);b=M.read_regular(p);need(pin(b)=={k:row[k]for k in("bytes","sha256")},"complete current input "+str(p))
  need(str(p)not in reads or reads[str(p)]==b,"same repeated input");reads[str(p)]=b;return b
 ir=read(q["canonical_index"]);mr=read(q["member_map"]);cr=read(q["composition_index"])
 I=M.parse(ir);P=M.parse(mr);C=M.parse(cr);cold_raw=q["cold_summary_whole_utf8"].encode()
 need(pin(cold_raw)==q["cold_summary"],"whole actual cold summary")
 cold=M.parse(cold_raw)
 need(cold["status"]=="PASS_MODULE80_R54_ORIGINAL_COLD_ONLY"and cold["all65_complete"]is True and cold["all_inputs_unchanged"]is True,"actual cold source binding")
 need(cold["source_index"]==pin(cr)and cold["native"]==q["native"],"exact current source and native")
 need(I["unit_count"]==C["unit_count"]==64 and I["limits"]==C["limits"]==M.LIMITS,"original64 and14 limits")
 need(I["functions"]==4470 and I["blocks"]==44361 and I["instructions"]==211340 and I["external_calls"]==26478,"exact physical population")
 need(P["normalization_preserves_all110_member_bytes"]is True and len(P["members"])==110,"complete canonical member map")
 groups={"source82":"source82","client14":"client14","canonical_client14":"canonical-client14"};payloads={};files={}
 for group,folder in groups.items():
  need(len(I[group])=={"source82":82,"client14":14,"canonical_client14":14}[group],"complete group")
  for name,row in sorted(I[group].items()):
   relative=folder+"/"+name;M.relative_name(relative)
   need(row["path"]==str(Path(P["candidate"])/relative)and relative not in files,"exact physical member path")
   b=read(row);files[relative]=pin(b);payloads[relative]=b
 need(files==C["files"]and len(files)==110 and sum(x["bytes"]for x in files.values())==32993978,"whole original110 composition")
 mapped={}
 for row in P["members"]:
  relative=groups[row["group"]]+"/"+row["name"]
  need(relative not in mapped and row["original"]==row["desktop"]==I[row["group"]][row["name"]],"complete one-to-one canonical mapping")
  need(row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,"original full member readback")
  mapped[relative]={k:row["desktop"][k]for k in("bytes","sha256")}
 need(mapped==files,"whole canonical member identity set")
 buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode="w",format=tarfile.USTAR_FORMAT)as tar:
  for name,b in sorted(payloads.items()):
   row=tarfile.TarInfo(name);row.size=len(b);row.mode=0o644;row.uid=row.gid=0;row.uname=row.gname="";row.mtime=0
   tar.addfile(row,io.BytesIO(b))
 tar_raw=buffer.getvalue();archive=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
 z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);decoded=z.decompress(archive,max_length=len(tar_raw)+1)
 need(z.eof and not z.unused_data and decoded==tar_raw,"exact bounded archive inverse")
 package=out/"runtime/current110_r54";package.mkdir(parents=True,exist_ok=False)
 index=dict(schema=M.SCHEMA,archive=dict(path="SOURCE.tar.xz",**pin(archive)),files=files,native=q["native"])
 idx=enc(index);index_row=write(package/"SOURCE_INDEX.json",idx);archive_row=write(package/"SOURCE.tar.xz",archive)
 base64_row=write(package/"SOURCE.tar.xz.base64",base64.b64encode(archive)+b"\n")
 write(package/"COMPOSITION_INDEX.json",cr);write(package/"ORIGINAL_COLD_SUMMARY.json",cold_raw)
 parsed,loaded_index,loaded_archive,loaded_payloads=M.load_package(package)
 need(parsed==index and loaded_index==idx and loaded_archive==archive and loaded_payloads==payloads,"unchanged original loader reads every exact member")
 restore=out/"restored-r50"
 need(M.main(["--package",str(package),"--output",str(restore),"--source-only"])==0,"original entry complete restoration")
 restore_report_raw=M.read_regular(restore/"REPORT.json");restore_report=M.parse(restore_report_raw)
 need(restore_report["status"]=="PASS_SOURCE_RESTORE"and restore_report["all110_source_files_rechecked"]is True,"original restore actual result")
 restored={}
 for name,b in payloads.items():
  actual=M.read_regular(restore/"candidate"/name);need(actual==b,"all restored member bytes");restored[name]=pin(actual)
 need(restored==files,"whole restored member index")
 final={}
 for path,b in reads.items():
  again=M.read_regular(Path(path));need(again==b,"all original sources still unchanged");final[path]=pin(again)
 need(M.read_regular(loader_path)==loader_raw,"original loader unchanged")
 before={path:pin(b)for path,b in reads.items()};need(before==final,"complete initial final input identities")
 custody=write(out/"COMPLETE_INPUT_AND_RESTORE_READBACK.json",enc(dict(schema="r54.portable110.complete-input-and-restoration.v1",before=before,after=final,restored=restored,all_original_input_bytes_equal=True,all110_restored_bytes_equal=True)))
 report=dict(schema="heptatorch.r54.portable110.actual-package.v1",status="PASS_COMPLETE110_PACKAGE_AND_ORIGINAL_RESTORE",source_composition=pin(cr),canonical_index=pin(ir),member_map=pin(mr),loader=pin(loader_raw),source_files=110,source_bytes=32993978,groups=M.GROUP_COUNTS,archive=archive_row,archive_base64=base64_row,package_index=index_row,tar=pin(tar_raw),native_expected=q["native"],cold_summary=pin(cold_raw),restore_report=dict(path=str(restore/"REPORT.json"),**pin(restore_report_raw)),complete_readback=custody,all_original_inputs_unchanged=True,all110_restored_exact=True,unit_count=64,original_limits=M.LIMITS,resources=dict(cpu_seconds=60,alarm_seconds=90,outer_seconds=95,memory_bytes=1073741824),elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,full_pytorch_rewrite_complete=False)
 rr=write(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr,archive=pin(archive),index=pin(idx)),sort_keys=True),flush=True)
 signal.alarm(0)
if __name__=="__main__":main(json.loads(sys.stdin.buffer.read()))
