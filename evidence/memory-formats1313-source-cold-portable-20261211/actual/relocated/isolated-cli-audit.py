import json,os,runpy,sys
from pathlib import Path
blocked,allowed,log,probe,target=sys.argv[1:6]
args=sys.argv[6:];events=[];denied=[];active=True
prefix=os.path.abspath(sys.base_prefix)
def within(path,root):return path==root or path.startswith(root+os.sep)
def audit(event,args):
 if not active:return
 if event=="import"and (str(args[0])=="torch"or str(args[0]).startswith("torch.")):
  raise PermissionError("reference execution forbidden")
 if event=="open"and args and isinstance(args[0],(str,bytes)):
  text=os.fsdecode(args[0]);path=os.path.abspath(text)
  if within(path,blocked)and not within(path,allowed)and not within(path,prefix):
   denied.append(path);raise PermissionError("original task path forbidden: "+path)
  events.append(path)
sys.addaudithook(audit)
try:
 with open(probe,"rb")as stream:stream.read(1)
except PermissionError:pass
else:raise AssertionError("original physical source access was not denied")
sys.argv=[target]+args
try:runpy.run_path(target,run_name="__main__")
finally:
 active=False
 Path(log).write_text(json.dumps(dict(schema="relocated-python-file-open-audit-v1",blocked_task_root=blocked,allowed_build_root=allowed,python_prefix=prefix,denied=denied,allowed_open_events=events,native_system_calls_traced=False),sort_keys=True,indent=2)+"\n")
