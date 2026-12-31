from pathlib import Path
import hashlib, json, os, resource, signal, subprocess, sys, time

R = Path(__file__).resolve().parent
OUT = Path('/workspace/heptatorch-root-state-r56/SOURCE_V13_TRANSFER_ROOT_REVIEW.json')
def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def version(p):
    s=p.stat()
    return dict(st_dev=s.st_dev,st_ino=s.st_ino,st_mode=s.st_mode,st_nlink=s.st_nlink,st_uid=s.st_uid,st_gid=s.st_gid,st_size=s.st_size,st_mtime_ns=s.st_mtime_ns,st_ctime_ns=s.st_ctime_ns)
raw=(R/'INPUTS.json').read_bytes()
assert pin(raw)=={'bytes':1176870,'sha256':'f937fbf2dd12e7a1ebd0958a152fc367dd501974d66424890c5cd612fdc8595e'}
packet=json.loads(raw)
assert set(packet)=={'files'}
inputs=packet['files']
assert len(inputs)==30
records=[]
for item in inputs:
    rel=Path(item['name'])
    assert not rel.is_absolute() and '..' not in rel.parts
    body=item['text'].encode('utf-8')
    assert pin(body)=={k:item[k] for k in ('bytes','sha256')}
    assert git(body)==item['git_blob_sha']
    p=R/rel
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        assert p.read_bytes()==body
    else:
        p.write_bytes(body)
    assert p.read_bytes()==body
    records.append(dict(name=item['name'],**pin(body),git_blob_sha=git(body),version_before=version(p)))
script=R/'VERIFY_REPORT_TRANSFER.py'
assert pin(script.read_bytes())=={'bytes':2234,'sha256':'599eefaf1973885dd0baa8f33edb7886378b7dab913fbd498806795c7459dad0'}
argv=[sys.executable,str(script)]
started=time.monotonic_ns()
before=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed_out=False
try:
    stdout,stderr=p.communicate(timeout=45)
except subprocess.TimeoutExpired:
    timed_out=True
    os.killpg(p.pid,signal.SIGKILL)
    stdout,stderr=p.communicate()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
elapsed=time.monotonic_ns()-started
for item in records:
    pth=R/item['name']
    item['version_after']=version(pth)
    assert item['version_before']==item['version_after']
    assert pin(pth.read_bytes())=={k:item[k] for k in ('bytes','sha256')}
outputs=[]
if p.returncode==0 and not timed_out:
    for name in ('REPORT.json','REPORT.json.zlib','HANDOFF.json','SOURCE_EXECUTION_ARGS.json'):
        body=(R/'actual-install'/name).read_bytes()
        outputs.append(dict(name=name,**pin(body),git_blob_sha=git(body)))
result=dict(schema='heptatorch.source147.v13.root-complete-original-transfer-review.v1',
    status='PASS' if p.returncode==0 and not timed_out else 'FAIL',
    input_packet=pin(raw),input_count=len(records),inputs=records,
    command=argv,checker=dict(pin(script.read_bytes()),git_blob_sha=git(script.read_bytes())),
    outer_timeout_seconds=45,elapsed_ns=elapsed,exit_code=p.returncode,timed_out=timed_out,
    stdout=dict(pin(stdout),whole_utf8=stdout.decode(),whole_hex=stdout.hex(),eof=True),
    stderr=dict(pin(stderr),whole_utf8=stderr.decode(),whole_hex=stderr.hex(),eof=True),
    child_reaped=p.poll() is not None,
    child_user_seconds=after.ru_utime-before.ru_utime,child_system_seconds=after.ru_stime-before.ru_stime,
    children_maxrss_before_kib=before.ru_maxrss,children_maxrss_after_kib=after.ru_maxrss,
    complete_original_outputs=outputs,
    installation_semantic_checker_reexecuted=False,SOURCE_reexecuted=False,native_reexecuted=False,
    resource_scope='Unchanged original pure transfer checker and its original 45 second outer bound; no installation or SOURCE semantic admission.')
encoded=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
OUT.parent.mkdir(parents=True,exist_ok=True)
if OUT.exists():
    assert OUT.read_bytes()==encoded
else:
    OUT.write_bytes(encoded)
assert OUT.read_bytes()==encoded
print(json.dumps(dict(path=str(OUT),**pin(encoded),git_blob_sha=git(encoded),status=result['status'],exit_code=p.returncode,elapsed_ns=elapsed,output_pins=outputs)))
assert result['status']=='PASS'
