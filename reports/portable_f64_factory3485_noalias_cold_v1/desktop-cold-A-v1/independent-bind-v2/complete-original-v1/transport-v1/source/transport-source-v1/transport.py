#!/usr/bin/env python3
"""Transport the existing completed A-binding gzip through bounded immutable Git blobs."""
import base64,hashlib,json,os,shutil,stat,subprocess,sys,time,traceback,zlib
from pathlib import Path
SOURCE=Path("/tmp/heptatorch-noalias-cold-A-binding-archive-c10d-v1/complete-original-binding.json.gz")
OUTPUT=Path("/tmp/heptatorch-noalias-cold-A-binding-existing-gzip-git-transport-c10d-v1")
P="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
PIN=(11967718,"694ac6e7478e648f4c4ccf037c17edbb6f17fb7980928c93321adb5f173db284")
RAW_PIN=(288169229,"f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda")
PART_BYTES=512*1024
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("existing A-binding file transport: "+message)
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
def verify_gzip(raw,expected):
 d=zlib.decompressobj(31);h=hashlib.sha256();count=0
 for at in range(0,len(raw),65536):
  pending=raw[at:at+65536]
  while pending:
   output=d.decompress(pending,1<<20);h.update(output);count+=len(output)
   need(count<=expected[0],"decompressed byte upper bound")
   pending=d.unconsumed_tail
   need(not d.unused_data,"no concatenated gzip member or trailing bytes")
 tail=d.flush();need(len(tail)<=1<<20,"bounded final decoder tail");h.update(tail);count+=len(tail)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and (count,h.hexdigest())==expected,
      "complete original raw bytes, gzip CRC and unique EOF")
 return dict(bytes=count,sha256=h.hexdigest(),complete_crc_eof=True,plain_copy_written=False)
def input_members():
 result={};payload={}
 for path in sorted(SOURCE.parent.rglob('*')):
  st=path.lstat()
  need(not path.is_symlink(),"no source-directory symlink")
  if stat.S_ISDIR(st.st_mode):continue
  need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"ordinary source-directory member")
  if path==SOURCE:continue
  need(st.st_size<=1<<20,"bounded existing archive metadata member")
  data,ident=stable(path);name=path.relative_to(SOURCE.parent).as_posix()
  result[name]=dict(bytes=len(data),sha256=sha(data),physical_identity=ident)
  payload[name]=data
 need(sum(map(len,payload.values()))<=16*(1<<20),"bounded original archive metadata population")
 return result,payload
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==P,"fixed isolated3.12.16")
 binary,binary_id=stable(Path(P));need((len(binary),sha(binary))==(13363368,"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"),"whole frozen Python")
 raw,source_id=stable(SOURCE);need((len(raw),sha(raw))==PIN,"whole original gzip")
 need((source_id["st_dev"],source_id["st_ino"],source_id["st_size"],source_id["st_mtime_ns"],source_id["st_ctime_ns"])==(2050,44207350,11967718,1797617010516355818,1797617010516355818),"same observed source version")
 gzip_check=verify_gzip(raw,RAW_PIN)
 metadata_before,metadata_payload=input_members()
 need(not OUTPUT.exists()and not OUTPUT.is_symlink()and OUTPUT.parent.resolve(strict=True)==OUTPUT.parent,"fresh preservation output")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});OUTPUT.mkdir()
 producer,producer_id=stable(Path(__file__).resolve());put(OUTPUT/"executed.py",producer)
 gh=shutil.which("gh");need(gh is not None,"existing authenticated GitHub CLI")
 result=dict(schema="heptatorch.noalias-cold-A.existing-gzip-git-transport.v1",status="FAIL_EXISTING_FILE_TRANSPORT",
  source=str(SOURCE),source_physical=source_id,source_sha256=PIN[1],source_bytes=PIN[0],
  original_report_bytes=RAW_PIN[0],original_report_sha256=RAW_PIN[1],original_umask=old_umask,explicit_umask=0o022,
  full_gzip_crc_and_eof=True,reference_or_native_process_started=False,original_job_restarted=False,
  git_remote_refs_written=False,credential_values_read_or_printed=False,processes=[],
  original_archive_job="1a28a529ab9-774e-6075",original_binding_job_suffix="5fb3",
  complete_raw_gzip_verification=gzip_check,source_archive_metadata=metadata_before,parts=[],metadata_blobs=[],
  compiler_executed=False,HIA_executed=False,Torch_executed=False,binding_reader_executed=False)
 def call(name,args,data=None):
  directory=OUTPUT/name;directory.mkdir()
  argv=[gh,*args];dump(directory/"request.json",dict(argv=argv,timeout_seconds=120,stdin_bytes=0 if data is None else len(data)))
  if data is not None:put(directory/"stdin",data)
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
  payloads=[("gzip-part-%03d"%i,raw[at:at+PART_BYTES],dict(offset=at))
            for i,at in enumerate(range(0,len(raw),PART_BYTES))]
  payloads += [("metadata-%03d"%i,data,dict(original_relative_path=name))
               for i,(name,data) in enumerate(sorted(metadata_payload.items()))]
  rate=call("natural-remaining",["api","rate_limit"])
  core=rate["resources"]["core"];result["natural_rate_before"]=core
  need(type(core["remaining"])is int and core["remaining"]>=2*len(payloads)+4,
       "existing credential natural quota must cover bounded object transaction")
  for name,data,extra in payloads:
   expected=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
   body=json.dumps(dict(encoding="base64",content=base64.b64encode(data).decode()),separators=(",",":")).encode()
   created=call(name+"-create",["api","--method","POST","repos/TrillionniumFoundation/HeptaTorch/git/blobs","--input","-"],body)
   need(created["sha"]==expected,"exact Git identity of bounded original bytes")
   checked=call(name+"-whole-postread",["api","repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+expected])
   need(checked["sha"]==expected and checked["size"]==len(data)and checked["encoding"]=="base64"
    and base64.b64decode("".join(checked["content"].split()),validate=True)==data,"every remote original byte")
   record=dict(name=name,bytes=len(data),sha256=sha(data),git_blob_sha1=expected,whole_remote_byte_postread=True,**extra)
   result["parts" if name.startswith("gzip-part-")else "metadata_blobs"].append(record)
   dump(OUTPUT/(name+"-checkpoint.json"),record)
  need(input_members()==(metadata_before,metadata_payload),"all original archive metadata unchanged")
  need(stable(SOURCE)==(raw,source_id)and stable(Path(P))==(binary,binary_id)
   and stable(Path(__file__).resolve())==(producer,producer_id),"source report producer and Python unchanged")
  result.update(status="PASS_COMPLETE_EXISTING_GZIP_PARTS_AND_METADATA_PRESERVED",whole_remote_byte_postread=True)
 except BaseException:result["error"]=traceback.format_exc()
 dump(OUTPUT/"report.json",result)
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_COMPLETE_EXISTING_GZIP_PARTS_AND_METADATA_PRESERVED"else 1
if __name__=="__main__":raise SystemExit(main())
