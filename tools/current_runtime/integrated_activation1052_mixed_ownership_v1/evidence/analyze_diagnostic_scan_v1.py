#!/usr/bin/env python3
"""Purely classify all 70 unchanged-gate failures from the actual244 diagnostic."""
from pathlib import Path
from collections import Counter
import hashlib,importlib.util,json,lzma,re,struct,sys,traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
BASE=ROOT.parent/'mixed1052'
DIRECTORY=BASE/'ownership-v1-diagnostic244'
OUTCOMES="13a709d2ba5d3b0d51ad8516c22a7f19022416b85d91cdb7bb700d9ee32f67f3"
REFERENCE="260805a0fe5436e4c85a59e0f5962417ccef2643fac26baea9dcce11d9cc3bdb"
FILES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 before=path.stat();raw=path.read_bytes();after=path.stat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert not path.is_symlink() and before.st_nlink==1 and key(before)==key(after)
 digest=sha(raw);assert expected is None or digest==expected
 FILES[str(path)]={'bytes':len(raw),'sha256':digest}
 return raw
def load(path,name,expected):
 raw=read(path,expected);spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
 return m
def frames(raw,tag):
 offset=0;rows=[]
 while offset<len(raw):
  assert raw[offset:offset+8]==tag
  n=struct.unpack_from('<Q',raw,offset+8)[0]
  assert n<=len(raw)-offset-16
  rows.append(raw[offset+16:offset+16+n]);offset+=16+n
 assert offset==len(raw)
 return rows
