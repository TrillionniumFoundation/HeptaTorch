"""Read an actual failed-v1 reference with corrected v2 boundary and explicit v1 parent."""
from pathlib import Path
import argparse,json,sys
parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--family',required=True)
args=parser.parse_args();family=args.family
OLD=Path('/data/heptatorch-26f138-forward-families-exact2504-v1')
NEW=Path('/data/heptatorch-26f138-forward-families-exact2504-v2')
OUT=Path('/data/heptatorch-26f138-forward-families2504-v2-reference-probes')/family
package=OLD/'repository/tests/forward_families_exact2504_v1';sys.path.insert(0,str(package))
import entry
entry.need(family in entry.derive.FAMILIES,'one original fixed family')
OUT.mkdir(parents=True,exist_ok=False)
profile,driver,_,_=entry.install(OLD/'preflight'/family/'admission-config.json')
inputs=driver.Inputs();original_module=driver.module;helper_path=profile.repository/'tests/pinned_reference_custody.py'
old_helper=original_module(helper_path,'family_v2_probe_original_custody',inputs.bind)
before=old_helper.read
scope={'__file__':str(NEW/'repository/tests/forward_families_exact2504_v2/derive.py'),'__name__':'family_v2_exact_whole_derivation'}
source=Path(scope['__file__']).read_bytes();exec(compile(source,scope['__file__'],'exec'),scope)
raw,proof=scope['derive_custody'](family)
helper=entry.module(raw,helper_path,'family_v2_explicit_old_actual_parent_probe',dict(
    EXACT_PARENT_PATH='tests/forward_families_exact2504_v1/entry.py',
    EXACT_REFERENCE_PATH='tests/'+family+'/reference.py',EXACT_PARENT_VERIFY=before.__globals__['EXACT_PARENT_VERIFY']))
def bound_module(path,name,bind):
    result=original_module(path,name,bind)
    if Path(path).resolve(strict=True)==helper_path:result.read=helper.read
    return result
driver.module=bound_module
if hasattr(driver,'custody'):driver.custody.read=helper.read
events=[]
def audit(event,args):
    if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
        events.append(event);raise RuntimeError('reference probe cannot start a process')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        events.append('torch import');raise RuntimeError('reference probe cannot import Torch')
sys.addaudithook(audit)
records=Path(profile.config['execution_directory'])/'native'
reference=driver.reference(profile.repository,records/'reference',records/'reference-execution',inputs,False)
inputs.recheck();entry.need(not events and 'torch' not in sys.modules,'no process or Torch in reader')
entry.need(entry.identity(Path(scope['__file__']).read_bytes())==entry.identity(source),'entire corrected reader unchanged')
report=dict(status='PASS_ORIGINAL_V1_ACTUAL_REFERENCE_WITH_CORRECT_OUTER_SCHEMA',family=family,
    cases=len(reference['report']['rows']),source=entry.identity(source),derivation=proof,actual_parent_version=1,reader_version=2,
    parent_role_override_explicit='tests/forward_families_exact2504_v1/entry.py',
    original_report=entry.identity((records/'reference/report.json').read_bytes()),
    strict_custody=reference['custody'],complete_inputs=inputs.records,
    original_reference_modified=False,Torch_executed=False,HIA_executed=False,
    no_numerical_qualification_granted=True,process_launch_attempts=events)
(OUT/'report.json').write_bytes(entry.encoded(report))
print(json.dumps({k:report[k] for k in ('status','family','cases','original_report','Torch_executed','HIA_executed')}))
