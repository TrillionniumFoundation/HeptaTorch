from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import subprocess,json,hashlib,time
N=Path('/tmp/HeptaTorch-common2764-native-only-20261216-v1')
O=N/'official-alternate-range-diagnostic-v1';assert not O.exists();O.mkdir()
plan=json.loads((N/'complete23-plan.json').read_bytes())
stage=next(s for s in plan['stages'] if s['name']=='read-official-wheel-download')
urls=[x for x in stage['argv'] if x.startswith('https://')]
assert len(urls)==1
u=urlsplit(urls[0]);assert u.hostname=='download-r2.pytorch.org' and u.path.endswith('torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl')
url=urlunsplit((u.scheme,'download.pytorch.org',u.path,u.query,u.fragment))
argv=['/usr/bin/curl','--silent','--show-error','--fail','--location','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','35','--range','0-1048575','--max-filesize','1048576','--dump-header',str(O/'headers.txt'),'--output',str(O/'partial.bin'),'--write-out','%{json}',url]
(O/'request.json').write_text(json.dumps(dict(argv=argv,diagnostic_only=True,original_plan_stage=stage,original_frozen_URL_modified=False),sort_keys=True,indent=2)+'\n')
start=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45)
(O/'stdout').write_bytes(p.stdout);(O/'stderr').write_bytes(p.stderr)
f=O/'partial.bin';raw=f.read_bytes() if f.exists() else b''
assert len(raw)<=1048576
r=dict(status='COMPLETE_BOUNDED_ALTERNATE_OFFICIAL_RANGE_OBSERVATION',argv=argv,exit_code=p.returncode,
elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,
stdout=dict(bytes=len(p.stdout),sha256=hashlib.sha256(p.stdout).hexdigest()),stderr=dict(bytes=len(p.stderr),sha256=hashlib.sha256(p.stderr).hexdigest()),
range_bytes=len(raw),range_sha256=hashlib.sha256(raw).hexdigest(),whole_wheel_downloaded=False,
original_fixed_URL_or_gate_modified=False,native_executed=False,Torch_executed=False)
(O/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True))
