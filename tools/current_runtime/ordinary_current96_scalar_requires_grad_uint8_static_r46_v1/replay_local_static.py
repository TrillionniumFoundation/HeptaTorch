#!/usr/bin/env python3
"""Apply the original sixth increment to an exact SOURCE11 assembly and replay records."""
import argparse,hashlib,json,pathlib,stat,sys,types
ROOT=pathlib.Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
def tree(root):
 out={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no symlink in complete assembly")
  if p.is_file():
   s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular assembly file")
   out[p.relative_to(root).as_posix()]=p.read_bytes()
 return out
def put(root,name,raw):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 need(p.read_bytes()==raw and p.stat().st_nlink==1,"whole output readback")
 return pin(raw)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--base-assembly",required=True,type=pathlib.Path);ap.add_argument("--complex-package",type=pathlib.Path)
 args=ap.parse_args();out=args.output.resolve();base=args.base_assembly.resolve()
 need(sys.version_info>=(3,12)and not sys.flags.optimize,"CPython3.12+ assertions enabled")
 need(base.is_dir()and not out.exists()and out!=ROOT and ROOT not in out.parents and base not in out.parents,"fresh independent output")
 def audit(ev,a):
  if ev=="import"and(a[0]=="torch"or str(a[0]).startswith("torch.")):raise RuntimeError("static replay never imports Torch")
  if ev=="subprocess.Popen"or ev in("os.system","os.fork","os.forkpty")or ev.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("static replay starts no process or network")
 sys.addaudithook(audit)
 D=load("sixth_portable_data",ROOT/"PORTABLE_DATA.py").Data(ROOT,args.complex_package);D.verify_files();D.all_artifacts();boundary=D.obj("PACKAGE_BOUNDARY.json")
 source=tree(base/"source82");clients=tree(base/"client14");canonical={n:D.raw("canonical/before/"+n)for n in D.obj("parent/INDEX.json")["canonical14"]}
 A=load("sixth_apply",ROOT/"APPLY_SCALAR_REQUIRES_UINT8.py")
 final,matching,canon,application,canonical_inverse=A.apply_to_source(source,clients,canonical,D)
 need(enc(application)==D.raw("preflight/APPLICATION.json")and enc(canonical_inverse)==D.raw("canonical/COMPLETE14_FORWARD_INVERSE.json"),"whole original static result and canonical inverse")
 out.mkdir(parents=True)
 R=load("sixth_record_replay",ROOT/"REPLAY_RECORDED_EXECUTIONS.py")
 records=R.replay(D,final,matching,application,out/"offline-original-readers")
 S=load("sixth_source_facts",ROOT/"REPLAY_SOURCE_FACTS.py");source12=S.replay(D,application)
 for dirname,values in(("source82",final),("client14",matching),("canonical14",canon)):
  for name,raw in sorted(values.items()):put(out/dirname,name,raw)
 put(out,"APPLICATION.json",enc(application));put(out,"CANONICAL_COMPLETE14_FORWARD_INVERSE.json",enc(canonical_inverse));put(out,"RECORDED_EXECUTIONS.json",enc(records));put(out,"RECORDED_SOURCE.json",enc(source12))
 E=load("sixth_entry",ROOT/"integration/ENTRY_PREPARATION.py");entry,inverse=E.derive(ROOT,application,D)
 for row in inverse["files"]:R.whole_inverse(row)
 for name,raw in entry.items():put(out/"current96-entry-candidate",name,raw)
 put(out,"CURRENT96_ENTRY_WHOLE_FORWARD_INVERSE.json",enc(inverse))
 need("torch"not in sys.modules,"no oracle imported")
 result=dict(status="PASS_CURRENT96_SCALAR_REQUIRES_UINT8_PORTABLE",source_files=82,client_files=14,canonical_files=14,unit_count=64,functions=application["functions"],blocks=application["blocks"],instructions=application["instructions"],external_calls=application["external_calls"],all14_limits=application["original14_limits"],application=pin(enc(application)),canonical_inverse=pin(enc(canonical_inverse)),recorded_execution_replay=pin(enc(records)),recorded_source=source12,entry_inverse=pin(enc(inverse)),actual_recorded_cold=records["cold"],actual_canonical_native=boundary["actual_canonical_native"],this_CLI_compiler_native_Torch_SOURCE_or_cold_executed=False,entry_actual_assembly_run=False,source11_frozen_unchanged=True,full_PyTorch_qualification=False)
 put(out,"REPORT.json",enc(result))
 print(json.dumps({k:result[k]for k in("status","source_files","client_files","unit_count","functions","external_calls","full_PyTorch_qualification")},sort_keys=True),flush=True)
if __name__=="__main__":main()
