"""Losslessly preserve the complete actual A binding report without replaying it."""
import argparse,gzip,hashlib,json,os,stat,sys,traceback,zlib
from pathlib import Path
SOURCE=Path('/tmp/heptatorch-final3485-noalias-python31216-cold-A-independent-bind-c10d-v2.json')
SIZE=288169229
SHA='f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda'
VERSION='2050:37036005:288169229:1797615874188193645:1797615874366187849'
PYTHON='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
 if not ok:raise ValueError('complete original A binding preservation: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(s):return {k:getattr(s,k) for k in FIELDS}
def version(s):return ':'.join(str(getattr(s,k)) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'))
def record(path):
 path=Path(path);before=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
      and before.st_nlink==1,'ordinary complete physical file')
 h=hashlib.sha256();count=0
 with path.open('rb') as f:
  need(identity(os.fstat(f.fileno()))==identity(before),'same open source')
  while chunk:=f.read(1<<20):h.update(chunk);count+=len(chunk)
  need(identity(os.fstat(f.fileno()))==identity(before),'same full open source')
 need(identity(path.lstat())==identity(before) and count==before.st_size,'complete stable source')
 return dict(path=str(path),bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(before.st_mode),physical_identity=identity(before),version=version(before))
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,'whole saved metadata')
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 ap.add_argument('--output',type=Path,required=True);ap.add_argument('--expected-script-sha256',required=True)
 a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
      and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),'fixed asserted isolated interpreter')
 own=Path(__file__).resolve(strict=True);python=Path(sys.executable).resolve(strict=True)
 own_record=record(own);python_record=record(python)
 need(own_record['sha256']==a.expected_script_sha256 and python_record['sha256']==PYTHON
      and python_record['bytes']==13363368,'complete fixed program and interpreter')
 out=a.output;need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists(),'new archive root')
 os.umask(0o022);out.mkdir(mode=0o755);failed=False
 result=dict(schema='heptatorch.noalias3485.complete-cold-A-binding-preservation.v1',status='RUNNING',
  original_job_id='1a28a3c0b40-774e-5fb3',original_report_sha256=SHA,original_report_bytes=SIZE,
  binding_reader_reexecuted=False,native_execution_performed=False,Torch_executed=False,
  numerical_qualification_transferred=False,whole_pytorch_rewrite_complete=False)
 try:
  before=record(SOURCE)
  need(before['bytes']==SIZE and before['sha256']==SHA and before['version']==VERSION
       and before['mode']==0o644,'the entire original published A binding report and physical version')
  target=out/'complete-original-binding.json.gz';digest=hashlib.sha256();count=0
  with SOURCE.open('rb') as src,target.open('xb') as dst:
   need(identity(os.fstat(src.fileno()))==before['physical_identity'],'original descriptor before compression')
   with gzip.GzipFile(filename='',mode='wb',fileobj=dst,compresslevel=9,mtime=0) as compressed:
    while chunk:=src.read(1<<20):compressed.write(chunk);digest.update(chunk);count+=len(chunk)
   dst.flush();os.fsync(dst.fileno())
   need(identity(os.fstat(src.fileno()))==before['physical_identity'],'original descriptor after compression')
  need(count==SIZE and digest.hexdigest()==SHA,'every complete original byte compressed')
  packed=record(target);decoded=hashlib.sha256();count=0;reader=zlib.decompressobj(31)
  with target.open('rb') as src,SOURCE.open('rb') as original:
   need(identity(os.fstat(original.fileno()))==before['physical_identity'],'same original comparison descriptor')
   while chunk:=src.read(1<<20):
    pending=chunk
    while pending:
     data=reader.decompress(pending,1<<20);pending=reader.unconsumed_tail
     need(original.read(len(data))==data,'every decompressed byte equals the original')
     decoded.update(data);count+=len(data)
     need(not reader.unused_data,'no bytes after the complete original gzip member')
   data=reader.flush();need(original.read(len(data))==data,'complete decoder tail equals original')
   decoded.update(data);count+=len(data)
   need(original.read(1)==b'' and reader.eof and not reader.unused_data and not reader.unconsumed_tail,
        'complete original and compressed EOF plus validated gzip CRC')
   need(identity(os.fstat(original.fileno()))==before['physical_identity'],'same complete original comparison descriptor')
  need(count==SIZE and decoded.hexdigest()==SHA and record(target)==packed and record(SOURCE)==before,
       'complete independent decode and both whole stable originals')
  need(record(own)==own_record and record(python)==python_record,'complete program and interpreter unchanged')
  result.update(status='PASS_COMPLETE_ORIGINAL_COLD_A_BINDING_ARCHIVE_ONLY',original=before,archive=packed,
   complete_decoded_bytes=count,complete_decoded_sha256=decoded.hexdigest(),
   every_decompressed_byte_compared_with_original=True,complete_gzip_crc_and_eof_verified=True,
   original_physical_identity_modes_and_complete_bytes_unchanged=True,
   actual_program=own_record,actual_python=python_record)
 except BaseException:
  failed=True;result.update(status='FAIL_COMPLETE_ORIGINAL_COLD_A_BINDING_ARCHIVE',complete_traceback=traceback.format_exc())
 save(out/'report.json',result)
 print(json.dumps(dict(status=result['status'],report=record(out/'report.json'),archive=result.get('archive')),sort_keys=True),flush=True)
 return int(failed)
if __name__=='__main__':raise SystemExit(main())
