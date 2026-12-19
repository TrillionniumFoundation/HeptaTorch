#!/usr/bin/env python3
"""Source-only strict-reader controls using labelled constructed parser records."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,subprocess,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):
 with p.open('x')as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--package',type=Path,required=True);a.add_argument('--reference',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a=a.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 package=a.package.resolve();raw=a.reference.read_bytes();need(pin(raw)==dict(bytes=171643,sha256='3d899fc986e4e2dcbaab3cb4276bcb47629dc9d0e1c2220397122c2035c116a5'),'complete actual24 reference input')
 for p in package.rglob('*.py'):ast.parse(p.read_bytes())
 help_result=subprocess.run([sys.executable,'-I','-S','-B',str(package/'compare.py'),'--help'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
 need(help_result.returncode==0 and help_result.stderr==b'','actual strict reader help')
 (a.output/'help.stdout').write_bytes(help_result.stdout);(a.output/'help.stderr').write_bytes(help_result.stderr)
 C=load(package/'compare.py','source_only_reshape_reader');C.source();sys.addaudithook(C.audit)
 reference=json.loads(raw);cases=json.loads((package/'cases.json').read_bytes())['cases'];image=dict(bytes=0,sha256='0'*64)
 # This fixture never represents an executed native image. It exercises parser
 # and comparison rejection rules with real fixed-reference snapshots only.
 rows=[];empty=dict(value=1,payload_hex='')
 for c in cases:
  i=c['index'];transport=dict(native=image.copy(),exit_code=0,stdout_EOF=True,stderr_EOF=True,stdin_closed_normally=True,only_public_protocol_used=True,process_memory_accessed=False,stderr=dict(bytes=0),stdout_after_final_response=dict(bytes=0))
  r=dict(index=i,case=copy.deepcopy(c),error=None,observations=[],cleanup=[],transport=transport,public_audit_before_release=empty.copy(),public_audit_after_release=empty.copy())
  if i<24:
   r.update(observations=copy.deepcopy(reference['rows'][i]['observations']),snapshots=c['expected_snapshot_count'],status='PASS_COMPLETE_PUBLIC_RESHAPE_OBSERVATION')
  else:
   r.update(status='PASS_EXACT_PUBLIC_REFUSAL',snapshots=0,refusal=dict(decoded_refusal=dict(status=c['expected_status'],rows=[]),opcodes=[96]if c['operation']=='legacy_query2'else[113]))
   if c['dtype']==4:
    t=copy.deepcopy(reference['rows'][0]['observations'][0]['tensor']);t['requires_grad']=c['requires_grad']
    r['before_refusal']=t;r['snapshots']=1
    if c['operation']!='stale':r['after_refusal']=copy.deepcopy(t);r['snapshots']+=1
  rows.append(r)
 fixture=dict(cases=36,rows=rows,snapshots=sum(r['snapshots']for r in rows),counts=dict(C.collections.Counter(r['status']for r in rows)))
 baseline=C.compare(fixture,reference,cases,image);need(baseline['difference_count']==0 and baseline['fields']==2240 and baseline['negative_atomic_fields']==126,'constructed parser fixture covers all declared cells')
 controls=C.negative_controls(fixture,reference,cases,image);need(len(controls)==21 and all(r['rejected']for r in controls),'all strict controls')
 additional=[]
 t=copy.deepcopy(reference['rows'][0]['observations'][0]['tensor']);x=copy.deepcopy(t);x['requires_grad']=0
 need(len(C.tensor_diff(0,'control',x,t))==1,'bool/int distinction is preserved');additional.append(dict(name='bool_is_not_integer',rejected=True))
 changed=copy.deepcopy(fixture);changed['rows'][0]['observations'][:2]=list(reversed(changed['rows'][0]['observations'][:2]));result=C.compare(changed,reference,cases,image)
 need(any(d['field']=='order'for d in result['differences']),'same-valued snapshots cannot hide stage/role reordering');additional.append(dict(name='equal_tensor_role_reordering',rejected=True))
 qnan=copy.deepcopy(reference['rows'][20]['observations'][0]['tensor']);changed=copy.deepcopy(qnan);changed['logical_hex']=format(int(changed['logical_hex'][:2],16)^1,'02x')+changed['logical_hex'][2:]
 need(len(C.tensor_diff(20,'control',changed,qnan))==1,'NaN words compare as exact public bytes');additional.append(dict(name='NaN_payload_not_normalized',rejected=True))
 inverses=[]
 for before,after,record in [('basis-ad84-compare.py','compare.py','comparison-whole-inverse.json'),('basis-raw_replay.py','raw_replay.py','raw-replay-inverse.json'),('basis-reference_recover.py','reference_recover.py','reference-reader-whole-inverse.json')]:
  old=(package/before).read_bytes();new=(package/after).read_bytes();d=json.loads((package/record).read_bytes());C.whole_inverse(old,new,d)
  for label,b,a1 in [('original-byte',old+b'\n',new),('derived-byte',old,new+b'\n')]:
   try:C.whole_inverse(b,a1,d)
   except ValueError:additional.append(dict(name=after+':'+label,rejected=True))
   else:raise ValueError('corrupted whole reader accepted')
  inverses.append(dict(original=pin(old),derived=pin(new),complete_edits=len(d['changes'])))
 old=(package/'basis-ad84-compare.py').read_text();new=(package/'compare.py').read_text();unchanged=[]
 for name in ['audit','need','pin','save','module','equal','tensor_diff']:
  nodes=[next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name==name)for s in [old,new]]
  need(ast.get_source_segment(old,nodes[0])==ast.get_source_segment(new,nodes[1])and ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'whole original comparison primitive '+name);unchanged.append(name)
 need(not C.EVENTS,'source-only checks attempt no native/Torch/network');C.source();need(a.reference.read_bytes()==raw,'actual fixed reference unchanged')
 report=dict(schema='heptatorch.reshape113.strict-reader.source-check.v1',status='PASS_STRICT_READER_SOURCE_AND_CONSTRUCTED_REJECTION_CONTROLS_ONLY',source_files=12,reference=pin(raw),whole_inverses=inverses,whole_original_comparison_primitives=unchanged,strict_comparison_controls=controls,additional_source_controls=additional,constructed_parser_fixture=True,constructed_image_has_no_real_file=True,constructed_fixture_never_published_as_native=True,reference_cases=24,reference_snapshots=160,reference_fields=2240,refusal_cases=12,refusal_atomic_fields=126,actual_help=dict(exit_code=help_result.returncode,timeout_seconds=30,stdout=pin(help_result.stdout),stderr=pin(help_result.stderr)),native_executed=False,Torch_executed=False,numerical_qualification_granted=False,raw_frame_replay_qualification_granted=False)
 save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in ['status','source_files','reference_cases','reference_snapshots','reference_fields','refusal_cases','refusal_atomic_fields','native_executed','Torch_executed','numerical_qualification_granted']},sort_keys=True))
if __name__=='__main__':main()
