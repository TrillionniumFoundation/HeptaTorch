#!/usr/bin/env python3
"""Actual raw Saved AD-leaf20 observations; every gradient and identity is measured."""
import gc,hashlib,itertools,json,struct,traceback,weakref
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN_SHA="77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30"
PLAN_BYTES=14316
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
 need(len(raw)==PLAN_BYTES and hashlib.sha256(raw).hexdigest()==PLAN_SHA,'entire original native20 input plan')
 plan=json.loads(raw);rows=plan['cases']
 need(plan['case_count']==len(rows)==20 and len({r['case_id']for r in rows})==20,'all20 original distinct inputs')
 need(set(plan['release_order'])=={r['case_id']for r in rows}
      and set(plan['release_order'].values())=={'tensor-last','saved-last'},
      'both exact original final-release orders')
 return rows
def group(values,label):
 ordered={n:values[n]for n in sorted(values)}
 return dict(label=label,snapshots=images(ordered),relations=relations(ordered),
  identities={n:dict(tensor_impl=int(x._cdata),storage_impl=int(x.untyped_storage()._cdata),python_id=id(x))for n,x in ordered.items()})
def saved_holder_class(torch):
 # The leaf is inside a non-Tensor tuple, so it creates no input edge.
 # The actual SavedVariable alone retains this leaf; the one input edge owns
 # only an independent trigger. This is reference instrumentation, not HIA.
 class SaveOriginalWithoutInputEdge(torch.autograd.Function):
  clear_saved_tensors_on_access=False
  @staticmethod
  def forward(ctx,trigger,box):
   need(type(box)is tuple and len(box)==1,'one non-Tensor holder input')
   ctx.save_for_backward(box[0])
   return trigger.clone()
  @staticmethod
  def backward(ctx,*unused):
   raise RuntimeError('The Saved holder is never a backward target in this reference.')
 return SaveOriginalWithoutInputEdge
