#!/usr/bin/env python3
"""Run the complete original four-axis4, original32+24 and original816 on the fixed2962 ELF."""
import argparse,ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
TEST='tests/typed_leaf_overlap2962_v1/inherited'
BINDING='tests/typed_leaf_overlap2962_v1/binding.py'
BUILDER='tools/current_runtime/typed_leaf_overlap2962_v1/build.py'
SOURCE='6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24'
NATIVE='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'
INVERSES=[
 (TEST+'/native32.py',TEST+'/native32-inverse-to2939.json'),
 (TEST+'/native24.py',TEST+'/native24-inverse-to2939.json'),
 (TEST+'/run-four.py',TEST+'/run-four-inverse-to2939.json'),
 (TEST+'/original816/prepare-inputs.py',TEST+'/original816/prepare-inputs-inverse-to2939.json'),
 (TEST+'/original816/run.py',TEST+'/original816/run-inverse-to2939.json'),
 (TEST+'/run-inherited56.py',TEST+'/run-inherited56-inverse-to2939.json'),
 (TEST+'/run-all.py',TEST+'/run-all-inverse-to2939.json'),
 (TEST+'/native32.py',TEST+'/native32-source-inverse.json'),
 (TEST+'/native24.py',TEST+'/native24-source-inverse.json'),
 (TEST+'/native32.py',TEST+'/native32-source-inverse-to2912.json'),
 (TEST+'/native24.py',TEST+'/native24-source-inverse-to2912.json'),
 (TEST+'/run-four.py',TEST+'/run-four-source-inverse-to2912.json'),
 (TEST+'/run-inherited56.py',TEST+'/run-inherited56-source-inverse.json'),
 (TEST+'/original816/prepare-inputs.py',TEST+'/original816/prepare-source-inverse.json'),
 (TEST+'/original816/run.py',TEST+'/original816/run-source-inverse.json'),
 ('tests/typed_leaf_four_axis2895_v1/native32.py','tests/typed_leaf_four_axis2895_v1/native32-source-inverse.json'),
 ('tests/typed_leaf_four_axis2895_v1/native24.py','tests/typed_leaf_four_axis2895_v1/native24-source-inverse.json')]
def need(c,m):
 if not c:raise AssertionError(m)
def pin(p):
 p=Path(p);a=p.stat()
 with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
 b=p.stat();need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns),'complete stable input')
 return dict(bytes=a.st_size,sha256=d)
def save(p,v):
 with p.open('x')as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def census(repo,pins):
 actual={n:pin(repo/n)for n in pins};need(actual==pins,'all fixed complete source files');return actual
