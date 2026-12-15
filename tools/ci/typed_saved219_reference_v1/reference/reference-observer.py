#!/usr/bin/env python3
"""Real locked-Torch SavedVariable observations; no native/model result supplies an expectation."""
import gc,hashlib,itertools,json,traceback,weakref
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN_SHA="6d703b6b849e014bd71e793b3cd791a8e1719ef6f97a07335a0237153fa9d3b2"
PLAN_BYTES=30781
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
 need(len(raw)==PLAN_BYTES and hashlib.sha256(raw).hexdigest()==PLAN_SHA,'entire original36 input plan')
 plan=json.loads(raw);rows=plan['cases']
 need(plan['case_count']==len(rows)==36 and len({r['case_id']for r in rows})==36,'all36 original distinct inputs')
 return rows
def group(values,label):
 ordered={n:values[n]for n in sorted(values)}
 return dict(label=label,snapshots=images(ordered),relations=relations(ordered),
  identities={n:dict(tensor_impl=int(x._cdata),storage_impl=int(x.untyped_storage()._cdata),python_id=id(x))for n,x in ordered.items()})
def observe_one(torch,row):
 values={};owners={};weak={};timeline=[];events=[];stage='construction';storage_weak=None
 result=dict(case_id=row['case_id'],dtype=row['dtype'],recipe=row,status=None,
  no_model_expectation_used=True,candidate_executed=False,actual_SavedVariable=True,
  public_unpack_explicit_detach=True,backward_executed=False,
  does_not_claim_autograd_metadata_restoration=True)
 def add(name,value):values[name]=value;weak[name]=weakref.ref(value)
 def record(label):
  gc.collect();timeline.append(group(values,label))
 def save(name,source):
  companion=torch.ones(values[source].shape,dtype=torch.float64,requires_grad=True)
  product=companion*values[source];owner=product.grad_fn
  need(owner is not None and hasattr(owner,'_saved_other'),'real MulBackward SavedVariable')
  actual=owner._saved_other
  events.append(dict(action='save',name=name,source=source,captured_version=actual._version,
   saved_snapshot=snapshot(actual),saved_tensor_impl=int(actual._cdata),
   same_storage_as_source=actual.untyped_storage()._cdata==values[source].untyped_storage()._cdata))
  del actual;owners[name]=owner
  del companion,product,owner
 def check(name,label):
  actual=owners[name]._saved_other
  events.append(dict(action='check',name=name,label=label,version=actual._version,snapshot=snapshot(actual)))
  del actual
 def unpack(name,saved):
  actual=owners[saved]._saved_other.detach();add(name,actual);del actual
 def mismatch(name,label):
  try:
   actual=owners[name]._saved_other
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='returned',
    snapshot=snapshot(actual),tensor_impl=int(actual._cdata)));del actual
  except BaseException as error:
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='exception',
    error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())))
 try:
  geometry=dict(shape=row['shape'],strides=row['strides'],storage_offset=row['offset'],storage_hex=row['physical_hex'])
  add('original',make_tensor(torch,dict(dtype=row['dtype'],input=geometry)))
  storage_weak=values['original'].untyped_storage()._weak_ref();record('created')
  stage='save-original';save('old','original');record('saved');check('old','check-saved')
  stage='first-unpack';unpack('first','old');record('first-unpack')
  del values['original'];record('released-original');check('old','check-after-source-drop')
  stage='second-unpack';unpack('second','old');record('second-unpack')
  stage='mutate-alias';values['first'].fill_(row['mutation_value']);record('mutated-alias')
  mismatch('old','changed-Version-check');mismatch('old','changed-Version-unpack')
  stage='resave-current';save('current','first');record('resaved-current-version');check('current','check-new-snapshot')
  stage='third-unpack';unpack('third','current');record('third-unpack')
  del owners['old'];record('released-mutated-saved')
  del values['first'];record('released-first')
  del values['second'];record('released-second');check('current','check-saved-with-one-alias')
  del owners['current'];record('released-current-saved')
  del values['third'];record('released-last')
  result.update(status='ok',stage='complete')
 except BaseException as error:
  result.update(status='error',stage=stage,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  try:result['error_snapshots']=group(values,'error')['snapshots']
  except BaseException as error2:result['error_snapshot_failure']=repr(error2)
 finally:
  values.clear();owners.clear();gc.collect()
  result.update(timeline=timeline,saved_events=events,
   final_tensor_weak_liveness={n:r()is not None for n,r in weak.items()},
   final_storage_expired=None if storage_weak is None else bool(torch.UntypedStorage._expired(storage_weak)),
   snapshots=sum(len(t['snapshots'])for t in timeline))
  if storage_weak is not None:torch.UntypedStorage._free_weak_ref(storage_weak)
 return result
def observe_all(torch,output):
 output=Path(output);need(not output.exists(),'new independent reference output')
 output.mkdir(parents=True);rows=[]
 with (output/'observations.jsonl').open('xb')as stream:
  for recipe in recipes():
   value=observe_one(torch,recipe)
   raw=(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
   stream.write(raw);stream.flush()
   rows.append(dict(case_id=recipe['case_id'],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
    status=value['status'],checkpoints=len(value['timeline']),snapshots=value['snapshots'],
    saved_events=len(value['saved_events'])))
 report=dict(schema='heptatorch.typed-saved219.reference-observer.v1',fixed_recipe_sha256=PLAN_SHA,
  original_recipes=36,rows=rows,Torch_outcome_is_observed_not_prescribed=True,candidate_executed=False,
  source_model_executed=False,torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED',
  actual_counts=dict(cases=len(rows),errors=sum(r['status']=='error'for r in rows),snapshots=sum(r['snapshots']for r in rows),
   fields=17*sum(r['snapshots']for r in rows),saved_events=sum(r['saved_events']for r in rows)))
 with (output/'observer-report.json').open('xb')as stream:stream.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 return report
if __name__=='__main__':
 raise SystemExit('Execution requires the separately admitted private Torch runtime, strict lock and complete before/after custody.')
