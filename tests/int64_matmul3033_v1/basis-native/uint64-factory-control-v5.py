def uint64_factory_case(binary,out,wire,memory,lifetime,spec):
    """Read the real unsupported factory boundary; no matmul coverage is claimed."""
    need(spec['name']=='refuse_UInt64' and spec['error']==7 and all(spec[r]['dtype']==3 and spec[r]['requires']==0 and len(spec[r]['shape'])<=4 and 'strides' not in spec[r] for r in ('a','b')),'exact original UInt64 fixture')
    n=Observer(binary,out,wire,memory,lifetime)
    row=dict(name=spec['name'],spec=spec,status='FAIL',error=None,observed_matmul_status=None,
             native_scope='UInt64 factory refusal only',matmul_executed=False,
             UInt64_tensor_creation_supported=False,factory_observations=[])
    sentinel=None;released=False
    try:
        sentinel_spec=dict(dtype=2,requires=0,shape=[1],values=[0])
        sentinel,handles=n.create(sentinel_spec);need(handles==[sentinel],'one ordinary private fixture Tensor')
        setup=n.tensor(sentinel);literal(sentinel_spec,setup);row['setup_tensor']=setup
        initial=lifetime.capture(memory,n.after['bytes']);row['lifetime_before_factory']=initial
        for role in ('a','b'):
            source=spec[role];shape=source['shape'];literal_bytes=raw_values(source)
            config=struct.pack('<8Q',len(shape),source['requires'],*shape,*([0]*(4-len(shape))),160,len(literal_bytes))
            packet=b'HTORCH03'+struct.pack('<3Q',1,160+len(literal_bytes),0)+struct.pack('<8Q',97,3,96,0,0,0,0,0)+config+literal_bytes
            status,records=n.issue(packet,'UInt64-factory-'+role)
            need(status==7 and len(records)==1 and records[0]['opcode']==97 and records[0]['value']==0 and not records[0]['payload'],'unchanged genuine UInt64 factory refusal')
            row['factory_observations'].append(dict(role=role,opcode=97,native_status=status,complete_request=pin(packet),literal_storage=pin(literal_bytes),entire_before_after_Owner_equal=True))
        need(n.tensor(sentinel)==setup,'complete setup Tensor unchanged by both factory refusals')
        n.release(sentinel);released=True
        need(n.one((53,))['value']==1,'original Owner audit after both unsupported factories and setup release')
        row['final_complete_lifetime']=lifetime.finish(memory,n.after['bytes'],initial)
        row['status']='PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER'
    except BaseException:row['error']=traceback.format_exc()
    finally:
        if sentinel is not None and not released:
            try:n.release(sentinel);released=True
            except BaseException:row['cleanup_error']=traceback.format_exc();row['status']='FAIL'
        try:n.finish()
        except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
        row['frames']=len(n.frames);row['complete_Owner_endpoints']=2*len(n.frames)
        row['actual_pid']=n.s.pid;row['native_exit_code']=n.s.exit_code
        if row['native_exit_code']!=0:row['status']='FAIL'
        save(out/'report.json',row)
    return row

