import json,os
from pathlib import Path
answer={}
for q in ("/proc/loadavg","/proc/pressure/io","/proc/pressure/cpu","/proc/pressure/memory","/proc/meminfo"):
 try:answer[q]=Path(q).read_text()
 except OSError as e:answer[q]=str(e)
for pid in (1767333,1767342):
 answer[str(pid)]={}
 for name in ("stat","status","io","wchan","cmdline","cgroup"):
  p=Path("/proc")/str(pid)/name
  try:answer[str(pid)][name]=p.read_bytes().replace(b"\0",b" ").decode()
  except OSError as e:answer[str(pid)][name]=str(e)
for base in ("/","/data"):
 v=os.statvfs(base);answer[base+"_free"]=v.f_bavail*v.f_frsize
print(json.dumps(answer,sort_keys=True))