def observe_one(torch,row,release_order):
 values={};owners={};weak={};owner_weak={};timeline=[];events=[];accesses=[];grad_accesses=[];backwards=[]
 stage='construction';storage_weak=None
 Holder=saved_holder_class(torch)
 result=dict(case_id=row['case_id'],dtype=row['dtype'],recipe=row,release_order=release_order,status=None,
  no_model_expectation_used=True,candidate_executed=False,actual_SavedVariable=True,
  public_unpack_explicit_detach=False,public_unpack_returns_actual_saved_tensor=True,
  holder_kind='save_for_backward_without_leaf_input_edge',
  saved_holder_backward_never_called=True,does_not_claim_hooks_nonleaf_or_general_autograd=True,
  native_error_controls_are_separate=True)
 def add(name,value):
  values[name]=value;weak[name]=weakref.ref(value)
 def identity(value):
  return dict(tensor_impl=int(value._cdata),storage_impl=int(value.untyped_storage()._cdata),python_id=id(value))
 def grad_image(value):
  actual=value.grad
  if actual is None:return dict(present=False)
  answer=dict(present=True,snapshot=snapshot(actual),identity=identity(actual))
  del actual
  return answer
 def record(label):
  gc.collect();item=group(values,label)
  item['saved_owners']=sorted(owners)
  item['known_holder_weak_liveness']={n:r()is not None for n,r in owner_weak.items()}
  item['known_public_weak_liveness']={n:r()is not None for n,r in weak.items()}
  item['storage_expired']=None if storage_weak is None else bool(torch.UntypedStorage._expired(storage_weak))
  item['gradient_bindings']={n:grad_image(x)for n,x in sorted(values.items())
   if int(x._cdata)==result['original_identity']['tensor_impl']}
  timeline.append(item)
 def construct(recipe):
  geometry=dict(shape=recipe['shape'],strides=recipe['strides'],
   storage_offset=recipe['offset'],storage_hex=recipe['physical_hex'])
  return make_tensor(torch,dict(dtype=recipe['dtype'],input=geometry))
 def save(name,source,label):
  nonlocal stage
  stage=label
  trigger=torch.ones((),dtype=torch.float64,requires_grad=True)
  product=Holder.apply(trigger,(values[source],));owner=product.grad_fn
  need(owner is not None and hasattr(owner,'saved_tensors'),'real PythonFunction SavedVariable holder')
  actual,=owner.saved_tensors
  edges=[]
  for edge,nr in owner.next_functions:
   variable=None if edge is None else getattr(edge,'variable',None)
   edges.append(dict(input_nr=nr,node_type=None if edge is None else type(edge).__name__,
    variable_identity=None if variable is None else identity(variable),
    same_tensor_impl_as_source=False if variable is None else int(variable._cdata)==int(values[source]._cdata),
    same_python_as_source=variable is values[source]))
   del variable,edge
  need(list(owner.needs_input_grad)==[True,False]and len(edges)==1
       and edges[0]['variable_identity']==identity(trigger)
       and not edges[0]['same_tensor_impl_as_source']and not edges[0]['same_python_as_source'],
       'the only holder input edge retains the independent trigger, not the saved leaf')
  events.append(dict(action='save',name=name,source=source,label=label,captured_version=actual._version,
   saved_snapshot=snapshot(actual),saved_identity=identity(actual),source_identity=identity(values[source]),
   same_python_as_source=actual is values[source],
   same_tensor_impl_as_source=int(actual._cdata)==int(values[source]._cdata),
   same_storage_as_source=actual.untyped_storage()._cdata==values[source].untyped_storage()._cdata,
   gradient_binding=grad_image(actual),holder_needs_input_grad=list(owner.needs_input_grad),
   holder_next_edges=edges,holder_declared_clear_saved_tensors_on_access=Holder.clear_saved_tensors_on_access,holder_trigger_identity=identity(trigger)))
  del actual;owners[name]=owner;owner_weak[name]=weakref.ref(owner)
  del trigger,product,owner
  record(label)
 def check(name,label):
  nonlocal stage
  stage=label;actual,=owners[name].saved_tensors
  events.append(dict(action='check',name=name,label=label,version=actual._version,
   snapshot=snapshot(actual),identity=identity(actual),gradient_binding=grad_image(actual)))
  del actual
 def unpack(name,saved,label):
  nonlocal stage
  stage=label;actual,=owners[saved].saved_tensors
  add(name,actual)
  accesses.append(dict(name=name,saved=saved,label=label,identity=identity(actual),
   version=actual._version,public_unpack_explicit_detach=False,gradient_binding=grad_image(actual)))
  del actual;record(label)
 def mismatch(name,label):
  nonlocal stage
  stage=label
  try:
   actual,=owners[name].saved_tensors
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='returned',
    snapshot=snapshot(actual),identity=identity(actual)));del actual
  except BaseException as error:
   events.append(dict(action='after-mutation-check',name=name,label=label,outcome='exception',
    error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())))
 def backward(source,label):
  nonlocal stage
  stage=label
  before=dict(leaf=snapshot(values[source]),identity=identity(values[source]),
   gradient_binding=grad_image(values[source]))
  values[source].backward(values['seed'],retain_graph=False,create_graph=False)
  backwards.append(dict(source=source,label=label,before=before,
   after=dict(leaf=snapshot(values[source]),identity=identity(values[source]),
    gradient_binding=grad_image(values[source])),retain_graph=False,create_graph=False))
  record(label)
 def get_grad(name,source,label):
  nonlocal stage
  stage=label;actual=values[source].grad
  add(name,actual)
  grad_accesses.append(dict(name=name,source=source,label=label,
   identity=identity(actual),snapshot=snapshot(actual)))
  del actual;record(label)
 def drop(name,label,saved=False):
  nonlocal stage
  stage=label
  if saved:del owners[name]
  else:del values[name]
  record(label)
 try:
  add('original',construct(row));result['original_identity']=identity(values['original'])
  storage_weak=values['original'].untyped_storage()._weak_ref();record('created-noAD')
  stage='enable-leaf';values['original'].requires_grad_(True);record('requires-grad-leaf')
  stage='create-seed';add('seed',construct(row['seed']));record('seed-created')
  if row['save_phase']=='after-backward':
   backward('original','backward-before-save');get_grad('prior_grad','original','public-prior-grad')
  save('first','original','saved-first');save('twin','original','saved-twin')
  check('first','checked-first');unpack('unpacked','first','unpacked-same-original')
  backward('unpacked','backward-after-unpack');get_grad('grad','unpacked','get-real-grad')
  drop('original','release-original');drop('unpacked','Saved-only-original-with-grad')
  check('first','check-private-AD-original');unpack('revived','first','revived-same-AD-node')
  get_grad('same_grad','revived','revived-same-grad');backward('revived','accumulate-existing-grad')
  stage='clear-grad-none';values['revived'].grad=None;record('cleared-grad-old-public-survives')
  backward('revived','rebuild-grad');get_grad('rebuilt_grad','revived','get-rebuilt-grad')
  stage='disable-requires-grad';values['revived'].requires_grad_(False);record('current-requires-grad-false')
  check('first','check-after-AD-toggle');unpack('toggled','first','unpack-current-metadata')
  stage='enable-again';values['revived'].requires_grad_(True);record('current-requires-grad-true')
  stage='no-grad-fill'
  mutation=struct.unpack('<f',struct.pack('<I',row['mutation_word']))[0]
  with torch.no_grad():values['revived'].fill_(mutation)
  record('stale-saved-current-original')
  for name in('first','twin'):
   for action in(2,3):mismatch(name,'stale-Version-'+name+'-'+str(action))
  drop('first','release-stale-first',saved=True);drop('twin','release-stale-twin',saved=True)
  save('current','revived','save-current-Version')
  drop('revived','drop-revived');drop('toggled','Saved-only-second-with-real-grad')
  unpack('last','current','republish-final-original')
  if release_order=='saved-last':
   drop('last','last-public-first');drop('current','last-Saved-reclaims-leaf',saved=True)
  else:
   drop('current','last-Saved-first',saved=True);drop('last','last-public-reclaims-leaf')
  for name in list(values):drop(name,'release-'+name)
  result.update(status='ok',stage='complete')
 except BaseException as error:
  result.update(status='error',stage=stage,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  try:result['error_snapshots']=group(values,'error')['snapshots']
  except BaseException as error2:result['error_snapshot_failure']=repr(error2)
 finally:
  values.clear();owners.clear();gc.collect()
  result.update(timeline=timeline,saved_events=events,public_accesses=accesses,gradient_accesses=grad_accesses,
   backward_calls=backwards,backward_executed=bool(backwards),
   final_tensor_weak_liveness={n:r()is not None for n,r in weak.items()},
   final_holder_weak_liveness={n:r()is not None for n,r in owner_weak.items()},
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
    saved_events=len(value['saved_events']),public_accesses=len(value['public_accesses']),
    backward_calls=len(value['backward_calls']),gradient_accesses=len(value['gradient_accesses'])))
 report=dict(schema='heptatorch.typed-saved-adleaf228.reference-observer.v1',fixed_recipe_sha256=PLAN_SHA,
  original_recipes=20,rows=rows,Torch_outcome_is_observed_not_prescribed=True,candidate_executed=False,
  source_model_executed=False,torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED',
  actual_counts=dict(cases=len(rows),errors=sum(r['status']=='error'for r in rows),snapshots=sum(r['snapshots']for r in rows),
   fields=17*sum(r['snapshots']for r in rows),saved_events=sum(r['saved_events']for r in rows),
   public_accesses=sum(r['public_accesses']for r in rows),
   backward_calls=sum(r['backward_calls']for r in rows),gradient_accesses=sum(r['gradient_accesses']for r in rows)))
 with (output/'observer-report.json').open('xb')as stream:stream.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 return report
if __name__=='__main__':
 raise SystemExit('Execution requires the separately admitted private Torch runtime, strict lock and complete before/after custody.')
