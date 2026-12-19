"""Pure original16 complete-frame comparison with whole current joint admission before/after."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("source-root","build-root","basis","source-package","native","reference","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-lock-sha256",required=True);p.add_argument("--native-report-sha256",required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated pure execution")
 a.output.mkdir(parents=True,exist_ok=False);inputs={};identities={}
 def read(path):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,"complete ordinary input")
  raw=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns");identity=[getattr(s,k)for k in keys]
  need(identity==[getattr(z,k)for k in keys],"stable complete pure input")
  name=str(path.resolve())
  if name in inputs:need(inputs[name]==pin(raw)and identities[name]==identity,"same whole input throughout")
  inputs[name]=pin(raw);identities[name]=identity;return raw
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):audit["process_attempts"]+=1;raise RuntimeError("pure comparison cannot execute native processes")
  if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):audit["Torch_import_attempts"]+=1;raise RuntimeError("pure comparison cannot import Torch")
 sys.addaudithook(hook)
 S=module(HERE/"source_gate.py","joint3837_f64_pure_source_gate");gate=S.check(HERE,a.source_lock_sha256)
 for name,want in gate["source_inputs"].items():need(pin(read(HERE/name))==want,"entire immutable pure source closure")
 J=module(HERE/"admission/admission.py","joint3837_f64_pure_admission")
 before=J.admit(a.source_root,a.build_root,a.basis,read,source_package=a.source_package)
 native_raw=read(a.native/"report.json");need(pin(native_raw)["sha256"]==a.native_report_sha256,"fixed actual native report")
 native=json.loads(native_raw);need(native["complete_image_admission"]==before and native["source"]==before["source"]and native["native"]==before["native"],"entire observed native/source admission equals current complete actual tree")
 need(native["source_gate"]==gate["source_index"]and native["whole_original_observer_unchanged"],"same whole observer source index")
 need(pin(read(a.reference))==gate["reference"],"entire original fixed reference unchanged")
 save(a.output/"admission-before.json",before)
 C=module(HERE/"basis-consumer/original-pure/compare_component.py","whole_original_step16_comparator")
 old=sys.argv[:]
 try:
  sys.argv=[str(HERE/"basis-consumer/original-pure/compare_component.py"),"--native",str(a.native),"--reference",str(a.reference),"--output",str(a.output/"comparison")]
  rc=C.main()
 finally:sys.argv=old
 pure_raw=(a.output/"comparison/report.json").read_bytes();pure=json.loads(pure_raw)
 after=J.admit(a.source_root,a.build_root,a.basis,read,source_package=a.source_package);need(after==before,"entire current source and physical native admission unchanged after pure comparison")
 save(a.output/"admission-after.json",after)
 need(S.check(HERE,a.source_lock_sha256)==gate,"entire source closure unchanged")
 for name,want in list(inputs.items()):need(pin(read(Path(name)))==want,"all whole pure inputs unchanged")
 need(audit==pure["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"both actual no-execution audits")
 passed=bool(rc==0 and pure["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS"and pure["cases"]==16 and pure["cycles"]==128 and pure["snapshots"]==3168 and pure["fields"]==38016 and pure["frames"]==12744 and pure["difference_count"]==0 and pure["differences"]==[]and len(pure["negative_controls"])==5)
 report=dict(schema="heptatorch.f64-step16-joint3837.whole-strict.v1",status="PASS_EXACT_F64_STEP16_JOINT3837"if passed else "FAIL_EXACT_F64_STEP16_JOINT3837",reference=pin(read(a.reference)),native_report=pin(native_raw),pure_report=pin(pure_raw),admission_before=pin((a.output/"admission-before.json").read_bytes()),admission_after=pin((a.output/"admission-after.json").read_bytes()),source=before["source"],native=before["native"],difference_count=pure["difference_count"],cases=16,cycles=128,snapshots=3168,fields=38016,frames=12744,words=pure["words"],negative_controls=pure["negative_controls"],source_gate=gate["source_index"],audit=audit,inputs=inputs,all_inputs_unchanged=True,original25_pure_files_byte_unchanged=True,original22_native_files_byte_unchanged=True,reference_resampled=False,original14_qualified=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 save(a.output/"report.json",report)
 print(json.dumps({k:report[k]for k in("status","cases","cycles","snapshots","fields","frames","words","difference_count","audit")},sort_keys=True));return int(not passed)
if __name__=="__main__":raise SystemExit(main())
