#!/usr/bin/env python3
"""Actual raw SavedOriginal220 observations; no native/model result supplies an expectation."""
import gc,hashlib,itertools,json,traceback,weakref
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN_SHA="500decb9edfd9f0c4cfaee12d6066842b517bf3fc0aebb3dca82c791f9899e5d"
PLAN_BYTES=18487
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
 need(len(raw)==PLAN_BYTES and hashlib.sha256(raw).hexdigest()==PLAN_SHA,'entire original native16 input plan')
 plan=json.loads(raw);rows=plan['cases']
 need(plan['case_count']==len(rows)==16 and len({r['case_id']for r in rows})==16,'all16 original distinct inputs')
 need(set(plan['release_order'])=={r['case_id']for r in rows}
      and set(plan['release_order'].values())=={'tensor-last','saved-last'},
      'both exact original final-release orders')
 return rows
def group(values,label):
 ordered={n:values[n]for n in sorted(values)}
 return dict(label=label,snapshots=images(ordered),relations=relations(ordered),
  identities={n:dict(tensor_impl=int(x._cdata),storage_impl=int(x.untyped_storage()._cdata),python_id=id(x))for n,x in ordered.items()})
def observe_one(torch,row,release_order):
 values={};owners={};weak={};timeline=[];events=[];accesses=[];stage='construction';storage_weak=None
 result=dict(case_id=row['case_id'],dtype=row['dtype'],recipe=row,release_order=release_order,status=None,
  no_model_expectation_used=True,candidate_executed=False,actual_SavedVariable=True,
  public_unpack_explicit_detach=False,public_unpack_returns_actual_saved_tensor=True,
  backward_executed=False,does_not_claim_autograd_metadata_restoration=True,
  native_error_controls_are_separate=True)
 def add(name,value):
  values[name]=value;weak[name]=weakref.ref(value)
 def identity(value):
  return dict(tensor_impl=int(value._cdata),storage_impl=int(value.untyped_storage()._cdata),python_id=id(value))
 def record(label):
  gc.collect();item=group(values,label)
  item['saved_owners']=sorted(owners)
  item['known_public_weak_liveness']={n:r()is not None for n,r in weak.items()}
  item['storage_expired']=None if storage_weak is None else bool(torch.UntypedStorage._expired(storage_weak))
  timeline.append(item)
 def save(name,source):
  companion=torch.ones(values[source].shape,dtype=torch.float64,requires_grad=True)
  product=companion*values[source];owner=product.grad_fn
  need(owner is not None and hasattr(owner,'_saved_other'),'real MulBackward SavedVariable')
  actual=owner._saved_other
  events.append(dict(action='save',name=name,source=source,captured_version=actual._version,
   saved_snapshot=snapshot(actual),saved_identity=identity(actual),source_identity=identity(values[source]),
   same_python_as_source=actual is values[source],
   same_tensor_impl_as_source=int(actual._cdata)==int(values[source]._cdata),
   same_storage_as_source=actual.untyped_storage()._cdata==values[source].untyped_storage()._cdata))
  del actual;owners[name]=owner
  del companion,product,owner
 def check(name,label):
  actual=owners[name]._saved_other
  events.append(dict(action='check',name=name,label=label,version=actual._version,
                     snapshot=snapshot(actual),identity=identity(actual)))
  del actual
 def unpack(name,saved,label):
  actual=owners[saved]._saved_other
  add(name,actual)
  accesses.append(dict(name=name,saved=saved,label=label,identity=identity(actual),
                       version=actual._version,public_unpack_explicit_detach=False))
  del actual
 def mismatch(name,label):
  try:
   actual=owners[name]._saved_other
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='returned',
    snapshot=snapshot(actual),identity=identity(actual)));del actual
  except BaseException as error:
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='exception',
    error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())))
 try:
  geometry=dict(shape=row['shape'],strides=row['strides'],storage_offset=row['offset'],storage_hex=row['physical_hex'])
  add('original',make_tensor(torch,dict(dtype=row['dtype'],input=geometry)))
  result['original_identity']=identity(values['original'])
  storage_weak=values['original'].untyped_storage()._weak_ref();record('created')
  stage='save-first';save('old','original');record('saved-first')
  stage='save-second';save('twin','original');record('saved-second');check('old','checked-first')
  stage='first-unpack';unpack('first','old','first-unpack');record('first-unpack')
  stage='second-unpack';unpack('second','twin','second-unpack');record('second-unpack')
  stage='release-original-public';del values['original'];record('released-original-public')
  stage='release-first-public';del values['first'];record('released-first-public')
  stage='release-last-public';del values['second'];record('only-two-Saved-retain-original')
  stage='check-Saved-only';check('old','check-Saved-only')
  stage='republish-original';unpack('revived','old','republished-original');record('republished-original')
  stage='same-republished-original';unpack('again','twin','same-republished-original');record('same-republished-original')
  stage='release-twin';del owners['twin'];record('released-twin')
  stage='mutate-original';values['revived'].fill_(row['mutation_value']);record('mutated-original')
  mismatch('old','Version-mismatch-check');mismatch('old','Version-mismatch-unpack')
  stage='release-stale-Saved';del owners['old'];record('release-stale-Version-Saved')
  stage='resave-current';save('current','revived');record('resaved-current')
  stage='drop-revived';del values['revived'];record('drop-revived')
  stage='only-one-Saved';del values['again'];record('only-one-Saved-retains-original')
  stage='check-current-Saved-only';check('current','check-after-GC-rollback')
  stage='republish-current';unpack('final','current','republished-again-same-node-UID');record('republished-again-same-node-UID')
  if release_order=='saved-last':
   stage='last-public-release';del values['final'];record('last-public-release')
   stage='last-Saved-release';del owners['current'];record('last-Saved-reclaims-original')
  else:
   stage='Saved-release-public-survives';del owners['current'];record('Saved-release-public-survives')
   stage='last-public-release';del values['final'];record('last-public-reclaims-original')
  result.update(status='ok',stage='complete')
 except BaseException as error:
  result.update(status='error',stage=stage,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  try:result['error_snapshots']=group(values,'error')['snapshots']
  except BaseException as error2:result['error_snapshot_failure']=repr(error2)
 finally:
  values.clear();owners.clear();gc.collect()
  result.update(timeline=timeline,saved_events=events,public_accesses=accesses,
   final_tensor_weak_liveness={n:r()is not None for n,r in weak.items()},
   final_storage_expired=None if storage_weak is None else bool(torch.UntypedStorage._expired(storage_weak)),
   snapshots=sum(len(t['snapshots'])for t in timeline))
  if storage_weak is not None:torch.UntypedStorage._free_weak_ref(storage_weak)
 return result
def observe_all(torch,output):
 output=Path(output);need(not output.exists(),'new independent reference output')
 output.mkdir(parents=True);rows=[]
 plan=json.loads((HERE/'fixed-inputs.json').read_bytes())
 with (output/'observations.jsonl').open('xb')as stream:
  for recipe in recipes():
   value=observe_one(torch,recipe,plan['release_order'][recipe['case_id']])
   raw=(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
   stream.write(raw);stream.flush()
   rows.append(dict(case_id=recipe['case_id'],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
    status=value['status'],checkpoints=len(value['timeline']),snapshots=value['snapshots'],
    saved_events=len(value['saved_events']),public_accesses=len(value['public_accesses'])))
 report=dict(schema='heptatorch.typed-saved-original220.reference-observer.v1',fixed_recipe_sha256=PLAN_SHA,
  original_recipes=16,rows=rows,Torch_outcome_is_observed_not_prescribed=True,candidate_executed=False,
  source_model_executed=False,torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED',
  actual_counts=dict(cases=len(rows),errors=sum(r['status']=='error'for r in rows),snapshots=sum(r['snapshots']for r in rows),
   fields=17*sum(r['snapshots']for r in rows),saved_events=sum(r['saved_events']for r in rows),
   public_accesses=sum(r['public_accesses']for r in rows)))
 with (output/'observer-report.json').open('xb')as stream:stream.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 return report
if __name__=='__main__':
 raise SystemExit('Execution requires the separately admitted private Torch runtime, strict lock and complete before/after custody.')
