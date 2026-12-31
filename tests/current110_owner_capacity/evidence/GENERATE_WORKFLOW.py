#!/usr/bin/env python3
"""Create an independent, triggerable Owner-v9 plus capacity-v2 workflow."""
import copy, hashlib, json
from pathlib import Path
ROOT=Path(__file__).parent
R=ROOT/'integration-v4';I=R/'install'
C=json.loads((R/'CI_COMPONENTS.json').read_bytes())
NAME='current110_owner_capacity';T='tools/current_runtime/';TEST='tests/'+NAME
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    assert p.read_bytes()==b
old=json.loads((ROOT/'inputs/owner-formal/.github/workflows/current110-query-journal.yml').read_bytes())
old_job=old['jobs']['cold-build']
checkout=copy.deepcopy(next(s for s in old_job['steps']if 'uses'in s and s['uses'].startswith('actions/checkout@')))
sparse=checkout['with']['sparse-checkout'].splitlines()
for name in ('/tools/current_runtime/'+NAME+'/', '/tests/'+NAME+'/', '/.github/workflows/current110-owner-capacity.yml'):
    if name not in sparse:sparse.append(name)
checkout['with']['sparse-checkout']='\n'.join(sparse)+'\n'
steps=[checkout,dict(name='Create fresh independent run and launch-record directories',
 run='set -euo pipefail\nroot="$RUNNER_TEMP/heptatorch-current110-owner-capacity-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"\ntest ! -e "$root"\nmkdir "$root"\nmkdir "$root/service-launch-records"\nprintf \'CURRENT110_CI_ROOT=%s\\n\' "$root" >> "$GITHUB_ENV"\n'),
 dict(id='restore',name='Restore and verify all canonical110 baseline bytes',
      run='set -euo pipefail\npython3 -I -S -B tools/current_runtime/materialize_current110.py --output "$CURRENT110_CI_ROOT/restored" --install-missing\n',**{'timeout-minutes':5}),
 dict(id='preflight',name='Verify all complete source relations, original controls and CI boundaries',
      run='set -euo pipefail\npython3 -I -S -B tests/current110_owner_capacity/test_integration.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/integration-tests.json" 2>&1 | tee "$CURRENT110_CI_ROOT/integration-tests.log"\n',**{'timeout-minutes':5})]
stages=[
 ('prepare',90,2147483648,19,'Prepare both exact source transformations in a private package'),
 ('source',600,4294967296,0,'Run the original complete110 source gate'),
 ('toolchain',600,4294967296,19,'Rebuild the exact toolchain in all four original processes'),
 ('native',600,4294967296,0,'Cold compile all64 units and link a fresh image under16MiB'),
 ('machine',600,4294967296,19,'Recompute all64 machine objects and every stack path'),
 ('api112',130,536870912,19,'Run all112 original public logical-not API cases'),
 ('copy112',420,4294967296,19,'Run all112 original copy cases and448 refusal checks'),
 ('fixed208',420,4294967296,19,'Run all208 original fixed-operation cases'),
 ('sgd-lifecycle',900,4294967296,19,'Run original112 named SGD and52 lifecycle cases'),
 ('original3043-matching',1300,4294967296,0,'Run the complete original3043 matching population'),
 ('original3043-canonical',1300,4294967296,0,'Run the complete original3043 canonical population'),
]
def stage_script(stage,wall,memory,nice):
    unit='heptatorch-current110-owner-capacity-'+stage
    driver=NAME+('_prepare_ci.py'if stage=='prepare'else'_ci.py')
    command=['/usr/bin/python3','-I','-S','-B','"$GITHUB_WORKSPACE/'+T+driver+'"']
    if stage!='prepare':command.append(stage)
    command+=['--unit','"$unit"','--repo','"$GITHUB_WORKSPACE"','--head','"$GITHUB_SHA"',
              '--output','"$CURRENT110_CI_ROOT/'+stage+'"']
    if stage=='prepare':
        command+=['--run-id','"$GITHUB_RUN_ID"','--run-attempt','"$GITHUB_RUN_ATTEMPT"','--job','"$GITHUB_JOB"']
    elif stage=='native':
        command+=['--toolchain','"$CURRENT110_CI_ROOT/toolchain/build"',
                  '--supervisor','"$GITHUB_WORKSPACE/'+T+NAME+'_supervised65.py"',
                  '--supervisor-bytes',str(C['supervisor']['bytes']),
                  '--supervisor-sha256',C['supervisor']['sha256']]
    elif stage in ('machine','api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical'):
        command+=['--native-report','"$CURRENT110_CI_ROOT/native/result/REPORT.json"']
        if stage!='machine':command+=['--machine-report','"$CURRENT110_CI_ROOT/machine/result/REPORT.json"']
    return ('set -euo pipefail\n'
      'unit="'+unit+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"\n'
      'record="$CURRENT110_CI_ROOT/service-launch-records/'+stage+'"\nmkdir "$record"\n'
      'set +e\nsudo systemd-run --unit="$unit" --service-type=exec --wait --pipe --collect --quiet \\\n'
      '  --property=MemoryMax='+str(memory)+' --property=MemoryAccounting=yes \\\n'
      '  --property=RuntimeMaxSec='+str(wall)+'s --property=TimeoutStopSec=5s --property=KillMode=control-group \\\n'
      '  --property=LimitCPU=infinity --property=Nice='+str(nice)+' \\\n'
      '  --property="User=$(id -un)" --property="Group=$(id -gn)" \\\n'
      '  --property="WorkingDirectory=$GITHUB_WORKSPACE" \\\n'
      '  '+' '.join(command)+' >"$record/stdout.log" 2>"$record/stderr.log"\n'
      'status=$?\nset -e\nprintf \'%s\\n\' "$status" >"$record/exit_code.txt"\n'
      'cat "$record/stdout.log"\ncat "$record/stderr.log" >&2\nexit "$status"\n')
