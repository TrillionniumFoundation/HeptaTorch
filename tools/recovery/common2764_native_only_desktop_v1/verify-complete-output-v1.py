#!/usr/bin/env python3
"""Read all completed native-only bytes and rerun the frozen whole seven-build admission."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,time,traceback
from types import SimpleNamespace
N=Path('/tmp/HeptaTorch-common2764-native-only-20261216-v1'); E=N/'execution'; R=N/'HeptaTorch'
O=N/'independent-readback-v1'
assert not O.exists()
O.mkdir()
def identity(path):
    h=hashlib.sha256(); size=0
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b); size+=len(b)
    return dict(bytes=size,sha256=h.hexdigest())
def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def census(root):
    out={}
    for p in sorted(root.rglob('*')):
        s=p.lstat()
        if stat.S_ISDIR(s.st_mode): out[str(p.relative_to(root))]=dict(type='directory',mode=stat.S_IMODE(s.st_mode))
        else:
            assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, ('only original regular evidence',p,s.st_mode,s.st_nlink)
            v=identity(p); a=p.stat()
            assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode),('stable read',p)
            out[str(p.relative_to(root))]=dict(type='file',mode=stat.S_IMODE(s.st_mode),**v,
                xattrs={k:os.getxattr(p,k).hex() for k in sorted(os.listxattr(p))})
    return out
started=time.monotonic()
try:
    before=census(E)
    dump(O/'complete-output-inventory-before.json',before)
    spec=importlib.util.spec_from_file_location('frozen_native_only_result_reader',N/'controller-v2.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);ci=m.ci
    report=json.loads((E/'report.json').read_bytes());plan=json.loads((E/'plan.json').read_bytes())
    assert report['status']=='PASS_PARTIAL_NATIVE_ONLY_SEVEN_COLD_BUILDS_AND_COMPLETE_SOURCE_ADMISSION'
    assert report['runtime_native_executed'] is report['actual_fresh_Torch_executed'] is report['numerical_qualification_granted'] is False
    assert report['full_original23_success_claimed'] is False and report['direct_native_cases']==0
    lock,inputs=ci.fixed_inputs()
    assert inputs==report['source_inputs'] and len(inputs)==579
    assert ci.make_plan(E,lock,inputs)==plan and len(plan['stages'])==23
    selected=m.selected_stages(plan)
    assert [x['name'] for x in selected]==report['executed_original_stages']==m.EXPECTED
    assert len(report['processes'])==len(selected)==16
    old_lock,_=ci.previous.fixed_inputs();resources=ci.previous.resource_module(old_lock)
    profile=ci.limits();assert profile==report['hosted_resource_profile']
    startup=json.loads((E/'resource-startup.json').read_bytes())
    assert startup['profile']==profile and resources.violation(startup['observation'],profile,startup=True) is None
    observations=json.loads((E/'resource-observations.json').read_bytes())
    assert observations==report['hosted_resource_observations'] and len(observations)==16
    processes=[]
    for row,request,obs in zip(report['processes'],selected,observations):
        assert row['name']==request['name']==obs['stage']
        p=E/'processes'/row['name'];receipt=row['receipt']
        assert json.loads((p/'request.json').read_bytes())==request==json.loads((E/'requests'/(row['name']+'.json')).read_bytes())
        assert json.loads((p/'process.json').read_bytes())==receipt
        assert receipt['argv']==request['argv'] and receipt['timeout_seconds']==request['timeout_seconds']
        assert row['expected_exit']==request['expected_exit']==0
        ci.complete_process(receipt,p,0)
        rr=json.loads((p/'resource-report.json').read_bytes())
        assert receipt.get('resource_violation') is None and rr['actual_process_resource_violation'] is None and rr['final_resource_violation'] is None and rr['profile']==profile
        assert resources.violation(obs['before'],profile) is None and resources.violation(obs['after'],profile) is None
        processes.append(dict(name=row['name'],process=identity(p/'process.json'),resource=identity(p/'resource-report.json'),
            exit_code=receipt['exit_code'],stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'],
            stdout_bytes=receipt['stdout_bytes'],stderr_bytes=receipt['stderr_bytes']))
    assert m.native_only_results(E)==report['complete_results']
    args=SimpleNamespace(binary=E/'common2764-build/native/heptatorch',build_report=E/'common2764-build/native/build.json',
        parent_source=E/'common2712-build/aggregate.hepta',parent_build_report=E/'common2712-build/native/build.json',
        seed_parent_source=E/'common2711-build/aggregate.hepta',seed_parent_build_report=E/'common2711-build/native/build.json',
        ancestor_source=E/'common2699-build/aggregate.hepta',ancestor_build_report=E/'common2699-build/native/build.json',
        base_build_report=E/'common2678-build/native/build.json',common_build_report=E/'common2671-build/native/build.json',
        donor_parent_source=E/'donor2553/aggregate.hepta',layout_build_report=E/'common2713-build/native/build.json')
    complete=ci.gate_binding().bind(args)
    original=json.loads((E/'joint-cold-observation/complete-build-before.json').read_bytes())
    assert complete==original==json.loads((E/'joint-cold-observation/complete-build-after.json').read_bytes())
    dump(O/'complete-independent-seven-build-admission.json',complete)
    for relative,pin in inputs.items():
        assert identity(R/relative)==pin==identity(E/'coordinator-producers'/relative)
        assert stat.S_IMODE((R/relative).stat().st_mode)==stat.S_IMODE((E/'coordinator-producers'/relative).stat().st_mode)
    after=census(E);assert after==before
    dump(O/'complete-output-inventory-after.json',after)
    observed=report['complete_results']['observed_final_execution']
    result=dict(schema='heptatorch.common2764.partial-native-only-independent-readback.v1',
        status='PASS_ALL_ORIGINAL_OUTPUT_BYTES_AND_FULL_SEVEN_BUILD_ADMISSION_REEXECUTED',
        original_report=identity(E/'report.json'),original_plan=identity(E/'plan.json'),
        controller=identity(N/'controller-v2.py'),original_execute_derivation=identity(N/'native-only-execute-inverse.json'),
        output_inventory=identity(O/'complete-output-inventory-before.json'),
        complete_independent_admission=identity(O/'complete-independent-seven-build-admission.json'),
        final_image=observed,complete_current_cold_builds=report['complete_cold_builds'],
        original_processes=processes,complete_fixed_sources=579,
        complete_output_entries=len(before),complete_output_files=sum(v['type']=='file' for v in before.values()),
        complete_output_file_bytes=sum(v.get('bytes',0) for v in before.values()),
        all_original_inputs_and_captured_modes_unchanged=True,whole_original_output_census_before_after_equal=True,
        all_original_process_EOF_exit_resource_predicates_reexecuted=True,
        complete_frozen_seven_build_binding_reexecuted=True,
        full_original23_success_claimed=False,original_historical_failures_reclassified=False,
        native_runtime_executed_by_readback=False,Torch_executed=False,numerical_qualification_granted=False,
        elapsed_seconds=time.monotonic()-started)
    dump(O/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','final_image','complete_output_entries','complete_output_files','complete_output_file_bytes','elapsed_seconds')},sort_keys=True))
except BaseException:
    dump(O/'failure.json',dict(status='FAIL_INDEPENDENT_READBACK_RETAINED',traceback=traceback.format_exc()))
    raise
