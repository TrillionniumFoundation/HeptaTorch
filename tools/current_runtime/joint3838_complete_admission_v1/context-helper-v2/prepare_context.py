"""Record explicit actual current roots and complete report identities; no admission."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
def stable_identity(s):
 return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--admission-package",type=Path,required=True)
 names=("source_root","source_package","basis","build_root","previous_source_root","previous_build_root","previous_source_package","previous_admission_package","previous_admission_report","source_request","source_control","projection_package","preflight","projection_preparer","projection_preparer_basis","original_projection_package","original_parent_projection","original_status_source","canonical")
 for n in names:p.add_argument("--"+n.replace("_","-"),type=Path,required=True)
 a=p.parse_args();roots={n:getattr(a,n).absolute()for n in names};need=lambda v,m:None if v else(_ for _ in()).throw(ValueError(m))
 paths=dict(source_proof=roots["source_root"]/"source-report.json",source_request=roots["source_request"],source_terminal=roots["source_control"]/"runner.json",projection_adaptation=roots["projection_package"].parent/"adaptation.json",projection_supervisor_request=roots["projection_package"].parent/"original-supervisor-request.json",preflight=roots["preflight"],supervised_preflight=roots["preflight"].parent.parent/"report.json",previous_admission=roots["previous_admission_report"],paired=roots["build_root"]/"paired.json",native_request=roots["build_root"].parent/"control/request-intent.json",native_terminal=roots["build_root"].parent/"control/terminal.json")
 reports={}
 for name,path in paths.items():
  s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"ordinary0644 complete report "+str(path));raw=path.read_bytes();middle=path.lstat();again=path.read_bytes();need(stable_identity(s)==stable_identity(middle)==stable_identity(path.lstat())and raw==again and len(raw)==s.st_size,"stable actual report "+str(path));json.loads(raw);reports[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 spec=importlib.util.spec_from_file_location("frozen3838_explicit_context_schema",a.admission_package/"source_evidence.py");E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
 binding=dict(schema="heptatorch.joint3838.explicit-current-physical-inputs.v1",roots={n:str(v)for n,v in roots.items()},reports=reports);E.context(binding,roots["source_root"],roots["build_root"],roots["basis"],roots["source_package"])
 out=roots["build_root"].parent/"portable-admission-inputs.json";raw=(json.dumps(binding,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with out.open("xb")as f:f.write(raw)
 out.chmod(0o644);need(out.read_bytes()==raw,"complete explicit context readback")
 print(json.dumps(dict(status="PREPARED_EXPLICIT_ACTUAL_PATHS_AND_RAW_REPORT_PINS_ONLY",path=str(out),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),new_admission_executed=False,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=="__main__":main()