for stage,wall,memory,nice,title in stages:
    condition=None
    if stage in ('api112','copy112','fixed208','sgd-lifecycle','original3043-matching','original3043-canonical'):
        condition="${{ !cancelled() && steps.machine.outcome == 'success' }}"
    step=dict(id=stage,name=title,run=stage_script(stage,wall,memory,nice))
    if condition is not None:step['if']=condition
    steps.append(step)
steps += [
 dict(name='Verify canonical PROFILE and all110 committed inputs remain unchanged',**{'if':"${{ always() && steps.restore.outcome == 'success' }}"},
      run='set -euo pipefail\npython3 -I -S -B tools/current_runtime/current110.py --package "$GITHUB_WORKSPACE/runtime/current110" check 2>&1 | tee "$CURRENT110_CI_ROOT/canonical-final-check.log"\ngit diff --exit-code -- runtime/current110\n'),
 dict(name='Collect every complete original file, final version and service state',**{'if':'${{ always() }}'},
      run='set -euo pipefail\npython3 -I -S -B tools/current_runtime/current110_owner_capacity_collect.py --root "$CURRENT110_CI_ROOT" --head "$GITHUB_SHA" --run-id "$GITHUB_RUN_ID" --run-attempt "$GITHUB_RUN_ATTEMPT" --job "$GITHUB_JOB"\n'),
 dict(name='Preserve all complete outputs including failed stages',**{'if':'${{ always() }}'},
      uses='actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
      **{'with':{'name':'current110-owner-v9-capacity-v2-complete-${{ github.run_id }}-${{ github.run_attempt }}',
                 'path':'${{ env.CURRENT110_CI_ROOT }}','include-hidden-files':True,'if-no-files-found':'error','compression-level':6,'retention-days':90}}),
]
workflow=dict(name='Isolated Owner-v9 plus capacity-v2 complete original applications',
  on={'workflow_dispatch':{},'push':{'paths':['.github/workflows/current110-owner-capacity.yml','tools/current_runtime/current110_owner_capacity*.py','tools/current_runtime/current110_owner_capacity/**','tests/current110_owner_capacity/**']}},
  permissions={'contents':'read','actions':'read'},
  concurrency={'group':'heptatorch-owner-v9-capacity-v2-${{ github.ref }}','cancel-in-progress':False},
  jobs={'owner_capacity':{'runs-on':'ubuntu-24.04','timeout-minutes':150,
                        'defaults':{'run':{'shell':'bash'}},'steps':steps}})
put(I/'.github/workflows/current110-owner-capacity.yml',enc(workflow))
for p in sorted((R/'inverses').iterdir()):put(I/TEST/'inverses'/p.name,p.read_bytes())
assets={p.relative_to(I).as_posix():pin(p.read_bytes())for p in sorted(I.rglob('*'))if p.is_file()}
put(I/TEST/'CONTROL_ASSETS.json',enc(dict(schema='heptatorch.owner-v9.capacity-v2.installed-controls.v1',files=assets,
 components=C,source_composition_actual_only=True,new_native_result=None,new_machine_result=None,new_application_results=None)))
put(R/'WORKFLOW_COMPONENTS.json',enc(dict(workflow=pin(enc(workflow)),stages=[dict(stage=n,wall_seconds=w,memory_max=m,nice=z)for n,w,m,z,_ in stages],assets=len(assets))))
print(json.dumps(dict(status='COMPLETE_INDEPENDENT_WORKFLOW',steps=len(steps),stages=len(stages),workflow=pin(enc(workflow)),assets=len(assets)),sort_keys=True))

