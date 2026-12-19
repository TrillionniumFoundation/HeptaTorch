from pathlib import Path
import hashlib,importlib.util,json,os,sys
R=Path('/tmp/HeptaTorch-scan3924-complete31-carry-H-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):p.write_bytes(b);p.chmod(420)
payload=json.load(sys.stdin);assert set(payload)=={'carry.py','basis-process.py'}
assert pin(payload['carry.py'].encode())=={'bytes':18229,'sha256':'df17535c57846930bb8391fcaf579b49c147c1755be7a1b45c16711091e59178'}
os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,body in payload.items():save(R/name,body.encode())
assert pin((R/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
s=importlib.util.spec_from_file_location('evacuate_original_supervisor',R/'basis-process.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
root=Path('/tmp/HeptaTorch-scan3920-native-H-v1');basis=Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis/package/capacity')
argv=[sys.executable,'-I','-S','-B',str(R/'carry.py'),'--parent','/tmp/HeptaTorch-scan3920-partition-repair-H-v4/actual/partition','--parent-report','/tmp/HeptaTorch-scan3920-partition-repair-H-v4/actual/report.json','--original',str(root/'original-partition'),'--refined',str(root/'refined32'),'--repacked',str(root/'repaired31'),'--runtime','/tmp/HeptaTorch-scan3924-native-H-v2/reachable/aggregate.hepta','--basis',str(basis),'--output',str(R/'actual')]
control=R/'control';control.mkdir();request=dict(argv=argv,cwd=str(R),timeout_seconds=1200,original_supervisor=pin((R/'basis-process.py').read_bytes()))
save(control/'request-intent.json',(json.dumps(request,sort_keys=True,indent=2)+'\n').encode())
terminal=P.execute(argv,control,1200,cwd=R,mirror_stderr=False);save(control/'terminal.json',(json.dumps(terminal,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(terminal,sort_keys=True),flush=True)
assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
