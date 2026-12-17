"""Create immutable Git blobs, then compare every fetched byte with its original."""
import base64,hashlib,json,stat,subprocess
from pathlib import Path,PurePosixPath
REPO='TrillionniumFoundation/HeptaTorch'
def need(v,m):
    if not v:raise ValueError(m)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def whole(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary original')
    b=p.read_bytes();z=p.lstat();f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(f(a)==f(z) and len(b)==a.st_size,'stable complete original');return b
def call(args,body=None):
    r=subprocess.run(['gh','api']+args,input=body,capture_output=True,timeout=180)
    need(r.returncode==0,'GitHub request failed: '+r.stderr.decode(errors='replace'))
    return json.loads(r.stdout)
def upload(config):
    output=Path(config['output']);output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for record in config['files']:
        p=Path(record['local_path']);rel=PurePosixPath(record['path'])
        need(not rel.is_absolute() and '..' not in rel.parts,'bounded repository path')
        raw=whole(p);identity=ident(raw)
        if 'sha256' in record:need(identity=={k:record[k] for k in ('bytes','sha256')},'entire pinned input')
        need(len(raw)<100*1024**2,'ordinary Git blob size')
        git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        created=call(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(encoding='base64',content=base64.b64encode(raw).decode())).encode())
        need(created['sha']==git_sha,'exact created Git object')
        fetched=call(['repos/'+REPO+'/git/blobs/'+git_sha]);need(fetched['sha']==git_sha and fetched['encoding']=='base64','exact complete Git fetch')
        returned=base64.b64decode(fetched['content'].encode(),validate=False)
        need(returned==raw and fetched['size']==len(raw),'every complete Git byte equals original')
        need(whole(p)==raw,'entire original unchanged after Git readback')
        rows.append(dict(path=record['path'],local_path=str(p),blob=git_sha,**identity,complete_git_readback_equal=True))
        print(json.dumps(dict(completed=len(rows),total=len(config['files']),path=record['path'],bytes=len(raw))),flush=True)
    report=dict(schema='heptatorch.root.complete-original-immutable-git-publication.v1',status='PASS_ALL_COMPLETE_ORIGINAL_AND_GIT_BYTES_EQUAL',files=rows,git_ref_modified=False)
    data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(output/'publication-map.json').write_bytes(data)
    created=call(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(encoding='base64',content=base64.b64encode(data).decode())).encode())
    sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();need(created['sha']==sha,'exact complete map Git object')
    fetched=call(['repos/'+REPO+'/git/blobs/'+sha]);need(base64.b64decode(fetched['content'])==data and fetched['size']==len(data),'entire map Git readback')
    print(json.dumps(dict(status=report['status'],files=len(rows),map_blob=sha,map=ident(data),map_path=str(output/'publication-map.json'))),flush=True)
    return report

