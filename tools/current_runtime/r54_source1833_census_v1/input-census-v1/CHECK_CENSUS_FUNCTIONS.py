import json,os,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/'SOURCE1833_CENSUS.py').read_bytes();ns={'__name__':'offline_census_checks'};exec(compile(raw,'SOURCE1833_CENSUS.py','exec'),ns)
cases=[]
with tempfile.TemporaryDirectory(prefix='hepta-census-check-')as name:
 root=Path(name);f=root/'original';f.write_bytes(b'original complete input\n');r=dict(path=str(f),**ns['pin'](f.read_bytes()))
 a=ns['input_observation'](r);b=ns['input_observation'](r);assert a==b and a['status']=='EXACT';cases.append(dict(name='stable complete original',result=a))
 missing=dict(r,path=str(root/'missing'));a=ns['input_observation'](missing);assert a['status']=='MISSING';cases.append(dict(name='missing complete original',result=a))
 wrong=dict(r,sha256='0'*64);a=ns['input_observation'](wrong);assert a['status']=='WRONG_WHOLE_BYTES';cases.append(dict(name='wrong complete hash',result=a))
 sym=root/'symlink';sym.symlink_to(f);a=ns['input_observation'](dict(r,path=str(sym)));assert a['status']=='REJECTED';cases.append(dict(name='symlink rejected',result=a));sym.unlink()
 link=root/'hardlink';os.link(f,link);a=ns['input_observation'](r);assert a['status']=='REJECTED';cases.append(dict(name='hardlink rejected',result=a));link.unlink()
 a=ns['directory_observation'](str(root),['original']);assert a['status']=='EXACT';cases.append(dict(name='exact complete inventory',result=a))
 a=ns['directory_observation'](str(root),['original','absent']);assert a['status']=='MEMBERSHIP_MISMATCH' and a['missing']==['absent'];cases.append(dict(name='missing inventory member',result=a))
 a=ns['directory_observation'](str(root),[]);assert a['status']=='MEMBERSHIP_MISMATCH' and a['extra']==['original'];cases.append(dict(name='extra inventory member',result=a))
 f.write_bytes(b'changed complete input\n');a=ns['input_observation'](r);assert a['status']=='WRONG_WHOLE_BYTES';cases.append(dict(name='input changed between complete passes',result=a))
result=dict(schema='r54.unified.complete1833-census.local-checks.v1',status='PASS_NINE_ACTUAL_LOCAL_FILESYSTEM_CASES_ONLY',controller=ns['pin'](raw),cases=cases,H_executed=False,actual1833_census_executed=False,full_SOURCE_admission=None)
out=HERE/'LOCAL_CHECKS.json';body=ns['encoded'](result)
with out.open('xb')as f:f.write(body)
print(json.dumps(dict(status=result['status'],cases=len(cases),**ns['pin'](body)),sort_keys=True))
