#!/usr/bin/env python3
"""Create exact reversible Decimal namespace repair and real preflight workflow."""
import argparse,ast,copy,hashlib,json,subprocess
from pathlib import Path
CONTROLS='tools/current_runtime/current110_scalartype_v1/'
WORKFLOW='.github/workflows/current110-scalartype.yml'
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def inverse(target,before,edits):
    value=before;steps=[]
    for removed,inserted in edits:
        need(value.count(removed)==1,'one exact complete edit anchor');at=value.index(removed);after=value[:at]+inserted+value[at+len(removed):]
        steps.append({'offset':at,'removed':removed.decode(),'inserted':inserted.decode(),'before':pin(value),'after':pin(after)});value=after
    after=value
    for row in reversed(steps):
        at=row['offset'];a=row['removed'].encode();b=row['inserted'].encode();need(pin(value)==row['after']and value[at:at+len(b)]==b,'whole inverse edit range');value=value[:at]+a+value[at+len(b):];need(pin(value)==row['before'],'whole inverse intermediate')
    need(value==before,'entire original driver restored')
    return after,{'schema':'heptatorch.scalartype.resource-namespace.whole-source-inverse.v1','target':target,'before':dict(pin(before),utf8=before.decode()),'after':dict(pin(after),utf8=after.decode()),'steps':steps,'whole_forward_equal':True,'whole_inverse_equal':True}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--failure',type=Path,required=True);p.add_argument('--template',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();need(not a.output.exists(),'create-only repair');a.output.mkdir(parents=True)
    old=(a.failure/'archive/ACTUAL_EXECUTED_RUN_CI_SCALARTYPE.py').read_bytes();need(pin(old)=={'bytes':16338,'sha256':'b5d617598f3a8c76b11b84c5095131c43e3d83020c1e7a5291a0fdbb2e1b7de0'},'entire actual failed driver source')
    new,relation=inverse(CONTROLS+'RUN_CI_SCALARTYPE.py',old,[(b'from pathlib import Path,PurePosixPath\n',b'from pathlib import Path,PurePosixPath\nfrom decimal import Decimal\n'),(b'm.__dict__.update(re=re,',b'm.__dict__.update(Decimal=Decimal,re=re,')])
    template=a.template.read_bytes();need(template.count(b'CURRENT_DRIVER_PIN = None')==1,'one exact current driver pin placeholder');checker=template.replace(b'CURRENT_DRIVER_PIN = None',('CURRENT_DRIVER_PIN = '+repr(pin(new))).encode())
    files={CONTROLS+'RUN_CI_SCALARTYPE.py':new,CONTROLS+'CHECK_RESOURCE_CLOSURE.py':checker,CONTROLS+'preflight/RESOURCE_NAMESPACE_WHOLE_INVERSE.json':enc(relation)}
    for name,path in [('REPORT.json','actual/stage/REPORT.json'),('RESOURCE_CHECKER_WHOLE_INVERSE.json','actual/stage/RESOURCE_CHECKER_WHOLE_INVERSE.json')]:files[CONTROLS+'preflight/resource_failure/'+name]=(a.failure/path).read_bytes()
    raw=(a.failure/'ORIGINAL_WORKFLOW.json').read_bytes();workflow=json.loads(raw);need((json.dumps(workflow,indent=2,allow_nan=False)+'\n').encode()==raw,'whole original workflow representation');old_workflow=copy.deepcopy(workflow);steps=workflow['jobs']['complete-scalartype']['steps'];need(len(steps)==4,'all original workflow steps')
    preflight={'name':'Execute original resource global closure before downloading cold artifacts','id':'resource-preflight','timeout-minutes':2,'run':'set -euo pipefail\npython3 -I -S -B tools/current_runtime/current110_scalartype_v1/CHECK_RESOURCE_CLOSURE.py --output "$RUNNER_TEMP/heptatorch-scalartype-resource-preflight-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"\n'}
    steps.insert(1,preflight);extra='${{ runner.temp }}/heptatorch-scalartype-resource-preflight-${{ github.run_id }}-${{ github.run_attempt }}/\n';need(steps[-1]['with']['path'].endswith('\n'),'original upload path newline');steps[-1]['with']['path']+=extra
    restored=copy.deepcopy(workflow);del restored['jobs']['complete-scalartype']['steps'][1];restored['jobs']['complete-scalartype']['steps'][-1]['with']['path']=old_workflow['jobs']['complete-scalartype']['steps'][-1]['with']['path'];need(restored==old_workflow,'every original workflow field and execution command retained')
    rendered=(json.dumps(workflow,indent=2,allow_nan=False)+'\n').encode();wf,wrel=inverse(WORKFLOW,raw,[(raw,rendered)]);files[WORKFLOW]=wf;files[CONTROLS+'preflight/RESOURCE_PREFLIGHT_WORKFLOW_WHOLE_INVERSE.json']=enc(wrel)
    for name,data in files.items():
        if name.endswith('.py'):ast.parse(data,filename=name)
        target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as f:f.write(data)
        need(target.read_bytes()==data,'full repair source readback')
    for step in steps:
        if 'run'in step:
            result=subprocess.run(['/bin/bash','-n'],input=step['run'].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5);need(result.returncode==0 and not result.stderr,'whole workflow shell syntax')
    report={'schema':'heptatorch.scalartype.resource-namespace.repair-preparation.v1','status':'PREPARED_FOR_REAL_RESOURCE_CLOSURE_TEST','original_run':52932108998,'original_artifact':18317326649,'old_driver':pin(old),'new_driver':pin(new),'old_workflow':pin(raw),'new_workflow':pin(wf),'exact_driver_edits':2,'all_other_driver_bytes_unchanged':True,'all_original_native_populations_and_limits_unchanged':True,'original_workflow_steps_retained':4,'new_pure_preflight_steps':1,'new_native_result':None,'registry_qualification':None,'files':[dict(name=n,target=n,path=str(a.output/n),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for n,b in sorted(files.items())]}
    (a.output.parent/'RESOURCE_REPAIR_PREPARATION.json').write_bytes(enc(report));print(json.dumps({'files':len(files),'new_driver':pin(new),'original_workflow_steps_retained':4,'new_pure_preflight_steps':1},sort_keys=True))
if __name__=='__main__':main()
