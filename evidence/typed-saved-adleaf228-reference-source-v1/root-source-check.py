#!/usr/bin/env python3
"""Independent whole-source regeneration and fixed native timeline review. No Torch or HIA execution."""
import argparse,ast,base64,hashlib,importlib.util,io,itertools,json,lzma,re,subprocess,sys,tarfile
from pathlib import Path
def need(ok,message):
    if not ok: raise AssertionError(message)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def checked(row,label):
    raw=row['text'].encode()
    got=identity(raw)
    need(all(got[k]==row[k] for k in got),('whole source identity',label))
    return raw
def write(root,name,raw):
    relative=Path(name)
    need(not relative.is_absolute() and '..' not in relative.parts,('local review path',name))
    destination=root/relative
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_bytes(raw)
    return destination
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--review',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    raw=a.review.read_bytes()
    need(len(raw)==2144455 and hashlib.sha256(raw).hexdigest()=='0753e10bcb9afe15fb9a45582b7a3890ab80550d9e110735f35e68922c847bf4','complete original review')
    r=json.loads(raw);out=a.output.resolve()
    need(not out.exists(),'new independent root output')
    out.mkdir(parents=True)
    result=dict(schema='heptatorch.root-adleaf20-reference-whole-regeneration.v1',
                original_review=identity(raw),Torch_executed=False,HIA_executed=False,
                original_reference=None,native_reference_comparison=None,source_identities={},original_processes=[])
    groups={'new':r['files'],'review':r['additional_files'],'parent':r['original_raw220_parent']['files'],
            'external':r['complete_smaller_external_sources'],'upstream':r['pinned_upstream']}
    for group,rows in groups.items():
        for name,row in rows.items():
            body=checked(row,group+'/'+name)
            result['source_identities'][group+'/'+name]=identity(body)
            if name.endswith('.py'): ast.parse(body,filename=group+'/'+name)
    need(r['actual_official_run']is None and r['actual_reference_outputs']is None
         and r['actual_native_reference_comparison']is None,'source-only state retained')
    obs=json.loads(r['additional_files']['observer-derivation.json']['text'])
    deriv=json.loads(r['additional_files']['reference8-derivation.json']['text'])
    wd=json.loads(r['additional_files']['workflow-derivation.json']['text'])
    production={n:v['text']for n,v in r['files'].items()}
    parent={n:v['text']for n,v in r['original_raw220_parent']['files'].items()}
    need(len(deriv['files'])==8 and deriv['files']=={n:t for n,t in production.items()if n!='workflow.yml'}
         and deriv['parents']=={n:parent[n]for n in deriv['files']},'all eight whole original inverse endpoints')
    need(wd['parent']==parent['workflow.yml']and wd['current']==production['workflow.yml']
         and wd['whole_forward']==dict(before=wd['parent'],after=wd['current'])
         and wd['whole_inverse']==dict(before=wd['current'],after=wd['parent']),'entire workflow inverse endpoints')
    need(obs['parent']==parent['reference/reference-observer.py']
         and obs['current']==production['reference/reference-observer.py'],'entire observer endpoints')
    work=out/'regeneration'
    for name,row in r['original_raw220_parent']['files'].items():write(work,'parent/'+name,row['text'].encode())
    write(work,'native/fixed-inputs.json',production['reference/fixed-inputs.json'].encode())
    for name in ('generate-observer.py','generate-integration.py','generate-workflow.py'):
        path=write(work,name,r['additional_files'][name]['text'].encode())
        command=[sys.executable,'-I','-S','-B',str(path)]
        done=subprocess.run(command,cwd=work,capture_output=True,timeout=60,check=False)
        stdout=write(out,'processes/'+name+'/stdout',done.stdout)
        stderr=write(out,'processes/'+name+'/stderr',done.stderr)
        result['original_processes'].append(dict(argv=command,exit_code=done.returncode,
            stdout=identity(done.stdout),stderr=identity(done.stderr)))
        need(done.returncode==0,('whole original generator',name,done.stderr.decode(errors='replace')))
    regenerated={}
    for name,row in r['files'].items():
        body=(work/'generated'/name).read_bytes()
        need(body==row['text'].encode(),('whole production regeneration',name))
        regenerated[name]=identity(body)
    result['whole_regenerated_sources']=regenerated
    for name,key in (('reference8-derivation.json','files'),('reference8-derivation.json','parents')):
        value=json.loads((work/name).read_bytes())
        need(value[key]==deriv[key],('regenerated complete inverse map',key))
    import yaml
    y=yaml.load(production['workflow.yml'],Loader=yaml.BaseLoader)
    old=yaml.load(parent['workflow.yml'],Loader=yaml.BaseLoader)
    expected=json.loads(re.search(r'^          expected = (.+)$',production['workflow.yml'],re.M)[1])
    external={v['name']:v for v in r['full_external_input_pins']}
    prefix=r['proposed_directory']+'/'
    inputs={**{prefix+n:v for n,v in r['files'].items()if n!='workflow.yml'},**external}
    need(len(expected)==20 and set(expected)==set(inputs),'all20 exact source input names')
    for name,(size,digest)in expected.items():
        need((size,digest)==(inputs[name]['bytes'],inputs[name]['sha256']),('whole workflow input pin',name))
    need(set(y['on']['push']['paths'])==set(expected)|{r['workflow_path']}
         and y['on']['push']['branches']==['codex/hia-native-20261210-closure'],'complete21 publication triggers')
    job=next(iter(y['jobs'].values()));oldjob=next(iter(old['jobs'].values()))
    need(len(job['steps'])==len(oldjob['steps'])==14 and job['timeout-minutes']==oldjob['timeout-minutes']=='180',
         'all original steps and timeout')
    need(job['defaults']==oldjob['defaults'] and job['env']==oldjob['env']
         and y['permissions']==old['permissions'],'whole process-capture environment and permissions')
    stages=[]
    for index,step in enumerate(job['steps']):
        if 'uses'in step:need(step['uses']==oldjob['steps'][index]['uses'],'unchanged action revision')
        if 'run'in step:
            rawstep=step['run'].encode();path=write(out,'shell/'+str(index)+'.sh',rawstep)
            done=subprocess.run(['bash','-n',str(path)],capture_output=True,check=False)
            need(done.returncode==0,('shell syntax',index,done.stderr.decode()))
            stages.append(dict(step=index,source=identity(rawstep),exit_code=done.returncode))
        if step['name'].startswith('Preserve'):
            need(step['shell']=='bash'and '--path'not in step['run']
                 and '--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"'in step['run'],
                 'whole original archive interface')
            need('workspace/tools/ci/typed_saved_adleaf228_reference_v1'in step['run']
                 and 'workspace/tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'in step['run'],
                 'archive includes the current producer and whole candidate input')
    need(len(stages)==9,'all nine shell run bodies')
    result['all_shell_syntax_checks']=stages
    archive=r['native20_original']['archive']
    data=base64.b64decode(archive['content'],validate=True)
    need(identity(data)=={k:archive[k]for k in identity(data)},'whole actual original native20 archive')
    plan=json.loads(production['reference/fixed-inputs.json'])
    reader=work/'generated/reader/reference_records.py'
    sys.path.insert(0,str(reader.parent))
    spec=importlib.util.spec_from_file_location('root_adleaf20_records',reader)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    rows=[];inventory=[];counts=dict(cases=0,checkpoints=0,snapshots=0,relations=0,fields=0)
    with tarfile.open(fileobj=io.BytesIO(lzma.decompress(data)),mode='r:')as tf:
        members=tf.getmembers()
        need(len(members)==823 and len({m.name for m in members})==823,'whole823 original member namespace')
        for m in members:
            need(m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts,'ordinary original archive member')
            body=tf.extractfile(m).read()
            need(len(body)==m.size,'complete original member bytes')
            inventory.append(dict(name=m.name,mode=m.mode,**identity(body)))
        for recipe in plan['cases']:
            name='native/'+recipe['case_id']+'/case.json'
            body=tf.extractfile(tf.getmember(name)).read();case=json.loads(body)
            need(case['recipe']==recipe,'actual native20 plan equality')
            states=module.lifecycle_states(recipe,plan['release_order'][recipe['case_id']])
            need(len(case['timeline'])==len(states),'whole native/reference checkpoint shape')
            for item,(label,names,saved)in zip(case['timeline'],states):
                need(item['label']==label and sorted(item['snapshots'])==names,'all original roles and labels')
                need(set(item['relations'])=={x+'--'+z for x,z in itertools.combinations(names,2)},'all original directed relationship keys')
            n=len(states);s=sum(len(x['snapshots'])for x in case['timeline']);q=sum(len(x['relations'])for x in case['timeline'])
            counts['cases']+=1;counts['checkpoints']+=n;counts['snapshots']+=s;counts['relations']+=q
            rows.append(dict(case_id=recipe['case_id'],original_case=identity(body),checkpoints=n,snapshots=s,relations=q))
    counts['fields']=17*counts['snapshots']
    need(counts==dict(cases=20,checkpoints=670,snapshots=2670,relations=5165,fields=45390),'complete finite original native interface')
    result.update(status='PASS_WHOLE_SOURCE_REGENERATION_AND_EXISTING_NATIVE_INTERFACE_ONLY',
                  counts=counts,original_native_archive=identity(data),original_native_members=inventory,
                  original_native_member_bytes=sum(v['bytes']for v in inventory),actual_native_cases=rows,
                  future_official_execution_unbound=True,current_main_228_allocation_conflict_remains_open=True,
                  full_pytorch_rewrite_complete=False)
    need('torch'not in sys.modules,'no Torch import or execution in root source review')
    (out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],source_bodies=len(result['source_identities']),
                         production_regenerated=len(regenerated),shell_steps=len(stages),
                         original_members=len(inventory),counts=counts),sort_keys=True))
if __name__=='__main__':main()
