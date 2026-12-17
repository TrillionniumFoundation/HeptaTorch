#!/usr/bin/env python3
"""One fresh actual2895 cold image, original hole4, and both complete original32/24 populations."""
import argparse,ast,hashlib,importlib.util,json,shutil,sys,traceback
from pathlib import Path,PurePosixPath
CI='tools/ci/typed_leaf_hole2895_original56_v1'
PARENT='tools/ci/typed_leaf_hole2894_v1'
TEST='tests/typed_leaf_hole2895_original56_v1'
BUILDER='tools/current_runtime/typed_leaf_hole2894_v1/build.py'
BINDING='tests/typed_leaf_hole2894_v1/binding.py'
FIXTURE32='tests/typed_leaf_interleave32_v1/fixture/interleaved32.py'
FIXTURE24='tests/typed_leaf_layout2849_v1/fixture-v1/leaf-layout24.py'
ADMISSION32='tests/typed_leaf_interleave32_v1/source-admission.json'
REFERENCE32='tests/typed_leaf_interleave32_v1/reference.py'
PARENT_LOCK='e222f0de23b2b5a459ff17bb0b85df4aa0bc4618019dd224e9f6f6e5bbd3d3b4'
SOURCE='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'
NATIVE='c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc'
def need(ok,why):
    if not ok:raise AssertionError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(path):
    path=Path(path);a=path.stat()
    with path.open('rb')as h:r=dict(bytes=a.st_size,sha256=hashlib.file_digest(h,'sha256').hexdigest())
    b=path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode),'complete stable source read '+str(path))
    return r
def save(path,value):
    with path.open('x')as h:json.dump(value,h,indent=2,sort_keys=True,allow_nan=False);h.write('\n')
def census(repo,pins):
    rows={}
    for name,wanted in sorted(pins.items()):
        rel=PurePosixPath(name);need(str(rel)==name and not rel.is_absolute()and '..'not in rel.parts and '\\'not in name,'canonical source path')
        p=repo/name;need(p.is_file()and not p.is_symlink(),'regular complete source '+name)
        rows[name]=pin(p);need(rows[name]==wanted,'entire fixed source '+name)
    return rows
