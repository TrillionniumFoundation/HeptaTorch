import hashlib,json,pathlib,subprocess,sys,time
root=pathlib.Path('/tmp/heptatorch-root-joint3444-v1')
e=root/'execution-v1';e.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(root/'repository/tools/current_runtime/joint_adam_ce3444_v1/compose.py'),'--parent','/tmp/heptatorch-owned-rankn-adam3427/parent3427.hepta','--repository',str(root/'repository'),'--output',str(root/'source-v1')]
(e/'request.json').write_text(json.dumps({'argv':argv,'timeout_seconds':180},indent=2)+'\n')
started=time.monotonic()
r=subprocess.run(argv,capture_output=True,timeout=180)
(e/'stdout.txt').write_bytes(r.stdout);(e/'stderr.txt').write_bytes(r.stderr)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
terminal=dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True,native_executed=False)
(e/'terminal.json').write_text(json.dumps(terminal,indent=2)+'\n')
sys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);print(json.dumps(terminal),flush=True)
raise SystemExit(r.returncode)
