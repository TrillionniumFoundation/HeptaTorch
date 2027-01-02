"""Ordinary public graph observations; no numerical update is implemented here."""
import gc,json,time,traceback,warnings

def graph_snapshot(C,M,api,native,root,base,input_node,held):
    if root is None:
        return dict(root=None,nodes=[])
    nodes=[]; objects=[]; indexes={}
    def visit(node):
        if node is None:return None
        key=id(node)
        if key in indexes:return indexes[key]
        C.need(len(nodes)<16,'finite observed public graph')
        i=len(nodes);indexes[key]=i;objects.append(node);held.append(node)
        name=node.name();edges=node.next_functions;again=node.next_functions
        C.need(type(name)is str and type(edges)is tuple and type(again)is tuple,'ordinary public Node interface')
        C.need(all(type(e)is tuple and len(e)==2 and type(e[1])is int for e in edges),'complete actual next_functions tuples')
        same=len(edges)==len(again)and all(a[0]is b[0]and a[1]==b[1]for a,b in zip(edges,again))
        row=dict(index=i,type=type(node).__name__,name=name,arity=len(edges),repeated_next_functions_same_identity=same,is_input_grad_fn=node is input_node,edges=[])
        nodes.append(row)
        if type(node).__name__=='AccumulateGrad':
            variable=node.variable
            row.update(variable_is_base=variable is base,variable=M.snapshot(C,variable,api,native))
        for child,output_nr in edges:row['edges'].append(dict(node=visit(child),output_nr=output_nr))
        return i
    return dict(root=visit(root),nodes=nodes)

def run_case(C,M,P,api,native,spec,want,out,deadline,report):
    row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],native_process_started=False)
    report['cases'].append(row);session=None;finished=False;error=None;held=[];starting=P.children()if native else[]
    trace=out/('case-%03d'%spec['case']);backward_warnings=[]
    try:
        C.guard(deadline);raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'whole original numerical fixture')
        dtype=getattr(api,M.DTYPES[spec['dtype']])
        if native:
            row['observer_construction_entered']=True;row['native_process_started']=None;report['native_HIA_executed']=None
            session=api.TensorSession(report['image_path'],expected_sha256=report['image_sha256'],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
            row['native_process_started']=True;report['native_HIA_executed']=True
            identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==__import__('os').getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned actual native process')
            row['native_process']=identity
            with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
            base=session.from_bytes(raw,spec['base_shape'],dtype=dtype,requires_grad=spec['requires_grad'])
        else:
            base=(api.frombuffer(bytearray(raw),dtype=dtype).clone()if raw else api.empty(spec['base_shape'],dtype=dtype))
            base=base.reshape(spec['base_shape']).requires_grad_(spec['requires_grad'])
        x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])if spec['as_strided']else base
        layout_before=session.native._completed if native else None
        y=x.contiguous();repeated=y.contiguous()
        if native:row['layout_interval']=dict(before=layout_before,after=session.native._completed,input_handle=session._handle(x),output_handle=session._handle(y),output_is_input=y is x,repeated_is_output=repeated is y)
        root=y.grad_fn;input_node=x.grad_fn;initial_root=root;held.extend([root,input_node])
        def observe(label,query_root,tensor_wrappers_released):
            C.guard(deadline)
            before=session.native._completed if native else None
            value=dict(label=label,base_grad_fn_is_none=base.grad_fn is None,root_same_as_initial=query_root is initial_root,tensor_wrappers_released=tensor_wrappers_released,
                       base=M.snapshot(C,base,api,native),input=M.snapshot(C,x,api,native),output=M.snapshot(C,y,api,native),base_gradient=M.snapshot(C,base.grad,api,native),
                       repeated_is_output=None if tensor_wrappers_released else repeated is y,output_is_input=None if tensor_wrappers_released else y is x,
                       graph=graph_snapshot(C,M,api,native,query_root,base,input_node,held),backward_warnings=list(backward_warnings))
            row['stages'].append(value)
            if native:
                index=len(row['stages'])-1;C.need(index<len(want['stages']),'reference stage exists')
                row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
                start=session.native._completed;reply=session.native.command(53);end=session.native._completed
                C.need(reply.value==1 and reply.payload==b'','full public53 with live graph wrappers')
                row['public53'].append(dict(label=label,before=start,after=end,observation_start=before))
        observe('forward_graph',root,False)
        count=1
        for n in spec['shape']:count*=n
        seed_bytes=bytes.fromhex(M.ONE[spec['dtype']])*count
        if native:seed=session.from_bytes(seed_bytes,spec['shape'],dtype=dtype)
        else:seed=(api.frombuffer(bytearray(seed_bytes),dtype=dtype).clone()if seed_bytes else api.empty(spec['shape'],dtype=dtype)).reshape(spec['shape'])
        if native:row['backward_interval']=dict(before=session.native._completed,output_handle=session._handle(y),seed_handle=session._handle(seed))
        _,backward_warnings=M.caught(lambda:y.backward(seed))
        if native:row['backward_interval']['after']=session.native._completed
        observe('backward_graph',y.grad_fn,False)
        x=None;y=None;repeated=None;seed=None;gc.collect()
        observe('held_graph_after_tensor_delete',root,True)
        root=None;initial_root=None;input_node=None;held.clear();gc.collect()
        C.need(len(row['stages'])==3,'all three finite graph lifecycle observations')
        if native:
            before=session.native._completed;reply=session.native.command(53);after=session.native._completed
            C.need(reply.value==1 and reply.payload==b'','full public53 after ordinary graph wrapper collection')
            row['public53'].append(dict(label='graph_wrappers_collected',before=before,after=after))
            session.close();row['wire']=M.audit_graph_wire(C,P,trace,row);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline)
            row['status']='PASS_COMPLETE_NATIVE_GRAPH_CASE'if not any(x['differences']for x in row['comparisons'])else'FAIL_COMPLETE_GRAPH_DIFFERENCE'
        else:row['status']='PASS_COMPLETE_REFERENCE_GRAPH_CASE'
        finished=True
    except BaseException as exc:
        error=exc;row['failure']=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    finally:
        if native and not finished:
            if session is not None and not session.native.closed:
                try:session.native.__exit__(type(error)if error else RuntimeError,error,None)
                except BaseException as exc:row['cleanup_failure']=dict(type=type(exc).__name__,message=str(exc))
            row['remaining_children']=P.children()
            if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
        row['finish_ok']=finished
        if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
        C.put(out/('case-%03d.RESULT.json'%spec['case']),C.enc(row))
        print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),failure=row.get('failure'))),flush=True)
    if native:C.need(not row.get('remaining_children'),'no native descendant leak')
    if isinstance(error,TimeoutError):raise error
