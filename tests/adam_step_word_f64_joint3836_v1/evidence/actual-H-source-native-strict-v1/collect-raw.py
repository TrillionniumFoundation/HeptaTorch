"""Archive complete current F64step16 math and raw trace, rechecking all654 live cold inputs."""
import base64,gzip,hashlib,json,os,stat,sys,zlib
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-F64-step16-joint3836-retain800-H-v1")
OUT=Path("/tmp/HeptaTorch-F64-step16-joint3836-raw-readback-H-v1")
REF=Path("/tmp/HeptaTorch-adam-step-word-complete-reference-reassembly-H-v1/restored-v1/original/reference-step-word/actual-provenance/adam-step-word-f64-report.json")
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def hook(event,args):
 if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):AUDIT["process_attempts"]+=1;raise RuntimeError("archive cannot execute workloads")
 if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("archive cannot sample Torch")
sys.addaudithook(hook)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def identity(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"ordinary single-link original")
 b=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns");physical=[getattr(a,k)for k in keys]
 need(physical==[getattr(z,k)for k in keys]and len(b)==a.st_size,"whole stable original")
 return b,dict(dev=a.st_dev,ino=a.st_ino,mode=stat.S_IMODE(a.st_mode),nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,physical=physical,**pin(b))
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole output")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated readonly collection");os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
 paths=list(ROOT.rglob("*"));need(not any(p.is_symlink()for p in paths),"no original symlinks")
 population=sorted(p.relative_to(ROOT).as_posix()for p in paths if p.is_file());selected={"original/"+n:ROOT/n for n in population};selected["reference/fixed-report.json"]=REF
 cache={};metadata={}
 def read(path,want=None):
  name=str(path)
  if name not in cache:cache[name],metadata[name]=identity(path)
  raw=cache[name]
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"entire original pin "+name)
  return raw
 np=ROOT/"native-observed-v1/native/report.json";pp=ROOT/"strict-v1/pure/report.json";cp=ROOT/"strict-v1/pure/comparison/report.json"
 n=json.loads(read(np,dict(bytes=2853808,sha256="92bde9e9fd504c377e0ce499bf65ac25fb721d09104207cb8e30fb316167d81e")))
 p=json.loads(read(pp,dict(bytes=168274,sha256="cbf5e3c25f98a2d35f6b9e586e4ea4e3948bbf8cacfb6bbb660693f9110172d3")))
 c=json.loads(read(cp,dict(bytes=1099585,sha256="63d7605b19fdca01c5ac135dc7194400b73362e6471fe9edea9827d787a6c0a3")))
 read(REF,dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc"))
 need(n["status"]=="PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS"and not n["failed_cases"]and n["all_inputs_unchanged"],"complete native")
 need(p["status"]=="PASS_EXACT_F64_STEP16_JOINT3836"and c["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS"and p["difference_count"]==c["difference_count"]==0 and c["differences"]==[]and c["words"]=={"4":6928}and len(c["negative_controls"])==5 and p["audit"]==c["audit"]==AUDIT,"entire strict comparison")
 for obj in(n,p,c):need(obj["cases"]==16 and obj["cycles"]==128 and obj["snapshots"]==3168 and obj["frames"]==12744,"whole traffic scope")
 need(p["fields"]==c["fields"]==38016 and c["native"]==p["native_report"]==pin(read(np))and c["reference"]==p["reference"]==pin(read(REF))and p["pure_report"]==pin(read(cp)),"all full report joins")
 before_raw=read(ROOT/"strict-v1/pure/admission-before.json",p["admission_before"]);after_raw=read(ROOT/"strict-v1/pure/admission-after.json",p["admission_after"]);before=json.loads(before_raw)
 need(before_raw==after_raw and before==n["complete_image_admission"]and len(before["inputs"])==654,"whole native/before/after current admission")
 cold=before["inputs"];known=set(map(str,selected.values()));external={}
 all_bound={}
 for obj in(n,p,c):
  for name,want in obj["inputs"].items():
   short={k:want[k]for k in("bytes","sha256")};need(name not in all_bound or all_bound[name]==short,"same whole bound input");all_bound[name]=short
 for name,want in cold.items():
  short={k:want[k]for k in("bytes","sha256")};need(name not in all_bound or all_bound[name]==short,"complete current cold join");all_bound[name]=short
 for name,want in all_bound.items():
  if name in known:read(Path(name),want)
  else:
   raw,row=identity(Path(name));need(pin(raw)==want,"whole current dependency")
   external[name]=row
 for name,want in cold.items():
  row=metadata[name]if name in metadata else external[name]
  need(row["mode"]==want["mode"]and row["physical"]==want["physical"],"all654 exact current physical identities and modes")
 inventory=dict(schema="heptatorch.joint3836.current-cold-physical-inventory.v1",original_admission_inputs=cold,all_external_inputs=external,all_bound_inputs=all_bound,complete_current_inputs_rechecked=True,shared_archive_join_pending=True,shared_original_index=dict(bytes=1831410,sha256="62236f56327b734bd9ea95453e4c784c1a50698845f1c7f14d32d20f7e5aec4b"),physical_identities_not_inherited=True)
 write(OUT/"current-cold-physical-inputs.json",encode(inventory));selected["custody/current-cold-physical-inputs.json"]=OUT/"current-cold-physical-inputs.json"
 for phase in("native-observed-v1","strict-v1"):
  outer=json.loads(read(ROOT/phase/"report.json"));r=outer["process"];need(r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and r["timeout_seconds"]==1200 and not any(r.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"original supervision")
  control=ROOT/phase/"control";need(json.loads(read(control/"runner.json"))==r,"whole original receipt")
  for ch in("stdout","stderr"):read(control/("runner."+ch),dict(bytes=r[ch+"_bytes"],sha256=r[ch+"_sha256"]))
 rows=[];blobs={}
 for alias,path in sorted(selected.items()):
  raw=read(path);i=metadata[str(path)];rows.append(dict(path=alias,original_path=str(path),**i));sha=i["sha256"]
  if sha in blobs:need(base64.b64decode(blobs[sha],validate=True)==raw,"whole duplicate bytes")
  else:blobs[sha]=base64.b64encode(raw).decode()
 def recheck():
  for name,row in metadata.items():
   raw,now=identity(Path(name));need(now==row and raw==cache[name],"all archived physical identities and bytes unchanged")
  for name,row in external.items():
   raw,now=identity(Path(name));need(now==row and pin(raw)==all_bound[name],"all external whole inputs unchanged")
  need(sorted(p.relative_to(ROOT).as_posix()for p in ROOT.rglob("*")if p.is_file())==population,"original complete population unchanged")
 recheck()
 def archive(directory,wanted):
  subset=[r for r in rows if r["path"]in wanted];need(len(subset)==len(wanted),"exact whole subset");used={r["sha256"]for r in subset};data=dict(schema="heptatorch.complete-original-deduplicated-files.v1",files=subset,blobs={s:blobs[s]for s in sorted(used)})
  payload=encode(data);compressed=gzip.compress(payload,compresslevel=6,mtime=0);d=zlib.decompressobj(16+zlib.MAX_WBITS);recovered=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and recovered==payload,"complete gzip CRC EOF")
  write(directory/"complete-originals.json.gz",compressed);parts=[]
  for number,offset in enumerate(range(0,len(compressed),524288)):
   b=compressed[offset:offset+524288];name=f"parts/{number:03d}.base64";text=base64.b64encode(b)+b"\n";write(directory/name,text);parts.append(dict(path=name,offset=offset,raw=pin(b),encoded=pin(text)))
  index=dict(schema="heptatorch.complete-original-archive-index.v1",archive=pin(compressed),uncompressed=pin(payload),file_count=len(subset),blob_count=len(used),materialized_bytes=sum(r["bytes"]for r in subset),files=subset,parts=parts);write(directory/"archive-index.json",encode(index))
  return dict(index=pin(encode(index)),archive=pin(compressed),uncompressed=pin(payload),files=len(subset),blobs=len(used),parts=len(parts))
 math_names={"reference/fixed-report.json","original/report.json","original/source-actual-v1/report.json","original/source-actual-v1/original-native.json","original/source-actual-v1/original-pure.json","original/native-observed-v1/report.json","original/native-observed-v1/native/report.json","original/strict-v1/report.json","original/strict-v1/pure/report.json","original/strict-v1/pure/comparison/report.json","original/strict-v1/pure/admission-before.json","original/strict-v1/pure/admission-after.json"}
 math=archive(OUT/"math",math_names);complete=archive(OUT/"complete",{r["path"]for r in rows});recheck();need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"no backend execution")
 report=dict(schema="heptatorch.f64step16-joint3836.complete-raw-readback.v1",status="PASS_COMPLETE_F64STEP16_RAW_AND_ALL654_CURRENT_INPUT_CUSTODY",math=math,complete=complete,original_files=len(population),all_current_admission_inputs=654,external_inputs=len(external),all_bound_inputs=len(all_bound),cases=16,cycles=128,snapshots=3168,fields=38016,frames=12744,words=c["words"],differences=0,negative_controls=c["negative_controls"],audit=AUDIT,native_executed=False,Torch_executed=False,all_original_raw_traffic_preserved=True,shared_cold_archive_join_pending=True,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 write(OUT/"report.json",encode(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
