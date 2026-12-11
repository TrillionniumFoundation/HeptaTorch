#!/usr/bin/env python3
"""Restore unchanged archived originals plus explicitly catalogued direct preparation evidence."""
import argparse,hashlib,json,os,stat,subprocess,sys
from pathlib import Path,PurePosixPath
def need(ok,label):
 if not ok:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();z=path.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(key(s)==key(z) and len(raw)==s.st_size and (pin is None or sha(raw)==pin),"whole stable expected input")
 return raw
def put(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with path.open("xb") as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw and stat.S_IMODE(path.lstat().st_mode)==mode,"whole restored bytes/mode")
def canonical(s):
 p=PurePosixPath(s);need(type(s) is str and not p.is_absolute() and str(p)==s and "\\" not in s and "\x00" not in s and all(c not in ("",".","..") for c in p.parts),"canonical relative name");return p.parts
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"pure complete restoration")
 raw=read(a.bundle/"complete-originals-manifest.json",a.expected_complete_catalog_sha256);c=json.loads(raw)
 need(c["schema"]=="heptatorch.exact1247.expm-complete-catalog.v2" and c["archived_original_files"]==85 and c["direct_original_files"]==1 and c["complete_original_files"]==86 and c["physical_source_inputs_archive_included"] is False,"complete fixed declared scope")
 old=read(a.bundle/"originals-manifest.json",c["core_catalog_sha256"]);index=read(a.bundle/"parts-index.json",c["core_index_sha256"])
 restorer=a.bundle/"restore.py";read(restorer,"7f19cc414c9445e07e7682a54b10e6479929cee0f9f1614d3af7cc5a9f09aa72")
 original=json.loads(old)
 need(c["files"][:85]==original["files"] and len({r["path"] for r in c["files"]})==86,"all original catalog rows preserved")
 core_report=a.report.with_name(a.report.name+".core.json")
 argv=[sys.executable,"-I","-S","-B",str(restorer),"--catalog",str(a.bundle/"originals-manifest.json"),"--expected-catalog-sha256",c["core_catalog_sha256"],"--index",str(a.bundle/"parts-index.json"),"--expected-index-sha256",c["core_index_sha256"],"--output",str(a.output),"--report",str(core_report)]
 result=subprocess.run(argv,capture_output=True,timeout=300)
 put(a.report.with_name(a.report.name+".core.stdout"),result.stdout);put(a.report.with_name(a.report.name+".core.stderr"),result.stderr)
 need(result.returncode==0 and not result.stderr,"unchanged original full archive restorer")
 cr=json.loads(read(core_report));need(cr["files"]==85 and cr["all_original_modes_and_bytes_equal"],"complete original core restored")
 row=c["files"][85];need(row["path"]=="preparation-framework/report.json" and row["bundle_path"]=="preparation-report.json","one explicit previously mislocated preparation report")
 data=read(a.bundle/row["bundle_path"],row["sha256"]);need(len(data)==row["bytes"],"entire preparation report")
 put(a.output.joinpath(*canonical(row["path"])),data,row["mode"])
 for row in c["files"]:
  p=a.output.joinpath(*canonical(row["path"]));r=read(p,row["sha256"]);need(len(r)==row["bytes"] and stat.S_IMODE(p.lstat().st_mode)==row["mode"],"all86 complete bytes and modes")
 names=sorted(p.relative_to(a.output).as_posix() for p in a.output.rglob("*") if p.is_file())
 need(names==sorted([r["path"] for r in c["files"]]+["MANIFEST.json"]),"complete output census")
 report=dict(status="RESTORED_ALL86_ORIGINALS_FROM_UNCHANGED85_ARCHIVE_AND_ONE_DIRECT_REPORT",archived_original_files=85,direct_original_files=1,complete_original_files=86,complete_original_bytes=sum(r["bytes"] for r in c["files"]),complete_catalog_sha256=sha(raw),archive_sha256=cr["archive_sha256"],all_complete_bytes_and_modes_equal=True,physical_source_inputs_listed=1704,physical_source_inputs_archive_included=False,native_executed=False,Torch_executed=False,core_restore_exit_code=result.returncode)
 put(a.report,enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for n in ("bundle","output","report"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--expected-complete-catalog-sha256",required=True);main(p.parse_args())
