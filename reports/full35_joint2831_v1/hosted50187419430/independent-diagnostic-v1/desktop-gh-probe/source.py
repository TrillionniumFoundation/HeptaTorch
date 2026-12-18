import pathlib,shutil,subprocess,os,json,hashlib
p=pathlib.Path('/tmp/heptatorch-joint50187419430-gh-probe-c10d-v1');p.mkdir(exist_ok=False)
g=shutil.which('gh');r={'gh':g,'GITHUB_TOKEN_present':'GITHUB_TOKEN' in os.environ,'GH_TOKEN_present':'GH_TOKEN' in os.environ,'gh_config_directory_present':(pathlib.Path.home()/'.config/gh').is_dir(),'credential_values_read':False,'numerical_processes_started':False}
if g:
 try:
  q=subprocess.run([g,'api','repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17179259591'],capture_output=True,timeout=30)
  r.update(exit_code=q.returncode,stdout_bytes=len(q.stdout),stdout_sha256=hashlib.sha256(q.stdout).hexdigest(),stderr_bytes=len(q.stderr),stderr_sha256=hashlib.sha256(q.stderr).hexdigest())
  if q.returncode==0:
   j=json.loads(q.stdout);r['artifact']={k:j.get(k) for k in ('id','size_in_bytes','digest','expired')}
 except subprocess.TimeoutExpired:r['metadata_request_timed_out']=True
(p/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(r,sort_keys=True))
