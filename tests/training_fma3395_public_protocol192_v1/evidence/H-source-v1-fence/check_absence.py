import json,os,pathlib,sys
original_job='1a28a34e4d4-774e-5f76'
roots=[pathlib.Path('/tmp/HeptaTorch-fma3395-public-protocol192-source-v1'),pathlib.Path('/tmp/HeptaTorch-fma3395-public-protocol192-source-admission-v1')]
before={str(p):p.exists() or p.is_symlink() for p in roots}
assert not any(before.values()),'original source or output path exists'
markers=[original_job.encode()]+[str(p).encode() for p in roots]
rows=[];unreadable=[];examined=0
for p in pathlib.Path('/proc').iterdir():
 if not p.name.isdecimal() or int(p.name)==os.getpid():continue
 try:
  if p.stat().st_uid!=os.getuid():continue
  raw=(p/'cmdline').read_bytes();examined+=1
 except FileNotFoundError:continue
 except ProcessLookupError:continue
 except PermissionError:
  unreadable.append(int(p.name));continue
 if any(marker in raw for marker in markers):rows.append(dict(pid=int(p.name),cmdline=raw.decode('utf-8','backslashreplace').split('\x00')))
after={str(p):p.exists() or p.is_symlink() for p in roots}
assert not unreadable and not rows and before==after,'old observable process or output is present'
print(json.dumps(dict(schema='heptatorch.ordinary-public192.launch-absence.v1',original_job=original_job,original_request_digest='9bc367afac4f939c715ad2525df902d5c1afcbe76cb554c299746b286e648213',historical_execution_outcome='unknown',official_future_fence_required=True,all_same_uid_cmdlines_read=examined,unreadable=unreadable,matching_processes=rows,paths_before=before,paths_after=after,application_executed=False,Torch_executed=False),sort_keys=True))
