from pathlib import Path
import base64,hashlib,importlib.util,json,os,stat,sys
R=Path('/tmp/HeptaTorch-cumprod21422-published-original80-restoration-H-v2')
ARCHIVE=Path('/tmp/HeptaTorch-cumprod21422-reference-transport-v1.tar.xz')
EXPECTED=dict(bytes=10050432,sha256='5e00eb530a9101d5cba1ce310b4c851e57cd949a5b1cf9d84440f52c5c7b5da6')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(420);assert p.read_bytes()==b
payload=json.load(sys.stdin);assert set(payload)=={'restore.py','archive-manifest.json','original80-manifest.json','basis-process.py'}
assert pin(payload['archive-manifest.json'].encode())==dict(bytes=10670,sha256='4d8f3c79a771b1ec2d4d58d0a73dfad8398575566516552b13bedeca553f797d')
assert pin(payload['original80-manifest.json'].encode())==dict(bytes=31377,sha256='cf1237b40b7168c325ec261cce43cb0c936b48553163ce533c03e6ad92889472')
assert pin(payload['restore.py'].encode())==dict(bytes=6320,sha256='2009d5c5f685a49c48fc279fed550bcec1340094e7a4e17da1b4519b43e6e5fd')
assert pin(payload['basis-process.py'].encode())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
fence_path=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a290413aaf-774e-9d73/launch.json')
fence_raw=fence_path.read_bytes();assert pin(fence_raw)==dict(bytes=820,sha256='aca7b1d08b3b905a82d7df1795b593487d490fed9edac05d629a9b1443edc44d')
fence=json.loads(fence_raw);assert fence['backend']=='retired_unobserved' and fence['original_request_must_not_be_replayed']is True and fence['historical_execution_outcome']=='unknown' and fence['current_process_quiescence_verified']is False
assert fence['job_id']=='1a290413aaf-774e-9d73' and fence['request_digest']=='2d499fe1e9b5f1cbf93c41462a23c70a9d0eb5c34e869ebe6c3f1551e0cbf2a0'
original_root=Path('/tmp/HeptaTorch-cumprod21422-published-original80-restoration-H-v1');assert not original_root.exists() and not original_root.is_symlink()
os.umask(0o022);R.mkdir(parents=True,exist_ok=False);package=R/'published-package';package.mkdir()
save(R/'original-launch-fence.json',fence_raw)
for name,body in payload.items():save((R if name=='basis-process.py'else package)/name,body.encode())
s=ARCHIVE.lstat();assert stat.S_ISREG(s.st_mode)and not ARCHIVE.is_symlink()and s.st_nlink==1
raw=ARCHIVE.read_bytes();assert identity(s)==identity(ARCHIVE.lstat())and pin(raw)==EXPECTED
m=json.loads(payload['archive-manifest.json']);assert m['archive']==EXPECTED and len(m['parts'])==20
for row in m['parts']:
 part=raw[row['offset']:row['offset']+row['raw']['bytes']];assert pin(part)=={k:row['raw'][k]for k in('bytes','sha256')}
 encoded=base64.b64encode(part)+b'\n';assert pin(encoded)=={k:row['encoded'][k]for k in('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(encoded)).encode()+bytes([0])+encoded).hexdigest()==row['encoded']['git_sha']
 save(package/row['path'],encoded)
assert identity(s)==identity(ARCHIVE.lstat())and ARCHIVE.read_bytes()==raw
save(R/'materialization.json',(json.dumps(dict(status='PASS_EVERY_COMPLETE_PUBLISHED_GIT_BYTE_REPRODUCED_FROM_VERIFIED_ORIGINAL_TRANSPORT',archive=EXPECTED,archive_physical=identity(s),Git_direct_download_performed=False,whole_Git_blob_readback_previously_verified=True,parts=20,physical_identity_transfer_granted=False),sort_keys=True,indent=2)+'\n').encode())
spec=importlib.util.spec_from_file_location('reference80_original_supervisor',R/'basis-process.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=R/'control';control.mkdir();argv=[sys.executable,'-I','-S','-B',str(package/'restore.py'),'--output',str(R/'restored-v1')]
save(control/'request-intent.json',(json.dumps(dict(argv=argv,cwd=str(R),timeout_seconds=1200),sort_keys=True,indent=2)+'\n').encode())
terminal=P.execute(argv,control,1200,cwd=R,mirror_stderr=False);save(control/'terminal.json',(json.dumps(terminal,sort_keys=True,indent=2)+'\n').encode())
assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
b=(R/'restored-v1/report.json').read_bytes();r=json.loads(b);assert r['file_count']==80 and r['total_original_bytes']==169573639 and r['status']=='PASS_ALL80_ORIGINAL_BYTES_MODES_AND_FULL_ARCHIVE'
print(json.dumps(dict(status=r['status'],report=pin(b),original_files=80,original_bytes=169573639,archive=EXPECTED,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
