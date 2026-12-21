"""Validate the frozen native-only copy refusal/transaction observations; no execution."""
import argparse, hashlib, json, stat
from pathlib import Path

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);seen={}
    def read(path):
        path=path.resolve(strict=True);s=path.lstat();assert stat.S_ISREG(s.st_mode)
        physical={k:getattr(s,k) for k in FIELDS};raw=path.read_bytes()
        assert physical=={k:getattr(path.lstat(),k) for k in FIELDS}
        row={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'physical':physical}
        assert str(path) not in seen or seen[str(path)]==row;seen[str(path)]=row
        return json.loads(raw)
    plan=read(a.plan);results=read(a.root/'case-results.json');capture=read(a.root/'report.json')
    assert len(plan['cases'])==18 and len(results)==18
    assert [x['id'] for x in plan['cases']]==[x['case_id'] for x in results]
    assert capture['cases']==capture['sessions']==18
    assert capture['all_inputs_unchanged'] and capture['all_sessions_clean']
    rows=[];checks=0
    for case,observation in zip(plan['cases'],results):
        assert read(a.root/'cases'/case['id']/'observation.json')==observation
        semantic=observation['semantic'];failures=[]
        def check(ok,label):
            nonlocal checks
            checks+=1
            if not ok:failures.append(label)
        check(semantic.get('actual_status')==case['expected_status'],'exact frozen status')
        check(semantic.get('expected_status')==case['expected_status'],'unchanged expected status')
        check(semantic.get('passed') is True,'observer completed')
        check('body_failure' not in semantic,'no observer failure')
        before=semantic.get('before');after=semantic.get('after')
        check(isinstance(before,dict) and isinstance(after,dict),'complete before/after')
        if isinstance(before,dict) and isinstance(after,dict):
            if case['scenario']=='reference_success':
                expected={name:dict(value) for name,value in before.items()}
                expected['destination']['version']+=1
                expected['destination']['raw_hex']=before['source']['raw_hex']
                check(after==expected,'exact copied bytes and one bump, all other identity unchanged')
                operation=semantic.get('operation',{})
                values=operation.get('response_values',[])
                check(operation.get('response_opcodes')==[19,3,41],'exact atomic reference opcode order')
                check(len(values)==3 and values[1]==before['destination']['handle'] and values[2]==1,
                      'copy preserves destination handle; temporary source released')
            else:
                check(after==before,'rejection/frame rollback preserves all observed bytes and identities')
        check(semantic.get('normal_probe')=='00004040','normal subsequent computation returns F32 3')
        cleanup=semantic.get('cleanup',[])
        check(bool(cleanup) and all(x.get('status')=='RELEASED' for x in cleanup),'all held values released')
        audits=observation.get('native_audits',[])
        check([x.get('stage') for x in audits]==['after_operation','after_probe','after_cleanup'],
              'all three audit stages completed')
        check(bool(audits) and all(x.get('status')=='RETURNED' and x.get('value') is True for x in audits),
              'all audits accepted')
        rows.append({'case_id':case['id'],'scenario':case['scenario'],'passed':not failures,'failures':failures})
    for path in list(seen):read(Path(path))
    report={'status':'PASS_FROZEN_COPY18_CONTROLS' if all(x['passed'] for x in rows) else 'FAIL_FROZEN_COPY18_CONTROLS',
            'cases':18,'passed':sum(x['passed'] for x in rows),'checks':checks,'frames':capture['frames'],
            'all_inputs_unchanged':True,'native_executed':False,'Torch_executed':False,
            'full_copy_AD_qualified':False,'default_changed':False}
    for name,value in [('inputs.json',seen),('cases.json',rows),('report.json',report)]:
        with (a.output/name).open('xb') as out:raw=enc(value);assert out.write(raw)==len(raw)
    print(json.dumps(report,sort_keys=True))
    return 0 if report['passed']==18 else 1
if __name__=='__main__':raise SystemExit(main())
