#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,signal,subprocess,sys,time,traceback,zipfile

ROOT=Path(__file__).resolve().parent
PYTHON=Path('/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/private/bin/python3.12')
def pin(p):
 with Path(p).open('rb')as f:return dict(bytes=Path(p).stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 need(sys.flags.isolated and sys.flags.dont_write_bytecode,'supervisor -I -B')
 need(pin(PYTHON)==dict(bytes=8020928,sha256='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f'),'entire exact private Python executable')
 out=ROOT/'reference-v1';out.mkdir(exist_ok=False)
 producer=ROOT/'fixture-v1/leaf-layout24.py';before={str(p.relative_to(ROOT)):pin(p)for p in sorted((ROOT/'fixture-v1').rglob('*'))if p.is_file()}
 before['reference-supervisor.py']=pin(Path(__file__))
 argv=[str(PYTHON),'-I','-B',str(producer),'--mode','reference','--output',str(out/'actual')]
 env=dict(os.environ,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
 save(out/'request.json',dict(argv=argv,environment_overrides={k:env[k]for k in ['ATEN_CPU_CAPABILITY','OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','PYTHONDONTWRITEBYTECODE']},timeout_seconds=600))
 process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
 start=time.monotonic();timed_out=False
 try:stdout,stderr=process.communicate(timeout=600)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=15)
 (out/'stdout').write_bytes(stdout);(out/'stderr').write_bytes(stderr)
 terminal=dict(argv=argv,pid=process.pid,exit_code=process.returncode,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,stdout=pin(out/'stdout'),stderr=pin(out/'stderr'),elapsed_seconds=time.monotonic()-start)
 save(out/'terminal.json',terminal)
 try:
  need(process.returncode==0 and not timed_out and not stderr,'actual complete fixed Torch child exit0 and no stderr')
  reference=json.loads((out/'actual/report.json').read_bytes())
  need(reference['status']=='PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_LAYOUT24_REFERENCE' and reference['cases']==24 and reference['layout_dtype_pairs']==12 and reference['backward_calls']==72,'all actual new fixed Torch cases')
  after={name:pin(ROOT/name)for name in before};need(after==before,'all complete source originals unchanged')
  save(out/'qualification.json',dict(status='PASS_FRESH_LAYOUT24_PINNED_TORCH_REFERENCE',reference=pin(out/'actual/report.json'),complete_source_census=before,actual_Torch_executed=True,native_executed=False,complete_fixed_private_environment_verified=False))
 except BaseException:
  save(out/'failure.json',dict(status='FAIL_FRESH_LAYOUT24_REFERENCE_SUPERVISOR',traceback=traceback.format_exc(),terminal=terminal));raise
 finally:
  members={str(p.relative_to(ROOT)):dict(**pin(p),mode=p.stat().st_mode&0o7777)for directory in [ROOT/'fixture-v1',out]for p in sorted(directory.rglob('*'))if p.is_file()}
  members['reference-supervisor.py']=dict(**pin(Path(__file__)),mode=Path(__file__).stat().st_mode&0o7777)
  save(ROOT/'reference-capsule-manifest.json',members)
  archive=ROOT/'layout24-reference-originals.zip'
  with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for name in members:z.write(ROOT/name,name)
   z.write(ROOT/'reference-capsule-manifest.json','reference-capsule-manifest.json')
  with zipfile.ZipFile(archive)as z:
   need(z.testzip()is None,'all ZIP CRC');need(set(z.namelist())==set(members)|{'reference-capsule-manifest.json'},'whole reference capsule member census')
   for name,identity in members.items():
    raw=z.read(name);need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())=={k:identity[k]for k in ['bytes','sha256']},'complete original reference member bytes')
  save(ROOT/'reference-capsule-verification.json',dict(archive=pin(archive),files=len(members),all_member_bytes_and_zip_crc_read=True))
  print(json.dumps(dict(terminal=terminal,archive=str(archive),archive_identity=pin(archive))),flush=True)
if __name__=='__main__':main()
