from pathlib import Path
import hashlib,json,sys,types
OLD=Path('/data/heptatorch-26f138-signbit97-unknown2504-v5')
NEW=Path('/data/heptatorch-26f138-signbit97-unknown2504-v6')
OUT=Path('/data/heptatorch-26f138-signbit97-v6-normalized-reference-probe-v1');OUT.mkdir(exist_ok=False)
package=OLD/'repository/tests/signbit_unknown_successors2504_v5';sys.path.insert(0,str(package))
import entry
profile,driver,_,_=entry.install(OLD/'preflight/u64max-successor/admission-config.json')
before=driver.evidence.custody.read
scope={'__file__':str(NEW/'repository/tests/signbit_unknown_successors2504_v6/derive.py'),'__name__':'signbit_v6_exact_whole_derivation'}
source=Path(scope['__file__']).read_bytes();exec(compile(source,scope['__file__'],'exec'),scope)
raw,proof=scope['derive_custody']()
helper=entry.module(raw,profile.repository/'tests/pinned_reference_custody.py','signbit_v6_old_actual_parent_probe',
    dict(EXACT_PARENT_PATH='tests/signbit_unknown_successors2504_v5/entry.py',EXACT_PARENT_VERIFY=before.__globals__['EXACT_PARENT_VERIFY']))
driver.evidence.custody.read=helper.read
events=[]
def audit(event,args):
    if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
        events.append(event);raise RuntimeError('reference probe cannot start a process')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        events.append('torch import');raise RuntimeError('reference probe cannot import Torch')
sys.addaudithook(audit)
inputs=driver.Inputs();records=Path(profile.config['execution_directory'])/'native'
reference=driver.evidence.read(profile.repository,records/'reference',records/'reference-execution',inputs.bind,False)
inputs.recheck();assert not events and 'torch' not in sys.modules
report=dict(status='PASS_ORIGINAL_V5_ACTUAL97_REFERENCE_WITH_CORRECT_NORMALIZED_STRICT_READER',
    source=entry.identity(source),derivation=proof,actual_parent_version=5,reader_version=6,
    parent_role_override_explicit='tests/signbit_unknown_successors2504_v5/entry.py',
    original_report=entry.identity((records/'reference/report.json').read_bytes()),
    strict_custody=reference['custody'],complete_inputs=inputs.records,
    original_reference_modified=False,Torch_executed=False,HIA_executed=False,
    no_numerical_qualification_granted=True,process_launch_attempts=events)
(OUT/'report.json').write_bytes(entry.encoded(report))
print(json.dumps({k:report[k] for k in ('status','original_report','Torch_executed','HIA_executed')}))
