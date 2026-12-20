"""Read-only standalone admission; this process alone owns the no-process audit hook."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("source-root","build-root","basis","source-package","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):
   audit["process_attempts"]+=1;raise RuntimeError("read-only admission cannot launch processes")
  if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):
   audit["Torch_import_attempts"]+=1;raise RuntimeError("read-only admission cannot import Torch")
 sys.addaudithook(hook)
 spec=importlib.util.spec_from_file_location("joint3837_readonly",HERE/"admission.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 check_spec=importlib.util.spec_from_file_location("joint3837_package_source_check",HERE/"source_check.py");check=importlib.util.module_from_spec(check_spec);check_spec.loader.exec_module(check);check.validate()
 report=m.admit(a.source_root,a.build_root,a.basis,lambda p:p.read_bytes(),source_package=a.source_package)
 report["audit"]=audit;assert audit==dict(process_attempts=0,Torch_import_attempts=0)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 a.output.chmod(0o644)
 print(json.dumps({k:report[k]for k in("status","source","native","units","products_per_side","processes","external_call_sites","audit")},sort_keys=True))
if __name__=="__main__":main()
