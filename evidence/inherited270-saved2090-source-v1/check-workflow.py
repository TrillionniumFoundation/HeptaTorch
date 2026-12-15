#!/usr/bin/env python3
"""Read complete workflow YAML; execute only bash -n, never any workflow step."""
import argparse,hashlib,json
from pathlib import Path
import subprocess
import yaml
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repository',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();root=args.repository.resolve(strict=True);path=root/'.github/workflows/inherited270-saved2090.yml';raw=path.read_bytes();doc=yaml.safe_load(raw)
    events=doc.get('on',doc.get(True));assert set(events)=={'push'}and events['push']['branches']==['codex/hia-native-20261210-closure']
    assert doc['permissions']=={'contents':'read'}and doc['concurrency']['cancel-in-progress']is False
    job=doc['jobs']['original270'];assert set(doc['jobs'])=={'original270'}and job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']==120
    assert job['defaults']['run']['shell']=='python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}'
    assert job['env']=={'ATEN_CPU_CAPABILITY':'avx2','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
    steps=job['steps'];assert len(steps)==20
    tool='tools/ci/inherited270_saved2090_v1';cfg=json.loads((root/tool/'config.json').read_bytes())
    expected=set(cfg['repository_inputs']);expected.update(tool+'/'+n for n in cfg['entry_tools'])
    expected.update((tool+'/config.json',tool+'/verify_ci.py','.github/workflows/inherited270-saved2090.yml'))
    assert len(expected)==77 and set(events['push']['paths'])==expected and len(events['push']['paths'])==77
    ids=[s['id']for s in steps if 'id'in s];assert len(ids)==len(set(ids));shells=[]
    for i,s in enumerate(steps):
        if 'run'in s:
            result=subprocess.run(['/bin/bash','-n'],input=s['run'].encode(),capture_output=True)
            assert result.returncode==0,(i,result.stderr);shells.append(i+1)
    assert [steps[i]['id']for i in (9,10,11,13,14)]==['oracle','qualification','after','compact-archive','compact-upload']
    assert all(steps[i]['if']=='always()'for i in (13,14,15,16,17,19))
    assert steps[18]['if']=="${{ always() && steps.evidence.outcome == 'failure' }}"
    for i in (14,17,18):
        assert steps[i]['uses']=='actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'and steps[i]['with']['if-no-files-found']=='error'
    assert steps[0]['uses']=='actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803'and steps[0]['with']['persist-credentials']is False
    value=dict(schema='heptatorch.original270.saved2090.workflow-yaml-static.v1',status='PASS_COMPLETE_YAML_AND_SHELL_SYNTAX',
        workflow=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()),
        steps=20,paths=77,full_shell_steps=shells,all_stage_ids=ids,permissions=doc['permissions'],runner=job['runs-on'],
        deadline_minutes=job['timeout-minutes'],native_executed=False,Torch_executed=False,CI_started=False)
    with args.output.open('x')as f:json.dump(value,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(value,sort_keys=True))
if __name__=='__main__':main()
