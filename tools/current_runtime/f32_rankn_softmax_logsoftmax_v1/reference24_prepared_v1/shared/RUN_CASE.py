def run_case(C,P,h,torch,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],output_handles=[],normalization_call_intervals=[],native_process_started=False);report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%02d'%spec['case'])
 try:
  C.guard(deadline);C.need(spec['operations']==['softmax','log_softmax']and spec['dtype']==0 and 5<=len(spec['shape'])<=64 and spec['logical_count']<=262144 and spec['requires_grad']is False,'frozen finite no-grad F32 rankN normalization domain');raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined storage bytes')
  if native:
   session=h.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True;identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32 if spec['dtype']==0 else h.float64,requires_grad=False)
  else:
   dtype=torch.float32 if spec['dtype']==0 else torch.float64;base=(torch.frombuffer(bytearray(raw),dtype=dtype).clone()if raw else torch.empty(spec['base_shape'],dtype=dtype));base=base.reshape(spec['base_shape']).requires_grad_(False)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])if spec['as_strided']else base;retained.extend([base,x]);y=None
  if native:row['input_handle']=session._handle(x)
  def observe(label):
   C.guard(deadline);g=base.grad;retained.append(g)
   value=dict(label=label,base=C.snapshot(torch,base,native,base),input=C.snapshot(torch,x,native,base),output=C.snapshot(torch,y,native),base_gradient=C.snapshot(torch,g,native),input_is_base=x is base)
   C.need(value['base_gradient'] is None,'no gradient created by no-grad normalization')
   if row['stages']:C.need(value['base']==row['stages'][0]['base']and value['input']==row['stages'][0]['input'],'complete original base/input bytes and metadata unchanged')
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'no additional original reference phase');row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
    before=session.native._completed;reply=session.native.command(53);after=session.native._completed;C.need(reply.value==1 and reply.payload==b'','actual successful public53');row['public53'].append(dict(label=label,before=before,after=after))
  observe('initial')
  before=session.native._completed if native else None;y=x.softmax(dim=spec['axis']);retained.append(y)
  if native:
   row['output_handles'].append(session._handle(y));row['normalization_call_intervals'].append(dict(label='softmax_explicit',before=before,after=session.native._completed))
  observe('softmax_explicit')
  before=session.native._completed if native else None;y=x.log_softmax(dim=spec['axis']);retained.append(y)
  if native:
   row['output_handles'].append(session._handle(y));row['normalization_call_intervals'].append(dict(label='logsoftmax_explicit',before=before,after=session.native._completed))
  observe('logsoftmax_explicit');C.need(len(row['stages'])==3,'all three declared forward-only observations')
  if native:
   C.need(len(want['stages'])==3,'both new reference phases');C.guard(deadline);session.close();row['wire']=audit_wire(C,P,trace,row,spec);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline);finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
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
