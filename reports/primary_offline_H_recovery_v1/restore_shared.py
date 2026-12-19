import hashlib,json,os,shutil,stat,subprocess,sys
from pathlib import Path
R=Path('/tmp/HeptaTorch-primary-offline-recovery-v1');G=R/'repository';C=R/'restore-control';C.mkdir(exist_ok=False)
P=G/'tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3'
script=P/'restore.py';assert hashlib.sha256(script.read_bytes()).hexdigest()=='46d87c633b9d48099d27e1fbb3873f437a03eef458d422125cbf27fee5191e72'
cold=R/'cold-restored-v1'
argv=[sys.executable,'-I','-S','-B',str(script),'--package',str(P),'--output',str(cold)]
(C/'request.json').write_text(json.dumps(dict(argv=argv,timeout_seconds=1200,source_commit='3c7a5d765bc6ae572996274c42a71faf6ba62a18'),indent=2)+'\n')
r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
(C/'stdout').write_bytes(r.stdout);(C/'stderr').write_bytes(r.stderr)
(C/'terminal.json').write_text(json.dumps(dict(exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr)),indent=2)+'\n')
print(r.stdout.decode(),flush=True);assert r.returncode==0 and r.stderr==b''
index_raw=(P/'archive-index.json').read_bytes();assert hashlib.sha256(index_raw).hexdigest()=='12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3'
index=json.loads(index_raw);S=R/'shared';S.mkdir(exist_ok=False)
mappings=[
 (Path('/run/heptatorch-optimizer-step64-workbench-v1'),S/'step67'),
 (Path('/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base'),S/'build-basis'),
 (Path('/run/heptatorch-scalar66-powcompat3811-v1'),S/'parent3811')
]
total=0
for row in index['files']:
 old=Path(row['original_path']);dest=[b/old.relative_to(a)for a,b in mappings if old.is_relative_to(a)];assert len(dest)==1
 q=dest[0];raw=(cold/'original'/row['path']).read_bytes();assert len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256']
 q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb')as f:f.write(raw)
 q.chmod(row['mode']);st=q.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==row['mode']and q.read_bytes()==raw
 total+=len(raw)
assert total==319770636
q=S/'step67/complete-native-archive-v1';q.mkdir(exist_ok=False);(q/'archive-index.json').write_bytes(index_raw)
fixed=G/'tools/current_runtime/optimizer_scalar67_step64_v1/source-package-v3/fixed-torch';target=S/'step67/fixed-torch';target.mkdir()
extra=[]
for p in sorted(fixed.iterdir()):
 assert p.is_file()and not p.is_symlink();raw=p.read_bytes();q=target/p.name
 with q.open('xb')as f:f.write(raw)
 q.chmod(0o644);extra.append(dict(path=str(q),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
report=dict(status='PASS_COMPLETE_1225_FILES_RESTORED_TO_NEW_H_PATHS',files=1225,materialized_bytes=total,physical_H_identity_is_new=True,original_inodes_not_claimed=True,root=str(S/'step67'),build_basis=str(S/'build-basis'),parent=str(S/'parent3811/source-v2/aggregate.hepta'),repository=str(G),fixed_torch_source_inputs=extra,mappings=[dict(original=str(a),restored=str(b))for a,b in mappings],compiler_executed=False,native_executed=False,Torch_executed=False)
(C/'mapping-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True),flush=True)
