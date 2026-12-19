#!/usr/bin/env python3
"""Observe failed-step rollback and scalar-counter boundaries using public frames."""
import argparse,hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def case(binary,out,spec):
 B=module(HERE/'basis.py','boundary_original_basis');W=B.load_wire();n=W.Session(binary,out)
 owned=[];opt=None;result=dict(spec=spec,status='FAIL');states={};params=[];grads=[]
 def keep(t):
  assert t>0
  if t not in owned:owned.append(t)
  return t
 def one(command,wide=False,error=0,version=1):
  b=bytearray(W.packet([command]))
  if wide:b[:8]=spec['protocol'].encode('ascii');struct.pack_into('<Q',b,24,version)
  rows=n.issue(bytes(b),[] if error else [command[0]])
  assert W.last_status==error,(W.last_status,error,command)
  assert all(r['error']==0 for r in rows)
  return rows[0] if rows else None
 def snapshot():return dict(parameters=[n.tensor(p) for p in params],gradients=[n.tensor(g) for g in grads],states={k:n.tensor(t) for k,t in states.items()})
 def word64(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
 def fill(t,x):
  row=one((204,1,2,t,4,word64(x),1,0));assert row['value']>0 and not row['payload']
 def value(t):
  row=n.tensor(t);assert row['shape']==[] and row['dtype']==spec['step_dtype']
  return struct.unpack('<f' if row['dtype']==0 else '<d',bytes.fromhex(row['logical_hex']))[0]
 try:
  assert one((53,))['value']==1
  assert one((60080,spec['step_dtype']))['value']==1
  dtypes=spec.get('dtypes',[4,4])
  for i,dtype in enumerate(dtypes):
   p=keep(n.create(dict(dtype=dtype,shape=[2],values=[1.25+i,-2.5-i],requires=True)));g=keep(n.create(dict(dtype=dtype,shape=[2],values=[0.125,-0.25],requires=False)))
   params.append(p);grads.append(g);assert one((92,p,g))['value']>0
  options=[word64(v) for v in (0.013,0.9,0.999,1e-8,0.01)]+[int(spec['amsgrad']),int(spec['maximize']),0]
  group=[1,2,0,*([0]*8),*params]
  opt=one((71,spec['algorithm'],W.Payload(W.Q(options)),W.Payload(W.Q(group))),True)['value'];assert opt>0
  initial=snapshot()
  if spec['kind']=='legacy65_mixed_refusal':
   masks=[]
   for i in range(2):
    r=one((76,opt,0,i));assert r['value']==0;masks.append(r['payload'].hex())
   one((72,opt),True,error=4);assert snapshot()==initial
   assert [one((76,opt,0,i))['payload'].hex() for i in range(2)]==masks
   result.update(status='PASS',before=initial,after=snapshot(),expected_error=4,state_remains_lazy=True)
  else:
   if spec['value']==-2.0:
    refused=[]
    for version in (0,2,(1<<64)-1):
     one((72,opt),True,error=100,version=version);assert snapshot()==initial;refused.append(version)
    result['invalid_versions_preserve_all_fields']=refused
   assert one((72,opt),True)['value']>0
   for i in range(2):
    for field in range(1,5 if spec['amsgrad'] else 4):states[str(i)+':'+str(field)]=keep(one((77,opt,0,i,field))['value'])
   assert value(states['0:1'])==value(states['1:1'])==1.0
   fill(states['1:1'],spec['value']);before=snapshot()
   if spec['kind']=='invalid_second_step_rollback':
    one((72,opt),True,error=7);after=snapshot();assert after==before,'all earlier parameters, gradients, moments and versions roll back'
    fill(states['1:1'],1.0);assert one((72,opt),True)['value']>0
    assert value(states['0:1'])==value(states['1:1'])==2.0
    result.update(status='PASS',before=before,after=after,expected_error=7,restored_step_succeeds=True,after_repair=snapshot())
   else:
    assert spec['kind']=='large_step_boundary';assert one((72,opt),True)['value']>0
    fmt='<f' if spec['step_dtype']==0 else '<d'
    expected=struct.unpack(fmt,struct.pack(fmt,spec['value']+1.0))[0]
    assert value(states['0:1'])==2.0 and value(states['1:1'])==expected
    result.update(status='PASS',before=before,after=snapshot(),actual_counter=expected,all_observed_values_finite=True)
 except BaseException:
  result.update(status='FAIL',error=traceback.format_exc())
 finally:
  if opt is not None:one((73,opt,1));assert one((78,opt))['value']>0
  for t in reversed(owned):one((41,t))
  assert one((53,))['value']==1
  result['transport']=n.finish();result.update(frames=len(n.rows),snapshots=n.snapshots)
 return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('binary','source','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);inputs={}
 for path in (a.binary,a.source,*[p for p in HERE.iterdir() if p.is_file()]):inputs[str(path.resolve())]=pin(path.read_bytes())
 assert inputs[str(a.binary.resolve())]==dict(bytes=13320192,sha256='0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd')
 assert inputs[str(a.source.resolve())]==dict(bytes=12532492,sha256='bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406')
 assert inputs[str((HERE/'plan.json').resolve())]['sha256']=='89da0dc0e759c81a5b77dc785d185f644d1a45cd7e5ce6dfece48c444c0603de'
 plan=json.loads((HERE/'plan.json').read_text());assert len(plan['cases'])==88
 rows=[]
 for i,spec in enumerate(plan['cases']):
  out=a.output/f'{i:03d}'
  try:row=case(a.binary,out,spec)
  except BaseException:row=dict(spec=spec,status='FAIL',error=traceback.format_exc())
  rows.append(row);save(out/'report.json',row)
  if i%16==0 or row['status']!='PASS':print(json.dumps(dict(index=i,kind=spec['kind'],status=row['status'],error=row.get('error'))),flush=True)
 for path,want in inputs.items():assert pin(Path(path).read_bytes())==want
 passed=sum(r['status']=='PASS' for r in rows)
 report=dict(schema='heptatorch.scalar66.f32-boundary-native-component.v1',status='PASS' if passed==88 else 'FAIL',cases=88,passed=passed,failed=88-passed,frames=sum(r.get('frames',0) for r in rows),snapshots=sum(r.get('snapshots',0) for r in rows),rows=rows,inputs=inputs,all_inputs_unchanged=True,public_stdio_only=True,process_memory_accessed=False,fixed_Torch_numeric_comparison=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','cases','passed','failed','frames','snapshots')}),flush=True)
 return int(passed!=88)
if __name__=='__main__':raise SystemExit(main())