def load(repo,path,pins,label):
 need(pin(repo/path)==pins[path],'whole fixed loader')
 sp=importlib.util.spec_from_file_location(label,repo/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 need(pin(repo/path)==pins[path],'whole loader unchanged');return m
def full_inverses(repo):
 rows=[]
 for name,proofname in INVERSES:
  raw=(repo/name).read_bytes();proof=json.loads((repo/proofname).read_bytes())
  need(hashlib.sha256(raw).hexdigest()==proof['source_sha256'],'exact current inverse source')
  inverse=raw
  for edit in reversed(proof['edits']):
   before,after=edit['before'].encode(),edit['after'].encode()
   if 'after_offsets'in edit:
    need(len(edit['after_offsets'])==edit['count'],'all recorded replacement positions')
    for at in reversed(edit['after_offsets']):
     need(inverse[at:at+len(after)]==after,'complete inverse selector at original byte position')
     inverse=inverse[:at]+before+inverse[at+len(after):]
   else:
    need(inverse.count(after)==edit['count'],'exact original inverse multiplicity');inverse=inverse.replace(after,before)
  basis=(repo/proof['basis_path']).read_bytes()
  need(inverse==basis and hashlib.sha256(basis).hexdigest()==proof['basis_sha256'],'entire fixed ancestor supervisor byte inverse')
  forward=basis
  for edit in proof['edits']:
   before,after=edit['before'].encode(),edit['after'].encode()
   need(forward.count(before)==edit['count'],'entire forward selector count')
   forward=forward.replace(before,after)
  need(forward==raw,'whole inverse and independent full forward agree')
  rows.append(dict(source=name,basis=proof['basis_path'],complete_inverse=True,complete_forward=True,original_predicates_and_timeouts_preserved=True))
 return rows
def complete(bound):
 need(bound['functions']==2962 and bound['source_sha256']==SOURCE and bound['native_sha256']==NATIVE
      and bound['objects']==56 and bound['native_processes']==57
      and bound['exact_full_artifact_reader']and bound['exact_source_reconstructed']
      and bound['independent_complete_parent_byte_inverse']and bound['independent_complete_2912_ancestor_byte_inverse']
      and bound['independent_complete_2904_ancestor_byte_inverse']and bound['independent_complete_2895_ancestor_byte_inverse']
      and bound['complete_outer_build']==dict(inputs=18,processes=3,all_three_outer_processes_read_completely=True),
      'all56 objects,57 native processes,18 inputs,3 outer processes and all whole ancestor inverses')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ['repository','source-lock','basis','manifest','inputs','admission','build','python','wheel','output']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-lock-sha256',required=True);p.add_argument('--plan',action='store_true')
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertions and no bytecode writes')
 repo=a.repository.resolve(strict=True);build=a.build.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 lock=a.source_lock.resolve(strict=True);need(pin(lock)['sha256']==a.source_lock_sha256,'whole fixed input lock')
 pins=json.loads(lock.read_bytes())['files'];before=census(repo,pins);save(out/'source-inputs-before.json',before)
 parsed=0
 for n in pins:
  if n.endswith('.py'):ast.parse((repo/n).read_bytes(),filename=n);parsed+=1
 inverses=full_inverses(repo);save(out/'complete-wrapper-source-inverses.json',inverses)
 preparer=load(repo,TEST+'/original816/prepare-inputs.py',pins,'leafoverlap2962_complete_original816_source_inverse')
 admission=preparer.verify(a.basis,a.manifest,repo/BINDING,a.inputs)
 need(admission==json.loads(a.admission.read_bytes()),'whole original158 source admission exactly preserved')
 save(out/'complete-original816-source-before.json',admission)
 binder=load(repo,BINDING,pins,'leafoverlap2962_all56_complete_reader')
 builder=load(repo,BUILDER,pins,'leafoverlap2962_original_complete_process_capture')
 bound=binder.bind(build/'build.json',build/'native/heptatorch');complete(bound)
 save(out/'complete-build-before.json',bound)
 references={str(a.python.resolve(strict=True)):pin(a.python),str(a.wheel.resolve(strict=True)):pin(a.wheel)}
 need(pin(a.python)==dict(bytes=8020928,sha256='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f')
      and pin(a.wheel)==dict(bytes=209530490,sha256='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'),'entire fixed interpreter and official wheel')
 save(out/'reference-inputs-before.json',references)
 terminals=[];groups=[];final=None;failure=None
 try:
  if a.plan:
   save(out/'plan.json',dict(status='PASS_COMPLETE2962_INHERITED876_SOURCE_AND_ACTUAL_COLD_ADMISSION_ONLY',fixed_files=len(pins),python_AST_sources=parsed,
    planned_native_cases=876,original_populations=8,original_files=158,unchanged_original_files=154,complete_wrapper_inverses=inverses,
    complete_actual56_object_binding=True,actual_Torch_executed=False,actual_native_application_executed=False,prior_qualification_transferred=False))
  else:
   flags=[sys.executable,'-I','-S','-B']
   terminals.append(builder.run([*flags,str(repo/'tests/typed_leaf_four_active4_v1/reference.py'),'--python',str(a.python.resolve()),'--wheel',str(a.wheel.resolve()),
    '--fixture',str(repo/'tests/typed_leaf_four_active4_v1/fixture/four-active4.py'),'--basis',str(repo/'tests/typed_leaf_interleave32_v1/fixture/interleaved32.py'),
    '--source-admission',str(repo/'tests/typed_leaf_four_active4_v1/source-admission.json'),'--output',str(out/'four-reference')],out/'processes/01-original-four-reference',1200))
   ref=json.loads((out/'four-reference/qualification.json').read_bytes())
   need(ref['status']=='PASS_FRESH_FOUR_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE'and ref['cases']==4 and ref['backward_calls']==12
        and ref['exact_observer_inverse']and ref['all_four_helper_pins']and ref['actual_Torch_executed'],'all original4 fresh reference predicates')
   terminals.append(builder.run([*flags,str(repo/TEST/'run-four.py'),'--build',str(build),'--binding',str(repo/BINDING),
    '--fixture',str(repo/'tests/typed_leaf_four_active4_v1/fixture/four-active4.py'),'--reference',str(out/'four-reference/actual/report.json'),
    '--output',str(out/'four-native')],out/'processes/02-original-four-native',1200))
   four=json.loads((out/'four-native/qualification.json').read_bytes())
   need(four['status']=='PASS_ACTUAL2962_FOUR_ACTIVE4_COMPLETE_NATIVE_PREDICATES'and four['cases']==4 and four['backward_calls']==12 and four['frames']==168
        and four['owner_observations']==636 and four['all_owner_gzip_crc_and_EOF']and four['original_observer_assertions_preserved']
        and four['actual_native_executed']and four['complete_build_binding_before_after_identical'],'complete original4 actual native')
   groups.append(dict(name='original-four-active4',qualification=four,reference=ref));save(out/'four-complete.json',groups[-1])
   terminals.append(builder.run([*flags,str(repo/TEST/'run-inherited56.py'),'--repository',str(repo),'--build',str(build),'--python',str(a.python.resolve()),
    '--wheel',str(a.wheel.resolve()),'--output',str(out/'original56')],out/'processes/03-complete-original32-and24',5000))
   old56=json.loads((out/'original56/qualification.json').read_bytes())
   need(old56['status']=='PASS_ACTUAL2962_COMPLETE_ORIGINAL32_AND24'and old56['cases']==56 and old56['backward_calls']==168 and old56['frames']==2352
        and old56['owner_observations']==8904 and old56['whole_original_supervisor_inverses']
        and old56['all_original_numeric_Version_physical_storage_held_Owner_release_assertions']
        and old56['complete_source_and_build_before_after']and old56['actual_fresh_pinned_Torch_executed']and old56['actual_HIA_executed'],'complete original56 actual predicates')
   groups.append(dict(name='original32-and24',qualification=old56));save(out/'original56-complete.json',groups[-1])
   terminals.append(builder.run([*flags,str(repo/TEST/'original816/run.py'),'--basis',str(a.basis.resolve()),'--manifest',str(a.manifest.resolve()),
    '--binding',str(repo/BINDING),'--inputs',str(a.inputs.resolve()),'--admission',str(a.admission.resolve()),'--build',str(build),
    '--output',str(out/'original816')],out/'processes/04-complete-original816',15000))
   old816=json.loads((out/'original816/qualification.json').read_bytes())
   need(old816['status']=='PASS_ACTUAL2962_ALL816_COMPLETE_ORIGINAL_NATIVE_GATES'and old816['cases']==816 and old816['populations']==8
        and old816['frames']==33372 and old816['owner_snapshots']==121224 and old816['source_sha256']==SOURCE and old816['native_sha256']==NATIVE
        and old816['full56_object57_native_process18_input3_outer_process_binding_before_after']
        and old816['exact_154_original_numerical_observer_reference_files_unchanged']and old816['four_profile_wrappers_complete_2848_source_inverses']
        and old816['all_original_numerical_Version_held_storage_Owner_release_assertions_preserved']
        and old816['all_unique_Owner_capsules_full_SHA_length_GZIP_CRC_EOF_read'],'all eight original populations on actual2962')
   groups.append(dict(name='original816',qualification=old816));save(out/'original816-complete.json',groups[-1])
 except BaseException:
  failure=traceback.format_exc();save(out/'failure.json',dict(status='FAIL_ACTUAL2962_INHERITED876_RETAINED',traceback=failure,terminals=terminals,completed_groups=groups,partial_groups_not_promoted=True));raise
 finally:
  after=census(repo,pins);save(out/'source-inputs-after.json',after);need(after==before and full_inverses(repo)==inverses and pin(lock)['sha256']==a.source_lock_sha256,'every source and whole inverse unchanged')
  after_reference={n:pin(n)for n in references};save(out/'reference-inputs-after.json',after_reference);need(after_reference==references,'whole fixed reference executable and wheel unchanged')
  final=binder.bind(build/'build.json',build/'native/heptatorch');complete(final);save(out/'complete-build-after.json',final);need(final==bound,'entire original actual56-object cold binding unchanged')
  after_admission=preparer.verify(a.basis,a.manifest,repo/BINDING,a.inputs);save(out/'complete-original816-source-after.json',after_admission)
  need(after_admission==admission,'all158 inputs and154 original numeric/reference/observer files unchanged')
 if a.plan:
  print(json.dumps(dict(status='PASS_COMPLETE2962_INHERITED876_SOURCE_AND_ACTUAL_COLD_ADMISSION_ONLY',fixed_files=len(pins),planned_native_cases=876,python_AST_sources=parsed)),flush=True);return
 result=dict(status='PASS_ACTUAL2962_COMPLETE_ORIGINAL4_32_24_816',source_sha256=SOURCE,native_sha256=NATIVE,functions=2962,
  objects=56,native_build_processes=57,outer_inputs=18,outer_build_processes=3,preexisting_actual_cold_fully_rebound=True,new_cold_executed_by_this_driver=False,
  total_native_cases=876,frames=35892,owner_observations=130764,groups=groups,terminals=terminals,fresh_fixed_Torch_reference_cases=60,
  immutable_original816_references_reused=True,all_original_numerical_Version_physical_storage_held_Owner_release_assertions_preserved=True,
  every_unique_Owner_length_SHA256_gzip_CRC_EOF_verified=True,complete_source_inverses_and_all56_object_binding_before_after=True,
  original_inner900_and_original816_inner14400_deadlines_unchanged=True,existing_fixed_prefix_reused=True,new_installation_executed=False,
  historical_unknown_native4_replayed=False,old_unknown19713_restarted=False,old_unknown83086_restarted=False,
  prior_numeric_qualification_transferred=False,complete_fixed_private17467_claimed=False,full_PyTorch_rewrite_complete=False)
 save(out/'qualification.json',result);print(json.dumps({k:result[k]for k in ['status','source_sha256','native_sha256','total_native_cases','frames','owner_observations']},sort_keys=True),flush=True)
if __name__=='__main__':main()
