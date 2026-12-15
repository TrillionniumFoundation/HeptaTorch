#!/usr/bin/env python3
"""Read-only YAML/CLI/source validation of the lifecycle-v2 workflow."""
import ast
import fnmatch
import hashlib
import json
import re
import subprocess
from pathlib import Path
import sys
import yaml


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


base=Path(sys.argv[1])
root=base/'generated-v2/repository'
workflow=root/'.github/workflows/public-sgd-owned-state-reference-v2.yml'
raw=workflow.read_bytes()
document=yaml.load(raw,Loader=yaml.BaseLoader)
need(set(document['on'])=={'push'}and document['on']['push']['branches']==['codex/hia-native-20261210-closure'],
     'only the declared branch push, no dispatch/rerun trigger')
need(document['permissions']=={'contents':'read'},'read-only workflow permission')
need(document['concurrency']['cancel-in-progress']=='false','preserve running evidence jobs')
job=document['jobs']['official_reference']
need(job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']=='120','original runner and job budget')
need(job['defaults']['run']['shell']=='python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}',
     'original complete stage supervisor')
need(job['env']==dict(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'),
     'original outer CPU environment')
steps=job['steps'];need(len(steps)==15,'all14 original steps and one new pure reader')
ids={s['id']:s for s in steps if 'id'in s}
need(set(ids)=={'before','capture','oracle','observation','pure','after','evidence','evidence-retry','compact-records'},
     'complete stage IDs')
sources=json.loads((base/'expected-all36.json').read_bytes())
need(len(sources)==36,'complete source union')
for name,expected in sources.items():
    need(pin((root/name).read_bytes())=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')},
         'entire fixed current source '+name)
    need(any(fnmatch.fnmatchcase(name,pattern)for pattern in document['on']['push']['paths']),
         'exact declared dependency is trigger-covered '+name)
contract=json.loads((root/'tests/public_sgd_owned_state_reference_v2/source-contract.json').read_bytes())
contract_sha=pin((root/'tests/public_sgd_owned_state_reference_v2/source-contract.json').read_bytes())['sha256']
verifier_sha=pin((root/'tools/ci/public_sgd_owned_state_reference_v2/verify_ci.py').read_bytes())['sha256']
for name in ('before','after'):
    need('--phase '+name in ids[name]['run']and contract_sha in ids[name]['run']
         and verifier_sha in ids[name]['run'],'actual exact verifier and contract CLI '+name)
need(contract_sha in ids['observation']['run']and contract_sha in ids['pure']['run'],
     'same exact format contract for observed and pure records')
need('reference_input_v2.py' in ids['pure']['run']and '--expected-report-sha256 "$report_sha"'in ids['pure']['run']
     and '--output "$RUNNER_TEMP/public-sgd-owned-state-reference-v2-ci/lifecycle-pure.json"'in ids['pure']['run'],
     'pure reads the actual new report and produces an independent output')
need('run_reference.py' in ids['observation']['run']and '--torch-python "$RUNNER_TEMP/public-sgd-owned-state-reference-v2-ci/oracle/bin/python"'in ids['observation']['run'],
     'one actual private interpreter, no invented invocation')
need('pytorch-reference-wheel.whl' in raw.decode()and 'pytorch-reference-installed' in raw.decode(),
     'original full evidence still includes private official entities')
compact=next(s for s in steps if s['name']=='Preserve an independent complete original-record subset')['run']
need('lifecycle-pure.json' in compact and 'reference-v2-ci/reference' in compact
     and 'pytorch-reference-wheel.whl'not in compact and 'pytorch-reference-installed'not in compact,
     'compact retains every record and the independent pure receipt without duplicate wheel trees')
shells=[];inline=[]
for number,step in enumerate(steps):
    if 'run'in step:
        script=step['run']
        result=subprocess.run(['bash','-n'],input=script.encode(),capture_output=True)
        need(result.returncode==0,('shell syntax',number,result.stderr.decode()))
        shells.append(dict(index=number,name=step['name'],exit_code=result.returncode,
                           stdout=result.stdout.decode(),stderr=result.stderr.decode()))
        lines=script.splitlines(True)
        for start,line in enumerate(lines):
            match=re.search(r"<<'([A-Z0-9_]+)'",line)
            if match:
                label=match.group(1);end=next(i for i in range(start+1,len(lines))if lines[i].strip()==label)
                body=''.join(lines[start+1:end]);ast.parse(body,filename=step['name']+'/'+label)
                inline.append(dict(step=number,label=label,body=pin(body.encode())))
for step in steps:
    if step.get('uses','').startswith('actions/'):
        need(step['uses']in ('actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803',
                            'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'),
             'original fixed checkout/upload actions')
before=json.loads((base/'actual-before-v2-restored/before.json').read_bytes())
need(before['status']=='PASS'and before['source_input_count']==36
     and before['unchanged_original_observation_helpers']==10
     and before['lifecycle_source_derivation']['old_reader_preserved']is True,
     'real36-source prior admission completed')
out=base/'workflow-static-result.json'
need(not out.exists(),'new workflow static result')
result=dict(schema='heptatorch.public-sgd.lifecycle-workflow-static.v2',status='PASS_SOURCE_ONLY',
    workflow=pin(raw),source_files=len(sources),Python_AST_source_count=len(before['Python_AST_sources']),
    steps=len(steps),bash_syntax=shells,inline_python_AST=inline,
    actual_before_report=pin((base/'actual-before-v2-restored/before.json').read_bytes()),
    original_failed_materialization=pin((base/'original-materialization-failure.json').read_bytes()),
    product_or_Torch_executed=False,GitHub_run=None,dispatch=False,refs_changed=False)
body=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
with out.open('xb')as f:f.write(body)
need(out.read_bytes()==body,'complete workflow checker report')
print(json.dumps(dict(status=result['status'],sources=len(sources),steps=len(steps),shells=len(shells),
    inline=len(inline),Python_AST_source_count=result['Python_AST_source_count'],result=pin(body)),sort_keys=True))
