"""Derive the NG535 restored-record auditor from the complete N435 auditor."""
from pathlib import Path
import hashlib,json
B=Path('/run/heptatorch-f64-clone-dirty-public-v1')
OLD=Path('/run/heptatorch-f64-clone-parent-public-v1')
P=B/'publisher'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 parent=(OLD/'publisher/verify_actual.py').read_bytes();text=parent.decode();edits=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count)
  text=text.replace(old,new);edits.append(dict(before=old,after=new,count=count))
 replace("f64_clone_parent_public_v1","f64_clone_dirty_public_v1")
 replace("actual-public-clone-v1","actual-public-clone-dirty-v1")
 replace("bytes=13783040,sha256='6035a774219f89be4a979812e636b1885abb78b3a6a20364cb5006e270cb4a81'","bytes=13795328,sha256='866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'")
 replace("bytes=11867580,sha256='4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5'","bytes=11882484,sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'")
 replace("bytes=13008559,sha256='72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8'","bytes=13023463,sha256='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235'")
 replace("('clone-matmul36',36)]","('clone-matmul36',36),('dirty32',32),('lifecycle22',22),('f64-controls4',4),('interactions42',42)]")
 replace("assert index['archive']==item['archive']","assert index['archive']==item['original_gzip']")
 replace("heptatorch.f64-clone-parent-public-build.actual.v1","heptatorch.f64-clone-dirty-public-build.actual.v1")
 replace("PASS_SOURCE_NATIVE_COLD_PAIR_AND_435_CASES","PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES")
 replace("actual['numerical_cases']==435","actual['numerical_cases']==535")
 replace("heptatorch.f64-clone-parent-public-build.profile.v1","heptatorch.f64-clone-dirty-public-build.profile.v1")
 replace("profile['full_functions']==3950 and len(profile['files'])==207 and len(profile['stages'])==5","profile['full_functions']==3951 and len(profile['files'])==242 and len(profile['stages'])==6")
 replace("len(actual['inputs'])==207","len(actual['inputs'])==242")
 replace("len(phase_names)==17","len(phase_names)==22")
 replace("d['external_calls']==32353","d['external_calls']==32382")
 replace("  d=json.loads(read('artifact-0/numerical-'+name+'/report.json',row['report']))","  report_name='receipt.json'if name in('lifecycle22','f64-controls4')else 'report.json'\n  d=json.loads(read('artifact-0/numerical-'+name+'/'+report_name,row['report']))")
 replace("  if n in(16,8,9,18,36):assert d['total']==d['passed']==n and d['native']==NATIVE","  if n in(16,8,9,18,36,32,42):assert d['total']==d['passed']==n and d['native']==NATIVE\n  elif n in(22,4):\n   assert d['total']==d['passed']==n\n   t=d['terminal'];assert t['exit_code']==0 and not t['timed_out'] and t['all_sources_unchanged'] and t['stderr']['bytes']==0\n   assert t['native_before']==t['native_after']==NATIVE\n   base='artifact-0/numerical-'+name\n   assert get(base+'/control/terminal.json')==t\n   assert get(base+'/control/sources-before.json')==get(base+'/control/sources-after.json')\n   for path,wanted in get(base+'/control/sources-before.json').items():input_file(path,wanted)\n   read(base+'/control/stdout.txt',t['stdout']);assert not read(base+'/control/stderr.txt',t['stderr'])\n   child=get(base+'/control/command.json');assert child['expected_cases']==n and child['outer_timeout_seconds']==1200 and child['argv'][1]=='-B'\n   nested=json.loads(read(base+'/actual/report.json',d['report']))\n   assert nested['status']=='PASS' and nested['passed']==nested['total']==len(nested['cases'])==n\n   assert all(r['status']=='PASS'for r in nested['cases']) and nested['sources_before']==nested['sources_after']\n   assert nested['native_before']==nested['native_after']==NATIVE")
 replace("  count+=n","  if name in('dirty32','interactions42'):\n   expected='artifact-1/'+('tools/current_runtime/f64_version_dirty_view_ad_v1/frozen-expected-matrix.json'if name=='dirty32'else 'tools/current_runtime/f64_clone_dirty_view_ad_v1/frozen-interactions42.json')\n   assert read('artifact-0/numerical-'+name+'/frozen-expected-matrix.json')==read(expected)\n   assert d['all_inputs_unchanged']\n   for path,wanted in d['sources'].items():input_file(path,wanted)\n  count+=n")
 replace("assert count==435","assert count==535")
 replace("heptatorch.f64-clone-parent-public.restored-actual-audit.v1","heptatorch.f64-clone-dirty-public.restored-actual-audit.v1")
 replace("source_inputs=207,fixed_inputs=69,source_phases=6","source_inputs=242,fixed_inputs=69,source_phases=7")
 replace("phases=17,numerical_cases=435","phases=22,numerical_cases=535")
 replace("archive=item['archive'],","archive=item['archive'],original_gzip=item['original_gzip'],raw_tar=item['raw_tar'],")
 after=text.encode();inverse=text
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['count'],e
  inverse=inverse.replace(e['after'],e['before'])
 assert inverse.encode()==parent
 compile(after,str(P/'verify_actual.py'),'exec')
 write(P/'verify_actual.py',after);write(P/'parent-verify-actual.py',parent)
 write(P/'actual-auditor-derivation.json',dict(before=pin(parent),after=pin(after),edits=edits,complete_inverse=True,native_executed=False))
 print(json.dumps(dict(status='PASS_COMPLETE_RESTORED_AUDITOR_DERIVATION',edits=len(edits),source=pin(after)),sort_keys=True))
if __name__=='__main__':main()

