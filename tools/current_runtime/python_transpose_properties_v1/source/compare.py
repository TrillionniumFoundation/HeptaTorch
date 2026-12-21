"""Strict immutable Torch/native semantic comparison for transpose84; no native execution."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--reference',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);seen={}
 def read(path):
  path=path.resolve(strict=True);s=path.stat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns');before={k:getattr(s,k)for k in fields};raw=path.read_bytes()
  assert before=={k:getattr(path.stat(),k)for k in fields}
  row={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'physical':before};assert str(path)not in seen or seen[str(path)]==row;seen[str(path)]=row;return raw
 plan=json.loads(read(a.plan));read(Path(__file__))
 want=json.loads(read(a.reference/'case-results.json'));got=json.loads(read(a.native/'case-results.json'));assert len(want)==len(got)==len(plan['cases'])==84
 (a.output/'inputs-before.json').write_text(json.dumps(seen,sort_keys=True,indent=2)+'\n')
 fields=0;comparisons=[]
 def walk(x,y,path,differences):
  nonlocal fields
  if type(x)is not type(y):differences.append({'path':path,'expected':x,'actual':y});fields+=1
  elif isinstance(x,dict):
   fields+=1
   if set(x)!=set(y):differences.append({'path':path+'.$keys','expected':sorted(x),'actual':sorted(y)})
   for k in sorted(set(x)&set(y)):walk(x[k],y[k],path+'.'+k,differences)
  elif isinstance(x,list):
   fields+=1
   if len(x)!=len(y):differences.append({'path':path+'.$length','expected':len(x),'actual':len(y)})
   for i,(u,v)in enumerate(zip(x,y)):walk(u,v,path+'['+str(i)+']',differences)
  else:
   fields+=1
   if x!=y:differences.append({'path':path,'expected':x,'actual':y})
 for case,expected,actual in zip(plan['cases'],want,got,strict=True):
  assert case['id']==expected['case_id']==actual['case_id']
  differences=[];walk(expected['semantic'],actual['semantic'],'semantic',differences)
  comparisons.append({'id':case['id'],'label':case['label'],'operation':case['operation'],'surface':case['surface'],'passed':not differences,'differences':differences})
 report={'status':'PASS_STRICT_TRANSPOSE84'if all(r['passed']for r in comparisons)else 'FAIL_STRICT_TRANSPOSE84','cases':84,'passed':sum(r['passed']for r in comparisons),'compared_fields':fields,'failed_ids':[r['id']for r in comparisons if not r['passed']],'policy':'Exact raw words, layout, version, flags, storage alias, object identity, release and exception class. Full messages retained but not compared.','native_executed':False,'Torch_executed':False,'source33':False,'original35':False,'default_changed':False}
 for path,before in list(seen.items()):read(Path(path));assert seen[path]==before
 report['all_inputs_unchanged']=True
 for name,value in [('report.json',report),('case-comparisons.json',comparisons),('inputs-after.json',seen)]:(a.output/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report,sort_keys=True));return 0 if report['passed']==84 else 1
if __name__=='__main__':sys.exit(main())
