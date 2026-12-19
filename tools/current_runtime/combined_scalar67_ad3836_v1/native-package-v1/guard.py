#!/usr/bin/env python3
"""One isolated paired build supervised by the unchanged original process runner."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":12564779,"sha256":"1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
 path.chmod(0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022)
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source-root","base","preflight","output","compiler","linker"):parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args()
 source_root=Path(a.source_root).resolve(strict=True);BASE=Path(a.base).resolve(strict=True)
 source=source_root/"aggregate.hepta";builder=HERE/"build.py";process=HERE/"basis-process.py"
 assert pin(source.read_bytes())==SOURCE
 assert pin(builder.read_bytes())==dict(bytes=5228,sha256="c72930653fa8c3d1b89d2ffd6a4f9351991e202c3a58f9b0581b5bd3dcc00964")
 assert pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 compiler=a.compiler.resolve(strict=True);linker=a.linker.resolve(strict=True)
 assert pin(compiler.read_bytes())==dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 assert pin(linker.read_bytes())==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 preflight=a.preflight.resolve(strict=True);p=json.loads(preflight.read_bytes())
 source_report=source_root/"source-admission.json";source_record=json.loads(source_report.read_bytes())
 assert source_record["status"]=="PASS_BOTH_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_GRAMMAR_ONLY" and source_record["source"]==SOURCE and source_record["functions"]==3836
 assert source_record["whole_projections"]["both_full_source_inverses"] and source_record["whole_projections"]["both_forward_compositions_whole_equal"] and source_record["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 assert p["status"]=="PASS_UNCHANGED_PROJECT_AND_PARTITION" and p["source"]==SOURCE and p["units"]==31 and all(x["returncode"]==0 for x in p["phases"])
 ledger={str(p):pin(p.read_bytes()) for p in (source,builder,process,compiler,linker,preflight,source_report)}
 basis_lock=HERE/"basis-lock.json";basis=json.loads(basis_lock.read_bytes());assert len(basis["files"])==88 and basis["package_files"]==86 and basis["toolchain_files"]==2
 assert {p.relative_to(BASE).as_posix() for p in (BASE/"package").rglob("*") if p.is_file()}=={r["path"] for r in basis["files"] if r["path"].startswith("package/")}
 for row in basis["files"]:
  path=BASE/row["path"];s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
  assert pin(path.read_bytes())=={k:row[k] for k in ("bytes","sha256")};ledger[str(path)]=pin(path.read_bytes())
 ledger[str(basis_lock)]=pin(basis_lock.read_bytes())
 out=a.output.absolute();out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(builder),"--source",str(source),"--base",str(BASE),"--output",str(out/"build"),"--compiler",str(compiler),"--linker",str(linker)]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=3600))
 spec=importlib.util.spec_from_file_location("scalar67_original_complete_process",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,3600,cwd=out,mirror_stderr=False)
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD)
 raw=(out/"build/paired.json").read_bytes();pair=json.loads(raw)
 assert pair["source"]==SOURCE and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY" and pair["products_count"]==len(pair["products"])==66
 for path,wanted in ledger.items():assert pin(Path(path).read_bytes())==wanted
 report=dict(schema="heptatorch.joint3836.original-supervised-paired-build.v1",status="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY",source=SOURCE,native=pair["native"],paired_report=pin(raw),process=receipt,outer_timeout_seconds=3600,child_phase_timeout_seconds=1200,inputs=ledger,all_inputs_unchanged=True,old_unknown_jobs_replayed=False,new_numeric_qualification=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
 save(out/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","native","paired_report")}),flush=True)
if __name__=="__main__":main()
