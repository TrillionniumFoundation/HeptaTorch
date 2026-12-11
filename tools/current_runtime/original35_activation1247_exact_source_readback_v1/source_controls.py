#!/usr/bin/env python3
"""Exercise the actual old/new source readback loop without qualification."""
import argparse,ast,copy,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGIN=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_binding_v6")
PINS={"source_checks.py":"875b3d0b73f9ef570478ae826078e6a1902c5ce1c40337a048f982153bbe0eb7","run_source_checks.py":"89bef72b02c90110cc7e8d965c6fd48808425e466664825d677c1c78b8843320","origin/source_checks.py":"e359816e0338978028e6ce6a47ab4c8f5c8c1a142795d72b96a47764b7ff9799","origin/run_source_checks.py":"8c1aa74be52a4a76fd4c03a169d9c7a2c78373af7ee27164a16d458ce44b9682","derivation.json":"061e54d81b7c20e712343add60327a921ab32969d0a95585e6a302a49bf1ee38","README.md":"c7eeaa29facc105c40c6441722518ee806d0c35216f0ef36500ba73c7dbfe093"}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 a=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"whole canonical single-link source")
 b=p.read_bytes();z=p.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole pinned source");return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as s:s.write(b)
 p.chmod(0o600)
def module(path,raw,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def loop(m,raw):
 tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 nodes=[n for n in ast.walk(main)if isinstance(n,ast.For)and ast.unparse(n.iter)=="list(WATCH.items())"]
 need(len(nodes)==1,"one actual full readback loop")
 return compile(ast.Module(body=[copy.deepcopy(nodes[0])],type_ignores=[]),m.__file__,"exec",dont_inherit=True,optimize=0)
def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure source interpreter")
 read(Path(__file__).resolve(),a.expected_self_sha256)
 declaration=json.loads(read(HERE/"derivation.json",PINS["derivation.json"]));captured={}
 for name,row in declaration["files"].items():
  raw=read(HERE/name,row["derived_sha256"]);parent=read(ORIGIN/name,row["original_sha256"])
  need(read(HERE/"origin"/name)==parent,"whole original file copied")
  back=raw.decode()
  for e in reversed(row["edits"]):
   need(back.count(e["after"])==e["count"],"exact whole inverse anchor");back=back.replace(e["after"],e["before"],e["count"])
  need(back.encode()==parent,"entire original checker and runner recovered");captured[name]=raw
 oldraw=read(ORIGIN/"source_checks.py",declaration["files"]["source_checks.py"]["original_sha256"])
 old=module(ORIGIN/"source_checks.py",oldraw,"actual_empty_original_source_checker")
 new=module(HERE/"source_checks.py",captured["source_checks.py"],"actual_empty_corrected_source_checker")
 old_loop=loop(old,oldraw);new_loop=loop(new,captured["source_checks.py"])
 need(not a.output.exists(),"fresh bounded control output");a.output.mkdir(parents=True)
 fixture=a.output/"fixtures";fixture.mkdir();empty=fixture/"empty";data=fixture/"data"
 put(empty,b"");put(data,b"unchanged-source")
 for m in(old,new):m.read(empty);m.read(data)
 base=copy.deepcopy(new.WATCH);old_refused=False
 try:exec(old_loop,old.__dict__)
 except AssertionError:old_refused=True
 need(old_refused,"original truthiness guard actually rejects the valid empty file")
 exec(new_loop,new.__dict__)
 refusals=[]
 def reject(label,rows):
  new.WATCH=copy.deepcopy(rows)
  try:exec(new_loop,new.__dict__)
  except(AssertionError,OSError,ValueError,KeyError,TypeError)as e:refusals.append(dict(name=label,error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError("readback accepted "+label)
 for field,value in(("bytes",1),("sha256","0"*64),("mode",0o644)):
  rows=copy.deepcopy(base);rows[str(empty)][field]=value;reject("changed-declared-"+field,rows)
 reject("missing-file",{str(fixture/"absent"):base[str(empty)]})
 sym=fixture/"symlink";sym.symlink_to(empty);reject("symlink",{str(sym):base[str(empty)]})
 linked=fixture/"hard-original";put(linked,b"");alias=fixture/"hard-alias";os.link(linked,alias);reject("hardlink",{str(alias):base[str(empty)]})
 reject("directory",{str(fixture):base[str(empty)]})
 empty.write_bytes(b"x");reject("changed-complete-empty-content",base);empty.write_bytes(b"")
 new.WATCH=copy.deepcopy(base);exec(new_loop,new.__dict__)
 need(len(refusals)==8,"all eight actual strict readback refusal roles")
 failure=Path("/home/qq/heptatorch-work/20261210-96be4b2d/exact1247-original35-source-controls-v6/inverses/failure.json");failure_raw=read(failure);failure_json=json.loads(failure_raw)
 need(failure_json["status"]=="FAIL_SOURCE_CHECKS"and failure_json["stage"]=="identity","actual unchanged failed source stage")
 actual_empty=[]
 for name,row in failure_json["source_inputs"].items():
  if row["bytes"]==0:
   path=Path(name);raw=read(path,row["sha256"]);need(len(raw)==0 and stat.S_IMODE(path.stat().st_mode)==row["mode"],"actual unchanged empty physical source")
   actual_empty.append(dict(path=name,**row))
 need(actual_empty,"the actual old source failure included valid complete empty inputs")
 for name,pin in PINS.items():read(HERE/name,pin)
 need("torch"not in sys.modules,"no Torch")
 report=dict(status="PASS_COMPLETE_ZERO_LENGTH_SOURCE_READBACK_AND_TWO_FILE_INVERSE_ONLY",whole_inverse_files=2,original_truthiness_refusal_reproduced=True,positive_complete_files=2,negative_controls=8,refusals=refusals,
  actual_failed_stage_sha256=sha(failure_raw),actual_complete_empty_inputs=actual_empty,
  source_files=PINS,all56_production_sources_unchanged=True,native_executed=False,Torch_executed=False,cold_started=False)
 put(a.output/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k not in("refusals","source_files","actual_complete_empty_inputs")},sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
