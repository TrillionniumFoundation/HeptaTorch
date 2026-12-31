#!/usr/bin/env python3
"""Derive a separate same-live-job three-classifier workflow and complete readbacks."""
import ast,copy,hashlib,importlib.util,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent;I=R/'inputs/ci975';O=R/'integration'
spec=importlib.util.spec_from_file_location('classification_full_derivation',R/'PREPARE_NATIVE_ROUTE.recovered.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
def pin(v):return G.pin(v)
def enc(v):return G.enc(v)
def change(s,a,b):
    assert a in s,(a[:100],s[:100]);return s.replace(a,b)
def walk(v,f):
    if isinstance(v,str):return f(v)
    if isinstance(v,list):return [walk(x,f)for x in v]
    if isinstance(v,dict):return {f(k):walk(x,f)for k,x in v.items()}
    return v
def main():
    O.mkdir(exist_ok=True)
    e=G.Edit((I/'READ_REFERENCE_REPORTS.py').read_bytes())
    e.all('native975','classification1799','separate classification streams retain all original environment files')
    e.one('"classification1799-regression-report.json", "classification1799.stdout", "classification1799.stderr")',
          '"classification1799-regression-report.json", "classification1799-readback-report.json",\n                    "classification1799.stdout", "classification1799.stderr")',
          'preserve the complete new readback boundary fixture report')
    ref,refrel=G.finish(e)
    e=G.Edit((I/'READ_NATIVE975_REPORTS.py').read_bytes());G.names(e)
    e.all('CURRENT110_NATIVE975_ARTIFACT','CURRENT110_CLASSIFICATION1799_ARTIFACT','bounded explicit transport identity')
    e.all('PASS_COMPLETE975_GENUINE_CI_NATIVE_TORCH_COMPARISON','PASS_COMPLETE1799_GENUINE_CI_NATIVE_TORCH_COMPARISON','whole classification stage status')
    e.all('PASS_ORIGINAL731_ADDITIONAL244_GENUINE_CI_NATIVE_TORCH_COMPARISON','PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON','both original populations')
    e.all('PASS_ORIGINAL731_AND_ADDITIONAL244_LOGICAL_NOT_NATIVE_ACTUAL_TORCH','PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH','actual original aggregate status')
    e.one('value.get("cases") == value.get("calls") == 975','value.get("cases") == 1799 and value.get("calls") == 5397','original complete cases and all three calls')
    e.one('all 975 cases and calls','all 1799 cases and 5397 calls','accurate artifact status description')
    native,nativerel=G.finish(e)
    old=(I/'REFERENCE_WORKFLOW.yml').read_bytes();before=json.loads(old)
    workflow=walk(copy.deepcopy(before),lambda s:s.replace('current110_native975','current110_classification1799').replace('native975','classification1799').replace('NATIVE975','CLASSIFICATION1799').replace('current110-reference.yml','current110-classification1799.yml'))
    workflow['name']='Current110 complete isnan isinf isfinite1799'
    workflow['on']={'push':{'branches':['main'],'paths':['.github/workflows/current110-classification1799.yml']},'workflow_dispatch':{}}
    workflow['concurrency']={'group':'current110-classification1799-${{ github.ref }}','cancel-in-progress':False}
    job=workflow['jobs']['reference-environment'];job['timeout-minutes']=180
    steps=job['steps'];by={s.get('id'):s for s in steps if s.get('id')}
    steps[0]['run']=change(steps[0]['run'],'heptatorch-original975-references-','heptatorch-classification1799-references-')
    sparse=by['checkout']['with']['sparse-checkout'].splitlines()
    bank='/tools/current_runtime/r54_smallint_comparison_inputs_v1/prepared/'
    for path in(bank,'/tools/current_runtime/current110_classification1799/'):
        if path not in sparse:sparse.append(path)
    # Preserve the full contemporary checkout inventory used by native entry tests,
    # without scheduling the unrelated SGD/API/3043 execution stages.
    current=json.loads((R/'inputs/CURRENT_NATIVE_WORKFLOW.json').read_bytes())
    nativejob=next(v for v in current['jobs'].values()if any(s.get('uses','').startswith('actions/checkout@')for s in v.get('steps',[])))
    checkout=next(s for s in nativejob['steps']if s.get('uses','').startswith('actions/checkout@'))
    for path in checkout['with']['sparse-checkout'].splitlines():
        if path not in sparse:sparse.append(path)
    by['checkout']['with']['sparse-checkout']='\n'.join(sparse)
    references=by['references'];references['name']='Collect all731 and1068 genuine Torch classifier cases with5397 calls'
    references['run']=change(references['run'],
        'str(controls / "reference-controls/RUN_ORIGINAL975_REFERENCE_PIPELINE.py")',
        'str(repo / "tools/current_runtime/current110_classification1799/RUN_CLASSIFICATION1799_REFERENCE_PIPELINE.py")')
    references['run']=change(references['run'],
        '"--reference-controls", str(controls / "reference-controls"),',
        '"--reference-controls", str(repo / "tools/current_runtime/current110_classification1799"),\n           "--classification-bank", str(repo / "tools/current_runtime/r54_smallint_comparison_inputs_v1/prepared"),')
    regression=by['classification1799-regression']
    regression['name']='Verify complete1799 source derivations and all local classification refusal controls'
    regression['if']="${{ !cancelled() && steps.restore.outcome == 'success' && steps.syntax.outcome == 'success' }}"
    regression['run']='''set -euo pipefail
test -d "$HT_REFERENCE_STREAMS"
python3 -I -S -B - <<'PY' > "$HT_REFERENCE_STREAMS/classification1799-regression.stdout" 2> "$HT_REFERENCE_STREAMS/classification1799-regression.stderr"
import os, shutil, subprocess, sys
from pathlib import Path
repo = Path(os.environ["GITHUB_WORKSPACE"])
controls = repo / "tools/current_runtime/current110_classification1799"
output = Path(os.environ["RUNNER_TEMP"]) / ("heptatorch-classification1799-regression-" + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"])
subprocess.run([sys.executable, "-I", "-S", "-B", str(controls / "CHECK_CLASSIFICATION1799_ROUTE.py"),
               "--controls", str(controls), "--classification-bank", str(repo / "tools/current_runtime/r54_smallint_comparison_inputs_v1/prepared"),
               "--runtime", str(repo / "runtime/current110/source82/tools/current_runtime/source/runtime.hepta"),
               "--output", str(output)], check=True, timeout=60)
shutil.copyfile(output / "REPORT.json", Path(os.environ["HT_REFERENCE_STREAMS"]) / "classification1799-regression-report.json")
subprocess.run([sys.executable, "-I", "-S", "-B", str(controls / "CHECK_CLASSIFICATION1799_READBACK.py"),
               "--controls", str(controls), "--workflow", str(repo / ".github/workflows/current110-classification1799.yml"),
               "--output", str(output / "readback")], check=True, timeout=30)
shutil.copyfile(output / "readback/REPORT.json", Path(os.environ["HT_REFERENCE_STREAMS"]) / "classification1799-readback-report.json")
PY
'''
    native_step=by['classification1799'];native_step['name']='Run original731 and1068 classifiers against same-job actual Torch references'
    for s in steps:
        if s.get('id')=='native-readback':
            s['name']='Read every native110 source object image and1799 output into a separate lossless artifact'
        if s.get('name')=='Read back complete original reference reports streams and proofs':
            s['run']=change(s['run'],'tools/current_runtime/logical_not_ci_reference_v1/READ_REFERENCE_REPORTS.py','tools/current_runtime/current110_classification1799/READ_CLASSIFICATION_REFERENCE_REPORTS.py')
        if 'with'in s and s.get('uses','').startswith('actions/upload-artifact'):
            if 'reference-environment'in s['with']['name']:
                s['with']['name']='current110-classification1799-references-${{ github.run_id }}-${{ github.run_attempt }}'
            s['name']=s['name'].replace('975','1799')
    # Restoration is pure and may proceed independently when the reference environment fails.
    steps.remove(by['restore']);steps.insert(7,by['restore'])
    steps.remove(regression);steps.insert(8,regression)
    references['if']="${{ !cancelled() && steps.pipeline.outcome == 'success' && steps.classification1799-regression.outcome == 'success' }}"
    workflowraw=enc(workflow);e=G.Edit(old);e.one(old,workflowraw,'whole independent classification workflow with original environment/native CLI and resource budgets')
    workflowrel=enc(e.relation())
    original_steps={s['id']:s for s in before['jobs']['reference-environment']['steps']if s.get('id')}
    unchanged=['pipeline','python-build-dependencies','prefix-regression','reference-regression','restore',
               'native-supervisor-preflight','native-machine-preflight','entry-tests','transplant-tests','source','toolchain','native','machine']
    for name in unchanged:assert by[name]==original_steps[name],('whole original workflow stage changed',name)
    original_includes={x for x in original_steps['checkout']['with']['sparse-checkout'].splitlines()if x.endswith('/Makefile.inc')}
    assert len(original_includes)==10 and original_includes<=set(sparse)
    assert job['timeout-minutes']==180 and workflow['permissions']==before['permissions']
    bash=[]
    for idx,s in enumerate(steps):
        if 'run'in s:
            result=subprocess.run(['/bin/bash','-n'],input=s['run'].encode(),capture_output=True)
            assert result.returncode==0,(idx,result.stderr.decode());bash.append({'step':s.get('id',s['name']),'returncode':0})
    files={'READ_CLASSIFICATION_REFERENCE_REPORTS.py':ref,'READ_CLASSIFICATION1799_REPORTS.py':native,
        'CLASSIFICATION_REFERENCE_READBACK_COMPLETE_INVERSE.json':refrel,
        'CLASSIFICATION_NATIVE_READBACK_COMPLETE_INVERSE.json':nativerel,
        'current110-classification1799.yml':workflowraw,'CLASSIFICATION_WORKFLOW_COMPLETE_INVERSE.json':workflowrel}
    for n,v in files.items():(O/n).write_bytes(v)
    report={'schema':'heptatorch.classification1799.same-live-job-integration.v1','status':'PASS_LOCAL_SYNTAX_AND_ORIGINAL_STAGE_RELATIONS_ONLY',
        'whole_original_workflow_stages_unchanged':unchanged,'all_ten_makefile_includes':sorted(original_includes),
        'native_sparse_dependency_snapshot':pin((R/'inputs/CURRENT_NATIVE_WORKFLOW.json').read_bytes()),
        'all_native_snapshot_sparse_paths_preserved':True,'shell_checks':bash,'complete_files':{n:pin(v)for n,v in files.items()},
        'same_live_run_requires_reference_and_machine_success':native_step['if'],
        'native_root_pattern':'heptatorch-current110-RUN-ATTEMPT','original_reference_transport_limit':268435456,
        'independent_native_transport_limit':1073741824,'original_numerical_output_limit':209715200,
        'individual_execution_limits_unchanged':True,'native_or_reference_execution':False,'numerical_qualification':None}
    (O/'LOCAL_INTEGRATION_REPORT.json').write_bytes(enc(report));print(json.dumps({'files':len(files),'shells':len(bash),'report':pin(enc(report))},sort_keys=True))
if __name__=='__main__':main()
