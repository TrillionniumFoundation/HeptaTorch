import subprocess,time,json,hashlib,os
from pathlib import Path
root=Path('/workspace/library-files/heptatorch-execution-cp175/owner/strict-ci-checkout-independent-v1')
argv=['/usr/bin/python3','-I','-S','-B',str(root/'CHECK_INSTALLATION.py')]
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(root/'EXEC_REQUEST.json').write_text(json.dumps({'argv':argv,'remote_ref_mutation':False,'HIA_native_executed':False},sort_keys=True,indent=2)+'\n')
start=time.monotonic();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd='/',start_new_session=True);timed=False
try:o,e=p.communicate(timeout=20)
except subprocess.TimeoutExpired:timed=True;os.killpg(p.pid,9);o,e=p.communicate()
(root/'EXEC.stdout').write_bytes(o);(root/'EXEC.stderr').write_bytes(e)
terminal={'pid':p.pid,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-start,'stdout_EOF':True,'stderr_EOF':True,'timed_out':timed,'stdout':pin(o),'stderr':pin(e)}
(root/'EXEC_TERMINAL.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
print(json.dumps({'terminal':terminal,'stdout':o.decode(),'stderr':e.decode()}))
