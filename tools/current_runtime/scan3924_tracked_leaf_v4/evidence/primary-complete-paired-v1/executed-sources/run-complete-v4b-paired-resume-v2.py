"""Run complete source admission and two new cold builds under original limits."""
from pathlib import Path
import hashlib, importlib.util, json, sys
ROOT=Path('/tmp/HeptaTorch-scan3924-tracked-leaf-H-v4b')
supervisor=Path('/tmp/HeptaTorch-scan3924-native-H-v2/projection-package/basis-process.py')
raw=supervisor.read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('tracked_leaf_original1200_supervisor',supervisor)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
def save(path,value):
    with path.open('x')as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write('\n')
def phase(name,args):
    control=ROOT/(name+'-control');control.mkdir(exist_ok=False)
    command=[sys.executable,'-I','-S','-B',*map(str,args)]
    save(control/'request.json',dict(argv=command,cwd=str(ROOT),timeout_seconds=1200))
    receipt=process.execute(command,control,1200,cwd=ROOT,mirror_stderr=False)
    save(control/'terminal.json',receipt)
    assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt.get('timed_out',False) and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
    return receipt
lock='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863'
source_receipt=json.loads((ROOT/'initial-source-retry1-control/terminal.json').read_bytes())
assert source_receipt['exit_code']==0 and source_receipt['stdout_EOF'] and source_receipt['stderr_EOF'] and not source_receipt.get('timed_out',False) and not source_receipt['forced_cleanup'] and not source_receipt['cleanup_errors'] and not source_receipt['running_descendants_after_cleanup']
source=json.loads((ROOT/'initial-source-retry1.json').read_bytes())
assert source['status']=='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY' and source['external_calls']==31898
paired_receipt=phase('paired-resume-v2',[ROOT/'source/build-paired.py','--partition',ROOT/'partition','--manifest-sha256',source['candidate_manifest']['sha256'],'--external-calls',31898,'--output',Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4b-paired-native'),'--source-lock-sha256',lock])
paired=json.loads((Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4b-paired-native/paired.json')).read_bytes())
assert paired['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'
assert paired['native']==dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf')
save(ROOT/'root-build-control-retry1.json',dict(status='PASS_COMPLETE_TRACKED_LEAF_SOURCE_AND_PAIRED_COLD_BUILD',source_receipt=source_receipt,paired_receipt=paired_receipt,native=paired['native'],source=source['source'],source_lock=lock,full_pytorch_rewrite_complete=False,numerical_qualification_granted=False))
print(json.dumps(dict(status='PASS_COMPLETE_TRACKED_LEAF_SOURCE_AND_PAIRED_COLD_BUILD',native=paired['native'],source=source['source'],external_calls=source['external_calls']),sort_keys=True))
