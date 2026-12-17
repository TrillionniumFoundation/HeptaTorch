import hashlib,json,os,time
from pathlib import Path
ROOT=Path('/tmp/heptatorch-original131-git-readonly-progress-c10d-v1')
ROOT.mkdir(exist_ok=False)
todo=[3646908];rows=[];seen=set()
while todo:
    pid=todo.pop(0)
    if pid in seen:continue
    if len(seen)>=128:raise RuntimeError('bounded original job process tree')
    seen.add(pid);base=Path('/proc')/str(pid)
    try:
        before=(base/'stat').read_text()
        status=(base/'status').read_text()
        children=(base/'task'/str(pid)/'children').read_text()
        wchan=(base/'wchan').read_text()
        after=(base/'stat').read_text()
        a=before.rsplit(')',1)[1].split();b=after.rsplit(')',1)[1].split()
        if a[19]!=b[19]:raise RuntimeError('process identity changed')
        row=dict(pid=pid,start_ticks=int(a[19]),state=a[0],parent_pid=int(a[1]),
          user_ticks=int(a[11]),system_ticks=int(a[12]),wchan=wchan,
          children=[int(x)for x in children.split()],raw_stat_before=before,raw_stat_after=after,
          memory=[x for x in status.splitlines()if x.startswith(('VmPeak:','VmSize:','VmRSS:','Threads:'))])
        todo.extend(row['children']);rows.append(row)
    except FileNotFoundError:rows.append(dict(pid=pid,disappeared_during_read=True))
value=dict(scope='read only original Git preservation job process tree; no argv/environment/credentials read',
  root_pid=3646908,clock_ticks=os.sysconf('SC_CLK_TCK'),uptime=Path('/proc/uptime').read_text(),processes=rows,
  numerical_executed=False,git_push_restarted=False,signals_sent=False)
raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
with (ROOT/'report.json').open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps(value,sort_keys=True))
