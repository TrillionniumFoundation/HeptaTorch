import fcntl,hashlib,json,pathlib,sys,types
probe=sys.stdin.read()
root=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v4')
prefix=pathlib.Path('/data/heptatorch-1b03-original35/private-v2')
out=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-path-diagnostic-v1')
out.mkdir(exist_ok=False)
p=root/'repository/tests/current_runtime_process.py';raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
s=types.ModuleType('original_supervisor');s.__file__=str(p);exec(compile(raw,str(p),'exec'),s.__dict__)
base=['/usr/bin/env','ATEN_CPU_CAPABILITY=avx2','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1','OPENBLAS_NUM_THREADS=1',str(prefix/'bin/python3.12'),'-I','-B']
verifier=root/'repository/tests/rankn_float_copysign_v1/reference_environment.py'
assert hashlib.sha256(verifier.read_bytes()).hexdigest()=='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
def run(label,args):
 directory=out/label;directory.mkdir()
 receipt=s.execute(base+args,directory,1800,cwd=root/'repository')
 assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and (directory/'runner.stderr').read_bytes()==b''
 return receipt
def custody(label):
 path=out/(label+'.json')
 run(label,[str(verifier),'--prefix',str(prefix),'--wheel',str(prefix/'pytorch-reference-wheel.whl'),'--copied-manifest','/data/heptatorch-1b03-original35/private-copy-manifest-v2.json','--output',str(path)])
 result=json.loads(path.read_bytes());assert result['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION' and result['installation_files']==17482 and result['wheel_members']==12567
 return result
with (prefix/'strict-oracle.lock').open('r+b') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 before=custody('before')
 (out/'probe.py').write_text(probe)
 run('probe',[str(out/'probe.py')])
 after=custody('after');assert before==after
print((out/'probe/runner.stdout').read_text())
