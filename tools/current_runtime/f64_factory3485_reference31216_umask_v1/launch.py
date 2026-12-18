#!/usr/bin/env python3
"""Launch the unchanged complete reference preparer under its original fixed022 umask."""
import argparse,hashlib,json,os,stat,sys,types
from pathlib import Path
SOURCE_COMMIT="e25fbebeced6aebc99266d4c221ec23903e2e2cd"
PREPARE=dict(bytes=20574,sha256="2e3185f40a047a6ccc2434dcd6ad16efb6a6c7ec2711834d74dfd977d90b1811")
PYTHON=dict(bytes=13363368,sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
INPUT_LOCK="3a49a730dd988b4839a7ef5b6a85dd16b273c776e1d01ec131c91cd4c895926d"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
SAFE_ENVIRONMENT=("ATEN_CPU_CAPABILITY","OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS",
 "PYTHONDONTWRITEBYTECODE","PIP_NO_INPUT","PIP_DISABLE_PIP_VERSION_CHECK")
def need(ok,message):
 if not ok:raise ValueError("fixed022 reference launch: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path).absolute();before=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single-link physical regular input")
 raw=path.read_bytes();after=path.lstat()
 need(all(getattr(before,k)==getattr(after,k)for k in FIELDS)and len(raw)==before.st_size,"whole stable source read")
 return raw,dict(**pin(raw),physical={k:getattr(before,k)for k in FIELDS})
def write(path,raw,mode=0o644):
 need(not path.exists()and not path.is_symlink(),"create-only launch evidence")
 with path.open("xb")as h:h.write(raw)
 path.chmod(mode);actual,row=read(path);need(actual==raw and stat.S_IMODE(row["physical"]["st_mode"])==mode,"whole launch evidence bytes and mode")
 return row
def save(path,value):return write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def admit(source_package,runtime):
 source_package=source_package.absolute();runtime=runtime.absolute()
 need(source_package.resolve(strict=True)==source_package and runtime.resolve(strict=True)==runtime,"canonical selected roots")
 path=source_package/"prepare.py";raw,record=read(path);need(pin(raw)==PREPARE,"entire unchanged original complete preparer")
 m=types.ModuleType("unchanged_original_complete_reference31216");m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(m.INPUTS_SHA==INPUT_LOCK,"original complete fixed input lock")
 lock,inputs=m.inputs();paths=m.source_paths()
 need(len(inputs)==len(paths)==14 and set(inputs)=={str(p)for p in paths},"all14 original complete preparation sources")
 need(m.inputs()[1]==inputs,"entire original source bytes and physical identities unchanged")
 python=runtime/"bin/python3.12";python_raw,python_record=read(python)
 need(pin(python_raw)==PYTHON,"whole actual exact reference executable")
 return path,record,inputs,python,python_record
def run(source_package,runtime,output):
 source_package=source_package.absolute();runtime=runtime.absolute()
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use active -I -S -B assertions")
 need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16),"actual CPython3.12.16")
 path,source_record,inputs,python,python_record=admit(source_package,runtime)
 need(Path(sys.executable).resolve(strict=True)==python,"run the exact frozen runtime executable")
 output=output.absolute()
 need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),"new independent launch root")
 need(not output.is_relative_to(runtime)and not runtime.is_relative_to(output)
  and not output.is_relative_to(source_package)and not source_package.is_relative_to(output),"disjoint frozen runtime, fixed source and fresh preparation")
 output.mkdir(mode=0o700);own,own_record=read(Path(__file__).resolve(strict=True))
 write(output/"executed-launcher.py",own)
 previous=os.umask(0o022);observed=os.umask(0o022);need(observed==0o022,"actual new process creation mask022")
 probe=output/"creation-mode-probe"
 with probe.open("xb")as h:h.write(b"")
 probe_raw,probe_record=read(probe)
 need(probe_raw==b""and stat.S_IMODE(probe_record["physical"]["st_mode"])==0o644,"actual ordinary file creation agrees with original fixed022")
 argv=[str(python),"-I","-S","-B",str(path),"--runtime",str(runtime),"--output",str(output/"prepared-v1")]
 record=dict(schema="heptatorch.reference31216.original-fixed022-launch.v1",status="LAUNCHING_UNCHANGED_ORIGINAL_COMPLETE_REFERENCE_PREPARER",
  original_source_commit=SOURCE_COMMIT,original_source_path=str(path),original_source=source_record,
  all14_original_source_inputs=inputs,actual_python=python_record,actual_executable=str(python),
  actual_version=list(sys.version_info[:3]),original_argv=argv,
  old_umask=previous,old_umask_octal=oct(previous),new_umask=observed,new_umask_octal=oct(observed),
  actual_created_regular_mode=stat.S_IMODE(probe_record["physical"]["st_mode"]),creation_probe=probe_record,
  launcher_source=own_record,launcher_argv=list(sys.argv),pid=os.getpid(),
  explicit_environment_overrides={},safe_selected_inherited_environment={k:os.environ.get(k)for k in SAFE_ENVIRONMENT},
  all_other_inherited_environment_values_intentionally_not_recorded=True,
  original_seven_child_environment_overrides_unchanged=True,original_preparer_whole_bytes_unchanged=True,
  original_seven_process_deadlines_seconds=[300,1800,1800,300,1800,300,300],
  original_private_custodian_deadline_seconds=900,original_snapshot_child_deadline_seconds=900,
  frozen_runtime_write_requested=False,old_failed_installation_write_requested=False,
  reference_installation_completed=False,native_HIA_executed=False,original35_executed=False,numerical_qualification_transferred=False)
 save(output/"launch.json",record)
 need(read(path)[1]==source_record and read(python)[1]==python_record,"selected whole producer and interpreter unchanged before exec")
 for source,wanted in inputs.items():need(read(Path(source))[1]==wanted,"all complete selected original inputs unchanged before exec")
 print(json.dumps(dict(status=record["status"],old_umask=oct(previous),new_umask=oct(observed),source_sha256=PREPARE["sha256"],output=str(output/"prepared-v1"),original_argv=argv),sort_keys=True),flush=True)
 os.execv(str(python),argv)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--source-package",type=Path,required=True);p.add_argument("--runtime",type=Path,required=True);p.add_argument("--output-root",type=Path,required=True)
 a=p.parse_args();run(a.source_package,a.runtime,a.output_root)
if __name__=="__main__":main()
