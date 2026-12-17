import hashlib,json,os,pathlib,stat
paths=[
"/tmp/HeptaTorch-current3147-sgd-saved-native-v1",
"/tmp/HeptaTorch-current3146-sgd-saved-whole-raw-replay-v1",
"/tmp/HeptaTorch-current3146-whole-raw-replay-v1.py"]
markers=[x.encode() for x in paths]
def census():
 matches=[];denied=[];examined=0
 for p in sorted(pathlib.Path("/proc").iterdir(),key=lambda x:x.name):
  if not p.name.isdecimal() or int(p.name)==os.getpid():continue
  try:
   a=(p/"stat").read_bytes();cmd=(p/"cmdline").read_bytes();b=(p/"stat").read_bytes()
  except (FileNotFoundError,ProcessLookupError):continue
  except PermissionError:denied.append(int(p.name));continue
  sa=a.rsplit(b")",1)[1].split()[19];sb=b.rsplit(b")",1)[1].split()[19]
  if sa!=sb:continue
  examined+=1
  if any(x in cmd for x in markers):matches.append(dict(pid=int(p.name),start_ticks=int(sa),command=cmd.replace(b"\0",b" ").decode(errors="replace"),command_sha256=hashlib.sha256(cmd).hexdigest()))
 return dict(examined=examined,matches=matches,permission_denied=denied)
def outputs():
 out=[]
 for s in paths:
  p=pathlib.Path(s)
  try:v=p.lstat()
  except FileNotFoundError:out.append(dict(path=s,exists=False));continue
  out.append(dict(path=s,exists=True,mode=stat.S_IMODE(v.st_mode),device=v.st_dev,inode=v.st_ino,bytes=v.st_size))
 return out
before=outputs();first=census();second=census();after=outputs()
result=dict(schema="heptatorch.sgd56.future-fence-readonly-census.v1",before=before,first=first,second=second,after=after,historical_execution_outcome="unknown",no_workload_started=True,no_signals_sent=True)
print(json.dumps(result,sort_keys=True),flush=True)
assert before==after and all(not x["exists"] for x in before),"existing output retained; do not start replacement"
assert not first["matches"] and not second["matches"] and not first["permission_denied"] and not second["permission_denied"],"complete current quiescence not established"
