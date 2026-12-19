"""Execute only the frozen complete admission source gate."""
from pathlib import Path
import argparse,importlib.util,json,sys
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source-package",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith(("subprocess","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"):audit["process_attempts"]+=1;raise RuntimeError("source-only process attempt")
  if event=="import"and args and str(args[0]).split(".")[0]=="torch":audit["Torch_import_attempts"]+=1;raise RuntimeError("source-only Torch attempt")
 sys.addaudithook(hook);s=importlib.util.spec_from_file_location("complete3838_source_checker",a.source_package/"source_check.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m);report=m.validate();report["audit"]=audit;assert audit==dict(process_attempts=0,Torch_import_attempts=0)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 a.output.chmod(0o644);print(json.dumps({k:report[k]for k in("status","source_files","whole_admission_edits","whole_source_evidence_edits","audit")},sort_keys=True),flush=True)
if __name__=="__main__":main()
