from pathlib import Path
import copy,json,hashlib,subprocess
ROOT=Path(__file__).parent
old=json.loads((ROOT/'original/current110-native.yml').read_bytes())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def capture_service(script,stage):
 marker='sudo systemd-run';assert script.count(marker)==1
 offset=script.index(marker);prefix=script[:offset];command=script[offset:].rstrip('\n')
 wrapped=prefix+'record_root="$CURRENT110_CI_ROOT/service-launch-records"\nmkdir -p "$record_root"\nset +e\n'+command+' > "$record_root/'+stage+'.stdout" 2> "$record_root/'+stage+'.stderr"\n'
 wrapped+='code=$?\nset -e\nprintf \'%s\\n\' "$code" > "$record_root/'+stage+'.exit_code"\ncat "$record_root/'+stage+'.stdout"\ncat "$record_root/'+stage+'.stderr" >&2\nexit "$code"\n'
 assert command in wrapped
 return wrapped,command
original_steps=old['jobs']['cold-build']['steps']
steps=[copy.deepcopy(x)for x in original_steps[:8]]
steps[0]['name']='Set fresh isolated capacity output'
steps[0]['run']=steps[0]['run'].replace('heptatorch-current110-%s-%s','heptatorch-current110-capacity-%s-%s')
checkout=steps[1]['with']['sparse-checkout'].splitlines()
checkout=[s for s in checkout if not any(v in s for v in ('current110_api112/','current110_copy_fixed/','r54_page_stack_probe_chain_v1/','current110_sgd_lifecycle/','current110_original3043/'))]
checkout += ['/.github/workflows/current110-capacity.yml','/tools/current_runtime/current110_capacity_v2/','/tests/current110_capacity/']
steps[1]['with']['sparse-checkout']='\n'.join(checkout)+'\n'
steps[1]['name']='Check out full canonical source and immutable private capacity inputs'
steps[3]['run']='''set -euo pipefail
python3 -I -S -B - <<'CHECK'
import ast,json,subprocess
from pathlib import Path
roots=[Path('runtime/current110'),Path('tools/current_runtime/current110_toolchain'),Path('tools/current_runtime/current110_capacity_v2'),Path('tests/current110_entry'),Path('tests/current110_supervisor'),Path('tests/current110_machine64'),Path('tests/current110_capacity')]
files={p for root in roots for p in root.rglob('*.py')}
files.update(Path('tools/current_runtime').glob('current110*.py'))
files.update(Path('tools/current_runtime')/name for name in ('materialize_current110.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'))
for path in sorted(files):
    raw=path.read_bytes();ast.parse(raw,filename=str(path));compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
workflow=json.loads(Path('.github/workflows/current110-capacity.yml').read_bytes())
for step in workflow['jobs']['capacity']['steps']:
    if 'run' in step:subprocess.run(['/usr/bin/bash','-n'],input=step['run'].encode(),check=True)
print(json.dumps({'status':'PASS_COMPLETE_CAPACITY_PYTHON_AND_WORKFLOW_SYNTAX_ONLY','complete_python_files':len(files),'native_tools_executed':False},sort_keys=True))
CHECK
'''
steps.append({'name':'Verify exact original ten stages and capacity boundaries','id':'capacity-controls','timeout-minutes':5,'run':'set -euo pipefail\npython3 -I -S -B tests/current110_capacity/test_integration.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/capacity-controls.json" 2>&1 | tee "$CURRENT110_CI_ROOT/capacity-controls.log"\n'})
baseline=[]
for stage in ('source','toolchain','native','machine'):
 s=copy.deepcopy(next(x for x in original_steps if x.get('id')==stage))
 before=s['run'];isolated=before.replace('/current110_ci.py','/current110_capacity_ci.py')
 s['run'],command=capture_service(isolated,stage)
 assert before.count('/current110_ci.py')==1
 steps.append(s);baseline.append({'stage':stage,'original_run':before,'isolated_run':s['run'],
     'original_command':before[before.index('sudo systemd-run'):].rstrip('\n'),'isolated_command':command,
     'only_command_driver_path_changed':True,'complete_raw_launch_streams_and_exit_code':True})
