"""Derive the independent clone/dirty public entry from the frozen N435 entry."""
from pathlib import Path
import hashlib,json,os,stat
B=Path('/run/heptatorch-f64-clone-dirty-public-v1')
OLD=Path('/run/heptatorch-f64-clone-parent-public-v1')
WORK=Path('/workspace/scratch/d5c0a953b5f8')
NG=WORK/'compatibility776_clone_dirty_combo_v1'
REPO=B/'repository';PREP=B/'preparation'
PREFIX=Path('tools/current_runtime/f64_clone_dirty_public_v1')
PARENT=Path('tools/current_runtime/f64_clone_parent_public_v1')
FEATURE=Path('tools/current_runtime/f64_clone_dirty_view_ad_v1')
DIRTY=Path('tools/current_runtime/f64_version_dirty_view_ad_v1')
INPUTS={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def identity(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 i=identity(p);assert stat.S_ISREG(i[2]) and i[3]==1 and not p.is_symlink()
 b=p.read_bytes();assert identity(p)==i
 if want is not None:assert pin(b)=={k:want[k]for k in('bytes','sha256')},str(p)
 INPUTS[str(p)]=dict(**pin(b),physical=i);return b
def write(p,v,mode=0o644):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode
 return b
def main():
 parent_profile=read(OLD/'repository'/PARENT/'profile.json',dict(bytes=51222,sha256='4b600100566e165cd434d5b3d17009553091325c8dee131774a7c4461c0c9250'))
 profile=json.loads(parent_profile);assert len(profile['files'])==207
 for row in profile['files']:write(REPO/row['path'],read(OLD/'repository'/row['path'],row))
 make_sdk=json.loads(read(PREP/'Git-Makefile-sdk.json'))['structuredContent']
 assert make_sdk['content'].encode()==read(REPO/'Makefile') and git(make_sdk['content'].encode())==make_sdk['sha']
 manifest_raw=read(PREP/'Git-ng-manifest.txt',dict(bytes=17290,sha256='23d9b3164239060a4472e1d9cb0e53f05e57f4bd11d37e194c50f0b84d277b33'))
 manifest=json.loads(manifest_raw);assert manifest['member_count']==len(manifest['members'])==55
 population={r['path']:r for r in manifest['members']}
 selected=[r for r in manifest['members']if r['path'].startswith(str(FEATURE)+'/source/') or r['path']in[str(FEATURE/name)for name in('prepare.py','check_interactions.py','frozen-interactions42.json')]]
 assert len(selected)==22
 for row in selected:
  p=NG/'source-publication-v1/repository'/row['path'];raw=read(p,row)
  assert git(raw)==row['git_blob'];write(REPO/row['path'],raw)
 dirty=[]
 for source,name in [('dirty-checker','check_native.py'),('dirty-matrix','frozen-expected-matrix.json')]:
  sdk=json.loads(read(PREP/('Git-'+source+'-sdk.json')))['structuredContent'];raw=sdk['content'].encode()
  assert git(raw)==sdk['sha']
  assert read(WORK/'compatibility776_dirty_rebase_recovery_v1'/name)==raw
  path=DIRTY/name;write(REPO/path,raw);dirty.append(dict(path=path.as_posix(),**pin(raw),git_blob=sdk['sha']))
 old535=read(Path('/run/heptatorch-clone-dirty-combo-v1/frozen535-v1/sources-before.json'))
 old535_after=read(Path('/run/heptatorch-clone-dirty-combo-v1/frozen535-v1/sources-after.json'))
 assert old535==old535_after
 before=json.loads(old535);aux=[]
 mapping=[
  ('run_once.py','compatibility776_lifecycle_revalidation_v1/run_once.py'),
  ('lifecycle22/run_native.py','compatibility776_scan_lifecycle_v1/run_native.py'),
  ('lifecycle22/cases.py','compatibility776_scan_lifecycle_v1/cases.py'),
  ('lifecycle22/basis-shape-runner.py','compatibility776_scan_lifecycle_v1/basis-shape-runner.py'),
  ('f64-controls4/run_native.py','compatibility776_lifecycle_revalidation_v1/f64-controls-reconstructed-v3/run_native.py'),
  ('f64-controls4/cases.py','compatibility776_lifecycle_revalidation_v1/f64-controls-reconstructed-v3/cases.py'),
 ]
 for relative,original in mapping:
  p=WORK/original;raw=read(p,before[str(p)])
  dest=PREFIX/'frozen-auxiliary'/relative;write(REPO/dest,raw)
  aux.append(dict(path=dest.as_posix(),source=str(p),**pin(raw),assertions_unchanged=True))
 write(PREP/'frozen535-sources-before.json',old535)
 write(PREP/'frozen535-sources-after.json',old535_after)
 write(PREP/'original535-controller.py',read(NG/'run_frozen535.py',population[str(FEATURE/'run_frozen535.py')]))
 write(PREP/'original535-report.json',read(Path('/run/heptatorch-clone-dirty-combo-v1/frozen535-v1/report.json'),population[str(FEATURE/'evidence/source-and-535-v1/report535.json')]))
 write(PREP/'composition-report.json',read(NG/'composition-report.json',population[str(FEATURE/'composition-report.json')]))
 parent=read(REPO/PARENT/'run.py',dict(bytes=11120,sha256='1d2b6c04d1c919ec2d89d694df4de14796f308ba56206c170b00af67b2097f89'))
 text=parent.decode();edits=[]
 def replace(old,new):
  nonlocal text
  assert text.count(old)==1,(old,text.count(old))
  text=text.replace(old,new,1);edits.append([old,new])
 replace('Build the F64 clone-parent view HIA candidate from the pinned completed 3924 basis.','Build the combined F64 clone-parent and dirty-view HIA candidate from the pinned completed 3924 basis.')
 replace('heptatorch.f64-clone-parent-public-build.profile.v1','heptatorch.f64-clone-dirty-public-build.profile.v1')
 replace("len({r['path']for r in profile['files']})==207","len({r['path']for r in profile['files']})==242")
 replace("('clone-matmul36','check_matmul.py',36,True)]","('clone-matmul36','check_matmul.py',36,True),('dirty32','check_native.py',32,True),('lifecycle22','run_once.py',22,False),('f64-controls4','run_once.py',4,False),('interactions42','check_interactions.py',42,True)]")
 replace("""                if name in ('clone36','clone-matmul36'):
                    runner_path=repo/'tools/current_runtime/f64_clone_parent_view_v1'/runner
                else:
                    runner_path=repo/'tools/current_runtime/f64_matmul_view_ad_v1/check_native.py'if name=='matmul18'else tests/runner
                arguments=[runner_path,'--repository',tests/'frozen-test-repository',
                           '--binary',output/'native-first/heptatorch','--sha256',profile['native']['sha256'],
                           '--output',actual]
                if with_source:arguments+=['--runtime-source',prepared/'runtime.hepta']""","""                if name in ('lifecycle22','f64-controls4'):
                    auxiliary=here/'frozen-auxiliary'
                    arguments=[auxiliary/'run_once.py','--runner',auxiliary/name/'run_native.py',
                               '--bindings',tests/'frozen-test-repository/bindings/python',
                               '--binary',output/'native-first/heptatorch','--sha256',profile['native']['sha256'],
                               '--cases',count,'--identity','fresh-clone-dirty-public-v1-frozen-'+name,'--output',actual]
                else:
                    if name in ('clone36','clone-matmul36'):
                        runner_path=repo/'tools/current_runtime/f64_clone_parent_view_v1'/runner
                    elif name=='dirty32':
                        runner_path=repo/'tools/current_runtime/f64_version_dirty_view_ad_v1'/runner
                    elif name=='interactions42':
                        runner_path=repo/'tools/current_runtime/f64_clone_dirty_view_ad_v1'/runner
                    else:
                        runner_path=repo/'tools/current_runtime/f64_matmul_view_ad_v1/check_native.py'if name=='matmul18'else tests/runner
                    arguments=[runner_path,'--repository',tests/'frozen-test-repository',
                               '--binary',output/'native-first/heptatorch','--sha256',profile['native']['sha256'],
                               '--output',actual]
                    if with_source:arguments+=['--runtime-source',prepared/'runtime.hepta']""")
 replace("                report_raw=(actual/'report.json').read_bytes();result=json.loads(report_raw)","                report_path=actual/('receipt.json'if name in ('lifecycle22','f64-controls4')else 'report.json')\n                report_raw=report_path.read_bytes();result=json.loads(report_raw)")
 replace("                if count in (16,8,9,18,36):assert result['passed']==result['total']==count and result['native']==profile['native']","                if count in (16,8,9,18,36,32,42):assert result['passed']==result['total']==count and result['native']==profile['native']\n                elif count in (22,4):\n                    assert result['passed']==result['total']==count\n                    terminal=result['terminal']\n                    assert terminal['exit_code']==0 and not terminal['timed_out'] and terminal['all_sources_unchanged']\n                    assert terminal['stderr']['bytes']==0\n                    assert terminal['native_before']==terminal['native_after']==profile['native']\n                    nested_raw=(actual/'actual/report.json').read_bytes();nested=json.loads(nested_raw)\n                    assert pin(nested_raw)==result['report'] and nested['status']=='PASS'\n                    assert nested['passed']==nested['total']==count and nested['sources_before']==nested['sources_after']\n                    assert nested['native_before']==nested['native_after']==profile['native']")
 replace("                numerical.append(dict(name=name,cases=count,report=pin(report_raw),path=str(actual/'report.json')))","                if name in ('dirty32','interactions42'):\n                    expected=repo/('tools/current_runtime/f64_version_dirty_view_ad_v1/frozen-expected-matrix.json'if name=='dirty32'else 'tools/current_runtime/f64_clone_dirty_view_ad_v1/frozen-interactions42.json')\n                    assert (actual/'frozen-expected-matrix.json').read_bytes()==expected.read_bytes()\n                numerical.append(dict(name=name,cases=count,report=pin(report_raw),path=str(report_path)))")
 replace("assert case_total==435 and len(numerical)==8","assert case_total==535 and len(numerical)==12")
 replace("assert len(phases)==(17 if a.reproduce else 9)","assert len(phases)==(22 if a.reproduce else 10)")
 replace("heptatorch.f64-clone-parent-public-build.actual.v1","heptatorch.f64-clone-dirty-public-build.actual.v1")
 replace("PASS_SOURCE_NATIVE_COLD_PAIR_AND_435_CASES","PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES")
 current=text.encode();inverse=text
 for old,new in reversed(edits):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==parent
 package=REPO/PREFIX;compile(current,str(package/'run.py'),'exec')
 write(package/'run.py',current);write(package/'parent-run.py',parent)
 write(package/'entry-derivation.json',dict(schema='heptatorch.f64-clone-dirty-public.entry-derivation.v1',before=pin(parent),after=pin(current),edits=edits,complete_inverse=True,frozen_assertions_unchanged=True))
 write(package/'parent-profile.json',parent_profile)
 make=read(REPO/PARENT/'Makefile.inc').decode().replace('HT_F64_CLONE_PARENT','HT_F64_CLONE_DIRTY').replace('f64-clone-parent','f64-clone-dirty').replace('f64_clone_parent','f64_clone_dirty').encode()
 write(package/'Makefile.inc',make)
 profile['schema']='heptatorch.f64-clone-dirty-public-build.profile.v1'
 profile['projected_source']=dict(bytes=11882484,sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
 profile['full_source']=dict(bytes=13023463,sha256='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235')
 profile['native']=dict(bytes=13795328,sha256='866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac')
 profile['full_functions']=3951
 profile['stages'].append(dict(name='clone-dirty',package=FEATURE.as_posix(),delta='source',source=profile['projected_source'],full_source=profile['full_source'],full_functions=3951,projected_functions=3747))
 profile['parent_profile']=pin(parent_profile)
 profile['parent_public_entry_commit']='8be12a3c18311c8b80ded1306311916986ffc7b8'
 profile['clone_parent_feature_source_commit']=profile.pop('feature_source_commit')
 profile['feature_source_reference']='cf54502'
 profile['feature_source_manifest']=pin(manifest_raw)
 profile['feature_source_manifest_git_blob']='f639734e493bc833277c4d36bc4590a84b3e4393'
 profile['inherited_repository_files']=207
 profile['feature_repository_files']=22
 profile['dirty_checker_repository_files']=2
 profile['frozen_auxiliary_files']=6
 profile['entry_repository_files']=5
 profile['frozen_auxiliary_sources']=aux
 for root in(package,REPO/FEATURE,REPO/DIRTY):
  for p in sorted(root.rglob('*')):
   if p.is_file():profile['files'].append(dict(path=p.relative_to(REPO).as_posix(),**pin(p.read_bytes())))
 profile['files'].sort(key=lambda r:r['path'])
 assert len(profile['files'])==len({r['path']for r in profile['files']})==242
 write(package/'profile.json',profile)
 fixed=[]
 for p in sorted((OLD/'inputs').rglob('*')):
  if p.is_file():
   raw=read(p);mode=stat.S_IMODE(p.stat().st_mode);relative=p.relative_to(OLD/'inputs')
   write(B/'inputs'/relative,raw,mode);fixed.append(dict(path=relative.as_posix(),source=str(p),mode=mode,**pin(raw)))
 assert len(fixed)==69
 old_prep=json.loads(read(OLD/'preparation/derivation-result.json'))
 assert [(r['path'],r['bytes'],r['sha256'],r['mode'])for r in sorted(fixed,key=lambda r:r['path'])]==[(r['path'],r['bytes'],r['sha256'],r['mode'])for r in sorted(old_prep['fixed_inputs'],key=lambda r:r['path'])]
 write(PREP/'actual-controller.py',read(OLD/'preparation/actual-controller.py'))
 write(PREP/'original-supervisor.py',read(OLD/'preparation/original-supervisor.py',dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')))
 for path,r in list(INPUTS.items()):
  assert identity(Path(path))==r['physical'] and pin(Path(path).read_bytes())=={k:r[k]for k in('bytes','sha256')}
 result=dict(schema='heptatorch.f64-clone-dirty-public.preparation.v1',status='PASS_COMPLETE_ENTRY_INVERSE_AND_FIXED_INPUT_RECOVERY',
  source_files=242,inherited_source_files=207,new_feature_files=selected,dirty_checker_files=dirty,
  frozen_auxiliary_files=aux,fixed_inputs=fixed,fixed_input_count=69,edits=len(edits),run=pin(current),
  profile=pin((package/'profile.json').read_bytes()),inputs=INPUTS,source_stages=7,numerical_cases_to_execute=535,
  numerical_matrices=12,native_executed=False,old_physical_qualification_transferred=False,default_runtime_promoted=False)
 write(PREP/'derivation-result.json',result)
 print(json.dumps({k:v for k,v in result.items()if k not in('inputs','fixed_inputs','new_feature_files','dirty_checker_files','frozen_auxiliary_files')},sort_keys=True))
if __name__=='__main__':main()

