"""Complete H F64 step16 raw archive with exact shared067 cold-member join."""
import base64,gzip,hashlib,json,os,stat,sys,zlib
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-adam-step-word-original16-H-reproduction-v1")
COLD=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/step67")
REF=Path("/tmp/HeptaTorch-adam-step-word-complete-reference-reassembly-H-v1/restored-v1/original/reference-step-word/actual-provenance/adam-step-word-f64-report.json")
OUT=Path("/tmp/HeptaTorch-adam-step-word-original16-H-complete-archive-v1")
OLD_INDEX=dict(bytes=624246,sha256="12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3")
NATIVE=dict(bytes=2103127,sha256="aecc111b8e4928b072f620a2f8aa3fd681dd3b6fcb873a7701854861a4a74f37")
PURE=dict(bytes=975718,sha256="017a43a2179e1ba4bebb239473f167363c76e26fd91615c219f76a971276c6f6")
REFERENCE=dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc")
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def need(v,m):
 if not v:raise ValueError(m)
def hook(event,args):
 if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("archive cannot launch workload")
 if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("archive cannot sample Torch")
sys.addaudithook(hook)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete archived output")
def identity(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link original")
 b=p.read_bytes();c=p.lstat()
 need(all(getattr(a,k)==getattr(c,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))and len(b)==a.st_size,"whole stable original")
 return b,dict(dev=a.st_dev,ino=a.st_ino,mode=stat.S_IMODE(a.st_mode),nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,**pin(b))
def main():
 os.umask(0o022);raw_index=sys.stdin.buffer.read();need(pin(raw_index)==OLD_INDEX,"complete original067 index")
 old=json.loads(raw_index);need(old["file_count"]==1225 and old["blob_count"]==465,"complete original cold scope")
 old_members={r["path"]:r for r in old["files"]};need(len(old_members)==1225,"all old members unique")
 OUT.mkdir(parents=True,exist_ok=False);write(OUT/"basis/full-original067-index.json",raw_index)
 paths=list(ROOT.rglob("*"));need(all(not p.is_symlink()for p in paths),"closed whole reproduction")
 population=sorted(p.relative_to(ROOT).as_posix()for p in paths if p.is_file())
 selected={"original/"+n:ROOT/n for n in population}
 selected.update({"reference/adam-step-word-f64-report.json":REF,"basis/full-original067-index.json":OUT/"basis/full-original067-index.json"})
 rows=[];blobs={};cache={};metadata={}
 for alias,path in sorted(selected.items()):
  b,i=identity(path);need(i["mode"]==0o644,"all observer/reference data0644")
  rows.append(dict(path=alias,original_path=str(path),**i));cache[str(path)]=b;metadata[str(path)]=i
  sha=i["sha256"]
  if sha in blobs:need(base64.b64decode(blobs[sha],validate=True)==b,"whole duplicate blob equal")
  else:blobs[sha]=base64.b64encode(b).decode()
 def raw(path,want=None):
  b=cache[str(path)]
  if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole original identity")
  return b
 native=json.loads(raw(ROOT/"native-observed-v1/native/report.json",NATIVE));pure=json.loads(raw(ROOT/"strict-v1/pure/report.json",PURE));raw(REF,REFERENCE)
 need(native["status"]=="PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS"and native["cases"]==16 and native["cycles"]==128 and native["snapshots"]==3168 and native["frames"]==12744 and not native["failed_cases"]and native["all_inputs_unchanged"],"actual native16 complete")
 need(pure["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS"and pure["native"]==NATIVE and pure["reference"]==REFERENCE and pure["cases"]==16 and pure["cycles"]==128 and pure["snapshots"]==3168 and pure["fields"]==38016 and pure["frames"]==12744 and pure["difference_count"]==0 and pure["differences"]==[]and pure["words"]=={"4":6928},"full strict zero difference")
 need(pure["audit"]==AUDIT and len(pure["negative_controls"])==5 and pure["all_inputs_unchanged"],"5controls and no execution")
 external={};all_bound={}
 for report in(native,pure):
  for name,want in report["inputs"].items():
   need(name not in all_bound or all_bound[name]==want,"same bound input")
   all_bound[name]=want;path=Path(name)
   if name in cache:raw(path,want);continue
   rel=path.relative_to(COLD).as_posix()
   if rel.startswith("native-v2/"):alias="actual/"+rel
   elif rel.startswith("source-v3/"):alias="source/"+rel
   else:raise ValueError("unrecognized cold member "+rel)
   need(alias in old_members,"exact archived member")
   b,current=identity(path);prior=old_members[alias]
   need(pin(b)==want=={k:prior[k]for k in("bytes","sha256")}and current["mode"]==prior["mode"],"whole current cold matches original archive")
   if name in external:need(external[name]["current_physical"]==current,"same current identity")
   external[name]=dict(current_path=name,original_archive_member=alias,current_physical=current,original_archive_record=prior)
 need(len(external)==135,"all135 shared cold inputs")
 for folder in("native-observed-v1","strict-v1"):
  report=json.loads(raw(ROOT/folder/"report.json"));receipt=report["process"]
  need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and receipt["timeout_seconds"]==1200 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole original1200 supervisor")
  control=ROOT/folder/"control";need(json.loads(raw(control/"runner.json"))==receipt,"complete original receipt")
  for channel in("stdout","stderr"):raw(control/("runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
 for name,i in metadata.items():
  b,current=identity(Path(name));need(current==i and b==cache[name],"all archive bytes and physical identities rechecked")
 for name,row in external.items():
  b,current=identity(Path(name));need(current==row["current_physical"]and pin(b)==all_bound[name],"all135 complete cold members reread")
 need(sorted(p.relative_to(ROOT).as_posix()for p in ROOT.rglob("*")if p.is_file())==population,"full original population unchanged")
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"zero compiler/native/Torch execution")
 external_rows=[external[n]for n in sorted(external)]
 data=dict(schema="heptatorch.complete-original-deduplicated-files.v1",files=rows,blobs=blobs,external_original_cold_members=external_rows)
 payload=enc(data);compressed=gzip.compress(payload,compresslevel=6,mtime=0);d=zlib.decompressobj(16+zlib.MAX_WBITS);recovered=d.decompress(compressed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and recovered==payload,"whole gzip CRC EOF and actual equality")
 write(OUT/"complete-originals.json.gz",compressed);parts=[]
 for number,offset in enumerate(range(0,len(compressed),524288)):
  chunk=compressed[offset:offset+524288];name=f"parts/{number:03d}.base64";text=base64.b64encode(chunk)+b"\n";write(OUT/name,text);parts.append(dict(path=name,offset=offset,raw=pin(chunk),encoded=pin(text)))
 index=dict(schema="heptatorch.complete-original-archive-index.v1",archive=pin(compressed),uncompressed=pin(payload),file_count=len(rows),blob_count=len(blobs),materialized_bytes=sum(r["bytes"]for r in rows),files=rows,parts=parts,external_original_cold_index=OLD_INDEX,external_original_cold_members=external_rows,external_archive_commit="7cf97aab750debd50c4e5a7c71b3a226d1dd2b26",external_archive_path="tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3/archive-index.json")
 write(OUT/"archive-index.json",enc(index))
 report=dict(schema="heptatorch.step-word-F64-original16.H-complete-archive.v1",status="PASS_COMPLETE_H_NATIVE_TRAFFIC_AND_STRICT_ARCHIVE_WITH_EXACT_FROZEN_COLD_JOIN",native=NATIVE,pure=PURE,reference=REFERENCE,files=len(rows),blobs=len(blobs),parts=len(parts),archive=pin(compressed),uncompressed=pin(payload),index=pin(enc(index)),all_bound_inputs=len(all_bound),complete_external_cold_inputs=135,cases=16,cycles=128,snapshots=3168,fields=38016,frames=12744,words={"4":6928},differences=0,negative_controls=5,all_original_raw_traffic_and_reports_preserved=True,all_current_cold_bytes_and_modes_equal_exact_frozen_members=True,all_original_physical_identities_rechecked=True,original_physical_identities_historical_only=True,old_primary_unavailable_raw_not_claimed_recovered=True,audit=AUDIT,native_executed=False,Torch_executed=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 write(OUT/"report.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
