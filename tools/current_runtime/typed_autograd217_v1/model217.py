#!/usr/bin/env python3
"""Execute complete candidate HIA in the original finite Owner interpreter.

No named HIA helper is replaced. Fixtures construct ordinary tensors using
the complete original creation functions. Commands under test run the real
step -> trial -> entry -> commit/rollback Owner path.
"""
from pathlib import Path
from contextlib import contextmanager
import sys,re,json,struct,hashlib,time,traceback,argparse

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'origin-model'))
from hia_owner_model import Program,pin,need

MAGIC=3688527548797375560
SHAPE=[2,1,2,1,2]
STRIDES=[4,4,2,2,1]
FIELDS=[0,8,16,24,32,40,48,56,64,72,80,88,192,200,208,216,224,232,240,304,312,320,360,384,392,400,408,416,424,432,600,608,616,624,632,640,648,656,664]

@contextmanager
def mutable(p,owner):
 s=p.borrow(owner,True)
 try:yield s
 finally:p.end(s)

def program():
 r=(ROOT/'origin-parser/rng03.hepta').read_text()
 # Both complete scalar narrowing bodies have no calls. Other RNG helpers
 # are not loaded or substituted; this finite test never uses RNG commands.
 bodies={m[1]:m[0]for m in re.finditer(r'^fn ([^(]+)\(.*?^end\n',r,re.M|re.S)}
 support=''.join(bodies[n]for n in ['round_f16','round_bf16']).encode()
 assert not re.findall(rb'"function":',support)
 return Program([('whole-candidate217',(ROOT/'candidate217.hepta').read_bytes()),('originalOwners',(ROOT/'origin-model/owners.hepta').read_bytes()),('two-original-narrowing-functions',support)],max_steps=1_000_000_000)

def geometry(dtype,shape=SHAPE,strides=STRIDES,offset=0,storage=8):
 return struct.pack('<'+'Q'*(4+2*len(shape)),dtype,len(shape),offset,storage,*shape,*strides)
def word(dtype,value):
 if dtype==5:return int.from_bytes(struct.pack('<e',value),'little')
 bits=int.from_bytes(struct.pack('<f',value),'little')
 return ((bits+0x7fff+((bits>>16)&1))>>16)&65535
def payload(dtype,values):return b''.join(struct.pack('<H',word(dtype,x))for x in values)
def frame(commands,tail=b''):
 n=32+64*len(commands)+len(tail)
 return struct.pack('<4Q',MAGIC,len(commands),n,0)+b''.join(struct.pack('<8Q',*row)for row in commands)+tail
def fields(p,s,node):
 d=p.call('dptr',s,node)
 return {str(off):p.call('getw',s,d+off)for off in FIELDS}
def audit(p,owner):
 with mutable(p,owner)as s:
  result={name:p.call(name,s)for name in ['dtype_audit','graph_audit','gradient_audit','so_audit']}
  need(result==dict.fromkeys(result,0),'complete audits '+str(result))
  need(p.call('getw',s,0)==0,'no state error')
 return result
def observe(p,owner,node):
 with mutable(p,owner)as s:
  f=fields(p,s,node);buf=bytearray(f['8']*2)
  need(p.call('rankn_read_values',s,buf,node,0)==len(buf),'complete gradient logical bytes')
  return dict(fields=f,version=p.call('tversion',s,node),logical_hex=bytes(buf).hex())
def step(p,owner,commands,tail=b''):
 before=bytes(owner.data);request=frame(commands,tail);out=bytearray(4096)
 fresh,length=p.call('step',request,out,owner,b'')
 response=bytes(out[:length]);need(length>=32,'frame response')
 status=struct.unpack_from('<Q',response,24)[0]
 p.audit_model_ownership([fresh.serial])
 row=dict(request_hex=request.hex(),reply_hex=response.hex(),status=status,owner_before=owner.serial,owner_after=fresh.serial,before_pin=pin(before),after_pin=pin(fresh.data),same_owner=fresh is owner,before_alive=owner.alive)
 return fresh,row
def result(row):return struct.unpack_from('<Q',bytes.fromhex(row['reply_hex']),48)[0]
def make(p,s,dtype,values,shape=SHAPE,strides=STRIDES,offset=0,requires=False):
 g=geometry(dtype,shape,strides,offset,len(values));data=payload(dtype,values)
 node=p.call('rankn_create_from_wire',g+data,s,0,len(g),len(g),len(data),0)
 need(node>0 and p.call('getw',s,0)==0,'create fixture')
 d=p.call('dptr',s,node);handle=p.call('getw',s,d+192)
 if requires:need(p.call('u1524_rankn_leaf_enable',s,handle)==handle,'original leaf enable')
 return node,handle,g

