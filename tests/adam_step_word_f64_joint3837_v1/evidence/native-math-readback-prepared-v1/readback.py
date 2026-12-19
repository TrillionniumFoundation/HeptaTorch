import gzip,hashlib,json,os,stat,sys,zlib
from pathlib import Path
audit=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
 if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):audit["process_attempts"]+=1;raise RuntimeError("readback cannot execute workloads")
 if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):audit["Torch_import_attempts"]+=1;raise RuntimeError("readback cannot sample Torch")
sys.addaudithook(hook)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o022)
path=Path("/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2/native-observed-v1/native/report.json")
before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
raw=path.read_bytes();assert identity(before)==identity(path.lstat())and pin(raw)==dict(bytes=4584217,sha256="806bb2055d5396c6bf89a3eb2c88c1b160c0c8a069655e3f97eaa5059b04d290")
packed=gzip.compress(raw,compresslevel=6,mtime=0);d=zlib.decompressobj(16+zlib.MAX_WBITS);restored=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw
out=Path("/tmp/HeptaTorch-F64-step16-joint3837-native-math-readback-H-v1");out.mkdir(parents=True,exist_ok=False)
with(out/"native-report.json.gz").open("xb")as f:f.write(packed)
(out/"native-report.json.gz").chmod(0o644)
assert (out/"native-report.json.gz").read_bytes()==packed and path.read_bytes()==raw and identity(path.lstat())==identity(before)
assert audit==dict(process_attempts=0,Torch_import_attempts=0)
report=dict(schema="heptatorch.f64-step16.joint3837.native-math-readback.v1",status="PASS_WHOLE_ACTUAL_NATIVE_REPORT_TRANSPORT_ONLY",original_path=str(path),original=pin(raw),original_mode=0o644,original_physical=identity(before),compressed=pin(packed),gzip_crc_eof_and_entire_raw_equal=True,original_bytes_mode_and_identity_unchanged=True,audit=audit,native_executed=False,Torch_executed=False,numerical_comparison_performed=False)
with(out/"report.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
(out/"report.json").chmod(0o644)
print(json.dumps({k:report[k]for k in("status","original","compressed","audit")},sort_keys=True))
