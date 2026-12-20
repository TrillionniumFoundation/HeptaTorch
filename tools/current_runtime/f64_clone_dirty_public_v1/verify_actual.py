"""Audit the complete restored new public run without executing native code."""
from pathlib import Path
import argparse,hashlib,json,stat,struct,sys
NS='tools/current_runtime/f64_clone_dirty_public_v1'
E='evidence/actual-public-clone-dirty-v1'
NATIVE=dict(bytes=13795328,sha256='866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac')
SOURCE=dict(bytes=11882484,sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
FULL=dict(bytes=13023463,sha256='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235')
MATRICES=[('strided16',16),('permutation8',8),('binary9',9),('regressions260',260),('f64-lifecycle52',52),('matmul18',18),('clone36',36),('clone-matmul36',36),('dirty32',32),('lifecycle22',22),('f64-controls4',4),('interactions42',42)]
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def safe(name):
 p=Path(name);assert not p.is_absolute() and '..'not in p.parts and p.parts
 return p
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
 p.add_argument('--restored',type=Path,required=True)
 p.add_argument('--report',type=Path)
 a=p.parse_args();package=a.package.resolve(strict=True);root=a.restored.resolve(strict=True)
 transfer=json.loads((package/E/'archive-transfer.json').read_bytes())
 assert len(transfer['archives'])==1
 item=transfer['archives'][0]
 index_raw=(package/safe(item['index_path'])).read_bytes();assert pin(index_raw)==item['index']
 index=json.loads(index_raw)
 assert index['archive']==item['original_gzip'] and index['process_success'] and index['complete_member_readback']
 rows={r['path']:r for r in index['members']};mapping={r['source']:r['path']for r in index['members']}
 assert len(rows)==len(mapping)==len(index['members'])==item['member_count']
 verified=set()
 def read(name,want=None):
  row=rows[name];path=root/safe(name);st=path.lstat()
  assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==row['mode']
  raw=path.read_bytes();assert pin(raw)=={k:row[k]for k in('bytes','sha256')}
  if want is not None:assert pin(raw)=={k:want[k]for k in('bytes','sha256')},name
  verified.add(name);return raw
 def get(name):return json.loads(read(name))
 def input_file(original,want):
  name=mapping[original];raw=read(name,want)
  if 'physical'in want:
   q=want['physical'];r=rows[name]['physical']
   assert len(q)==7 and q[3]==1 and stat.S_ISREG(q[2])
   assert [q[0],q[1],q[4],q[5],q[6],stat.S_IMODE(q[2])]==r
  return raw
 def inputs(d):
  for original,want in d['inputs'].items():input_file(original,want)
 def receipt(r,control):
  assert r['started'] and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF']
  assert r['stderr_bytes']==0 and not r.get('timed_out',False)
  assert not r['forced_cleanup'] and not r['cleanup_errors'] and not r['running_descendants_after_cleanup']
  assert r['argv'][1:4]==['-I','-S','-B']
  assert get(control+'/runner.json')==r
  assert pin(read(control+'/runner.stdout'))==dict(bytes=r['stdout_bytes'],sha256=r['stdout_sha256'])
  assert pin(read(control+'/runner.stderr'))==dict(bytes=0,sha256=r['stderr_sha256'])
  request=get(control+'/request.json')
  assert request['argv']==r['argv'] and request['timeout_seconds']==r['timeout_seconds']
 outer=get('control/runner.json');receipt(outer,'control')
 assert outer['timeout_seconds']==4980
 terminal=get('control/terminal.json');assert terminal['receipt']==outer and terminal['all_inputs_unchanged']
 request=get('artifact-0/request.json')
 actual=get('artifact-0/report.json')
 assert actual['schema']=='heptatorch.f64-clone-dirty-public-build.actual.v1'
 assert actual['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES'
 assert actual['source']==SOURCE and actual['full_source']==FULL and actual['native']==NATIVE
 assert actual['numeric_tests_executed'] and actual['numerical_cases']==535
 assert actual['all_inputs_unchanged'] and not actual['old_physical_qualification_transferred']
 assert not actual['default_runtime_promoted'] and not actual['full_pytorch_rewrite_complete']
 assert actual['units_per_build']==31 and actual['tool_processes']==64 and actual['compared_native_products']==34
 profile_raw=read('artifact-1/'+NS+'/profile.json',actual['profile'])
 profile=json.loads(profile_raw)
 assert profile['schema']=='heptatorch.f64-clone-dirty-public-build.profile.v1'
 assert profile['native']==NATIVE and profile['projected_source']==SOURCE and profile['full_source']==FULL
 assert profile['full_functions']==3951 and len(profile['files'])==242 and len(profile['stages'])==6
 assert request['profile']==actual['profile'] and request['inputs']==actual['inputs'] and request['workers']==4
 assert request['original_native_phase_timeout_seconds']==1200 and request['per_tool_timeout_seconds']==120
 assert request['outer_native_cleanup_budget_seconds']==60
 assert len(actual['inputs'])==242
 for row in profile['files']:
  raw=read('artifact-1/'+row['path'],row)
  original=str(Path(request['repository'])/safe(row['path']))
  assert input_file(original,actual['inputs'][original])==raw
 old=read('artifact-1/'+NS+'/parent-run.py')
 new=read('artifact-1/'+NS+'/run.py')
 derivative=get('artifact-1/'+NS+'/entry-derivation.json')
 assert pin(old)==derivative['before'] and pin(new)==derivative['after'] and derivative['complete_inverse']
 text=old.decode()
 for before,after in derivative['edits']:
  assert text.count(before)==1;text=text.replace(before,after,1)
 assert text.encode()==new
 for before,after in reversed(derivative['edits']):
  assert text.count(after)==1;text=text.replace(after,before,1)
 assert text.encode()==old
 prep=get('artifact-3/derivation-result.json')
 assert prep['fixed_input_count']==len(prep['fixed_inputs'])==69
 for row in prep['fixed_inputs']:read('artifact-2/'+row['path'],row)
 contract=get('artifact-1/tools/current_runtime/f64_detach_owner_v1/baseline-contract.json')
 limits=contract['limits'];assert len(limits)==14 and actual['original_limits']==limits
 read('artifact-2/basis/runtime.hepta',profile['basis_projected_source'])
 read('artifact-2/basis/heptatorch',profile['basis_native'])
 read('artifact-2/full-aggregate.hepta',profile['basis_full_source'])
 phase_names=['source']+['source-'+r['name']for r in profile['stages']]+['native-first','native-second','pair-readback']+[n for n,c in MATRICES]
 assert len(phase_names)==22 and [p['name']for p in actual['phases']]==phase_names
 for phase in actual['phases']:
  r=phase['receipt'];name=phase['name'];receipt(r,'artifact-0/'+name+'-control')
  assert r['timeout_seconds']==(1260 if name in('native-first','native-second')else 1200)
 stages=[dict(name='integrated',source=profile['integrated_parent']['source'],full_source=profile['integrated_parent']['full_source'],full_functions=3940,projected_functions=3736),*profile['stages']]
 for stage in stages:
  base='artifact-0/source-'+stage['name'];d=get(base+'/source-report.json')
  assert d['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
  assert d['source']==stage['source'] and d['full_source']==stage['full_source']
  assert d['full_functions']==stage['full_functions'] and d['projected_functions']==stage['projected_functions']
  assert d['complete_source_inverses'] and d['all_unchanged_bodies_preserved']
  assert not d['original_functions_removed'] and not d['native_executed'] and not d['old_physical_qualification_transferred']
  assert d['limits']==limits and d['original_unit_count']==d['current_unit_count']==31
  read(base+'/runtime.hepta',d['source']);read(base+'/full-aggregate.hepta',d['full_source']);inputs(d)
  manifest=get(base+'/manifest.json');assert len(manifest['units'])==31
  for u in manifest['units']:assert pin(read(base+'/'+u['path']))['sha256']==u['sha256']
 pair_raw=read('artifact-0/paired-readback.json',actual['paired_report']);pair=json.loads(pair_raw)
 assert pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR' and pair['source']==SOURCE and pair['full_source']==FULL and pair['native']==NATIVE
 assert pair['units_per_build']==31 and pair['tool_processes']==64
 assert pair['compared_native_products']==len(pair['products'])==34 and pair['complete_link_requests_reconstructed']==2
 assert pair['limits']==limits and not pair['native_or_Torch_executed_by_reader']
 inputs(pair)
 builds=[]
 for name in('native-first','native-second'):
  base='artifact-0/'+name;d=get(base+'/report.json');builds.append(d)
  assert d['status']=='PASS_NATIVE_COLD_BUILD_ONLY' and d['units']==31 and d['tool_processes']==32
  assert not d['object_reuse'] and d['all_inputs_unchanged'] and not d['old_physical_qualification_transferred']
  assert d['phase_timeout_seconds']==1200 and d['per_tool_timeout_seconds']==120 and d['elapsed_seconds']<=1200
  assert d['source']==SOURCE and d['full_source']==FULL and d['native']==NATIVE and d['limits']==limits
  assert d['external_calls']==32382 and len(d['processes'])==32
  inputs(d);manifest=get(base+'/manifest.json');assert len(manifest['units'])==31
  objects=[]
  for u,r in zip(manifest['units'],d['processes'][:-1]):
   assert u['name']==r['name'];raw=input_file(r['input_path'],r['input']);assert pin(raw)['sha256']==u['sha256']
   obj=read(base+'/objects/'+r['name']+'.o',r['stdout']);objects.append(obj)
   assert r['exit_code']==0 and not r['timed_out'] and r['stdout_eof'] and r['stderr_eof'] and r['process_stopped']
   assert not read(base+'/processes/'+r['name']+'/stderr',r['stderr'])
  link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
  last=d['processes'][-1]
  assert last['name']=='heptatorch' and last['exit_code']==0 and not last['timed_out'] and last['process_stopped'] and last['stdout_eof'] and last['stderr_eof']
  assert read(base+'/link.request.bin',last['input'])==link
  assert not read(base+'/processes/heptatorch/stderr',last['stderr'])
  assert pin(read(base+'/heptatorch',last['stdout']))==NATIVE
 assert builds[0]['stack']==builds[1]['stack']==pair['stack']
 for row in pair['products']:
  first='artifact-0/native-first/'+row['path'];second='artifact-0/native-second/'+row['path']
  assert read(first,row)==read(second,row)
  assert rows[first]['mode']==rows[second]['mode']==row['mode']
 count=0
 assert [(r['name'],r['cases'])for r in actual['numerical_reports']]==MATRICES
 for row,(name,n)in zip(actual['numerical_reports'],MATRICES):
  report_name='receipt.json'if name in('lifecycle22','f64-controls4')else 'report.json'
  d=json.loads(read('artifact-0/numerical-'+name+'/'+report_name,row['report']))
  assert d['status']=='PASS'
  if n in(16,8,9,18,36,32,42):assert d['total']==d['passed']==n and d['native']==NATIVE
  elif n in(22,4):
   assert d['total']==d['passed']==n
   t=d['terminal'];assert t['exit_code']==0 and not t['timed_out'] and t['all_sources_unchanged'] and t['stderr']['bytes']==0
   assert t['native_before']==t['native_after']==NATIVE
   base='artifact-0/numerical-'+name
   assert get(base+'/control/terminal.json')==t
   assert get(base+'/control/sources-before.json')==get(base+'/control/sources-after.json')
   for path,wanted in get(base+'/control/sources-before.json').items():input_file(path,wanted)
   read(base+'/control/stdout.txt',t['stdout']);assert not read(base+'/control/stderr.txt',t['stderr'])
   child=get(base+'/control/command.json');assert child['expected_cases']==n and child['outer_timeout_seconds']==1200 and child['argv'][1]=='-B'
   nested=json.loads(read(base+'/actual/report.json',d['report']))
   assert nested['status']=='PASS' and nested['passed']==nested['total']==len(nested['cases'])==n
   assert all(r['status']=='PASS'for r in nested['cases']) and nested['sources_before']==nested['sources_after']
   assert nested['native_before']==nested['native_after']==NATIVE
  else:
   assert d['expected_cases']==n
   if n==260:assert d['native_before']==d['native_after']==NATIVE
   else:assert d['native']==NATIVE
  if name in('dirty32','interactions42'):
   expected='artifact-1/'+('tools/current_runtime/f64_version_dirty_view_ad_v1/frozen-expected-matrix.json'if name=='dirty32'else 'tools/current_runtime/f64_clone_dirty_view_ad_v1/frozen-interactions42.json')
   assert read('artifact-0/numerical-'+name+'/frozen-expected-matrix.json')==read(expected)
   assert d['all_inputs_unchanged']
   for path,wanted in d['sources'].items():input_file(path,wanted)
  count+=n
 assert count==535
 report=dict(schema='heptatorch.f64-clone-dirty-public.restored-actual-audit.v1',status='PASS_COMPLETE_RESTORED_PUBLIC_EXECUTION_AUDIT',
  profile=pin(profile_raw),native=NATIVE,source=SOURCE,full_source=FULL,source_inputs=242,fixed_inputs=69,source_phases=7,
  cold_builds=2,units_per_build=31,tool_processes=64,compared_native_products=34,complete_link_requests_reconstructed=2,
  original_limits_unchanged=True,phases=22,numerical_cases=535,numerical_matrices=[dict(name=n,cases=c)for n,c in MATRICES],
  original_elapsed_seconds=outer['elapsed_seconds'],unique_members_reread=len(verified),archive=item['archive'],original_gzip=item['original_gzip'],raw_tar=item['raw_tar'],
  actual_source_original_physical_metadata_matches_archive=True,restored_physical_identities_are_new=True,
  native_executed_by_audit=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False)
 if a.report:
  a.report.parent.mkdir(parents=True,exist_ok=True)
  with a.report.open('x')as out:json.dump(report,out,sort_keys=True,indent=2);out.write('\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

