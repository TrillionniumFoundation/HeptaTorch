import json,os,subprocess,sys
from pathlib import Path
p=Path(sys.argv[1]);blocked=[]
def hook(event,args):
 if event.startswith('subprocess.'):
  blocked.append(event);raise RuntimeError('source-only permanent hook control')
sys.addaudithook(hook)
try:subprocess.run([sys.executable,'-c','raise AssertionError("must never execute")'],check=True)
except RuntimeError:pass
else:raise AssertionError('hook did not refuse attempted child')
with p.open('x') as f:f.write('ordinary source output\n')
assert len(blocked)==1
print(json.dumps({'permanent_hook_installed':True,'attempted_inner_child_rejected':True,'actual_created_mode':p.stat().st_mode&0o777}),flush=True)