def check(compare,actual,expected,label):
 counters=dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,max_absolute_error=0.0,max_relative_error=0.0)
 try:
  compare(actual,expected,label,counters)
  return dict(status="PASS_ORIGINAL_NUMERIC_PREDICATES",counters=counters)
 except Exception:
  return dict(status="FAIL_ORIGINAL_NUMERIC_PREDICATES",counters=counters,error=traceback.format_exc())
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12) and 'torch' not in sys.modules
 q=load(ROOT/'tools/current_runtime/empty_saved_view_lifetime/qualify.py','mixed_census_pure_owners','9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7')
 ctx=q.helpers()
 comp=load(ROOT/'tools/current_runtime/tanhshrink_f32/qualify_main.py','mixed_census_frozen_comparator','2ab928a2d86725875e046728fb0c6b9313854cae3c8c74d147ce1733dffab892')
 outcomes=[json.loads(x) for x in read(DIRECTORY/'outcomes.jsonl',OUTCOMES).splitlines()]
 references=[json.loads(x) for x in read(DIRECTORY/'reference.jsonl',REFERENCE).splitlines()]
 assert len(outcomes)==len(references)==244
 rows=[]
 for outcome,reference in zip(outcomes,references):
  assert outcome['original_index']==reference['spec']['index']
  if outcome['error'] is None:continue
  label=outcome['error'].strip().splitlines()[-1].split('metadata: gradient-')[-1]
  assert label in reference['expected']['rounds'][0]['gradients']
  process=outcome['process'];n=DIRECTORY/process['path']
  events=[json.loads(x) for x in read(n/'owner-events.jsonl',process['owner_events_sha256']).splitlines()]
  responses=frames(read(n/'responses.frames.bin',process['responses_sha256']),b'HTOWNS01')
  requests=frames(read(n/'requests.frames.bin',process['requests_sha256']),b'HTOWNR01')
  assert len(responses)==len(requests)==len(events)==process['frames']
  event=events[-2];assert event['frame']==process['frames']-1 and events[-1]['phase']=='terminal-owner-audit'
  roundno=int(re.search(r'backward-([12])$',event['phase'])[1])
  expected=reference['expected']['rounds'][roundno-1]['gradients'][label]
  status,parsed=ctx['wire'].parse(responses[-2])
  assert status==0 and len(parsed)==1
  assert responses[-2][32:40]==struct.pack('<Q',13)
  words=struct.unpack('<16Q',parsed[0]['payload'])
  meta=dict(rank=words[0],numel=words[1],requires_grad=words[2],shape=list(words[3:7]),strides=list(words[7:11]),storage_id=words[11],version_id=words[12],version=words[13],storage_offset=words[14],storage_bytes=words[15])
  simple=dict(meta,shape=meta['shape'][:meta['rank']],strides=meta['strides'][:meta['rank']])
  wanted={k:v for k,v in expected.items() if k not in ('logical_hex','physical_hex')};wanted['rank']=len(wanted['shape'])
  diff={k:dict(actual=simple[k],expected=v) for k,v in wanted.items() if simple[k]!=v}
  assert diff
  ref=event['after'];packed=read(DIRECTORY/ref['path'],ref['compressed_sha256'])
  owner=lzma.decompress(packed);assert len(owner)==ref['bytes'] and sha(owner)==ref['sha256']
  class Recorded:
   def owner(self):return dict(pointer=ref['pointer'],length=ref['length'],live=ref['live'],bytes=owner)
  physical,node=ctx['prod'].physical(Recorded(),ctx['Memory'],parsed[0]['value'],meta)
  assert node[72]==0 and len(physical)==meta['storage_bytes']
  logical=[]
  for index in range(meta['numel']):
   remainder=index;offset=meta['storage_offset']
   for axis in reversed(range(meta['rank'])):
    coordinate=remainder%meta['shape'][axis];remainder//=meta['shape'][axis]
    offset+=coordinate*meta['strides'][axis]*4
   assert offset>=0 and offset+4<=len(physical)
   logical.append(physical[offset:offset+4])
  logical=b''.join(logical)
  row=dict(ordinal=outcome['ordinal'],index=outcome['original_index'],graph=outcome['graph'],geometry=outcome['geometry'],
   round=roundno,label=label,metadata_differences=diff,actual=simple,expected=wanted,
   actual_physical_hex=physical.hex(),actual_logical_hex=logical.hex(),
   expected_physical_hex=expected['physical_hex'],expected_logical_hex=expected['logical_hex'],
   physical=check(comp.compare,physical,bytes.fromhex(expected['physical_hex']),'recorded-census-physical'),
   logical=check(comp.compare,logical,bytes.fromhex(expected['logical_hex']),'recorded-census-logical'),
   source_process=process,source_frame=event['frame'],owner=ref,qualification_transferred=False)
  rows.append(row)
 assert len(rows)==70
 classes=Counter()
 for row in rows:
  signature=json.dumps(row['metadata_differences'],sort_keys=True)
  classes[signature]+=1
 result=dict(schema='heptatorch.integrated1052-mixed.recorded-diagnostic-analysis.v1',
  status='COMPLETE_RECORDED_FAILURE_CLASSIFICATION',actual_census_cases=244,
  original_full_gate_passes=174,original_full_gate_failures=70,metadata_classes=dict(classes),
  physical_numeric_failures=sum(x['physical']['status'].startswith('FAIL') for x in rows),
  logical_numeric_failures=sum(x['logical']['status'].startswith('FAIL') for x in rows),
  source_outcomes_sha256=OUTCOMES,source_reference_sha256=REFERENCE,
  rows=rows,read_files=FILES,native_execution_performed=False,Torch_executed=False,
  qualification_transferred=False,full_pytorch_rewrite_complete=False)
 out=BASE/'ownership-v1-diagnostic-analysis.json'
 with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
 compact={k:v for k,v in result.items() if k not in ('rows','read_files')}
 compact.update(report_sha256=sha(out.read_bytes()),report_bytes=out.stat().st_size,
  failing_cases=[{k:row[k] for k in ('index','graph','geometry','round','label','metadata_differences')} for row in rows])
 summary=BASE/'ownership-v1-diagnostic-analysis-summary.json'
 with summary.open('x') as f:json.dump(compact,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
 print(json.dumps(compact,sort_keys=True),flush=True)
if __name__=='__main__':main()
