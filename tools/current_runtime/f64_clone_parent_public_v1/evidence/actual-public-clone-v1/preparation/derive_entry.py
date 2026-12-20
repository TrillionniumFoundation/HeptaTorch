"""Derive the clone-parent public entry from the pinned matmul public entry."""
from pathlib import Path
import hashlib,json,os,stat
B=Path('/run/heptatorch-f64-clone-parent-public-v1')
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
REPO=B/'repository'
PREP=B/'preparation'
PREFIX=Path('tools/current_runtime/f64_clone_parent_public_v1')
PARENT=Path('tools/current_runtime/f64_matmul_public_v1')
FEATURE=Path('tools/current_runtime/f64_clone_parent_view_v1')
FIXED=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4b-paired-native/native-first')
FEATURE_COMMIT='39da4fefb083cecd6f2686aa6de6dc0a3a146927'
reads={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def identity(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 i=identity(p);assert stat.S_ISREG(i[2]) and i[3]==1 and not p.is_symlink()
 b=p.read_bytes();assert identity(p)==i
 if want is not None:assert pin(b)=={k:want[k]for k in('bytes','sha256')},str(p)
 reads[str(p)]=dict(**pin(b),physical=i)
 return b
def write(p,b,mode=0o644):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode
 return b
def main():
 old_profile=read(W/'f64-matmul-public-v1/profile.json',dict(bytes=45130,sha256='d55e8b99aea577147b86c7bb20ae6c805d00770bd0ae85ec4257ff0cf812cbef'))
 profile=json.loads(old_profile)
 assert len(profile['files'])==182
 for row in profile['files']:read(REPO/row['path'],row)
 assert read(B/'fixed-main-Makefile')==read(REPO/'Makefile')
 manifest_raw=read(B/'fixed-N-publication-manifest.json',dict(bytes=41493,sha256='f876118cb1449fbcb9a25c0002a689867835abc7024104c221f5c254017b1b5e'))
 manifest=json.loads(manifest_raw)
 population={r['path']:r for r in manifest['files']}
 paths=[Path(x)for x in('prepare.py','check_native.py','check_matmul.py','frozen-binding-pins.json','frozen-expectations.json','frozen-matmul-expectations.json')]
 paths += [Path(p).relative_to(FEATURE)for p in sorted(population)if p.startswith(str(FEATURE)+'/delta-v1/')]
 assert len(paths)==20 and len(set(paths))==20
 copied=[]
 for relative in paths:
  row=population[(FEATURE/relative).as_posix()]
  raw=read(W/'f64-clone-parent-view-v1'/relative,row)
  assert git(raw)==row['git_blob']
  dest=REPO/FEATURE/relative
  write(dest,raw);copied.append(dict(path=dest.relative_to(REPO).as_posix(),source=str(W/'f64-clone-parent-view-v1'/relative),**pin(raw),git_blob=git(raw)))
 frozen=REPO/'tools/current_runtime/f64_strided_ad_v1/frozen-test-repository'
 bindings=json.loads((REPO/FEATURE/'frozen-binding-pins.json').read_bytes())
 assert len(bindings)==19
 for row in bindings:read(frozen/row['path'],row)
 parent=read(REPO/PARENT/'run.py')
 assert parent==read(W/'f64-matmul-public-v1/run.py')
 text=parent.decode();edits=[]
 def replace(old,new):
  nonlocal text
  assert text.count(old)==1,(old,text.count(old))
  text=text.replace(old,new,1);edits.append([old,new])
 replace('Build the F64 view matmul HIA candidate from the pinned completed 3924 basis.','Build the F64 clone-parent view HIA candidate from the pinned completed 3924 basis.')
 replace('heptatorch.f64-matmul-public-build.profile.v1','heptatorch.f64-clone-parent-public-build.profile.v1')
 replace("    inputs={}\n    for row in profile['files']:","    inputs={}\n    assert len(profile['files'])==len({r['path']for r in profile['files']})==207\n    for row in profile['files']:")
 replace("        assert pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR'","        assert pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR'\n        assert pair['units_per_build']==31 and pair['tool_processes']==64\n        assert pair['compared_native_products']==len(pair['products'])==34\n        assert pair['complete_link_requests_reconstructed']==2")
 replace("('matmul18','check_native.py',18,True)]","('matmul18','check_native.py',18,True),('clone36','check_native.py',36,True),('clone-matmul36','check_matmul.py',36,True)]")
 replace("                runner_path=repo/'tools/current_runtime/f64_matmul_view_ad_v1/check_native.py'if name=='matmul18'else tests/runner","                if name in ('clone36','clone-matmul36'):\n                    runner_path=repo/'tools/current_runtime/f64_clone_parent_view_v1'/runner\n                else:\n                    runner_path=repo/'tools/current_runtime/f64_matmul_view_ad_v1/check_native.py'if name=='matmul18'else tests/runner")
 replace("if count in (16,8,9,18):","if count in (16,8,9,18,36):")
 replace("            assert case_total==363 and len(numerical)==6","            assert case_total==435 and len(numerical)==8")
 replace("        assert identity(profile_path)==profile_identity and profile_path.read_bytes()==profile_raw","        assert len(phases)==(17 if a.reproduce else 9)\n        assert identity(profile_path)==profile_identity and profile_path.read_bytes()==profile_raw")
 replace('heptatorch.f64-matmul-public-build.actual.v1','heptatorch.f64-clone-parent-public-build.actual.v1')
 replace('PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES','PASS_SOURCE_NATIVE_COLD_PAIR_AND_435_CASES')
 current=text.encode();inverse=text
 for old,new in reversed(edits):
  assert inverse.count(new)==1
  inverse=inverse.replace(new,old,1)
 assert inverse.encode()==parent
 package=REPO/PREFIX
 compile(current,str(package/'run.py'),'exec')
 write(package/'run.py',current);write(package/'parent-run.py',parent)
 write(package/'entry-derivation.json',dict(schema='heptatorch.f64-clone-parent-public.entry-derivation.v1',before=pin(parent),after=pin(current),edits=edits,complete_inverse=True))
 write(package/'parent-profile.json',old_profile)
 make=read(REPO/PARENT/'Makefile.inc').decode().replace('HT_F64_MATMUL','HT_F64_CLONE_PARENT').replace('f64-matmul','f64-clone-parent').replace('f64_matmul','f64_clone_parent').encode()
 write(package/'Makefile.inc',make)
 profile['schema']='heptatorch.f64-clone-parent-public-build.profile.v1'
 profile['projected_source']=dict(bytes=11867580,sha256='4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5')
 profile['full_source']=dict(bytes=13008559,sha256='72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8')
 profile['native']=dict(bytes=13783040,sha256='6035a774219f89be4a979812e636b1885abb78b3a6a20364cb5006e270cb4a81')
 profile['full_functions']=3950
 profile['stages'].append(dict(name='clone-parent',package=FEATURE.as_posix(),delta='delta-v1',source=profile['projected_source'],full_source=profile['full_source'],full_functions=3950,projected_functions=3746))
 profile['parent_profile']=pin(old_profile)
 profile['feature_source_commit']=FEATURE_COMMIT
 profile['inherited_repository_files']=182
 profile['feature_repository_files']=20
 profile['entry_repository_files']=5
 for root in(package,REPO/FEATURE):
  for p in sorted(root.rglob('*')):
   if p.is_file():profile['files'].append(dict(path=p.relative_to(REPO).as_posix(),**pin(p.read_bytes())))
 profile['files'].sort(key=lambda row:row['path'])
 assert len(profile['files'])==len({r['path']for r in profile['files']})==207
 write(package/'profile.json',profile)
 contract=json.loads(read(REPO/'tools/current_runtime/f64_detach_owner_v1/baseline-contract.json',dict(bytes=15162,sha256='9ecd0ab8b26dd5d7f7910bf1bd9bf5a470f7974eed946eb118f9e3b0a11c0b95')))
 fixed=[]
 source_paths={x['name']+'.hepta':x['source']for x in contract['units']}
 source_paths.update({x['name']+'.o':x['object']for x in contract['units']})
 source_paths.update({'toolchain/'+name:p for name,p in contract['toolchain'].items()})
 source_paths.update({'manifest.json':contract['manifest'],'runtime.hepta':profile['basis_projected_source'],'heptatorch':profile['basis_native'],'build.json':None})
 assert len(source_paths)==68
 for relative,want in sorted(source_paths.items()):
  p=FIXED/relative;raw=read(p,want);mode=stat.S_IMODE(p.stat().st_mode)
  dest=B/'inputs/basis'/relative;write(dest,raw,mode)
  fixed.append(dict(path=dest.relative_to(B/'inputs').as_posix(),source=str(p),mode=mode,**pin(raw)))
 baseline=json.loads((B/'inputs/basis/build.json').read_bytes())
 assert baseline['source_sha256']==profile['basis_projected_source']['sha256']
 assert baseline['native_sha256']==profile['basis_native']['sha256']
 assert baseline['limits']==contract['limits']
 aggregate=W/'scan-view-integration-v1/baseline-full.hepta'
 raw=read(aggregate,profile['basis_full_source'])
 write(B/'inputs/full-aggregate.hepta',raw)
 fixed.append(dict(path='full-aggregate.hepta',source=str(aggregate),mode=0o644,**pin(raw)))
 for name in ['local-input-recovery.json','fixed-Git-read-0-sdk.json','fixed-Git-read-1-sdk.json','fixed-main-Makefile','fixed-N-publication-manifest.json']:
  write(PREP/name,read(B/name))
 write(PREP/'actual-controller.py',read(W/'f64-matmul-public-v1/actual-controller.py'))
 write(PREP/'original-supervisor.py',read(W/'f64-matmul-public-v1/original-supervisor.py',dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')))
 for path,row in list(reads.items()):
  p=Path(path)
  assert identity(p)==row['physical'] and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
 result=dict(schema='heptatorch.f64-clone-parent-public.preparation.v1',status='PASS_COMPLETE_ENTRY_INVERSE_AND_FIXED_INPUT_RECOVERY',source_files=len(profile['files']),inherited_source_files=182,new_feature_files=copied,fixed_inputs=fixed,fixed_input_count=len(fixed),fixed_binding_files=len(bindings),edits=len(edits),run=pin(current),profile=pin((package/'profile.json').read_bytes()),inputs=reads,source_stages=6,numerical_cases_to_execute=435,native_executed=False,old_physical_qualification_transferred=False,default_runtime_promoted=False)
 write(PREP/'derivation-result.json',result)
 print(json.dumps({k:v for k,v in result.items()if k not in('inputs','fixed_inputs','new_feature_files')},sort_keys=True))
if __name__=='__main__':main()

