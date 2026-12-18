#!/usr/bin/env python3
"""Read one immutable public Git blob and compare every byte with the fixed original."""
import argparse,hashlib,json,os,stat,sys,traceback,urllib.request
from pathlib import Path
SOURCE=Path("/tmp/heptatorch-reference31216-success-archive-c10d-v1/complete-selected-evidence.tar.xz")
OUTPUT=Path("/tmp/heptatorch-reference-success-archive-git-postread-c10d-v1")
COMMIT="c8907bba58ebfe8e5d3e3a90ed70fd669908fa4a"
RELPATH="reports/f64_factory3485_noalias_acceptance_deployment_v1/reference-installation-success-archive-v1/complete-selected-evidence.tar.xz"
URL="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/"+RELPATH
SIZE=7120164
SHA="166f50c57e917525371feac86ca46efbf34bb28af36ef2cfc7cf0358b59f4f27"
GIT="64a6b65ea76a45f985347d5244791eff2bb6d0f1"
VERSION="2050:44195310:7120164:1797613494759728699:1797613494759728699"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("complete fixed Git archive read: "+message)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def identity(s):return {k:getattr(s,k)for k in FIELDS}
def stable(p):
 p=p.absolute();need(p.resolve(strict=True)==p,"canonical regular source")
 before=identity(p.lstat());need(stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"one singly linked ordinary source")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  need(identity(os.fstat(fd))==before,"same opened physical source")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  need(identity(os.fstat(fd))==identity(p.lstat())==before and len(b)==before["st_size"],"entire stable source read")
 finally:os.close(fd)
 return b,before
def record(p,b,i):return dict(path=str(p),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),physical_identity=i)
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);parser.add_argument("--expected-program-sha256",required=True);args=parser.parse_args()
 need(not OUTPUT.exists()and OUTPUT.parent.resolve(strict=True)==OUTPUT.parent,"fresh independent read-report directory")
 OUTPUT.mkdir(mode=0o700)
 result=dict(schema="heptatorch.reference-selected-evidence.complete-Git-postread.v1",status="FAIL_COMPLETE_GIT_ARCHIVE_POSTREAD",
  commit=COMMIT,repository_path=RELPATH,url=URL,expected_bytes=SIZE,expected_sha256=SHA,expected_git_blob_sha1=GIT,
  original_archive_modified=False,reference_installation_rerun=False,compiler_executed=False,native_HIA_executed=False,
  Torch_executed=False,source33_executed=False,F64_executed=False,original35_executed=False,candidate_reference_custody_prepared=False)
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"active -I -S -B")
  need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16),"exact frozen reference Python")
  own=Path(__file__).absolute();program,program_id=stable(own);need(sha(program)==args.expected_program_sha256,"entire explicitly bound executed program")
  (OUTPUT/"executed.py").write_bytes(program);result["actual_program"]=record(own,program,program_id)
  original,physical=stable(SOURCE)
  version=":".join(str(physical[k])for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
  need(version==VERSION and (len(original),sha(original),git(original))==(SIZE,SHA,GIT),"fixed complete original XZ identity")
  result["original_archive"]=record(SOURCE,original,physical)
  request=urllib.request.Request(URL,headers={"User-Agent":"HeptaTorch-fixed-archive-read/1"})
  with urllib.request.urlopen(request,timeout=60)as response:
   need(response.status==200 and response.geturl()==URL,"exact successful immutable raw Git URL")
   result["HTTP"]=dict(status=response.status,url=response.geturl(),headers={k:response.headers.get(k)for k in("Content-Type","Content-Length","ETag")})
   downloaded=response.read(SIZE+1);need(response.read(1)==b"","complete HTTP response EOF")
  need(downloaded==original and (len(downloaded),sha(downloaded),git(downloaded))==(SIZE,SHA,GIT),"every remote byte equals entire original archive")
  result["remote"]=dict(bytes=len(downloaded),sha256=sha(downloaded),git_blob_sha1=git(downloaded),EOF=True)
  need(stable(SOURCE)==(original,physical)and stable(own)==(program,program_id),"original archive and complete program unchanged")
  result.update(status="PASS_COMPLETE_IMMUTABLE_GIT_ARCHIVE_WHOLE_BYTE_POSTREAD_ONLY",every_remote_byte_equal=True,
   original_archive_physical_identity_unchanged=True,complete_program_physical_identity_unchanged=True)
 except BaseException:result["error"]=traceback.format_exc()
 raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode();(OUTPUT/"report.json").write_bytes(raw)
 print(json.dumps(dict(status=result["status"],report=str(OUTPUT/"report.json"),report_bytes=len(raw),report_sha256=sha(raw)),sort_keys=True),flush=True)
 return 0 if result["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