def run(dtype,dest):
 p=program();owner=p.owned(bytearray(p.call('object_size',32,1<<20)))
 log={'schema':'heptatorch.typed-autograd217.owner-model.v1','dtype':dtype,'native':False,'steps':[],'source_pins':p.sources}
 def command(label,cmds,tail=b'',expected=0):
  nonlocal owner
  owner,row=step(p,owner,cmds,tail);row['label']=label;log['steps'].append(row)
  (dest/(str(len(log['steps'])).zfill(3)+'-'+label+'.owner')).write_bytes(owner.data)
  need(row['status']==expected,label+' status '+str(row['status']))
  if expected==0:
   need(not row['same_owner'] and not row['before_alive'],'successful actual Owner replacement')
  else:
   need(row['same_owner'] and row['before_alive'] and row['before_pin']==row['after_pin'],'complete failed Owner rollback')
  row['audits']=audit(p,owner)
  return row
 try:
  with mutable(p,owner)as s:
   need(p.call('init_state',s,32,1<<20)==1,'init')
   base,baseh,g=make(p,s,dtype,[0]*8,requires=True)
   seed,seedh,_=make(p,s,dtype,list(range(1,9)))
  log['base_node']=base;log['base_handle']=baseh;log['seed_node']=seed;log['seed_handle']=seedh
  log['initial_audits']=audit(p,owner)
  vr=command('view',[[211,1,1,baseh,96,len(g),0,0]],g);viewh=result(vr)
  with mutable(p,owner)as s:view=p.call('u1542_rankn_adview_lookup',s,viewh)
  log['view_node']=view;log['view_handle']=viewh
  command('backward1',[[217,1,1,viewh,seedh,0,0,0]])
  with mutable(p,owner)as s:grad=p.call('getw',s,p.call('dptr',s,base)+384)
  log['first_gradient']=observe(p,owner,grad)
  need(log['first_gradient']['logical_hex']==payload(dtype,range(1,9)).hex(),'first actual VJP contribution')
  need(log['first_gradient']['version']==0,'first gradient Version zero')
  need(log['first_gradient']['fields']['208']==log['first_gradient']['fields']['400']==1,'real retained gradient reference')
  command('backward2',[[217,1,1,viewh,seedh,0,0,0]])
  log['second_gradient']=observe(p,owner,grad)
  need(log['second_gradient']['logical_hex']==payload(dtype,[2*i for i in range(1,9)]).hex(),'repeated gradient accumulation')
  need(log['second_gradient']['version']==1,'existing gradient Version bump')
  gr=command('get_gradient',[[217,1,2,baseh,0,0,0,0]]);gh=result(gr)
  log['gradient_handle']=gh
  rr=command('read_gradient',[[147,1,3,gh,0,0,0,0]])
  need(bytes.fromhex(rr['reply_hex'])[64:]==payload(dtype,[2*i for i in range(1,9)]),'original rank-N read of real .grad')
  command('clear_gradient',[[217,1,3,baseh,0,0,0,0]])
  log['cleared_but_public_gradient']=observe(p,owner,grad)
  need(log['cleared_but_public_gradient']['fields']['400']==0,'unbind removes private gradient reference')
  need(log['cleared_but_public_gradient']['logical_hex']==log['second_gradient']['logical_hex'],'external gradient survives clear')
  command('drop_base',[[211,1,4,baseh,0,0,0,0]])
  command('drop_view',[[211,1,4,viewh,0,0,0,0]])
  command('drop_gradient',[[147,1,5,gh,0,0,0,0]])
  command('drop_seed',[[147,1,5,seedh,0,0,0,0]])
  with mutable(p,owner)as s:
   log['final_fields']={str(n):fields(p,s,n)for n in [base,view,seed,grad]}
   need(all(row['304']==0 for row in log['final_fields'].values()),'all finite descriptors retired')
  log['status']='PASS'
 except Exception as exc:
  log['status']='FAIL';log['error']=repr(exc);log['traceback']=traceback.format_exc()
  log['hia_stack']=getattr(exc,'hia_stack',None)
  try:
   with mutable(p,owner)as s:
    count=p.call('getw',s,8);log['failure_fields']={str(n):fields(p,s,n)for n in range(1,count)}
  except Exception as nested:log['capture_error']=repr(nested)
  (dest/'failure.owner').write_bytes(owner.data)
 finally:
  log['model']=p.summary();(dest/'report.json').write_text(json.dumps(log,sort_keys=True,indent=2)+'\n')
 print(json.dumps({'dtype':dtype,'status':log['status'],'steps':len(log['steps']),'instructions':p.steps,'report':str(dest/'report.json'),'error':log.get('error')}),flush=True)
 return log['status']=='PASS'

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--dtype',type=int,choices=[5,6],default=5);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
 args.out.mkdir(parents=True,exist_ok=False)
 sys.exit(0 if run(args.dtype,args.out) else 1)
