#!/usr/bin/env python3
"""Readback boundary fixtures, never evidence of native or Torch execution."""
import argparse,copy,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(v):return {'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}
def module(p,n):
    spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main(argv=None):
    p=argparse.ArgumentParser(allow_abbrev=False)
    for key in('controls','workflow','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args(argv);c=a.controls.resolve(strict=True);o=a.output.absolute();need(not o.exists(),'fresh fixture root');o.mkdir()
    N=module(c/'READ_CLASSIFICATION1799_REPORTS.py','classification_native_readback_fixture')
    E=module(c/'READ_CLASSIFICATION_REFERENCE_REPORTS.py','classification_reference_readback_fixture')
    checks=[]
    def yes(n,f):r=f();checks.append({'name':n,'passed':True});return r
    def no(n,f):
        try:f()
        except (ValueError,KeyError,FileNotFoundError)as e:
            checks.append({'name':n,'rejected':True,'message':str(e)});return
        raise ValueError('negative accepted: '+n)
    need((N.MAX_FILES,N.MAX_DIRECTORIES,N.MAX_FILE,N.MAX_TOTAL,N.NUMERICAL_LIMIT,N.NUMERICAL_FILES)
         ==(100000,100000,209715200,1073741824,209715200,50000),'entire original transport and numerical bounds')
    need(E.MAX_TOTAL==268435456 and E.MAX_FILE==67108864,'original environment transport bounds')
    root=o/'heptatorch-current110-123-1';root.mkdir();rows={};head='a'*40
    for name,status in N.REQUIRED_REPORTS.items():
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
        doc={'schema':'fixture-only','status':status,'head':head,'run_id':'123','attempt':'1','cases':1799,'calls':5397,'error_calls':0}
        raw=enc(doc);path.write_bytes(raw);rows[name]=pin(raw)
    result=yes('all synthetic status fixtures recognized only as transport metadata',lambda:N.required_reports(root,rows,head,'123','1'))
    need(not result[1]and not result[2],'complete status fixture inventory')
    for n in N.REQUIRED_REPORTS:
        bad=dict(rows);bad.pop(n)
        r=N.required_reports(root,bad,head,'123','1');need(n in r[1],'missing is not pass');checks.append({'name':'missing '+n,'rejected':True})
    for n in('classification1799/REPORT.json','classification1799-launch/REPORT.json'):
        path=root/n;original=path.read_bytes()
        for key,value in(('head','b'*40),('run_id','124'),('attempt','2'),('cases',975),('calls',1799),('error_calls',1),('status','PASS')):
            j=json.loads(original);j[key]=value;raw=enc(j);path.write_bytes(raw);mut=dict(rows);mut[n]=pin(raw)
            answer=N.required_reports(root,mut,head,'123','1');need(any(r['name']==n for r in answer[2]),'invalid is not pass')
            checks.append({'name':'wrong '+n+' '+key,'rejected':True})
        path.write_bytes(original)
    yes('complete readback physical inventory',lambda:N.inventory(root))
    for label,size,allocated in(('logical bytes',209715201,4096),('allocated bytes',1,209715201)):
        fake={'files':{N.NUMERICAL_ROOT+'/x':{'bytes':size,'allocated_bytes':allocated}},'directories':{N.NUMERICAL_ROOT:{}}}
        no('original200MiB '+label,lambda fake=fake:N.numerical_inventory_check(fake))
    target=root/'native/REPORT.json';link=root/'fixture-link';link.symlink_to(target)
    no('symlink in complete tree',lambda:N.inventory(root));link.unlink()
    hard=root/'fixture-hardlink';os.link(target,hard)
    no('second physical file link',lambda:N.inventory(root));hard.unlink()
    no('duplicate status JSON fields',lambda:N.parse(b'{"status":1,"status":2}'))
    no('truncated status JSON',lambda:N.parse(b'{'))
    inventory=N.inventory(root);row=inventory['files']['native/REPORT.json'];bad=copy.deepcopy(row);bad['version'][1]+=1
    no('wrong physical version',lambda:N.stream_hash(target,bad))
    yes('whole-file original physical read and SHA',lambda:N.stream_hash(target,row))
    paths=a.workflow.resolve(strict=True)
    if paths.is_file():
        workflow=json.loads(paths.read_bytes());job=workflow['jobs']['reference-environment'];steps=job['steps'];by={s.get('id'):s for s in steps}
        need(job['timeout-minutes']==180 and workflow['on']['push']=={'branches':['main'],'paths':['.github/workflows/current110-classification1799.yml']},'narrow isolated trigger and original job envelope')
        need('heptatorch-current110-'in steps[0]['run']and 'heptatorch-classification1799-evidence-'in steps[0]['run'],'same current native root and separate transport')
        need("steps.references.outcome == 'success'"in by['classification1799']['if']and "steps.machine.outcome == 'success'"in by['classification1799']['if'],'genuine both stages required')
        for s in steps:
            if 'run'in s:
                yes('Bash syntax '+s.get('id',s['name']),lambda s=s:subprocess.run(['/bin/bash','-n'],input=s['run'].encode(),capture_output=True,check=True))
    report={'schema':'heptatorch.classification1799.local-readback-boundaries.v1',
        'status':'PASS_PURE_TRANSPORT_FIXTURES_ONLY','checks':checks,'checks_count':len(checks),
        'refusals':sum(r.get('rejected',False)for r in checks),'native_executed':False,'Torch_executed':False,
        'synthetic_metadata_is_not_execution_evidence':True,'native_qualification':None,'reference_qualification':None}
    raw=enc(report);(o/'REPORT.json').write_bytes(raw);print(json.dumps({'checks':len(checks),'refusals':report['refusals'],'report':pin(raw)},sort_keys=True))
if __name__=='__main__':main()
