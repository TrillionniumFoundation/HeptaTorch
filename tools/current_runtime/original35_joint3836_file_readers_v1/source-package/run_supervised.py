#!/usr/bin/env python3
"""Execute only complete original file readers under the original process supervisor."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--package",type=Path,required=True)
 ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--expected-publication-manifest-sha256",required=True)
 ap.add_argument("--expected-source-lock-sha256",required=True)
 a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 raw=(HERE/"publication-manifest.json").read_bytes();assert pin(raw)["sha256"]==a.expected_publication_manifest_sha256
 manifest=json.loads(raw);expected={r["path"]for r in manifest["files"]}
 assert len(expected)==len(manifest["files"]) and {p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==expected|{"publication-manifest.json"}
 for row in manifest["files"]:
  p=HERE/row["path"];assert not p.is_symlink()and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==0o644
  assert pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}
 package=a.package.resolve();assert package==HERE/"package"
 assert pin((package/"source-lock.json").read_bytes())["sha256"]==a.expected_source_lock_sha256
 p=HERE/"basis-process.py";assert pin(p.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 spec=importlib.util.spec_from_file_location("joint3836_original_reader_process",p);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(package/"read_originals.py"),"--expected-source-lock-sha256",a.expected_source_lock_sha256,"--output",str(out/"readers")]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=1200,source_publication=pin(raw)))
 t=P.execute(argv,control,1200,cwd=out);save(control/"terminal.json",t)
 assert t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
 assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 result=json.loads((out/"readers/report.json").read_bytes());assert result["status"]=="PASS_ORIGINAL_BUILD_READERS_CURRENT3836_FILES_ONLY"
 save(out/"report.json",dict(status=result["status"],terminal=t,complete_reader_report=pin((out/"readers/report.json").read_bytes()),source_publication=pin(raw),original35_qualified=False,Torch_executed=False,native_executed=False))
 print(json.dumps(dict(status=result["status"],seconds=t["elapsed_seconds"],complete_report=pin((out/"readers/report.json").read_bytes())),sort_keys=True))
if __name__=="__main__":main()
