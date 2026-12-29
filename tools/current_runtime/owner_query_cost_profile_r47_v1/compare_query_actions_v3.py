"""Compare original query actions with fixed Owner bytes and native image."""
import gc
import hashlib
import json
import os
from pathlib import Path
import resource
import statistics
import sys
import time
import types


def pin(path):
    raw=path.read_bytes()
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def cpu(pid):
    fields=Path('/proc/%s/stat'%pid).read_text().rsplit(')',1)[1].split()
    return (int(fields[11])+int(fields[12]))/os.sysconf('SC_CLK_TCK')


def counters(pid):
    fields=Path('/proc/%s/stat'%pid).read_text().rsplit(')',1)[1].split()
    return {'utime_ticks':int(fields[11]), 'stime_ticks':int(fields[12]),
            'minor_faults':int(fields[7]), 'major_faults':int(fields[9])}


def main():
    out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
    resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    root=Path('/home/qq/HeptaTorch-work/r47-complex32-native-integration-39d4e389')
    index_path=root/'source-v5/STATIC_SOURCE_INDEX.json'
    assert pin(index_path)['sha256']=='92dc75644bf19746563a2ea2dc49db66f9481c3e7cbd99cb5f0ca4b64f2d5cc1'
    index=json.loads(index_path.read_text());inputs={}
    for group,n in [('source82',82),('client14',14),('canonical_client14',14)]:
        assert len(index[group])==n
        for entry in index[group].values():
            identity={k:entry[k] for k in ['bytes','sha256']};assert pin(Path(entry['path']))==identity;inputs[entry['path']]=identity
    binary=root/'cold-v2/heptatorch'
    assert pin(binary)['sha256']=='83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab'
    observer=Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/original-suite-adapter-v1/repository/tests/f32_mean_original_gradient/owner/owner_observer.py')
    assert pin(observer)['sha256']=='663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'
    owner=types.ModuleType('original_owner');owner.__file__=str(observer);exec(compile(observer.read_bytes(),str(observer),'exec'),owner.__dict__)
    sys.path.insert(0,str(root/'source-v5/candidate/client14'))
    import heptatorch as ht
    report={'schema':'r47.query96.action-cost-profile.v2','scope':'Diagnostic original action2 versus action3; no source edits, no original3043 qualification.', 'source_index':dict(path=str(index_path),**pin(index_path)),'native':dict(path=str(binary),**pin(binary)),'harness':pin(Path(__file__)),'observed_rlimit_as':resource.getrlimit(resource.RLIMIT_AS),'rows':[],'status':'RUNNING'}
    def publish():(out/'REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    session=ht.TensorSession(binary,expected_sha256=report['native']['sha256'],trace_directory=out/'wire',timeout=30)
    report['native_limits']=Path('/proc/%s/limits'%session.native.pid).read_text()
    try:
        for _ in range(3000):
            temporary=session.tensor([1.0],dtype=ht.float32);temporary.release()
        x=session.tensor([2.0,3.0],dtype=ht.float32,requires_grad=True);y=x*x;node=y.grad_fn
        assert y.tolist()==[4.0,9.0]
        probe=owner.proxy(session.native)
        basis=probe.owner();memory=owner.Memory(basis['bytes'])
        report.update(churn_constructions=3000,owner_bytes=basis['length'],owner_sha256=hashlib.sha256(basis['bytes']).hexdigest(),slots=memory.slots,next_node=memory.q(8),live_counts=memory.live_counts())
        for ordinal,action in enumerate([2,3,3,2,2,3]):
            before_counters=counters(session.native.pid);startcpu=cpu(session.native.pid);start=time.perf_counter_ns()
            observed=[session.native._graph_probe(node._lease,action) for _ in range(1000)]
            elapsed=time.perf_counter_ns()-start;elapsedcpu=cpu(session.native.pid)-startcpu;after_counters=counters(session.native.pid)
            assert observed==[True]*1000
            after=probe.owner();assert after['bytes']==basis['bytes']
            row={'ordinal':ordinal,'action':action,'queries':1000,'native_counters_before':before_counters,'native_counters_after':after_counters,'native_counter_delta':{k:after_counters[k]-before_counters[k] for k in before_counters},'wall_ns':elapsed,'native_cpu_seconds':elapsedcpu,'all_observations_true':True,'full_owner_bytes_unchanged':True,'pointer_before':basis['pointer'],'pointer_after':after['pointer']}
            report['rows'].append(row);publish();print(json.dumps(row),flush=True)
        y.release();report['after_public_release']={'action2':session.native._graph_probe(node._lease,2),'action3':session.native._graph_probe(node._lease,3)};assert report['after_public_release']['action2'] is False and report['after_public_release']['action3'] is True
        del node;gc.collect();x.release()
        assert all(pin(Path(path))==identity for path,identity in inputs.items())
        report['all110_inputs_unchanged']=True;report['status']='PASS_DIAGNOSTIC_ACTION_COST_ONLY'
    except BaseException as error:
        report['status']='FAIL';report['failure']={'type':type(error).__name__,'message':str(error)};raise
    finally:
        session.close();report['native_exit_code']=session.native._process.returncode;report['cleanup_errors']=session.native.cleanup_errors
        report['wire_files']={p.name:pin(p) for p in sorted((out/'wire').iterdir()) if p.is_file()}
        if report['native_exit_code']!=0 or report['cleanup_errors']:report['status']='FAIL'
        publish()
    return 0 if report['status'].startswith('PASS') else 1


if __name__=='__main__':raise SystemExit(main())
