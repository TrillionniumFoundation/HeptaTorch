import hashlib,json,pathlib,resource,subprocess,sys,time
root=pathlib.Path(__file__).resolve().parent
reader=pathlib.Path('/tmp/heptatorch-entry3485-resource37-publication-review-v1/read_complete_archive.py')
assert hashlib.sha256(reader.read_bytes()).hexdigest()=='d23491a6c31a4285a5f4a4daafb2d27f0fe3ce3ab865f7c98ae6dc99ef2503f2'
capture=root/'capture-v1';capture.mkdir()
command=[sys.executable,'-I','-S','-B',str(reader),'--parts-root',str(root/'inputs'),'--output',str(root/'actual-v1')]
request={'argv':command,'timeout_seconds':120,'address_space_bytes':1073741824,'scope':'file/archive readback only; no source proof/compiler/native/Torch'}
(capture/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 resource.setrlimit(resource.RLIMIT_CPU,(120,120))
start=time.monotonic(); timed_out=False
with (capture/'stdout').open('xb') as stdout,(capture/'stderr').open('xb') as stderr:
 p=subprocess.Popen(command,stdout=stdout,stderr=stderr,stdin=subprocess.DEVNULL,preexec_fn=limits)
 try:code=p.wait(timeout=120)
 except subprocess.TimeoutExpired:
  timed_out=True;p.kill();code=p.wait()
result={'exit_code':code,'timed_out':timed_out,'wall_seconds':time.monotonic()-start,'stdout_eof':True,'stderr_eof':True,'max_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
for name in ('stdout','stderr'):
 b=(capture/name).read_bytes();result[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(capture/'terminal.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(code if code>=0 else 1)
