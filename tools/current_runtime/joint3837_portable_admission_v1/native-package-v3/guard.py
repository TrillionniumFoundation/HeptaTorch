#!/usr/bin/env python3
"""One isolated paired build supervised by the unchanged original process runner."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":12572609,"sha256":"e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
PROJECTION_LOCK=dict(bytes=2889,sha256="ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
def projection_inputs(root,canonical):
 lock_raw=(root/"source-lock.json").read_bytes();assert pin(lock_raw)==PROJECTION_LOCK
 lock=json.loads(lock_raw);rows=lock["files"];assert len(rows)==13
 expected={r["path"]for r in rows}|{"source-lock.json"}
 assert len(expected)==14 and not any(p.is_symlink()for p in root.rglob("*"))
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==expected
 records=[(root/r["path"],{k:r[k]for k in("bytes","sha256")})for r in rows]+[(root/"source-lock.json",PROJECTION_LOCK),(canonical,CANONICAL)]
 ledger={}
 for path,want in records:
  before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
  raw=path.read_bytes();after=path.lstat()
  assert all(getattr(before,k)==getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
  assert len(raw)==before.st_size and pin(raw)==want
  ledger[str(path)]=want
 return ledger
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
 path.chmod(0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022)
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source-root","source-package","base","preflight","output","compiler","linker","projection-package","canonical-source","source-control","preparer-package","preparer-control"):parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args()
 spec=importlib.util.spec_from_file_location("joint3837_portable_native_source_check",HERE/"source_check.py");C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);package=C.validate_package()
 source_root=Path(a.source_root).resolve(strict=True);BASE=Path(a.base).resolve(strict=True)
 source=source_root/"grafted/aggregate.hepta";builder=HERE/"build.py";process=HERE/"basis-process.py"
 assert pin(source.read_bytes())==SOURCE
 assert pin(builder.read_bytes())==dict(bytes=6835,sha256="cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a")
 assert pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 compiler=a.compiler.resolve(strict=True);linker=a.linker.resolve(strict=True)
 assert pin(compiler.read_bytes())==dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 assert pin(linker.read_bytes())==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 projection_root=a.projection_package.resolve(strict=True);canonical=a.canonical_source.resolve(strict=True)
 projection_ledger=projection_inputs(projection_root,canonical)
 preflight=a.preflight.resolve(strict=True);p=json.loads(preflight.read_bytes())
 source_report=source_root/"source-admission.json";source_record=json.loads(source_report.read_bytes())
 binding_reader=HERE/"portable_binding.py";assert pin(binding_reader.read_bytes())=={'bytes': 13040, 'sha256': 'd31b9538cb2afcdc075c17508ec0d82c36ee7aea5b6e690a46bd0acbcd258e32'}
 spec=importlib.util.spec_from_file_location("joint3837_portable_bound_inputs",binding_reader);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 binding=B.capture(source_root=source_root,source_package=a.source_package,projection_package=projection_root,preflight=preflight,basis=BASE,canonical=canonical,source_control=a.source_control,preparer_package=a.preparer_package,preparer_control=a.preparer_control)
 assert pin(source_report.read_bytes())=={k:binding["reports"]["source_proof"][k]for k in("bytes","sha256")}
 source_reader=HERE/"source_evidence.py"
 assert pin(source_reader.read_bytes())=={'bytes': 19034, 'sha256': 'b6f076bc2ab69fdd0968442eea6bb0936f8f90a6a0e1b23994660e7e5f002d19'}
 spec=importlib.util.spec_from_file_location("joint3837_complete_source_capacity_evidence",source_reader);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
 evidence=E.admit(source_root,a.source_package,projection_root,preflight,BASE,canonical,binding=binding)
 assert evidence["source"]==SOURCE and evidence["projected"]==dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899") and evidence["units"]==31 and evidence["external_call_sites"]==31560
 ledger={str(p):pin(p.read_bytes()) for p in (source,builder,process,compiler,linker,preflight,source_report)}
 basis_lock=HERE/"basis-lock.json";basis=json.loads(basis_lock.read_bytes());assert len(basis["files"])==88 and basis["package_files"]==86 and basis["toolchain_files"]==2
 assert {p.relative_to(BASE).as_posix() for p in (BASE/"package").rglob("*") if p.is_file()}=={r["path"] for r in basis["files"] if r["path"].startswith("package/")}
 for row in basis["files"]:
  path=BASE/row["path"];s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
  assert pin(path.read_bytes())=={k:row[k] for k in ("bytes","sha256")};ledger[str(path)]=pin(path.read_bytes())
 ledger[str(basis_lock)]=pin(basis_lock.read_bytes())
 ledger.update(projection_ledger)
 ledger[str(source_reader)]=pin(source_reader.read_bytes())
 ledger.update({str(HERE/name):wanted for name,wanted in package["files"].items()})
 ledger.update({path:{k:row[k]for k in("bytes","sha256")}for path,row in evidence["physical_inputs"].items()})
 out=a.output.absolute();out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 save(out/"source-capacity-admission.json",evidence)
 save(out/"portable-inputs.json",binding)
 argv=[sys.executable,"-I","-S","-B",str(builder),"--source",str(source),"--base",str(BASE),"--output",str(out/"build"),"--compiler",str(compiler),"--linker",str(linker),"--projection-package",str(projection_root),"--canonical-source",str(canonical)]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=3600))
 spec=importlib.util.spec_from_file_location("scalar67_original_complete_process",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,3600,cwd=out,mirror_stderr=False)
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD)
 raw=(out/"build/paired.json").read_bytes();pair=json.loads(raw)
 assert pair["source"]==SOURCE and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY" and pair["schema"]=="heptatorch.joint3837-retain800.paired-native.v1" and pair["projection_package"]==PROJECTION_LOCK and pair["canonical"]==CANONICAL and pair["products_count"]==len(pair["products"])==66
 for path,wanted in ledger.items():assert pin(Path(path).read_bytes())==wanted
 report=dict(schema="heptatorch.joint3837-retain800.original-supervised-paired-build.v1",status="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY",source=SOURCE,projection_package=PROJECTION_LOCK,canonical=CANONICAL,native=pair["native"],paired_report=pin(raw),source_capacity_admission=pin((out/"source-capacity-admission.json").read_bytes()),portable_binding=pin((out/"portable-inputs.json").read_bytes()),native_controller_source_lock=pin((HERE/"source-lock.json").read_bytes()),process=receipt,outer_timeout_seconds=3600,child_phase_timeout_seconds=1200,inputs=ledger,all_inputs_unchanged=True,old_unknown_jobs_replayed=False,new_numeric_qualification=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
 save(out/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","native","paired_report")}),flush=True)
if __name__=="__main__":main()
