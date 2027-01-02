#!/usr/bin/env python3
"""Prepare a new six-case lawful API reference; never replay reference55169."""
import copy,hashlib,json,struct
from pathlib import Path
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=W/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return pin(b)
def scalar(v):return {'type':'int','value':str(v)}if type(v)is int else {'type':'float','bits':struct.pack('<d',v).hex()}
def derive(src,dst,edits):
 raw=(W/src).read_bytes();before=raw.decode();after=before;rows=[]
 for a,b,n in edits:assert after.count(a)==n,(a,after.count(a));after=after.replace(a,b);rows.append({'before':a,'after':b,'occurrences':n})
 inv=after
 for e in reversed(rows):assert inv.count(e['after'])==e['occurrences'];inv=inv.replace(e['after'],e['before'])
 assert inv==before;compile(after,str(W/dst),'exec');p=put(dst,after.encode());put(dst+'.RELATION.json',{'before':before,'after':after,'edits':rows,'whole_inverse_equal':True,'all_original_resource_and_site_readback_gates_unchanged':True});return p
def main():
 base=json.loads((W/'PREDECLARED_STEPLR.json').read_bytes());plan={k:v for k,v in base.items()if k not in('cases','power_cases')};plan['schema']='heptatorch.steplr.signed-rate-lawful-api-reference-plan.v1';plan['cases']=[];plan['power_cases']=[];plan['old55169_not_replayed']=True
 sequence=[{'action':'optimizer'},{'action':'scheduler'},{'action':'save'},{'action':'optimizer'},{'action':'scheduler'},{'action':'load'},{'action':'optimizer'},{'action':'scheduler','epoch':-3},{'action':'optimizer'}]
 specs=[
 ('negative-float-gamma-current-and-checkpoint',0.25,-0.5,1,sequence),
 ('negative-int-gamma-integer-LR-type',2,-2,1,sequence),
 ('zero-integer-gamma-negative-exp-error',1,0,2,[{'action':'scheduler'},{'action':'scheduler'},{'action':'save'},{'action':'scheduler','epoch':-1},{'action':'optimizer'},{'action':'load'},{'action':'scheduler','epoch':0},{'action':'optimizer'}]),
 ('negative-group-override-construction',-0.125,-0.5,1,[{'action':'optimizer'},{'action':'scheduler'},{'action':'optimizer'},{'action':'scheduler'}]),
 ('negative-default-rejected-but-added-group-accepted',0.25,0.5,1,[{'action':'negative_default_constructor'},{'action':'add_group','lr':scalar(-0.125)},{'action':'optimizer'},{'action':'scheduler'},{'action':'save'},{'action':'load'},{'action':'optimizer'}]),
 ('empty-groups-chain-versus-closed-form-zero-period',0.25,0.5,0,[{'action':'clear_groups'},{'action':'scheduler'},{'action':'scheduler','epoch':0},{'action':'optimizer'}]),
 ]
 for i,(label,lr,gamma,period,actions)in enumerate(specs):plan['cases'].append(dict(case=i,label=label,optimizer='SGD',lrs=[scalar(lr)],initial_lrs=None,step_size=period,gamma=scalar(gamma),last_epoch=-1,actions=copy.deepcopy(actions)))
 stages=sum(1+len(c['actions'])for c in plan['cases']);planpin=put('PREDECLARED_SIGNED_STEPLR6.v1.json',plan)
 old=(W/'REFERENCE_STEPLR.v1.py').read_bytes();assert pin(old)['sha256']=='64b48eb3daa29fc3e6318f559a6c23d353f620afcfe7bf8d06459eea295884d6'
 worker=derive('REFERENCE_STEPLR.v1.py','REFERENCE_SIGNED_STEPLR6.v1.py',[
 ("len(plan['cases'])==28 and len(plan['power_cases'])==336","len(plan['cases'])==6 and len(plan['power_cases'])==0",1),
 ("if name=='optimizer_then_scheduler':opt.step();result=scheduler.step()","if name=='negative_default_constructor':result=torch.optim.SGD([params[0]],lr=-0.125,foreach=False)\n                                elif name=='clear_groups':opt.param_groups.clear()\n                                elif name=='optimizer_then_scheduler':opt.step();result=scheduler.step()",1),
 ("len(report['cases'])==28","len(report['cases'])==6",1),
 ("len(report['power_cases'])==336","len(report['power_cases'])==0",1),
 ("schema='heptatorch.native-steplr.actual-fixed-torch.v1'","schema='heptatorch.native-steplr.signed-rate-six.actual-fixed-torch.v1'",1)])
 outer=derive('RUN_REFERENCE_STEPLR_ONCE.v1.py','RUN_SIGNED_STEPLR6_ONCE.v1.py',[
 ('One fixed low-precision Adam reference cohort','One new signed-rate StepLR reference cohort',1),
 ('heptatorch.native-steplr.reference-request.v1','heptatorch.native-steplr.signed-rate-six.reference-request.v1',1),
 ('dict(cases=28,stages=176)','dict(cases=6,stages='+str(stages)+')',1),
 ('r.get("passed_cases")==28','r.get("passed_cases")==6',1),
 ('r.get("completed_stages")==176','r.get("completed_stages")=='+str(stages),1),
 ('r.get("completed_power_cases")==336','r.get("completed_power_cases")==0',1)])
 q=json.loads((W/'REFERENCE_REQUEST.json').read_bytes());q['schema']='heptatorch.native-steplr.signed-rate-six.reference-request.v1';q['cohort']={'cases':6,'stages':stages};q['worker']={'path':str(W/'REFERENCE_SIGNED_STEPLR6.v1.py'),'content':worker};q['worker_report_path']=str(W/'actual-signed-reference6-v1/result/REPORT.json')
 q['control_inputs'][0]={'path':str(W/'PREDECLARED_SIGNED_STEPLR6.v1.json'),'content':planpin}
 for flag,value in [('--plan',str(W/'PREDECLARED_SIGNED_STEPLR6.v1.json')),('--plan-sha256',planpin['sha256']),('--output',str(W/'actual-signed-reference6-v1/result'))]:q['arguments'][q['arguments'].index(flag)+1]=value
 qp=put('SIGNED_REFERENCE6_REQUEST.v1.json',q);print(json.dumps({'prepared_only':True,'cases':6,'stages':stages,'plan':planpin,'worker':worker,'outer':outer,'request':qp}),flush=True)
if __name__=='__main__':main()
