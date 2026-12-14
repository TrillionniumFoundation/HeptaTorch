#!/usr/bin/env python3
"""Finite whole-HIA Owner continuations from the actual local smoke images.

No HIA function is substituted. Two explicitly named local fault injections
call the original terror function after real writes/retains, then require the
original step transaction to return the byte-identical original Owner.
"""
from pathlib import Path
import json,struct,argparse,traceback,itertools
from model217 import program,mutable,geometry,SHAPE,STRIDES,payload,step,result,audit,observe,fields,make,pin,need
ROOT=Path(__file__).resolve().parent

class Case:
 def __init__(self,name,out,checkpoint='003-backward2.owner',dtype=5):
  self.out=out/name;self.out.mkdir(parents=True,exist_ok=False);self.name=name;self.dtype=dtype
  self.p=program();folder=ROOT/('model-v5-half'if dtype==5 else'model-v5-bfloat')
  self.smoke=json.loads((folder/'report.json').read_text());need(self.smoke['status']=='PASS','original smoke complete')
  need(self.p.sources==self.smoke['source_pins'],'identical whole HIA/Owner model source')
  raw=(folder/checkpoint).read_bytes();self.owner=self.p.owned(raw)
  self.log={'schema':'heptatorch.typed-autograd217.targeted-owner-model.v1','case':name,'dtype':dtype,'native':False,'checkpoint':str(folder/checkpoint),'checkpoint_pin':pin(raw),'source_pins':self.p.sources,'steps':[],'observations':{}}
  self.base=self.smoke['base_node'];self.bh=self.smoke['base_handle'];self.seed=self.smoke['seed_node'];self.sh=self.smoke['seed_handle'];self.view=self.smoke['view_node'];self.vh=self.smoke['view_handle']
  with mutable(self.p,self.owner)as s:self.grad=self.p.call('getw',s,self.p.call('dptr',s,self.base)+384)
 def command(self,label,commands,tail=b'',expected=0,hook=None):
  before=bytes(self.owner.data);(self.out/(label+'.before.owner')).write_bytes(before)
  self.p.after_call=hook
  try:self.owner,row=step(self.p,self.owner,commands,tail)
  finally:self.p.after_call=None
  row['label']=label;self.log['steps'].append(row);(self.out/(label+'.after.owner')).write_bytes(self.owner.data)
  need(row['status']==expected,label+' status '+str(row['status']))
  if expected==0:need(not row['same_owner']and not row['before_alive'],'successful replacement')
  else:need(row['same_owner']and row['before_alive']and bytes(self.owner.data)==before,'full failed Owner identity and bytes')
  row['audits']=audit(self.p,self.owner)
  print(json.dumps({'case':self.name,'step':label,'status':row['status'],'instructions':self.p.steps}),flush=True)
  return row
 def snapshot(self,label,node):
  x=observe(self.p,self.owner,node);self.log['observations'][label]=x;return x
 def rawfields(self,node):
  with mutable(self.p,self.owner)as s:return fields(self.p,s,node)
 def retired(self,nodes):
  x={str(n):self.rawfields(n)for n in nodes};self.log['retired']=x;need(all(a['304']==0 and a['240']==0 and a['208']==0 and a['400']==0 for a in x.values()),'all requested descriptors and references retired')
 def finish(self,error=None):
  self.log['status']='FAIL'if error else'PASS'
  if error:self.log['error']=repr(error);self.log['traceback']=traceback.format_exc();self.log['hia_stack']=getattr(error,'hia_stack',None)
  self.log['model']=self.p.summary();(self.out/'report.json').write_text(json.dumps(self.log,sort_keys=True,indent=2)+'\n')
  print(json.dumps({'case':self.name,'status':self.log['status'],'instructions':self.p.steps,'report':str(self.out/'report.json'),'error':repr(error)if error else None}),flush=True)


def shared(c):
 # Same actual leaf, a second op44 view transposes the outer/inner size2 axes.
 strides=[1,8,2,4,4];g=geometry(c.dtype,SHAPE,strides)
 vh2=result(c.command('second_view',[[211,1,1,c.bh,96,len(g),0,0]],g))
 with mutable(c.p,c.owner)as s:v2=c.p.call('u1542_rankn_adview_lookup',s,vh2)
 mapping=[sum(i*j for i,j in zip(index,strides))for index in itertools.product(*(range(n)for n in SHAPE))]
 contribution=[0]*8
 for value,at in zip(range(1,9),mapping):contribution[at]+=value
 c.log['independent_index_map']=mapping;c.log['independent_contribution']=contribution
 c.command('third_backward_shared_leaf',[[217,1,1,vh2,c.sh,0,0,0]])
 ob=c.snapshot('shared_third',c.grad);want=[2*(i+1)+v for i,v in enumerate(contribution)]
 need(ob['logical_hex']==payload(c.dtype,want).hex()and ob['version']==2,'two real paths accumulate into same gradient Tensor')
 need(c.rawfields(c.base)['384']==c.grad,'same gradient descriptor')
 c.command('base_public_drop',[[211,1,4,c.bh,0,0,0,0]])
 need(c.rawfields(c.base)['200']==0 and c.rawfields(c.base)['304']==1,'base retained by two graph/ViewInfo pairs')
 c.command('backward_after_base_public_drop',[[217,1,1,vh2,c.sh,0,0,0]])
 ob=c.snapshot('private_base_fourth',c.grad);want=[2*(i+1)+2*v for i,v in enumerate(contribution)]
 need(ob['logical_hex']==payload(c.dtype,want).hex()and ob['version']==3,'private base accumulation')
 c.command('drop_first_view',[[211,1,4,c.vh,0,0,0,0]])
 b=c.rawfields(c.base);need(b['88']==b['600']==1 and b['208']==2 and b['304']==1,'one graph/ViewInfo pair survives')
 c.command('drop_last_view_and_seed',[[211,1,4,vh2,0,0,0,0],[147,1,5,c.sh,0,0,0,0]])
 c.retired([c.base,c.view,v2,c.seed,c.grad])


