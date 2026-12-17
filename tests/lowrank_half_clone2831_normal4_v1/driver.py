#!/usr/bin/env python3
"""Normal low-rank Half/BF leaf/clone chain, repeated backward and full release.
This preliminary actual native gate is distinct from the subsequent fixedTorch108 join.
"""
import argparse,hashlib,importlib.util,json,math,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(n):
 s=importlib.util.spec_from_file_location('halfclone_'+n,HERE/(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--build',type=Path,required=True);p.add_argument('--source',required=True);p.add_argument('--native',required=True);p.add_argument('--functions',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 inputs={str(x):pin(x.read_bytes()) for x in sorted(HERE.iterdir()) if x.is_file()}
 image=a.build/'heptatorch';source=a.build/'runtime.hepta';br=a.build/'build.json';build=json.loads(br.read_bytes())
 need(pin(image.read_bytes())['sha256']==a.native and pin(source.read_bytes())['sha256']==a.source and build['source_sha256']==a.source and build['native_sha256']==a.native and build['functions']==a.functions and build['status']=='PASS_NATIVE_BUILD_ONLY','whole independently cold-built image')
 probe=load('probe');wire=load('protocol');memory=load('memory');life=load('lifetime');encoding=load('literal_encoding');rows=[]
 for dtype in (5,6):
  for rank in (0,2):
   case=dict(name='dtype%d-rank%d-clones2'%(dtype,rank),dtype=dtype,shape=[] if rank==0 else [2,2]);n=math.prod(case['shape']);directory=out/case['name'];ob=probe.Observer(image,directory,wire,memory,life);row=dict(spec=case,status='FAIL',error=None,rounds=[]);handles=[];held=set();held_values={};released=set()
   def own(h):
    if h and h not in handles:handles.append(h)
    return h
   try:
    x,hh=ob.create(dict(dtype=dtype,shape=case['shape'],requires=1,values=[0.5,-1.5,2.0,3.0][:n]));handles+=hh;before=life.capture(memory,ob.after['bytes']);row['leaf_before']=ob.tensor(x);chain=[x]
    for step in range(2):
     y=own(ob.one((18,chain[-1]))['value']);observed=ob.tensor(y);row.setdefault('clones',[]).append(observed)
     need(observed['requires_grad'] and not observed['is_leaf'] and not observed['is_view'] and observed['dtype']==dtype and observed['shape']==case['shape'] and observed['logical_hex']==row['leaf_before']['logical_hex'],'normal clone preserves values, dtype and a real requires-grad nonleaf')
     need(int(observed['node_words'][5],16)==17 and int(observed['node_words'][6],16)>0,'actual clone17 AD edge recorded')
     chain.append(y);need(ob.one((93,y))['value']==1,'retain_grad enabled through original public protocol')
    seed,hh=ob.create(dict(dtype=dtype,shape=case['shape'],requires=0,values=list(range(1,n+1))));handles+=hh
    for index,factor in enumerate((1,2,1,2)):
     need(ob.one((57,chain[-1],seed,0))['value']==1,'normal clone backward(False) without saved values remains repeatable')
     gradients=[]
     for node in chain:
      g=own(ob.one((91,node))['value']);need(g!=0,'leaf or retained clone has a real gradient');held.add(g);t=ob.tensor(g)
      need(t['dtype']==dtype and t['shape']==case['shape'] and not t['requires_grad'] and t['is_leaf'] and not t['is_view'] and t['logical_hex']==encoding.encode(dtype,[factor*v for v in range(1,n+1)]).hex(),'actual copied/accumulated gradient values and owned Tensor metadata')
      held_values[g]=t['logical_hex'];gradients.append(dict(node=node,handle=g,tensor=t))
     row['rounds'].append(dict(index=index,gradients=gradients,whole_lifetime=life.capture(memory,ob.after['bytes'])))
     if index==1:
      for node in chain:need(ob.one((92,node,0))['value']==1 and ob.one((91,node))['value']==0,'normal clear removes binding')
      row['held_after_clear']=[dict(handle=g,tensor=ob.tensor(g)) for g in sorted(held)]
      need(all(x['tensor']['logical_hex']==held_values[x['handle']] for x in row['held_after_clear']),'all held old gradients remain valid after clear')
    for node in chain:need(ob.one((92,node,0))['value']==1,'final normal gradient clear')
    order=chain if dtype==5 else list(reversed(chain))
    for node in order:ob.one((41,node));released.add(node);need(ob.one((53,))['value']==1,'full native Owner audit after each public graph release')
    for h in handles:
     if h not in released:ob.one((41,h));released.add(h)
    need(ob.one((53,))['value']==1,'whole native final Owner audit');row['final']=life.finish(memory,ob.after['bytes'],before);row['status']='PASS_NORMAL_HALF_CLONE_CHAIN_AND_ALL_RELEASES'
   except BaseException:row['error']=traceback.format_exc()
   finally:
    for h in reversed(handles):
     if h not in released:
      try:ob.one((41,h));released.add(h)
      except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
    try:ob.finish()
    except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
    row.update(frames=len(ob.frames),owners=2*len(ob.frames),pid=ob.s.pid,exit_code=ob.s.exit_code);save(directory/'report.json',row);rows.append(row);print(json.dumps(dict(name=case['name'],status=row['status'],frames=row['frames'])),flush=True)
 for p,expected in inputs.items():need(pin(Path(p).read_bytes())==expected,'all complete observer sources unchanged')
 need(pin(image.read_bytes())['sha256']==a.native and pin(source.read_bytes())['sha256']==a.source,'exact complete native and source unchanged')
 failures=[i for i,r in enumerate(rows) if r['status']!='PASS_NORMAL_HALF_CLONE_CHAIN_AND_ALL_RELEASES'];report=dict(status='PASS_NORMAL_HALF_CLONE4' if not failures else 'FAIL_NORMAL_HALF_CLONE4',cases=4,failed=failures,rows=rows,frames=sum(r['frames'] for r in rows),owners=sum(r['owners'] for r in rows),source=pin(source.read_bytes()),native=pin(image.read_bytes()),build=pin(br.read_bytes()),source_inputs=inputs,Torch_executed=False,fixed_reference_join_executed=False)
 save(out/'report.json',report);print(json.dumps({k:report[k] for k in ('status','cases','failed','frames','owners')}),flush=True);return int(bool(failures))
if __name__=='__main__':raise SystemExit(main())
