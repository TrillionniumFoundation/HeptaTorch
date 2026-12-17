#!/usr/bin/env python3
"""Execute the unchanged complete original32 and original24 populations on actual2929."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
PINS={
  "tests/typed_leaf_interleave32_v1/fixture/interleaved32.py": {
    "bytes": 26446,
    "sha256": "cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c"
  },
  "tests/typed_leaf_interleave32_v1/run.py": {
    "bytes": 6130,
    "sha256": "5ad44fd7f83b03830779dcfe89e5ec8313ec8f0d681539ef7eb54380b02ff345"
  },
  "tests/typed_leaf_interleave32_v1/reference.py": {
    "bytes": 7796,
    "sha256": "49d1b524756b0b579af3f0a5934807353a47eb35b3aac7d367db70d87e5b089e"
  },
  "tests/typed_leaf_interleave32_v1/source-admission.json": {
    "bytes": 6319,
    "sha256": "6b88048217560a8a097257c2fac00bd76644c7bf9095b0256d5bf37d1a815528"
  },
  "tests/typed_leaf_interleave32_v1/runner-source-admission.json": {
    "bytes": 3633,
    "sha256": "a5855b7d2defd8099669057c4a3ee68af38e3880cfae7ebb459d964a50e08a26"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/leaf-layout24.py": {
    "bytes": 25674,
    "sha256": "8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a"
  },
  "tests/typed_leaf_interleave32_v1/fixture/source/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tests/typed_leaf_interleave32_v1/fixture/source/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/typed_leaf_interleave32_v1/fixture/source/owner_memory.py": {
    "bytes": 6156,
    "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
  },
  "tests/typed_leaf_interleave32_v1/fixture/source/reference_identity.py": {
    "bytes": 5172,
    "sha256": "cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4"
  },
  "tests/typed_leaf_interleave32_v1/fixture/source/derived-cases.json": {
    "bytes": 22210,
    "sha256": "3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/source/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/source/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/source/owner_memory.py": {
    "bytes": 6156,
    "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/source/reference_identity.py": {
    "bytes": 5172,
    "sha256": "cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4"
  },
  "tests/typed_leaf_layout2849_v1/fixture-v1/source/derived-cases.json": {
    "bytes": 22210,
    "sha256": "3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022"
  },
  "tests/typed_leaf_hole2895_original56_v1/native32.py": {
    "bytes": 6139,
    "sha256": "53dd0e9acb483da39fbf1a000bd7bc01be818beedb322406a587c74c8aae2f94"
  },
  "tests/typed_leaf_hole2895_original56_v1/native24.py": {
    "bytes": 6130,
    "sha256": "9f24fe155ffd6a6c45a2233654627d4b2f49949b05d3081174a5e9c9dd28a596"
  },
  "tests/typed_leaf_hole2895_original56_v1/reference24.py": {
    "bytes": 8057,
    "sha256": "9be49c42af9427d04eb31bb134dae1def6d5d9344bfd4047a6dd8e50c29f083f"
  },
  "tests/typed_leaf_readonly2929_v1/inherited/native32.py": {
    "bytes": 6147,
    "sha256": "06eb081d49a0b0233cc81493c2749f39b168845d5f84bc016520a404a2593c52"
  },
  "tests/typed_leaf_readonly2929_v1/inherited/native24.py": {
    "bytes": 6138,
    "sha256": "b5a7f0d619eb0e0898c227e0c117b4fc6ba98384df8a85b95a7a5aad3d23dcbb"
  },
  "tools/current_runtime/typed_leaf_readonly2925_v1/build.py": {
    "bytes": 8849,
    "sha256": "bf6ad55105eb84ccdeba3b3b2dbed13e2504ec3ae36985eee98adeaa7b7787d8"
  },
  "tests/typed_leaf_readonly2929_v1/binding.py": {
    "bytes": 8651,
    "sha256": "c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2"
  },
  "tests/typed_leaf_readonly2929_v1/inherited/native32-source-inverse.json": {
    "bytes": 1345,
    "sha256": "76d9d248d6ec9643f489ddbc9c3e34cdacedc5345334b478e191fc6e3ff51d61"
  },
  "tests/typed_leaf_readonly2929_v1/inherited/native24-source-inverse.json": {
    "bytes": 1345,
    "sha256": "01ce04e9e646811341f48c19e401765716280510f6221bd1dbf6e69e989b02a2"
  },
  "tests/typed_leaf_four_axis2895_v1/native32.py": {
    "bytes": 6139,
    "sha256": "2ccdc22890252aaa8f2e57781c528c0cf2097aae614f617e8671af4022498a85"
  },
  "tests/typed_leaf_four_axis2895_v1/native24.py": {
    "bytes": 6130,
    "sha256": "ea2ec92a64d64d25a2438c7f54bc915996fb49fc6fbfa4b2f8b59c04593f858b"
  }
}
BINDING='tests/typed_leaf_readonly2929_v1/binding.py'
BUILDER='tools/current_runtime/typed_leaf_readonly2925_v1/build.py'
SOURCE='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5'
NATIVE='0d39b98bde04c78ac156ab3a6e8d3a759eb45639618261b8ce1775911187029d'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 p=Path(p);a=p.stat()
 with p.open('rb')as h:r=dict(bytes=a.st_size,sha256=hashlib.file_digest(h,'sha256').hexdigest())
 b=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode),'stable complete physical source');return r
def save(p,x):
 with p.open('x')as h:json.dump(x,h,indent=2,sort_keys=True);h.write('\n')
def load(repo,name,tag):
 p=repo/name;need(pin(p)==PINS[name],'exact complete producer '+name)
 sp=importlib.util.spec_from_file_location(tag,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 need(pin(p)==PINS[name],'entire imported producer unchanged');return m
def census(repo):
 out={name:pin(repo/name)for name in PINS};need(out==PINS,'all complete frozen sources');return out
def inverses(repo):
 out=[]
 for n in (32,24):
  proof=json.loads((repo/('tests/typed_leaf_readonly2929_v1/inherited/native%d-source-inverse.json'%n)).read_bytes())
  source=(repo/('tests/typed_leaf_readonly2929_v1/inherited/native%d.py'%n)).read_text();inverse=source
  for edit in reversed(proof['edits']):
   need(inverse.count(edit['after'])==edit['count'],'exact complete source inverse selector');inverse=inverse.replace(edit['after'],edit['before'])
  old=(repo/proof['basis_path']).read_bytes()
  need(inverse.encode()==old and hashlib.sha256(old).hexdigest()==proof['basis_sha256'],'entire original hosted numeric supervisor recovered')
  need(hashlib.sha256(source.encode()).hexdigest()==proof['source_sha256'],'whole current numeric supervisor')
  out.append(dict(population=n,basis=proof['basis_path'],complete_inverse=True,complete_original_predicates_and_900s_deadline_unchanged=True))
 return out
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ['repository','build','python','wheel','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
 repo=a.repository.resolve(strict=True);build=a.build.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 before=census(repo);save(out/'source-inputs-before.json',before);save(out/'whole-supervisor-source-inverses.json',inverses(repo))
 binder=load(repo,BINDING,'leafpure2929_full_original_artifact_binding');builder=load(repo,BUILDER,'leafpure2929_full_original_process_capture')
 bound=binder.bind(build/'build.json',build/'native/heptatorch');save(out/'complete-build-binding-before.json',bound)
 need(bound['functions']==2929 and bound['source_sha256']==SOURCE and bound['native_sha256']==NATIVE and bound['objects']==55
      and bound['native_processes']==56 and bound['complete_outer_build']['inputs']==17,'entire actual2929 profile')
 specifications=[
 dict(name='original32',cases=32,pairs=16,backs=96,frames=1344,owners=5088,
      fixture='tests/typed_leaf_interleave32_v1/fixture/interleaved32.py',basis='tests/typed_leaf_layout2849_v1/fixture-v1/leaf-layout24.py',
      reference='tests/typed_leaf_interleave32_v1/reference.py',native='tests/typed_leaf_readonly2929_v1/inherited/native32.py',
      reference_status='PASS_FRESH_INTERLEAVED32_COMPLETE_THREE_LOADED_TORCH_REFERENCE',native_status='PASS_ACTUAL2929_ORIGINAL32_COMPLETE_NATIVE_PREDICATES'),
 dict(name='original24',cases=24,pairs=12,backs=72,frames=1008,owners=3816,
      fixture='tests/typed_leaf_layout2849_v1/fixture-v1/leaf-layout24.py',basis='tests/typed_leaf_interleave32_v1/fixture/interleaved32.py',
      reference='tests/typed_leaf_hole2895_original56_v1/reference24.py',native='tests/typed_leaf_readonly2929_v1/inherited/native24.py',
      reference_status='PASS_FRESH_ORIGINAL_LAYOUT24_COMPLETE_THREE_LOADED_TORCH_REFERENCE',native_status='PASS_ACTUAL2929_ORIGINAL24_COMPLETE_NATIVE_PREDICATES')]
 terminals=[];groups=[];failure=None;after_binding=None
 try:
  for i,pop in enumerate(specifications):
   reference=out/(pop['name']+'-reference');native=out/(pop['name']+'-native')
   terminals.append(builder.run([sys.executable,'-I','-S','-B',str(repo/pop['reference']),'--python',str(a.python.resolve()),'--wheel',str(a.wheel.resolve()),
      '--fixture',str(repo/pop['fixture']),'--basis',str(repo/pop['basis']),'--source-admission',str(repo/'tests/typed_leaf_interleave32_v1/source-admission.json'),
      '--output',str(reference)],out/'processes'/('%02d-%s-reference'%(2*i+1,pop['name'])),1200))
   ref=json.loads((reference/'qualification.json').read_bytes())
   need(ref['status']==pop['reference_status']and ref['cases']==pop['cases']and ref['layout_dtype_pairs']==pop['pairs']
        and ref['backward_calls']==pop['backs']and ref['actual_Torch_executed']and ref['exact_observer_inverse']and ref['all_four_helper_pins'],
        'all complete original fresh reference predicates')
   terminals.append(builder.run([sys.executable,'-I','-S','-B',str(repo/pop['native']),'--build',str(build),'--binding',str(repo/BINDING),
      '--fixture',str(repo/pop['fixture']),'--reference',str(reference/'actual/report.json'),'--output',str(native)],
      out/'processes'/('%02d-%s-native'%(2*i+2,pop['name'])),1200))
   actual=json.loads((native/'qualification.json').read_bytes())
   need(actual['status']==pop['native_status']and actual['cases']==pop['cases']and actual['layout_dtype_pairs']==pop['pairs']
        and actual['backward_calls']==pop['backs']and actual['frames']==pop['frames']and actual['owner_observations']==pop['owners']
        and actual['all_owner_gzip_crc_and_EOF']and actual['actual_native_executed']and actual['original_observer_assertions_preserved']
        and actual['complete_build_binding_before_after_identical'],'every complete original native and Owner assertion')
   groups.append(dict(name=pop['name'],reference_qualification=ref,native_qualification=actual))
  after_binding=binder.bind(build/'build.json',build/'native/heptatorch')
  save(out/'complete-build-binding-after.json',after_binding);need(after_binding==bound,'whole actual cold before/after binding')
 except BaseException:
  failure=traceback.format_exc();save(out/'failure.json',dict(status='FAIL_ACTUAL2929_COMPLETE_ORIGINAL56',traceback=failure,terminals=terminals,completed_groups=groups));raise
 finally:
  after=census(repo);save(out/'source-inputs-after.json',after);need(after==before and inverses(repo),'whole frozen sources and exact supervisor inverses unchanged')
  if after_binding is None:
   after_failure=binder.bind(build/'build.json',build/'native/heptatorch');save(out/'complete-build-binding-after-failure.json',after_failure);need(after_failure==bound,'whole cold after failure')
 result=dict(status='PASS_ACTUAL2929_COMPLETE_ORIGINAL32_AND24',cases=56,backward_calls=168,frames=2352,owner_observations=8904,
  source_sha256=SOURCE,native_sha256=NATIVE,functions=2929,objects=55,native_build_processes=56,outer_inputs=17,
  groups=groups,terminals=terminals,whole_original_supervisor_inverses=True,all_original_numeric_Version_physical_storage_held_Owner_release_assertions=True,
  original_inner_deadline_seconds=900,complete_source_and_build_before_after=True,actual_fresh_pinned_Torch_executed=True,actual_HIA_executed=True,
  prior_qualification_transferred=False,old_unknown_jobs_restarted=False,full_PyTorch_rewrite_claimed=False)
 save(out/'qualification.json',result);print(json.dumps({k:result[k]for k in ['status','cases','backward_calls','frames','owner_observations','source_sha256','native_sha256']}),flush=True)
if __name__=='__main__':main()
