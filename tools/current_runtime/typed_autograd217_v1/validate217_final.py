#!/usr/bin/env python3
"""Whole-source/inverse/parser verification only; no product execution."""
from pathlib import Path
import hashlib,json,re,importlib.util
ROOT=Path(__file__).resolve().parent

def pin(b):
 if isinstance(b,str): b=b.encode()
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}

def main():
 names=['parent2019.hepta','candidate217.hepta','whole-derivation.json','generate217.py','model217.py','model217_controls.py','origin-parser/build_portable.py','origin-parser/partition_portable.py','origin-parser/rng03.hepta','origin-model/owners.hepta']
 inputs={n:(ROOT/n).read_bytes()for n in names}
 old=inputs['parent2019.hepta'];new=inputs['candidate217.hepta'];d=json.loads(inputs['whole-derivation.json'])
 assert pin(old)==d['parent'] and pin(new)==d['candidate']
 def funcs(raw):
  matches=list(re.finditer(rb'^fn ([^(]+)\(.*?^end\n',raw,re.M|re.S))
  assert len({m[1]for m in matches})==len(matches)
  return {m[1].decode():m[0]for m in matches}
 before,after=funcs(old),funcs(new)
 assert len(before)==2019 and len(after)==2037
 changed=d['changed'];added=d['added'];assert len(changed)==6 and len(added)==18
 assert set(after)==set(before)|{x['name']for x in added}
 for row in changed:
  assert before[row['name']]==row['before'].encode() and after[row['name']]==row['after'].encode()
  assert pin(row['before'])==row['before_pin'] and pin(row['after'])==row['after_pin']
 for row in added:
  assert after[row['name']]==row['text'].encode()
  assert pin(row['text'])=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
 untouched=set(before)-{x['name']for x in changed}
 assert len(untouched)==2013 and all(before[n]==after[n]for n in untouched)
 assert {x['name']for x in d['unchanged_functions']}==untouched
 for row in d['unchanged_functions']:
  assert pin(before[row['name']])=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
 inv=new;suffix=''.join(x['text']for x in added).encode();assert inv.endswith(suffix);inv=inv[:-len(suffix)]
 for row in reversed(changed):
  a,b=row['after'].encode(),row['before'].encode();assert inv.count(a)==1;inv=inv.replace(a,b,1)
 assert inv==old
 fwd=old
 for row in changed:
  a,b=row['before'].encode(),row['after'].encode();assert fwd.count(a)==1;fwd=fwd.replace(a,b,1)
 assert fwd+suffix==new
 spec=importlib.util.spec_from_file_location('autograd217_original_partition',ROOT/'origin-parser/partition_portable.py')
 part=importlib.util.module_from_spec(spec);spec.loader.exec_module(part)
 parsed=part.build.parse_source(new)
 units=part.partition(new,inputs['origin-parser/rng03.hepta'],inputs['origin-model/owners.hepta'],'hiaauto217')
 summaries=[]
 for name,raw in units:
  u=part.build.parse_source(raw,unit=True)
  summaries.append({'name':name,**pin(raw),'functions':u['functions'],'blocks':u['blocks'],'instructions':u['instructions']})
 assert parsed['functions']==2037 and len(units)==37
 for n,b in inputs.items():assert (ROOT/n).read_bytes()==b,'input changed '+n
 report={'schema':'heptatorch.typed-autograd217.final-source-validation.v1','status':'PASS_SOURCE_ONLY','inputs':{n:pin(b)for n,b in inputs.items()},'parent_functions':2019,'candidate_functions':2037,'added':18,'changed':6,'unchanged':2013,'whole_forward_inverse':True,'parser':{k:parsed[k]for k in ('functions','blocks','instructions')},'unit_count':len(units),'units':summaries,'compiler_executed':False,'native_executed':False,'Torch_executed':False}
 out=ROOT/'partition-local-final.json';raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 if out.exists(): assert out.read_bytes()==raw
 else: out.write_bytes(raw)
 print(json.dumps({'status':report['status'],'candidate':pin(new),'functions':2037,'unit_count':len(units),'report':pin(raw)}))

if __name__=='__main__':main()
