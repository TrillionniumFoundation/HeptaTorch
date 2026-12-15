#!/usr/bin/env python3
"""Actual locked-Torch chain/fan-in observations, with no HIA model expectations."""
import gc,hashlib,json,traceback,weakref,itertools
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN_SHA="5443ea476e41b5e57be4100fc7f4534688b2c1f72d859196c017329fa50f42be"
PLAN_BYTES=103632

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w] for ix in itertools.product(*(range(n) for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),
  dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)

def make_tensor(torch, row):
    geometry = row['input']
    raw = bytearray.fromhex(geometry['storage_hex'])
    dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64,
             5: torch.float16, 6: torch.bfloat16}[row['dtype']]
    root = torch.frombuffer(raw, dtype=dtype) if raw else torch.empty((0,), dtype=dtype)
    value = torch.as_strided(root, geometry['shape'], geometry['strides'],
                             geometry['storage_offset']).detach()
    need(bytes(value.untyped_storage()) == bytes(raw), 'actual source construction preserves all raw words')
    return value

def images(values):
    return {name: snapshot(value) for name, value in values.items()}

def relations(values):
    return {a + '--' + b: dict(same_tensor=values[a] is values[b],
        same_storage=values[a].untyped_storage()._cdata == values[b].untyped_storage()._cdata,
        left_version=values[a]._version, right_version=values[b]._version)
        for a, b in itertools.combinations(values, 2)}


def recipes():
 raw=(HERE/'fixed-inputs.json').read_bytes()
 need(len(raw)==PLAN_BYTES and hashlib.sha256(raw).hexdigest()==PLAN_SHA,'entire fixed input population')
 rows=json.loads(raw)['cases']
 need(len(rows)==42 and len({r['case_id']for r in rows})==42,'all forty-two independent immutable rows')
 need(sum(r['domain']=='candidate-supported-finite'for r in rows)==42 and sum(r['domain']=='candidate-domain-refusal'for r in rows)==0,'forty-two independent finite-domain probes')
 return rows

def group(values,label):
 live=dict(values);base=values.get('base')
 if base is not None and base.grad is not None and not any(v is base.grad for v in live.values()):
  live['bound_gradient']=base.grad
 parent=values.get('parent')
 if parent is not None and parent.retains_grad and parent.grad is not None:
  live['retained_parent_gradient']=parent.grad
 return dict(label=label,snapshots=images(live),relations=relations(live),
  identities={n:dict(tensor_impl=int(x._cdata),storage_impl=int(x.untyped_storage()._cdata),python_id=id(x))for n,x in live.items()},
  leaf_binding=dict(leaf_public=base is not None,gradient_is_none=None if base is None else base.grad is None))

def observe_one(torch,row):
 values={};refs={};timeline=[];backward_calls=0;stage='construction'
 result=dict(case_id=row['case_id'],dtype=row['dtype'],recipe=row,domain=row['domain'],status=None,stage=stage,
  no_model_expectation_used=True,candidate_executed=False,automatic_backward=True,
  retain_graph_argument_supplied=False,create_graph_argument_supplied=False)
 def add(name,value):values[name]=value;refs[name]=weakref.ref(value)
 def record(label):
  gc.collect();timeline.append(group(values,label))
 def backward(label):
  nonlocal stage,backward_calls
  stage=label;returned=values[row['root']].backward(values['seed'])
  need(returned is None,'actual Tensor.backward return');backward_calls+=1
 try:
  add('base',make_tensor(torch,dict(dtype=row['dtype'],input=row['base'])))
  add('seed',make_tensor(torch,dict(dtype=row['dtype'],input=row['seed'])))
  record('created')
  need(values['base'].requires_grad_(True) is values['base'],'same real leaf')
  record('leaf')
  for edge in row['graph']:
   stage='create-'+edge['name']
   if edge['kind']=='view':
    g=edge['geometry'];made=torch.as_strided(values[edge['parent']],g['shape'],g['strides'],g['storage_offset'])
   elif edge['kind']=='add':made=values[edge['left']]+values[edge['right']]
   else:raise AssertionError('unknown frozen graph kind')
   add(edge['name'],made);del made
   if row.get('retain_parent_gradient') and edge['name']=='parent':values['parent'].retain_grad()
   record('after-'+edge['name'])
  if row['domain']=='candidate-supported-finite':
   for edge in row['graph']:
    if edge['name']!=row['root']:
     del values[edge['name']];record('private-'+edge['name'])
  backward('first-backward');record('first-backward')
  if row['domain']=='candidate-supported-finite':
   need(values['base'].grad is not None,'real reached leaf gradient')
   add('oldgrad',values['base'].grad);record('get-first-gradient')
   backward('repeat-backward');record('repeat-backward')
   values['base'].grad=None;record('clear-gradient-old-public-survives')
   backward('recreate-backward');record('recreate-backward')
   need(values['base'].grad is not None,'real recreated leaf gradient')
   add('newgrad',values['base'].grad);record('get-recreated-gradient')
  stage='release'
  order=['base',row['root']]if row.get('release_order')=='base-first'else[row['root'],'base']
  order+=list(values)
  for name in dict.fromkeys(order):
   if name in values:del values[name];record('released-'+name)
  result.update(status='ok',stage='complete')
 except BaseException as error:
  result.update(status='error',stage=stage,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  try:result['error_snapshots']=group(values,'error')['snapshots']
  except BaseException as error2:result['error_snapshot_failure']=repr(error2)
 finally:
  values.clear();gc.collect();result['timeline']=timeline;result['successful_backward_calls']=backward_calls
  result['final_weak_liveness']={n:r() is not None for n,r in refs.items()}
  result['snapshots']=sum(len(x['snapshots'])for x in timeline)
 return result


def observe_all(torch,output):
 output=Path(output);need(not output.exists(),'new independent reference output')
 output.mkdir(parents=True,exist_ok=False);rows=[]
 with (output/'observations.jsonl').open('xb') as stream:
  for row in recipes():
   observed=observe_one(torch,row)
   raw=(json.dumps(observed,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
   stream.write(raw);stream.flush()
   rows.append(dict(case_id=row['case_id'],domain=row['domain'],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),status=observed['status'],checkpoints=len(observed['timeline']),snapshots=observed['snapshots'],successful_backward_calls=observed['successful_backward_calls']))
 report=dict(schema='heptatorch.typed-chain218.leaf-fanin-probe.reference-observer.v1',fixed_recipe_sha256=PLAN_SHA,rows=rows,
  original_recipes=42,supported_inputs=42,separate_domain_observations=0,
  Torch_outcome_is_observed_not_prescribed=True,candidate_executed=False,source_model_executed=False,
  torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED',
  actual_counts=dict(cases=len(rows),errors=sum(r['status']=='error'for r in rows),snapshots=sum(r['snapshots']for r in rows),fields=17*sum(r['snapshots']for r in rows),successful_backward_calls=sum(r['successful_backward_calls']for r in rows)))
 with (output/'observer-report.json').open('xb')as stream:stream.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 return report

if __name__=='__main__':
 raise SystemExit('Execution requires the separately admitted private Torch runtime, strict lock and complete before/after custody.')
