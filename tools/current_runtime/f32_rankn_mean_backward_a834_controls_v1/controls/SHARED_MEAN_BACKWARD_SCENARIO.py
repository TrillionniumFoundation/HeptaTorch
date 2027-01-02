def graph_snapshot(C,y,parameter,spec,retained):
 if y is None:return None
 fn=y.grad_fn;C.need(fn is not None and type(fn).__name__=='MeanBackward0','actual MeanBackward0')
 retained.append(fn);edges=fn.next_functions
 C.need(type(edges)is tuple and len(edges)==1 and edges[0][0]is not None and edges[0][1]==0,'one actual mean parent edge')
 parent=edges[0][0];retained.append(parent)
 result=dict(type=type(fn).__name__,name=fn.name(),next_functions=[dict(type=type(parent).__name__,name=parent.name(),output_nr=edges[0][1])])
 if spec['construction']=='view_of_leaf':
  links=parent.next_functions;C.need(type(links)is tuple and len(links)==1 and links[0][0]is not None and links[0][1]==0,'one actual view-to-base edge')
  leaf=links[0][0];retained.append(leaf);result['parent_next_functions']=[dict(type=type(leaf).__name__,name=leaf.name(),output_nr=links[0][1])]
 else:leaf=parent;result['parent_next_functions']=None
 C.need(type(leaf).__name__=='AccumulateGrad','actual final leaf accumulator')
 variable=leaf.variable;retained.append(variable);result['leaf_variable_is_parameter']=variable is parameter
 sizes=fn._saved_self_sym_sizes;numel=fn._saved_self_sym_numel
 C.need(type(sizes)is tuple and all(type(x)is int for x in sizes)and type(numel)is int,'exact saved metadata Python types')
 C.need(sizes==tuple(spec['shape'])and numel==spec['logical_count'],'complete mean saved shape/count')
 result['saved_self_sym_sizes']=list(sizes);result['saved_self_sym_numel']=numel
 return result
def run_case(C,P,h,torch,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],backward_intervals=[],clear_intervals=[],native_process_started=False);report['cases'].append(row)
 session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%02d'%spec['case'])
 first=dict(base=None,input=None);y=seed=None
 try:
  C.guard(deadline);C.need(spec['operation']=='mean_omitted'and spec['dtype']==0 and spec['requires_grad']is True and 5<=len(spec['shape'])<=64 and spec['logical_count']<=262144,'frozen legal tracked F32 mean domain')
  raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined storage bytes');view=spec['construction']=='view_of_leaf'
  if native:
   session=h.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True
   identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=view)
  else:
   base=(torch.frombuffer(bytearray(raw),dtype=torch.float32).clone()if raw else torch.empty(spec['base_shape'],dtype=torch.float32)).reshape(spec['base_shape']).requires_grad_(view)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])
  if not view:x=x.detach().requires_grad_(True)
  else:x.retain_grad()
  parameter=base if view else x;retained.extend([base,x,parameter]);optimizer=(h.optim.SGD if native else torch.optim.SGD)([parameter],lr=spec['optimizer']['lr'])
  ss=spec['seed']
  if ss['kind']=='explicit':
   sb=bytes.fromhex(ss['hex']);C.need(C.pin(sb)==ss['pin']and ss['dtype']in(0,4),'exact finite scalar seed bytes')
   if native:seed=session.from_bytes(sb,(),dtype=h.float32 if ss['dtype']==0 else h.float64,requires_grad=False)
   else:seed=torch.frombuffer(bytearray(sb),dtype=torch.float32 if ss['dtype']==0 else torch.float64).clone().reshape(())
   retained.append(seed)
  else:C.need(ss==dict(kind='implicit',dtype=None,hex=None,pin=None),'one declared implicit scalar seed')
  if native:
   row['base_handle']=session._handle(base);row['input_handle']=session._handle(x);row['parameter_handle']=session._handle(parameter);row['seed_handle']=0 if seed is None else session._handle(seed)
  def observe(label):
   C.guard(deadline);bg=base.grad;ig=x.grad;retained.extend([bg,ig])
   if first['base']is None and bg is not None:first['base']=bg
   if first['input']is None and ig is not None:first['input']=ig
   value=dict(label=label,base=C.snapshot(torch,base,native,base,retained),input=C.snapshot(torch,x,native,base,retained),output=C.snapshot(torch,y,native,retained=retained),seed=C.snapshot(torch,seed,native,retained=retained),base_gradient=C.snapshot(torch,bg,native,retained=retained),input_gradient=C.snapshot(torch,ig,native,retained=retained),first_base_gradient=C.snapshot(torch,first['base'],native,retained=retained),first_input_gradient=C.snapshot(torch,first['input'],native,retained=retained),parameter_is_base=parameter is base,input_is_base=x is base,graph=graph_snapshot(C,y,parameter,spec,retained))
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'no additional reference phase')
    row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
    before=session.native._completed;reply=session.native.command(53);after=session.native._completed
    C.need(reply.value==1 and reply.payload==b'','actual successful public53');row['public53'].append(dict(label=label,before=before,after=after))
  def backward(index):
   C.guard(deadline);retain=spec['backward_retain_graph'][index];before=session.native._completed if native else None
   if seed is None:y.backward(retain_graph=retain)
   else:y.backward(seed,retain_graph=retain)
   report['high_rank_backward_executed']=True
   if native:row['backward_intervals'].append(dict(index=index,retain_graph=retain,before=before,after=session.native._completed))
  observe('initial')
  before=session.native._completed if native else None;y=x.mean();retained.append(y)
  if native:row['output_handle']=session._handle(y);row['mean_call_interval']=dict(before=before,after=session.native._completed)
  observe('mean_forward');backward(0);observe('backward_seed');backward(1);observe('backward_accumulated')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=False)
  if native:row['clear_intervals'].append(dict(set_to_none=False,before=before,after=session.native._completed))
  observe('zero_grad_false');backward(2);observe('backward_after_zero')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=True)
  if view:x.grad=None
  if native:row['clear_intervals'].append(dict(set_to_none=True,before=before,after=session.native._completed))
  observe('zero_grad_none');backward(3);observe('backward_after_none')
  C.need([x['label']for x in row['stages']]==['initial','mean_forward','backward_seed','backward_accumulated','zero_grad_false','backward_after_zero','zero_grad_none','backward_after_none'],'all eight frozen observations')
  if native:
   C.need(len(want['stages'])==8,'all eight reference phases');C.guard(deadline);session.close()
   row['wire']=audit_wire(C,P,trace,row,spec);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline)
   finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
  else:row['status']='PASS_COMPLETE_REFERENCE_CASE';finish=True
 except BaseException as e:exc=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if native and not finish:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(exc)if exc else RuntimeError,exc,None)
    except BaseException as cleanup:row['cleanup_failure']=dict(type=type(cleanup).__name__,message=str(cleanup))
   row['remaining_children']=P.children()
   if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
  row['finish_ok']=finish
  if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  C.put(out/('case-%02d.RESULT.json'%spec['case']),C.enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),differences=sum(len(x['differences'])for x in row['comparisons']),failure=row.get('failure'))),flush=True)
 if native:C.need(not row.get('remaining_children'),'no native descendant leak')
 if isinstance(exc,TimeoutError):raise exc
