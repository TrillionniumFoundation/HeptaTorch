from pathlib import Path
import gzip,hashlib,json,os,stat,sys,shutil
root=Path("/tmp/HeptaTorch-bool-not2778-result-capture-v2")
root.mkdir(parents=True,exist_ok=False)
source=sys.orig_argv[-1].encode()
assert sys.orig_argv[4]=="-c"
(root/"capture.py").write_bytes(source)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 p=Path(path);a=p.lstat()
 assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat()
 assert len(raw)==a.st_size
 assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return raw,dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
def put(name,raw):
 p=root/name
 with p.open("xb") as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
assert shutil.disk_usage(root).free>=512<<20
native_path="/tmp/HeptaTorch-bool-not2778-native-v2/report.json"
pure_path="/tmp/HeptaTorch-bool-not2778-pure-v1/report.json"
native_raw,native_pin=read(native_path);pure_raw,pure_pin=read(pure_path)
native=json.loads(native_raw);pure=json.loads(pure_raw)
assert native["status"]=="PASS_ALL311_NATIVE_ACTUAL_TORCH_BOOL_BITWISE_NOT"
assert pure["status"]=="PASS_ALL311_COMPLETE_ORIGINAL_NUMERICAL_AND_RAW_OWNER_REPLAY"
for key,expected in (("cases",311),("calls",311),("success_calls",311),("error_calls",0),("compared_elements",3766),("frames",1986),("owner_observations",2938),("allocation_refusals",2)):
 assert native[key]==pure[key]==expected,(key,native.get(key),pure.get(key))
assert pure["native_report_sha256"]==native_pin["sha256"]
assert native["build"]==pure["build"]
assert pure["all_frames_and_Owners_consumed"] is True
assert native["native_executed"] is native["actual_torch_comparison"] is True
assert pure["native_executed"] is pure["torch_executed"] is False
assert native["full_pytorch_rewrite_complete"] is pure["full_pytorch_rewrite_complete"] is False
build=native["build"]
assert build["source_sha256"]=="c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
assert build["native_sha256"]=="b6870d0f8ffbee311169fc28baae4c2be75c8d988245083464dadec5d8d34ec4"
assert build["total_actual_cold_builds"]==8 and build["all_physical_inputs_unchanged"] is True
packed={}
for name,raw,pin in (("native",native_raw,native_pin),("pure",pure_raw,pure_pin)):
 packed[name]=dict(original=pin,compressed=put(name+"-report.json.gz",gzip.compress(raw,compresslevel=9,mtime=0)))
processes={}
for label,directory in (("native","/tmp/HeptaTorch-bool-not2778-native-control-v2"),("pure","/tmp/HeptaTorch-bool-not2778-pure-control-v1")):
 raw,pin=read(directory+"/process.json");receipt=json.loads(raw)
 assert receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
 assert receipt["exit_code"]==receipt["stderr_bytes"]==0
 assert not any(receipt.get(k) for k in ("resource_violation","timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups"))
 streams={}
 for channel in ("stdout","stderr"):
  content,identity=read(directory+"/process/runner."+channel)
  assert len(content)==receipt[channel+"_bytes"] and sha(content)==receipt[channel+"_sha256"]
  streams[channel]=dict(original=identity,captured=put(label+"."+channel,content))
 processes[label]=dict(original=pin,captured=put(label+"-process.json",raw),streams=streams,receipt=receipt)
assert read(native_path)[1]==native_pin and read(pure_path)[1]==pure_pin
public=dict(schema="heptatorch.bool-bitwise-not2778.native-and-pure-result-capture.v1",
 status="PASS_COMPLETE_ORIGINAL311_NATIVE_AND_RAW_REPLAY_REPORT_JOIN",
 original_reports=packed,processes=processes,
 original_native={k:v for k,v in native.items() if k not in ("build","native_derivation")},
 original_pure={k:v for k,v in pure.items() if k not in ("build","source_files","native_derivation")},
 source_sha256=build["source_sha256"],native_sha256=build["native_sha256"],
 complete_actual_cold_builds=8,all_physical_build_inputs_unchanged=True,
 complete_source_files_in_pure=len(pure["source_files"]),
 native_or_Torch_executed_by_this_capture=False,
 full_pytorch_rewrite_complete=False,
 complete_raw_archive_scope="All original raw records remain in their original H directories; separately archived with full cold closure.",
 producer=dict(path=str(root/"capture.py"),bytes=len(source),sha256=sha(source)))
encoded=(json.dumps(public,sort_keys=True,indent=2)+"\n").encode()
summary=put("summary.json",encoded)
print(json.dumps(dict(status=public["status"],summary=summary,packed=packed,
 cases=native["cases"],frames=native["frames"],owner_observations=native["owner_observations"],
 logical_owner_bytes=pure["logical_owner_bytes"],source_files=len(pure["source_files"]),
 sessions=len(native["sessions"])),sort_keys=True))