def load(repo,name,pins,label):
    p=repo/name;need(pin(p)==pins[name],'whole fixed module before import')
    spec=importlib.util.spec_from_file_location(label,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(pin(p)==pins[name],'whole fixed module after import');return m
def complete_inverses(repo,pins):
    proof=json.loads((repo/TEST/'source-inverse.json').read_bytes())
    need(proof['schema']=='heptatorch.actual2895.original56.complete-supervisor-inverses.v1'
         and len(proof['derivations'])==3 and proof['fixtures_modified']is False
         and proof['original_complete_numeric_Version_physical_Storage_held_Owner_and_release_assertions_unchanged']is True,
         'entire original supervisor adaptation population')
    results=[]
    for row in proof['derivations']:
        current=(repo/row['current_path']).read_bytes();basis=(repo/row['basis_path']).read_bytes()
        need(ident(current)=={k:row['current'][k]for k in ('bytes','sha256')}
             and ident(basis)=={k:row['original'][k]for k in ('bytes','sha256')},'whole original/current supervisor identities')
        forward=basis.decode()
        for edit in row['edits']:
            need(forward.count(edit['before'])==edit['count'],'one complete forward source selector')
            forward=forward.replace(edit['before'],edit['after'])
        need(forward.encode()==current,'whole supervisor forward identity')
        reverse=current.decode()
        for edit in reversed(row['edits']):
            need(reverse.count(edit['after'])==edit['count'],'one complete source inverse selector')
            reverse=reverse.replace(edit['after'],edit['before'])
        need(reverse.encode()==basis and row['complete_original_source_byte_inverse']is True,'whole original supervisor byte inverse')
        need(b',900)'in current or b'timeout=900'in current,'original 900-second population deadline retained')
        results.append(dict(current=row['current_path'],basis=row['basis_path'],edits=len(row['edits']),complete_forward_and_inverse=True))
    admission=json.loads((repo/ADMISSION32).read_bytes())
    basis=(repo/FIXTURE24).read_bytes();current=(repo/FIXTURE32).read_bytes();reverse=current.decode()
    for edit in reversed(admission['substitutions']):
        need(reverse.count(edit['after'])==edit['count'],'whole original fixture inverse selector')
        reverse=reverse.replace(edit['after'],edit['before'])
    need(reverse.encode()==basis and admission['complete_original_source_byte_inverse']
         and admission['original_numeric_version_physical_storage_owner_retained_release_assertions_changed']is False,
         'all original numeric/Version/physical-storage/Owner fixture body assertions unchanged')
    need(ident(basis)==dict(bytes=25674,sha256='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a')
         and ident(current)==dict(bytes=26446,sha256='cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c'),'exact original24 and original32 population files')
    return dict(status='PASS_COMPLETE_ORIGINAL56_SOURCE_INVERSES_ONLY',supervisors=results,
                original32_to24_entire_fixture_inverse=True,fixtures_modified=False,native_executed=False,Torch_executed=False)
def main():
    q=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('repository','source-lock','output'):q.add_argument('--'+n,type=Path,required=True)
    q.add_argument('--source-lock-sha256',required=True);q.add_argument('--reference-prefix',type=Path);q.add_argument('--plan',action='store_true')
    a=q.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'assertion-enabled -I -S -B')
    repo=a.repository.resolve(strict=True);lockpath=a.source_lock.resolve(strict=True)
    need(pin(lockpath)['sha256']==a.source_lock_sha256,'entire fixed explicit source lock')
    lock=json.loads(lockpath.read_bytes())
    need(lock['schema']=='heptatorch.actual2895.original56.ci-source-lock.v1'and lock['functions']==2895
         and lock['source_sha256']==SOURCE and lock['native_sha256']==NATIVE,'fixed exact final runtime identity')
    pins=lock['files'];need(len(pins)==lock['file_count']and len(pins)>80,'entire fixed source census')
    need(Path(__file__).resolve()==repo/CI/'run.py'and pin(Path(__file__))==pins[CI+'/run.py'],'exact executing source coordinator')
    before=census(repo,pins);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    save(out/'source-inputs-before.json',before);shutil.copy2(lockpath,out/'source-lock.json')
    copied=out/'repository';copied.mkdir()
    for name in sorted(pins):
        dst=copied/name;dst.parent.mkdir(parents=True,exist_ok=True)
        with(repo/name).open('rb')as src,dst.open('xb')as target:shutil.copyfileobj(src,target,1<<20)
        dst.chmod(0o644)
    need(census(copied,pins)==before,'independent entire pinned source copy')
    parsed=0
    for name in pins:
        if name.endswith('.py'):ast.parse((copied/name).read_bytes(),filename=name);parsed+=1
    parent_lock_path=copied/PARENT/'source-lock.json'
    need(pin(parent_lock_path)['sha256']==PARENT_LOCK,'fixed complete parent pipeline source lock')
    parent_lock=json.loads(parent_lock_path.read_bytes())
    need(len(parent_lock['files'])==62 and all(pins.get(n)==p for n,p in parent_lock['files'].items()),'all62 original cold/hole4/environment inputs remain exact')
    inverses=complete_inverses(copied,pins);save(out/'complete-original56-source-inverses.json',inverses)
    parent_inverse=json.loads((copied/PARENT/'cold-fixed-source-inverse.json').read_bytes())
    parent_source=(copied/PARENT/'cold-fixed.py').read_text()
    for edit in reversed(parent_inverse['edits']):
        need(parent_source.count(edit['after'])==edit['count'],'whole fixed parent cold source inverse selector')
        parent_source=parent_source.replace(edit['after'],edit['before'])
    need(parent_source.encode()==(copied/PARENT/'cold.py').read_bytes(),'entire fixed original source-chain cold driver inverse')
    stages=[dict(name='unchanged-parent-cold-environment-hole4',actual_cold_builds=1,functions=2895,objects=55,native_build_processes=56,cases=4),
            dict(name='fresh-original32-reference',cases=32,backward_calls=96,original_inner_deadline_seconds=900),
            dict(name='actual-original32-native',cases=32,backward_calls=96,original_inner_deadline_seconds=900),
            dict(name='fresh-original24-reference',cases=24,backward_calls=72,original_inner_deadline_seconds=900),
            dict(name='actual-original24-native',cases=24,backward_calls=72,original_inner_deadline_seconds=900)]
    save(out/'plan.json',dict(status='PASS_COMPLETE_ORIGINAL56_CI_SOURCE_PLAN_ONLY',fixed_files=len(pins),python_AST_sources=parsed,stages=stages,
         source_inverses=inverses,actual_native_executed=False,actual_Torch_executed=False,old_lost56_relabelled=False,old_unknown816_restarted=False))
    if a.plan:
        after=census(repo,pins);need(after==before and census(copied,pins)==before,'complete plan source inputs unchanged')
        save(out/'source-inputs-after.json',after);print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL56_CI_SOURCE_PLAN_ONLY',fixed_files=len(pins),stages=len(stages))),flush=True);return
    need(a.reference_prefix is not None and not a.reference_prefix.exists(),'new independent reference environment')
    builder=load(copied,BUILDER,pins,'original56_whole_actual2895_process_capture')
    binding=load(copied,BINDING,pins,'original56_whole_actual2895_build_reader')
    terminals=[];native_groups=[];reference_groups=[];bound_before=None;bound_after=None;failure=None
    try:
        terminals.append(builder.run([sys.executable,'-I','-S','-B',str(copied/PARENT/'run.py'),
            '--repository',str(copied),'--source-lock',str(parent_lock_path),'--source-lock-sha256',PARENT_LOCK,
            '--reference-prefix',str(a.reference_prefix.absolute()),'--output',str(out/'parent')],out/'processes/01-unchanged-parent-pipeline',9000))
        parent_report=json.loads((out/'parent/qualification.json').read_bytes())
        need(parent_report['status']=='PASS_PUBLIC_ACTUAL2895_COLD_FRESH_REFERENCE_AND_COMPLETE_HOLE4'
             and parent_report['cases']==4 and parent_report['actual_cold_builds']==1
             and parent_report['source_sha256']==SOURCE and parent_report['native_sha256']==NATIVE
             and parent_report['complete_cold_binding_before_after']and parent_report['complete_native_predicates_and_entire_Owner_readback'],
             'entire unchanged actual parent cold/fresh4/native4 gate')
        cold=out/'parent/build/cold'
        need(pin(cold/'aggregate.hepta')['sha256']==SOURCE and pin(cold/'native/heptatorch')['sha256']==NATIVE,'whole exact same newly built image')
        bound_before=binding.bind(cold/'build.json',cold/'native/heptatorch');save(out/'complete-build-binding-before-original56.json',bound_before)
        environment=json.loads((out/'parent/environment/report.json').read_bytes())
        need(environment['status']=='PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT','fresh actual fixed interpreter/Torch environment')
        specifications=[
            dict(name='original32',cases=32,pairs=16,backwards=96,frames=1344,owners=5088,fixture=FIXTURE32,basis=FIXTURE24,
                 reference=REFERENCE32,native=TEST+'/native32.py',reference_status='PASS_FRESH_INTERLEAVED32_COMPLETE_THREE_LOADED_TORCH_REFERENCE',
                 native_status='PASS_ACTUAL2895_ORIGINAL32_COMPLETE_NATIVE_PREDICATES'),
            dict(name='original24',cases=24,pairs=12,backwards=72,frames=1008,owners=3816,fixture=FIXTURE24,basis=FIXTURE32,
                 reference=TEST+'/reference24.py',native=TEST+'/native24.py',reference_status='PASS_FRESH_ORIGINAL_LAYOUT24_COMPLETE_THREE_LOADED_TORCH_REFERENCE',
                 native_status='PASS_ACTUAL2895_ORIGINAL24_COMPLETE_NATIVE_PREDICATES')]
        for i,pop in enumerate(specifications):
            name=pop['name'];refout=out/(name+'-reference');nativeout=out/(name+'-native')
            terminals.append(builder.run([sys.executable,'-I','-S','-B',str(copied/pop['reference']),
                '--python',environment['python'],'--wheel',environment['wheel'],'--fixture',str(copied/pop['fixture']),
                '--basis',str(copied/pop['basis']),'--source-admission',str(copied/ADMISSION32),'--output',str(refout)],
                out/'processes'/('%02d-%s-fresh-reference'%(2+2*i,name)),1200))
            ref=json.loads((refout/'qualification.json').read_bytes())
            need(ref['status']==pop['reference_status']and ref['cases']==pop['cases']and ref['layout_dtype_pairs']==pop['pairs']
                 and ref['backward_calls']==pop['backwards']and ref['actual_Torch_executed']and ref['exact_observer_inverse']
                 and ref['all_four_helper_pins'],'all complete original fresh reference predicates')
            reference_groups.append(dict(name=name,qualification=pin(refout/'qualification.json'),reference=pin(refout/'actual/report.json')))
            terminals.append(builder.run([sys.executable,'-I','-S','-B',str(copied/pop['native']),
                '--build',str(cold),'--binding',str(copied/BINDING),'--fixture',str(copied/pop['fixture']),
                '--reference',str(refout/'actual/report.json'),'--output',str(nativeout)],
                out/'processes'/('%02d-%s-native'%(3+2*i,name)),1200))
            native=json.loads((nativeout/'qualification.json').read_bytes())
            need(native['status']==pop['native_status']and native['cases']==pop['cases']and native['layout_dtype_pairs']==pop['pairs']
                 and native['backward_calls']==pop['backwards']and native['frames']==pop['frames']and native['owner_observations']==pop['owners']
                 and native['all_owner_gzip_crc_and_EOF']and native['actual_native_executed']
                 and native['original_observer_assertions_preserved']and native['complete_build_binding_before_after_identical'],
                 'complete original population counts and all original numeric/Version/physical-storage/held/Owner/release predicates')
            native_groups.append(dict(name=name,qualification=pin(nativeout/'qualification.json'),cases=native['cases'],backward_calls=native['backward_calls'],
                 frames=native['frames'],owner_observations=native['owner_observations'],owner_logical_bytes=native['owner_logical_bytes'],
                 unique_owner_files=native['unique_owner_files'],all_unique_owner_bytes_read=native['all_unique_owner_bytes_read']))
        bound_after=binding.bind(cold/'build.json',cold/'native/heptatorch');save(out/'complete-build-binding-after-original56.json',bound_after)
        need(bound_after==bound_before,'every55object/56build-process/15input/3outer original before-after binding identical')
        save(out/'original56-qualification.json',dict(status='PASS_FRESH_ACTUAL2895_COMPLETE_ORIGINAL32_AND24',cases=56,backward_calls=168,
             frames=2352,owner_observations=8904,groups=native_groups,fresh_references=reference_groups,
             all_original_assertions_and_full_Owner_readback=True,complete_build_binding_before_after=True,actual_native_executed=True,actual_Torch_executed=True))
    except BaseException:
        failure=traceback.format_exc();save(out/'failure.json',dict(status='FAIL_FRESH_ACTUAL2895_ORIGINAL56_PIPELINE',traceback=failure,terminals=terminals,native_groups=native_groups))
        raise
    finally:
        after=census(repo,pins);copied_after=census(copied,pins)
        save(out/'source-inputs-after.json',after);save(out/'copied-source-inputs-after.json',copied_after)
        need(before==after==copied_after and pin(lockpath)['sha256']==a.source_lock_sha256,'all original and copied source/input files unchanged')
        if bound_before is not None and bound_after is None:
            after_failure=binding.bind(cold/'build.json',cold/'native/heptatorch');save(out/'complete-build-binding-after-failure.json',after_failure)
            need(after_failure==bound_before,'all complete original cold artifacts unchanged after failed population')
    report=dict(status='PASS_ONE_PUBLIC2895_COLD_HOLE4_AND_COMPLETE_ORIGINAL56',source_sha256=SOURCE,native_sha256=NATIVE,
        actual_cold_builds=1,functions=2895,objects=55,native_build_processes=56,original56_cases=56,original56_backward_calls=168,
        original56_frames=2352,original56_owner_observations=8904,parent_hole4_cases=4,total_new_native_cases=60,
        complete_original_numeric_Version_held_physical_storage_Owner_release_assertions=True,complete55_object_binding_before_after=True,
        all_unique_Owner_gzip_SHA_length_CRC_EOF_read=True,entire_source_lock_and_original_driver_inverses_before_after=True,
        parent_qualification=pin(out/'parent/qualification.json'),original56_qualification=pin(out/'original56-qualification.json'),
        original_population_inner_deadline_seconds=900,terminals=terminals,actual_fresh_fixed_Torch_executed=True,actual_HIA_executed=True,
        old_lost56_results_relabelled=False,old_unknown816_restarted=False,prior_native_qualification_transferred=False,
        complete_fixed_private17467_claimed=False,full_pytorch_rewrite_complete=False)
    save(out/'qualification.json',report)
    print(json.dumps({k:report[k]for k in ('status','source_sha256','native_sha256','actual_cold_builds','original56_cases','original56_backward_calls','original56_frames','original56_owner_observations','total_new_native_cases')},sort_keys=True),flush=True)
if __name__=='__main__':main()
