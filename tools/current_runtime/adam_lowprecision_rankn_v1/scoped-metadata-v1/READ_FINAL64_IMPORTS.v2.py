#!/usr/bin/env python3
"""Read fixed full source; no compiler, linker, model, or native execution."""
import hashlib,json,resource,signal,time,types
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(q):return (json.dumps(q,sort_keys=True,indent=2)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();start=time.monotonic()
 ep=ROOT/'actual-source-v4/result/ENTRY.py';raw=ep.read_bytes();assert pin(raw)==dict(bytes=11421,sha256='a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73')
 E=types.ModuleType('fixed_original_entry');E.__file__=str(ep);exec(compile(raw,str(ep),'exec'),E.__dict__)
 ctx=E.load(ROOT/'actual-source-v4/result/package');B=ctx['builder'];rows=[];names=set();targets=set();import_targets=set();definition_sites={}
 for path,body in sorted(ctx['data'].items()):
  if '/source/units/'not in path or not path.endswith('.hepta'):continue
  p=B.parse_source(body,unit=True);all_calls=[t.decode()for t in B.CALL.findall(body)];import_calls=[t for t in all_calls if t in p['imports']]
  for n,b in p['definitions'].items():definition_sites.setdefault(n,[]).append(dict(unit=path,exported=n in p['exports'],body=pin(b)))
  names.update(p['definitions']);targets.update(all_calls);import_targets.update(p['imports'])
  rows.append(dict(path=path,content=pin(body),definitions=len(p['definitions']),imports=len(p['imports']),declarations=len(p['signatures']),exports=len(p['exports']),blocks=p['blocks'],instructions=p['instructions'],call_instructions=len(all_calls),imported_call_instructions=len(import_calls),imported_targets=sorted(p['imports'])))
 assert len(rows)==64;assert all(sum(x['exported']for x in sites)<=1 for sites in definition_sites.values());E.recheck(ctx);assert ep.read_bytes()==raw
 report=dict(schema='heptatorch.scoped-metadata.complete64-import-census.v1',status='PASS_COMPLETE64_SOURCE_CENSUS',profile=pin(ctx['data']['PROFILE.json']),runtime=pin(ctx['data']['source82/tools/current_runtime/source/runtime.hepta']),units=rows,totals={k:sum(r[k]for r in rows)for k in('definitions','imports','declarations','exports','blocks','instructions','call_instructions','imported_call_instructions')},unique_definitions=len(names),repeated_private_helper_names={n:sites for n,sites in sorted(definition_sites.items())if len(sites)>1},unique_called_targets=len(targets),unique_imported_targets=len(import_targets),limits=dict(CPU=10,wall=15,AS=268435456),original14_limits=B.LIMITS,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,all113_source_inputs_reread=True,native_VM_Torch_executed=False)
 assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
 out=ROOT/'FINAL64_IMPORT_CENSUS.v2.json';data=enc(report)
 with out.open('xb')as f:assert f.write(data)==len(data)
 assert out.read_bytes()==data;print(json.dumps({k:report[k]for k in('status','totals','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
