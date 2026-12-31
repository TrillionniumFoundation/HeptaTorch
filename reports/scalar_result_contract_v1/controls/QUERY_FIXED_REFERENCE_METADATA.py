#!/usr/bin/env python3
"""Read one frozen metadata index and retain complete exact environment matches."""
import hashlib,json,os,stat,sys
from pathlib import Path
PYTHON=Path('/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12')
SOURCE=Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/full-suite-inventory-v1/EXACT_PIN_METADATA_MATCHES.json')
OUT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-metadata-query-v1')
EXPECTED_VERSION=(66306,81200880,20878272,1798263878599516439,1798263878599516439)
EXPECTED_SHA='d0d7c4373684911f08ced170d1c06085ebdf3365c08a8ee3c95eda074c088c8f'
PINS={
 'torch_wheel':'0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
 'python31216':'4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d',
 'r46_pip_install':'ce555e297279949a903bd5f4b9d0e7a288a7fef4308527f2eafac62d5ea8aa57',
 'r46_oracle_lock':'3f57416826a03a6a8a20b874ce916d7782ddb795913bb0fce0cfe7b2995e60e6',
 'original_complete_private_manifest':'3250acaa4e90090030f841b93af773bc5216a564acfc0ccb1313dcdb646ebe0a'}
def version(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def pin(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
python=pin(PYTHON);assert python=={'bytes':31062600,'sha256':PINS['python31216']}
assert version(SOURCE)==EXPECTED_VERSION
raw=SOURCE.read_bytes();assert len(raw)==EXPECTED_VERSION[2] and hashlib.sha256(raw).hexdigest()==EXPECTED_SHA
doc=json.loads(raw);del raw
matches=doc['matches'];assert isinstance(matches,dict)
exact={name:{'sha256':sha,'records':matches.get(sha,[])} for name,sha in PINS.items()}
selected=[]
suffixes=('.whl','pip-install.json','pytorch-install.json','pytorch-oracle-lock.json','complete-private-manifest.json','/torch/lib/libtorch_cpu.so')
for sha,rows in matches.items():
 assert isinstance(rows,list)
 for row in rows:
  path=row.get('path','')
  if isinstance(path,str) and path.endswith(suffixes):
   selected.append({'match_sha256':sha,'complete_record':row})
assert version(SOURCE)==EXPECTED_VERSION and pin(SOURCE)=={'bytes':EXPECTED_VERSION[2],'sha256':EXPECTED_SHA}
assert pin(PYTHON)==python
report={'schema':'heptatorch.scalar-result.fixed-reference-metadata-query.v1',
 'source':{'path':str(SOURCE),'bytes':EXPECTED_VERSION[2],'sha256':EXPECTED_SHA,'physical_version':EXPECTED_VERSION},
 'python':python,'source_top_level_keys':sorted(doc),'all_match_hashes_visited':len(matches),
 'exact_pin_queries':exact,'all_named_environment_matches':selected,'selected_records':len(selected),
 'selection_truncated':False,'Torch_executed':False,'native_executed':False,'physical_environment_admitted':False}
out=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();assert len(out)<=16777216
OUT.mkdir(parents=True,exist_ok=False);(OUT/'REPORT.json').write_bytes(out)
print(json.dumps({'output':str(OUT/'REPORT.json'),'bytes':len(out),'sha256':hashlib.sha256(out).hexdigest(),
 'exact_counts':{k:len(v['records']) for k,v in exact.items()},'selected_records':len(selected),'Torch_executed':False}),flush=True)
