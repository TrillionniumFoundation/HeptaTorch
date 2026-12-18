#!/usr/bin/env python3
"""Preserve one completed input-deployment report through immutable Git blobs."""
import base64,hashlib,json,os,shutil,stat,subprocess,sys,time,traceback,zlib
from pathlib import Path
SOURCE=Path("/tmp/heptatorch-noalias-original35-integration-c10d-v1/report.json.gz")
OUTPUT=Path("/tmp/heptatorch-noalias-acceptance-assembly-report-export-c10d-v1")
P="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
PIN=(511862,"7e3ab233f54409b45b6b72891f4680cb2e534bcdb68d766244754f21cabd62ec")
RAW_PIN=(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("complete assembly report preservation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):return {k:getattr(path.lstat(),k) for k in FIELDS}
def stable(path):
 path=Path(path);before=identity(path)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"ordinary independent source")
 raw=path.read_bytes();need(identity(path)==before and len(raw)==before["st_size"],"whole stable read")
 return raw,before
def put(path,raw):
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,"complete new evidence")
def dump(path,value):put(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==P,"fixed isolated3.12.16")
 binary,binary_id=stable(Path(P));need((len(binary),sha(binary))==(13363368,"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"),"whole frozen Python")
 raw,source_id=stable(SOURCE);need((len(raw),sha(raw))==PIN,"whole original gzip")
 need((source_id["st_dev"],source_id["st_ino"],source_id["st_size"],source_id["st_mtime_ns"],source_id["st_ctime_ns"])==(2050,44214147,511862,1797618412846006802,1797618412846006802),"same observed source version")
 d=zlib.decompressobj(31);complete=d.decompress(raw)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and (len(complete),sha(complete))==RAW_PIN,"entire original report CRC EOF and raw identity")
 report=json.loads(complete)
 need(report["status"]=="PASS_COMPLETE_FIXED_INPUT_ASSEMBLY_ONLY"and report["complete_files"]==2907
  and report["complete_bytes"]==75748810 and report["git_calls"]==26
  and all(p["exit_code"]==0 and not p["timed_out"] and p["stdout_EOF"] and p["stderr_EOF"] for p in report["processes"]),"complete actual input-only result")
 need(all(report[k] is False for k in ("compiler_executed","native_executed","Torch_executed","original33_executed","original35_executed","F64_executed")),"no numerical qualification")
 need(not OUTPUT.exists()and not OUTPUT.is_symlink()and OUTPUT.parent.resolve(strict=True)==OUTPUT.parent,"fresh preservation output")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});OUTPUT.mkdir()
 producer,producer_id=stable(Path(__file__).resolve());put(OUTPUT/"executed.py",producer)
 gh=shutil.which("gh");need(gh is not None,"existing authenticated GitHub CLI")
 result=dict(schema="heptatorch.noalias-acceptance.complete-report-preservation.v1",status="FAIL_REPORT_PRESERVATION",
  source=str(SOURCE),source_physical=source_id,source_sha256=PIN[1],source_bytes=PIN[0],
  original_report_bytes=RAW_PIN[0],original_report_sha256=RAW_PIN[1],original_umask=old_umask,explicit_umask=0o022,
  full_gzip_crc_and_eof=True,reference_or_native_process_started=False,original_job_restarted=False,
  git_remote_refs_written=False,credential_values_read_or_printed=False,processes=[])
 def call(name,args,data=None):
  directory=OUTPUT/name;directory.mkdir()
  argv=[gh,*args];dump(directory/"request.json",dict(argv=argv,timeout_seconds=120,stdin_bytes=0 if data is None else len(data)))
  started=time.monotonic();stdout=stderr=b"";terminal=dict(argv=argv,started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=False)
  try:
   child=subprocess.run(argv,input=data,capture_output=True,timeout=120)
   stdout,stderr=child.stdout,child.stderr;terminal.update(started=True,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
  except subprocess.TimeoutExpired as error:
   stdout,stderr=error.stdout or b"",error.stderr or b"";terminal.update(started=True,timed_out=True,execution_error=repr(error));raise
  finally:
   put(directory/"stdout",stdout);put(directory/"stderr",stderr)
   terminal.update(elapsed_seconds=time.monotonic()-started,stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
   dump(directory/"terminal.json",terminal);result["processes"].append(terminal)
  need(terminal["exit_code"]==0 and stderr==b"","complete GitHub object process "+name)
  return json.loads(stdout)
 try:
  expected=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  body=json.dumps(dict(encoding="base64",content=base64.b64encode(raw).decode()),separators=(",",":")).encode()
  created=call("create-immutable-blob",["api","--method","POST","repos/TrillionniumFoundation/HeptaTorch/git/blobs","--input","-"],body)
  need(created["sha"]==expected,"Git identity of the entire original report")
  checked=call("whole-object-postread",["api","repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+expected])
  need(checked["sha"]==expected and checked["size"]==len(raw)and checked["encoding"]=="base64"
   and base64.b64decode("".join(checked["content"].split()),validate=True)==raw,"whole remote original bytes")
  need(stable(SOURCE)==(raw,source_id)and stable(Path(P))==(binary,binary_id)
   and stable(Path(__file__).resolve())==(producer,producer_id),"source report producer and Python unchanged")
  result.update(status="PASS_COMPLETE_ORIGINAL_REPORT_BLOB_PRESERVED",git_blob_sha1=expected,whole_remote_byte_postread=True)
 except BaseException:result["error"]=traceback.format_exc()
 dump(OUTPUT/"report.json",result)
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_COMPLETE_ORIGINAL_REPORT_BLOB_PRESERVED"else 1
if __name__=="__main__":raise SystemExit(main())
