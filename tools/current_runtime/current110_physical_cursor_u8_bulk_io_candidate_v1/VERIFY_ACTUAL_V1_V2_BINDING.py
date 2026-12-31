"""Bind two actual native builds by complete source/object/image byte equality."""
import hashlib,json
from pathlib import Path
W=Path('/workspace/heptatorch-physical-cursor-u8-bulk-io-v1')
B=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,expected=None):
 b=p.read_bytes()
 if expected is not None:assert pin(b)==expected,(str(p),pin(b),expected)
 return b
def main():
 roots=[B/'source-v4/package',B/'source-v5/package'];native=[B/'native-build',B/'native-build-v2']
 prs=[read(p/'PROFILE.json') for p in roots];profiles=[json.loads(x)for x in prs]
 reports_raw=[read(p/'REPORT.json')for p in native];reports=[json.loads(x)for x in reports_raw]
 assert pin(prs[0])==dict(bytes=28586,sha256='5d541450c8ab089260e4a317884bfe142dc1e319ad20ffa34564a833a35e1a23')
 assert pin(prs[1])==dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')
 assert pin(reports_raw[0])==dict(bytes=388855,sha256='ab7abb7ac5e2b7d80bf5c1e9bbb4138bbb51cc1ddca3bc3769a48fc16f79fafe')
 assert pin(reports_raw[1])==dict(bytes=388885,sha256='9dcd160bccdd6345ebcddc57f0349b4046423d3dadd4299b55a70b60df0ffcba')
 assert all(r['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and r['all_inputs_unchanged']and len(r['processes'])==2 and r['reused_original_objects']==63 for r in reports)
 assert all(all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr']['bytes']==0 for x in r['processes'])for r in reports)
 assert profiles[0]['original14_limits']==profiles[1]['original14_limits']==reports[0]['all14_original_limits']==reports[1]['all14_original_limits']
 assert set(profiles[0]['files'])==set(profiles[1]['files'])and len(profiles[0]['files'])==110
 source=[];changed=[];watched=[{x['path']:x for x in r['watched_inputs']}for r in reports]
 for n in sorted(profiles[0]['files']):
  data=[read(root/n,p['files'][n])for root,p in zip(roots,profiles)]
  for i in range(2):
   wr=watched[i][str(roots[i]/n)];assert {k:wr[k]for k in('bytes','sha256')}==pin(data[i])
  same=data[0]==data[1]
  source.append(dict(path=n,v4=pin(data[0]),v5=pin(data[1]),whole_bytes_equal=same))
  if not same:changed.append((n,data[0],data[1]))
 assert len(changed)==1 and changed[0][0]=='source82/tools/current_runtime/build.py'
 old_digest=b'91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'
 new_digest=b'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'
 assert changed[0][1].count(old_digest)==1 and changed[0][1].replace(old_digest,new_digest,1)==changed[0][2]
 builders=[]
 for item in(profiles[0]['builder'],profiles[0]['stack_inspector']):
  rows=[read(root/item['path'])for root in roots];assert rows[0]==rows[1]
  assert pin(rows[0])=={k:item[k]for k in('bytes','sha256')}
  builders.append(dict(path=item['path'],pin=pin(rows[0]),whole_bytes_equal=True))
 objs=[]
 for x,y in zip(reports[0]['complete64_objects'],reports[1]['complete64_objects']):
  assert x==y and x['name']==y['name']
  data=[read(n/'objects'/(x['name']+'.o'),x['object'])for n in native];assert data[0]==data[1]
  objs.append(dict(name=x['name'],source=x['source'],object=x['object'],fresh_compilation=x['fresh_compilation'],whole_bytes_equal=True))
 assert len(objs)==64 and sum(x['fresh_compilation']for x in objs)==1
 images=[read(n/'heptatorch')for n in native];assert images[0]==images[1]
 np=pin(images[0]);assert np==dict(bytes=16773120,sha256='951c2c4c36cd2530b650d775b24971465854ce72ba43639ace2a623ac8422a69')
 for i in range(2):
  assert read(native[i]/'linker.stdout')==images[i] and pin(read(native[i]/'linker.input'))==reports[i]['processes'][1]['input']
  assert np=={k:reports[i]['native'][k]for k in('bytes','sha256')} and reports[i]['image_headroom_bytes']==4096
 assert read(native[0]/'linker.input')==read(native[1]/'linker.input')
 assert reports[0]['complete64_stack']==reports[1]['complete64_stack']
 fixed=read(W/'FIXED_PREFIX_REPORT.json',dict(bytes=96324,sha256='61725d3e1820e5900b0d6a1fd387a03b33325bad2d09dd01ba199e2acbb31595'))
 paired=read(W/'PAIRED_READBACK_REPORT.json',dict(bytes=234282,sha256='fb066ff94712e2518bb83c6c8b0cd1792b3b4ae915701fd908d9749751e484e6'))
 output=dict(schema='heptatorch.bulk-io.actual-v1-v2-whole-byte-binding.v1',status='PASS_COMPLETE_SOURCE110_OBJECT64_IMAGE_AND_ORIGINAL_FIXED_REPORT_BINDING',profiles=[pin(x)for x in prs],actual_native_reports=[pin(x)for x in reports_raw],source110=source,source110_changed_paths=[x[0]for x in changed],complete_builder_literal_inverse=dict(path=changed[0][0],before_utf8=changed[0][1].decode(),after_utf8=changed[0][2].decode(),before=pin(changed[0][1]),after=pin(changed[0][2]),exact_forward_and_reverse=True),unchanged_support_controls=builders,complete64_objects=objs,all65_hia_sources_byte_equal=True,whole_link_input_equal=True,whole_native_image_equal=True,native=np,image_headroom_bytes=4096,complete64_stack=reports[0]['complete64_stack'],original_fixed_report=pin(fixed),original_paired_report=pin(paired),fixed_execution_native_build_version=1,new_actual_native_build_version=2,actual_tool_processes_per_build=2,new_fixed_native_execution=False,old_fixed_report_modified=False,native_processes_executed_by_this_reader=0,formal_fresh65_qualification=None,formal_machine64_qualification=None,formal_original3043_qualification=None,all14_original_limits=profiles[1]['original14_limits'])
 raw=enc(output)
 with (W/'ACTUAL_V1_V2_WHOLE_BYTE_BINDING.json').open('xb')as f:f.write(raw)
 for name,raw in [('PROFILE_V5.json',prs[1]),('SOURCE82_BUILD_V5.py',changed[0][2]),('ACTIVE_BUILD_V5.py',read(roots[1]/profiles[1]['builder']['path']))]:
  with (W/name).open('xb')as f:f.write(raw)
 print(json.dumps(dict(status=output['status'],report=pin(enc(output)),native=np,changed_source110=output['source110_changed_paths']),sort_keys=True))
if __name__=='__main__':main()

