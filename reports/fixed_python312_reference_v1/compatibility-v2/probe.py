#!/usr/bin/env python3
"""Test a new system-home venv with the exact fixed ELF and original three Torch members."""
import gzip,hashlib,json,os,shutil,subprocess,time,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-fixed-python312-compatibility-c10d-v2')
OLD=Path('/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/private')
SYSTEM=Path('/usr/bin/python3.12')
FIXED=dict(bytes=8020928,sha256='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f')
MEMBERS={'torch/__init__.py':(133486,'7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db'),'torch/_C.cpython-312-x86_64-linux-gnu.so':(10721,'b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0'),'torch/lib/libtorch_cpu.so':(440280512,'afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170')}
ROOT.mkdir(parents=True,exist_ok=False)
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path).resolve(strict=True)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,value):Path(path).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
env=dict(os.environ,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
removed=env.pop('LD_LIBRARY_PATH',None)
def run(argv,name,timeout=60):
    d=ROOT/name;d.mkdir()
    save(d/'request.json',dict(argv=argv,timeout_seconds=timeout,LD_LIBRARY_PATH_removed=removed))
    start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
    timed_out=False
    try:out,err=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True;p.kill();out,err=p.communicate()
    (d/'stdout').write_bytes(out);(d/'stderr').write_bytes(err)
    t=dict(argv=argv,pid=p.pid,exit_code=p.returncode,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,stdout=pin(d/'stdout'),stderr=pin(d/'stderr'),elapsed_seconds=time.monotonic()-start)
    save(d/'terminal.json',t);return t,out,err
before={str(SYSTEM):pin(SYSTEM),str(OLD/'bin/python3.12'):pin(OLD/'bin/python3.12')}
need(before[str(OLD/'bin/python3.12')]==FIXED,'whole original fixed ELF')
for name,(size,sha)in MEMBERS.items():
    path=OLD/'lib/python3.12/site-packages'/name;before[str(path)]=pin(path)
    need(before[str(path)]==dict(bytes=size,sha256=sha),'all three original complete Torch member pins')
save(ROOT/'inputs-before.json',before)
status='FAIL_FIXED_ELF_SYSTEM_STDLIB_PREFLIGHT';records=[]
try:
    prefix=ROOT/'prefix'
    t,out,err=run([str(SYSTEM),'-I','-B','-m','venv','--copies','--without-pip',str(prefix)],'01-venv')
    records.append(t);need(t['exit_code']==0 and not err,'actual system venv creation')
    python=prefix/'bin/python3.12';need(python.is_file()and not python.is_symlink(),'fresh copied executable')
    initial=pin(python);python.write_bytes((OLD/'bin/python3.12').read_bytes());python.chmod(0o755)
    need(pin(python)==FIXED,'complete fixed ELF in fresh system-home venv')
    probe="""import ctypes,_ctypes,sys,sysconfig,json,hashlib
from pathlib import Path
def pin(p):
 p=Path(p).resolve(strict=True)
 with p.open('rb')as f:return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
print(json.dumps(dict(version=list(sys.version_info),prefix=sys.prefix,base_prefix=sys.base_prefix,base_executable=sys._base_executable,stdlib=sysconfig.get_path('stdlib'),executable=pin(sys.executable),ctypes=pin(ctypes.__file__),extension=pin(_ctypes.__file__),sizeof_pointer=ctypes.sizeof(ctypes.c_void_p)),sort_keys=True))
"""
    t,out,err=run([str(python),'-I','-B','-c',probe],'02-fixed-ctypes')
    records.append(t);need(t['exit_code']==0 and not err and not t['timed_out'],'actual fixed-ELF/system-stdlib ctypes import')
    ctypes=json.loads(out);save(ROOT/'ctypes-admission.json',dict(initial_system_copy=initial,actual=ctypes,pyvenv_cfg=(prefix/'pyvenv.cfg').read_text()))
    probe="""import sys,json,ctypes,_ctypes,hashlib
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import torch
torch.set_num_threads(1);torch.set_num_interop_threads(1)
def pin(p):
 p=Path(p).resolve(strict=True)
 with p.open('rb')as f:return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
root=Path(torch.__file__).resolve().parent
print(json.dumps(dict(version=str(torch.__version__),git=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),executable=pin(sys.executable),prefix=sys.prefix,base_prefix=sys.base_prefix,ctypes=pin(_ctypes.__file__),loaded={name:pin(root.parent/name)for name in ['torch/__init__.py','torch/_C.cpython-312-x86_64-linux-gnu.so','torch/lib/libtorch_cpu.so']},probe_value=torch.tensor([1.0,2.0],dtype=torch.float64).sum().item()),sort_keys=True))
"""
    t,out,err=run([str(python),'-I','-B','-c',probe,str(OLD/'lib/python3.12/site-packages')],'03-fixed-torch-import',90)
    records.append(t);need(t['exit_code']==0 and not err and not t['timed_out'],'actual fixed Torch import under the new system-home interpreter')
    torch=json.loads(out)
    need(torch['version']=='2.15.0+cpu'and torch['git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and torch['cpu_capability']=='AVX2'and torch['threads']==torch['interop_threads']==1,'fixed actual Torch version/git/CPU')
    for name,(size,sha)in MEMBERS.items():need({k:torch['loaded'][name][k]for k in ['bytes','sha256']}==dict(bytes=size,sha256=sha),'whole actual loaded member')
    need(torch['probe_value']==3.0,'actual CPU float64 import smoke operation')
    save(ROOT/'torch-admission.json',torch);status='PASS_ACTUAL_FIXED_ELF_SYSTEM_STDLIB_CTYPES_AND_FIXED_TORCH_IMPORT'
except BaseException:
    save(ROOT/'failure.json',dict(status=status,traceback=traceback.format_exc(),records=records))
finally:
    after={name:pin(name)for name in before};need(after==before,'all original interpreter and loaded package bytes unchanged')
    save(ROOT/'inputs-after.json',after)
    report=dict(status=status,records=records,all_original_inputs_unchanged=True,fixed_python=FIXED,actual_Torch_import_executed=status.startswith('PASS'),
                reused_original_site_packages=True,new_pip_installation_claimed=False,full_private_environment_qualification_claimed=False,native_HIA_executed=False,numerical_population_qualified=False)
    save(ROOT/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
need(status.startswith('PASS'),'actual compatibility gate failed')