for stage,predecessor,nice in [('capacity-semantics','machine',19),('capacity-prepare','capacity-semantics',19),('capacity-native','capacity-prepare',0),('capacity-machine','capacity-native',19),('capacity-readback','capacity-machine',19)]:
 command='''set -euo pipefail
unit="heptatorch-current110-STAGE-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
sudo systemd-run --unit="$unit" --service-type=exec --wait --pipe --collect --quiet \\
  --property=MemoryMax=4294967296 --property=MemoryAccounting=yes \\
  --property=RuntimeMaxSec=600s --property=TimeoutStopSec=5s --property=KillMode=control-group \\
  --property=LimitCPU=infinity --property=Nice=NICE \\
  --property="User=$(id -un)" --property="Group=$(id -gn)" \\
  --property="WorkingDirectory=$GITHUB_WORKSPACE" \\
  /usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/tools/current_runtime/current110_capacity_ci.py" STAGE \\
  --unit "$unit" --repo "$GITHUB_WORKSPACE" --head "$GITHUB_SHA" \\
  --run-id "$GITHUB_RUN_ID" --run-attempt "$GITHUB_RUN_ATTEMPT" --job "$GITHUB_JOB" \\
  --output "$CURRENT110_CI_ROOT/STAGE"
'''.replace('STAGE',stage).replace('NICE',str(nice))
 command,_=capture_service(command,stage)
 steps.append({'name':{'capacity-semantics':'Execute all4271 new semantic cases and complete trap proofs','capacity-prepare':'Prepare private110 and rerun complete baseline64 machine readback','capacity-native':'Fresh compile all64 private units and link under original16MiB cap','capacity-machine':'Decode every private object and complete stack path','capacity-readback':'Compare all128 objects and retain complete new capacity evidence'}[stage],
 'id':stage,'if':"${{ !cancelled() && steps."+predecessor+".outcome == 'success' && steps.capacity-controls.outcome == 'success' }}",'run':command})
steps.append({'name':'Collect every complete raw artifact and actual service termination','id':'capacity-collection','if':'${{ always() }}','timeout-minutes':10,
 'run':'set -euo pipefail\npython3 -I -S -B tools/current_runtime/current110_capacity_collect.py --root "$CURRENT110_CI_ROOT" --repo "$GITHUB_WORKSPACE" --head "$GITHUB_SHA" --run-id "$GITHUB_RUN_ID" --run-attempt "$GITHUB_RUN_ATTEMPT" --job "$GITHUB_JOB"\n'})
steps.append({'name':'Always preserve complete baseline private sources128objects and failures','if':'${{ always() }}','uses':'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
 'with':{'name':'current110-capacity-complete-${{ github.run_id }}-${{ github.run_attempt }}','path':'${{ env.CURRENT110_CI_ROOT }}','if-no-files-found':'error','compression-level':6,'retention-days':14,'include-hidden-files':True}})
paths=[p for p in old['on']['push']['paths'] if not any(v in p for v in ('api112','copy_fixed','probe_chain','original3043','current110-native.yml'))]
paths+=['tools/current_runtime/current110_capacity_v2/**','tests/current110_capacity/**','.github/workflows/current110-capacity.yml']
workflow={'name':'Isolated current110 capacity candidate complete cold build','on':{'push':{'branches':['main'],'paths':paths},'workflow_dispatch':{}},
 'permissions':{'contents':'read'},'concurrency':{'group':'heptatorch-current110-capacity-${{ github.ref }}','cancel-in-progress':False},
 'jobs':{'capacity':{'runs-on':'ubuntu-24.04','timeout-minutes':150,'permissions':{'contents':'read'},'defaults':{'run':{'shell':'bash'}},'steps':steps}}}
raw=enc(workflow);(ROOT/'prepared/current110-capacity.yml').write_bytes(raw)
for s in steps:
 if 'run'in s:subprocess.run(['/usr/bin/bash','-n'],input=s['run'].encode(),check=True)
relation={'schema':'heptatorch.capacity-ci.workflow-whole-relation.v2','original':{'whole_utf8':(ROOT/'original/current110-native.yml').read_text(),**pin((ROOT/'original/current110-native.yml').read_bytes())},'independent':{'whole_utf8':raw.decode(),**pin(raw)},'baseline_four_exact_run_relations':baseline,
 'original_native_workflow_modified':False,'old_stage_functions_modified':False,'same_run_baseline_first':True,'isolated_capacity_stages':5,'active_PROFILE_modified':False,'artifact_upload_always':True,'native_executed':False}
(ROOT/'prepared/WHOLE_WORKFLOW_RELATION.json').write_bytes(enc(relation))
print(json.dumps({'status':'PASS_WORKFLOW_JSON_AND_BASH_SYNTAX','steps':len(steps),'run_steps':sum('run'in s for s in steps),'workflow':pin(raw),'all4baseline_argv_only_driver_path_change':True},sort_keys=True))
