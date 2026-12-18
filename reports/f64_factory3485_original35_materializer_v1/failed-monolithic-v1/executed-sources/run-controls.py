import hashlib,json,os,pathlib,signal,subprocess,sys,time
root=pathlib.Path(__file__).resolve().parent
out=root/'control-run-v1';out.mkdir(exist_ok=False)
args=[sys.executable,'-I','-S','-B',str(root/'repository/tests/f64_factory3485_original35_materializer_v1/controls.py'),
 '--repository',str(root/'repository'),'--source','/tmp/heptatorch-f64-factory3485-argument-c10d-v1/candidate-v2/aggregate3485-argument-rank.hepta',
 '--canonical','/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/original/tools/current_runtime/source/runtime.hepta','--output',str(out/'actual')]
request=dict(argv=args,cwd=str(root),timeout_seconds=300,purpose='ordinary Python source/control execution only',native=False,Torch=False)
(out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
start=time.monotonic();timeout=False
with (out/'stdout.txt').open('xb') as stdout,(out/'stderr.txt').open('xb') as stderr:
 p=subprocess.Popen(args,cwd=root,stdout=stdout,stderr=stderr,start_new_session=True)
 try:code=p.wait(timeout=300)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(p.pid,signal.SIGKILL);code=p.wait()
terminal=dict(returncode=code,timed_out=timeout,seconds=time.monotonic()-start,stdout_eof=True,stderr_eof=True,
 stdout={'bytes':(out/'stdout.txt').stat().st_size,'sha256':hashlib.sha256((out/'stdout.txt').read_bytes()).hexdigest()},
 stderr={'bytes':(out/'stderr.txt').stat().st_size,'sha256':hashlib.sha256((out/'stderr.txt').read_bytes()).hexdigest()},
 native_executed=False,Torch_executed=False,synthetic_profile_used=False)
(out/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
print(json.dumps(terminal,sort_keys=True));sys.exit(code)
