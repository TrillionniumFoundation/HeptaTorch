import gzip,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'regular input')
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def save(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
script=Path('/tmp/heptatorch-family-monitor-v5-preserve-c10d-v1.py')
s0=identity(script);raw=script.read_bytes()
need(len(raw)==6109 and sha(raw)=='42f7a10ef8929a7b4d7487582c36e6c82cb5b6058851b367fd8dc32a2a397564' and identity(script)==s0,'exact original archive producer')
meta=Path('/tmp/heptatorch-generator131-preservation-metadata-c10d-v1')
need(not meta.exists() and meta.resolve()==meta,'fresh metadata directory')
meta.mkdir()
manifest=Path('/tmp/heptatorch-generator131-lookup-hoist-preserved-c10d-v1/manifest.json')
m0=identity(manifest);m=manifest.read_bytes()
need(len(m)==987099 and sha(m)=='9e2da756d7664280a0af8b835d89c06553fea4cf688617bf6bb9d9f02eeeba3e' and identity(manifest)==m0,'whole completed new-run archive manifest')
packed=gzip.compress(m,compresslevel=9,mtime=0)
need(gzip.decompress(packed)==m,'complete gzip CRC and inverse')
save(meta/'lookup-hoist-complete-manifest.json.gz',packed)
paths=[Path('/home/agent/.codex/plugins/cache/openai-curated-remote/openai-library/0.1.94/skills/library/scripts/library_upload.py'),Path.home()/'.codex/plugins/cache/openai-curated-remote/openai-library/0.1.94/skills/library/scripts/library_upload.py']
observed=[]
for p in paths:
    row={'path':str(p),'exists':p.exists(),'is_regular_file':p.is_file() and not p.is_symlink()}
    if row['is_regular_file']:row['bytes']=p.stat().st_size
    observed.append(row)
report={'schema':'heptatorch.original96.archive-manifest-and-upload-helper-readonly.v1','status':'PASS_COMPLETE_MANIFEST_GZIP_AND_READONLY_HELPER_OBSERVATION','manifest':{'path':str(manifest),'bytes':len(m),'sha256':sha(m)},'gzip':{'path':str(meta/'lookup-hoist-complete-manifest.json.gz'),'bytes':len(packed),'sha256':sha(packed)},'official_upload_helper_paths':observed,'CODEX_APPS_env_keys_present':sorted(k for k in os.environ if k.startswith('CODEX_APPS_')),'environment_values_read':False,'credential_files_read':False,'library_session_created':False,'native_or_Torch_started':False}
save(meta/'manifest-and-helper-observation.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(report,sort_keys=True),flush=True)
command=[sys.executable,'-I','-S','-B',str(script),'--output','/tmp/heptatorch-generator131-image16-first-failure-preserved-c10d-v1','--archive-name','HeptaTorch_Generator131_Image16_FirstAttemptFailure_CompleteOriginals_v1.zip','--root','original96_first_attempt=/tmp/heptatorch-generator131-image16-c10d-v1']
result=subprocess.run(command,stdin=subprocess.DEVNULL,check=False)
need(identity(script)==s0 and script.read_bytes()==raw and identity(manifest)==m0 and manifest.read_bytes()==m,'all previously completed producer and manifest inputs unchanged')
save(meta/'old-root-archive-exit.json',(json.dumps({'argv':command,'exit_code':result.returncode,'native_or_Torch_started':False,'previous_new_root_archive_unchanged':True},sort_keys=True,indent=2)+'\n').encode())
raise SystemExit(result.returncode)
