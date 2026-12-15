import json
from pathlib import Path
root=Path("/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/hepta-runtime-job-1a279b746f2-10ced-1d6c8.service")
answer={}
for name in ("cpu.max","cpu.stat","cpu.pressure","io.stat","io.pressure","memory.current","memory.max","memory.events"):
 p=root/name
 try:answer[name]=p.read_text()
 except OSError as e:answer[name]=str(e)
print(json.dumps(answer,sort_keys=True))