root=Path('/data/heptatorch-26f138-negation-unified2662-v1')
source=root/'source/tests/negation_unified2662_v1'
out=Path('/data/heptatorch-26f138-root-negation2662-source-publication-v1');out.mkdir(parents=True,exist_ok=False)
authority=json.loads("{\"stage_status\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"at_unix_ms\\\": 1797459798626,\\n  \\\"audit_recorded\\\": true,\\n  \\\"automatic_retry\\\": false,\\n  \\\"cancelled\\\": false,\\n  \\\"exit_code\\\": 0,\\n  \\\"job_id\\\": \\\"1a280f3d874-10ced-22a3f\\\",\\n  \\\"launch_nonce\\\": \\\"45253e9d074b88df7823eadec3cde0bf\\\",\\n  \\\"log_bytes\\\": {\\n    \\\"stderr\\\": {\\n      \\\"seen\\\": 0,\\n      \\\"stored\\\": 0\\n    },\\n    \\\"stdout\\\": {\\n      \\\"seen\\\": 148,\\n      \\\"stored\\\": 148\\n    }\\n  },\\n  \\\"log_errors\\\": {\\n    \\\"stderr\\\": null,\\n    \\\"stdout\\\": null\\n  },\\n  \\\"log_synced\\\": {\\n    \\\"stderr\\\": true,\\n    \\\"stdout\\\": true\\n  },\\n  \\\"log_truncated\\\": {\\n    \\\"stderr\\\": false,\\n    \\\"stdout\\\": false\\n  },\\n  \\\"output_complete\\\": true,\\n  \\\"output_durable\\\": true,\\n  \\\"state\\\": \\\"succeeded\\\",\\n  \\\"terminal_publication_confirmed\\\": true,\\n  \\\"terminal_publication_protocol\\\": 1,\\n  \\\"timed_out\\\": false\\n}\"}],\"structuredContent\":null,\"isError\":false},\"stage_terminal\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"audit_recorded\\\": true,\\n  \\\"job_id\\\": \\\"1a280f3d874-10ced-22a3f\\\",\\n  \\\"stderr\\\": {\\n    \\\"bytes_hex\\\": \\\"\\\",\\n    \\\"eof\\\": true,\\n    \\\"next_offset\\\": 0,\\n    \\\"offset\\\": 0,\\n    \\\"size\\\": 0,\\n    \\\"text\\\": \\\"\\\"\\n  },\\n  \\\"stdout\\\": {\\n    \\\"bytes_hex\\\": \\\"7b22737461747573223a2022504153535f434f4d504c4554455f4e45474154494f4e5f534f555243455f494e5645525345535f4f4e4c59222c202266616d696c696573223a205b7b2266616d696c79223a202268616c665f6e6567222c20226361736573223a203337317d2c207b2266616d696c79223a2022776964655f6e6567222c20226361736573223a203430357d5d7d0a\\\",\\n    \\\"eof\\\": true,\\n    \\\"next_offset\\\": 148,\\n    \\\"offset\\\": 0,\\n    \\\"size\\\": 148,\\n    \\\"text\\\": \\\"{\\\\\\\"status\\\\\\\": \\\\\\\"PASS_COMPLETE_NEGATION_SOURCE_INVERSES_ONLY\\\\\\\", \\\\\\\"families\\\\\\\": [{\\\\\\\"family\\\\\\\": \\\\\\\"half_neg\\\\\\\", \\\\\\\"cases\\\\\\\": 371}, {\\\\\\\"family\\\\\\\": \\\\\\\"wide_neg\\\\\\\", \\\\\\\"cases\\\\\\\": 405}]}\\\\n\\\"\\n  }\\n}\"}],\"structuredContent\":null,\"isError\":false},\"native_starts\":{\"half_neg\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"audit_recorded\\\": true,\\n  \\\"job\\\": {\\n    \\\"args\\\": [\\n      \\\"-I\\\",\\n      \\\"-S\\\",\\n      \\\"-B\\\",\\n      \\\"-\\\",\\n      \\\"half_neg\\\"\\n    ],\\n    \\\"created_unix_ms\\\": 1797459843349,\\n    \\\"cwd\\\": \\\"/data\\\",\\n    \\\"env_keys\\\": [],\\n    \\\"executable\\\": \\\"/usr/bin/python3\\\",\\n    \\\"execution_mode\\\": \\\"operator\\\",\\n    \\\"host\\\": \\\"desktop\\\",\\n    \\\"id\\\": \\\"1a280f49915-10ced-22a4d\\\",\\n    \\\"idempotency_key\\\": \\\"root-negation-half_neg-common2662-native-pure-v1-26f138\\\",\\n    \\\"launch_error\\\": null,\\n    \\\"launch_state\\\": \\\"launched\\\",\\n    \\\"remote_job_dir\\\": \\\"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a280f49915-10ced-22a4d\\\",\\n    \\\"request_digest\\\": \\\"68a4ce60c14dd3aed7640b081adce2eec649d476e9da6234f78b8c595a1e246a\\\",\\n    \\\"request_fingerprint\\\": 7540378591080338350,\\n    \\\"ssh_target\\\": \\\"desktop-ts\\\",\\n    \\\"system_jobctl\\\": false,\\n    \\\"unit\\\": \\\"hepta-runtime-job-1a280f49915-10ced-22a4d\\\"\\n  },\\n  \\\"launch\\\": {\\n    \\\"backend\\\": \\\"systemd\\\",\\n    \\\"launcher_pid\\\": null,\\n    \\\"ok\\\": true,\\n    \\\"unit\\\": \\\"hepta-runtime-job-1a280f49915-10ced-22a4d\\\"\\n  },\\n  \\\"local_record_pending\\\": false,\\n  \\\"reused\\\": false\\n}\"}],\"structuredContent\":null,\"isError\":false},\"wide_neg\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"audit_recorded\\\": true,\\n  \\\"job\\\": {\\n    \\\"args\\\": [\\n      \\\"-I\\\",\\n      \\\"-S\\\",\\n      \\\"-B\\\",\\n      \\\"-\\\",\\n      \\\"wide_neg\\\"\\n    ],\\n    \\\"created_unix_ms\\\": 1797459844951,\\n    \\\"cwd\\\": \\\"/data\\\",\\n    \\\"env_keys\\\": [],\\n    \\\"executable\\\": \\\"/usr/bin/python3\\\",\\n    \\\"execution_mode\\\": \\\"operator\\\",\\n    \\\"host\\\": \\\"desktop\\\",\\n    \\\"id\\\": \\\"1a280f49f57-10ced-22a4e\\\",\\n    \\\"idempotency_key\\\": \\\"root-negation-wide_neg-common2662-native-pure-v1-26f138\\\",\\n    \\\"launch_error\\\": null,\\n    \\\"launch_state\\\": \\\"launched\\\",\\n    \\\"remote_job_dir\\\": \\\"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a280f49f57-10ced-22a4e\\\",\\n    \\\"request_digest\\\": \\\"19398c559a0bd30d98e603740e6c5cefd5a4f32c74aa4d14466f5f668ea84824\\\",\\n    \\\"request_fingerprint\\\": 1817638223905280781,\\n    \\\"ssh_target\\\": \\\"desktop-ts\\\",\\n    \\\"system_jobctl\\\": false,\\n    \\\"unit\\\": \\\"hepta-runtime-job-1a280f49f57-10ced-22a4e\\\"\\n  },\\n  \\\"launch\\\": {\\n    \\\"backend\\\": \\\"systemd\\\",\\n    \\\"launcher_pid\\\": null,\\n    \\\"ok\\\": true,\\n    \\\"unit\\\": \\\"hepta-runtime-job-1a280f49f57-10ced-22a4e\\\"\\n  },\\n  \\\"local_record_pending\\\": false,\\n  \\\"reused\\\": false\\n}\"}],\"structuredContent\":null,\"isError\":false}}}")
(out/'authority.json').write_text(json.dumps(authority,sort_keys=True,indent=2)+'\n')
files=[dict(local_path=str(path),path='tests/negation_unified2662_v1/'+path.name) for path in sorted(source.iterdir()) if path.is_file()]
assert len(files)==20
for family in ('half_neg','wide_neg'):
 for name in ('admission-config.json','derived-run.py','source-inverse.json'):
  path=root/'preflight'/family/name
  files.append(dict(local_path=str(path),path='reports/negation_unified2662_v1/source-admission-v1/'+family+'/'+name))
files.extend([dict(local_path=str(root/'source-stage.json'),path='reports/negation_unified2662_v1/source-admission-v1/source-stage.json'),dict(local_path=str(out/'authority.json'),path='reports/negation_unified2662_v1/source-admission-v1/authoritative-source-stage-and-native-launches.json')])
upload(dict(output=str(out/'git-publication'),files=files))