def view_first(c):
 c.command('drop_view_first',[[211,1,4,c.vh,0,0,0,0]])
 b=c.rawfields(c.base);need(b['88']==b['600']==b['208']==0 and b['304']==1 and b['384']==c.grad,'base public Tensor owns gradient after view death')
 c.command('drop_base_and_seed',[[211,1,4,c.bh,0,0,0,0],[147,1,5,c.sh,0,0,0,0]])
 c.retired([c.base,c.view,c.seed,c.grad])


def public_handles(c):
 h1=result(c.command('get_first',[[217,1,2,c.bh,0,0,0,0]]))
 h2=result(c.command('get_second',[[217,1,2,c.bh,0,0,0,0]]));need(h1==h2,'same real Tensor handle for two acquisitions')
 f=c.rawfields(c.grad);need(f['200']==(1<<32)|2,'two public acquisitions encoded')
 c.command('drop_one_public',[[147,1,5,h1,0,0,0,0]])
 need(c.rawfields(c.grad)['200']==1,'one public survives')
 c.command('drop_last_public',[[147,1,5,h2,0,0,0,0]])
 f=c.rawfields(c.grad);need(f['200']==0 and f['400']==f['208']==f['304']==1,'private .grad survives all public drops')
 h3=result(c.command('reacquire',[[217,1,2,c.bh,0,0,0,0]]));need(h3!=h1,'original retained publish rotates stale Tensor identity')
 c.command('stale_handle_refused',[[147,1,3,h1,0,0,0,0]],expected=1)
 c.command('clear_and_release_all',[[217,1,3,c.bh,0,0,0,0],[147,1,5,h3,0,0,0,0],[211,1,4,c.vh,0,0,0,0],[211,1,4,c.bh,0,0,0,0],[147,1,5,c.sh,0,0,0,0]])
 c.retired([c.base,c.view,c.seed,c.grad]);c.log['public_handles']=[h1,h2,h3]


def late_failure(c,callee):
 fired=[]
 def hook(p,caller,name,args,value):
  if caller=='typed_autograd217_accumulate'and name==callee and not fired:
   need(value==1,'failure injected only after complete successful original helper')
   s=args[0];raw=bytes(p.memory(s));(c.out/'actual-partial-before-injected-error.owner').write_bytes(raw)
   fired.append({'caller':caller,'callee':name,'returned':value,'partial_pin':pin(raw),'leaf':fields(p,s,c.base),'gradient':fields(p,s,args[1]if callee=='gradient_reference_retain'else args[3])})
   p.call('terror',s,8)
  return value
 c.command('late_actual_write_rollback',[[217,1,1,c.vh,c.sh,0,0,0]],expected=8,hook=hook)
 need(len(fired)==1,'exact injection reached');need(fired[0]['partial_pin']!=c.log['steps'][0]['before_pin'],'real partial effects were produced')
 c.log['explicit_model_fault_injection']=fired
 if callee=='gradient_reference_retain':need(fired[0]['gradient']['400']==1 and fired[0]['leaf']['384']==0,'retain precedes complete binding')
 else:need(fired[0]['gradient']['400']==1 and fired[0]['leaf']['384']==c.grad,'existing bound gradient written before failure')


def version_overflow(c):
 with mutable(c.p,c.owner)as s:
  d=c.p.call('dptr',s,c.grad);v=c.p.call('getw',s,d+224);row=c.p.call('so_version_live',s,v);c.p.call('so_uput',s,row+16,(1<<64)-1)
 c.log['fixture_version_counter']=(1<<64)-1;c.log['fixture_audits']=audit(c.p,c.owner)
 c.command('original_version_overflow',[[217,1,1,c.vh,c.sh,0,0,0]],expected=8)
 need(c.snapshot('overflow_unchanged',c.grad)['version']==(1<<64)-1,'no Version wrapping')


def seed_shape(c):
 with mutable(c.p,c.owner)as s:node,handle,g=make(c.p,s,c.dtype,[1,2,3,4],shape=[1,1,2,1,2],strides=[4,4,2,2,1])
 c.log['fixture_audits']=audit(c.p,c.owner)
 c.command('original_seed_shape_refusal',[[217,1,1,c.vh,handle,0,0,0]],expected=2)
 need(c.rawfields(c.base)['384']==c.grad,'old gradient binding preserved')

CASES={'shared':shared,'view-first':view_first,'public-handles':public_handles,'late-add':lambda c:late_failure(c,'rankn_half_arithmetic_fill'),'late-retain':lambda c:late_failure(c,'gradient_reference_retain'),'version-overflow':version_overflow,'seed-shape':seed_shape}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--case',choices=list(CASES),required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 c=Case(a.case,a.out,checkpoint='001-view.owner'if a.case=='late-retain'else'003-backward2.owner')
 try:CASES[a.case](c)
 except Exception as e:c.finish(e);raise SystemExit(1)
 c.finish()
