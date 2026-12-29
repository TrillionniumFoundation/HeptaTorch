from pathlib import Path
import hashlib,json,os,sys
base=Path('/home/qq/heptatorch-work/9104446caa89')
repo=base/'native-core-module-recovery/frozen-module-v2-repo-v2'
source=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b')
native=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4/native')
output=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-original374-v3')
execution=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-original374-execution-v3')
index_sha='c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a'
image_sha='a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef'
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert not output.exists() and not execution.exists()
assert pin(source/'SOURCE_INDEX.json')=={'bytes':22939,'sha256':index_sha}
assert pin(native/'heptatorch')=={'bytes':16773120,'sha256':image_sha}
assert pin(repo/'tests/integrated_module_gradient_r54_v2/FROZEN_INPUTS.json')=={'bytes':5031,'sha256':'39f4399805f2e93e84e76f58cd5011a01dd8c0f8d02d91ed1195cd24b08cfa3b'}
assert pin(source/'REPORT.json')=={'bytes':118219,'sha256':'d327ff20aac5722ad4e6e14aa29e1c37f1c0f9339f01a9fd024dc405843c0d93'}
assert pin(native.parent/'COLD_PROCESS.json')=={'bytes':74545,'sha256':'c9dec7eb1cc10b7b742ab1382eeed83bd97631271493c7a51c78c2f95140fb7e'}
assert pin(native/'build.json')=={'bytes':109077,'sha256':'c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254'}
record=json.loads((native/'build.json').read_bytes())
assert record['status']=='PASS_NATIVE_BUILD_ONLY' and record['objects_reused'] is False
assert len(record['processes'])==65 and record['native_sha256']==image_sha and record['all_inputs_unchanged']
command=[sys.executable,'-I','-S','-B',str(repo/'tests/integrated_module_gradient_r54_v2/qualify.py'),
 '--candidate',str(source/'candidate'),'--composition-index',str(source/'SOURCE_INDEX.json'),
 '--source-index-sha256',index_sha,'--binary',str(native/'heptatorch'),'--expected-sha256',image_sha,
 '--build-report',str(native/'build.json'),'--output',str(output),'--label','module32-r54-c8fd-a49e2c93-original374']
execution.mkdir(parents=True)
custody={'schema':'heptatorch.module-gradient.unified-execution-custody.r54.v1','command':command,
 'selected_source_index':pin(source/'SOURCE_INDEX.json'),'selected_native':pin(native/'heptatorch'),
 'selected_complete_fresh_build':pin(native/'build.json'),'fresh_build_processes':65,'objects_reused':False,
 'selected_source_preparation':pin(source/'REPORT.json'),'selected_original_cold_process':pin(native.parent/'COLD_PROCESS.json'),
 'original_cases_per_role':187,'roles':['client14','canonical-client14'],'original_total':374,
 'original_module_frozen_inputs':pin(repo/'tests/integrated_module_gradient_r54_v2/FROZEN_INPUTS.json'),
 'original_module_plan':pin(repo/'tests/integrated_module_gradient_r54_v2/FIXED_PLAN.json'),
 'frozen_runner_recovery':pin(base/'native-core-module-recovery/FROZEN_MODULE_V2_RECOVERY_V2.json'),
 'scope':'The unchanged qualifier binds complete currentc8fd source and actual fresha49e2c93 65-process build. Its original_native_build_reused/new_cold_build_performed fields describe this qualification stage; prior2c09/61272971, current0d2d/7447179d and currentbd848/ef0bac92 failures remain preserved.',
 'qualification_result':None,'full_pytorch_rewrite_complete':False}
(execution/'EXECUTION_INPUTS.json').write_text(json.dumps(custody,sort_keys=True,indent=2)+'\n')
sys.stdout.flush();sys.stderr.flush();os.execv(sys.executable,command)
