import ast,hashlib,importlib.util,json,os,struct,sys,types,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-archive8-source-controls-c10d-v2')
payload=json.load(sys.stdin);ROOT.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def load(p,name):
    m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
    exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m
positive=[];negative=[]
def refused(name,fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,TypeError):negative.append(name)
    else:raise AssertionError('accepted mutation '+name)
try:
    for name,row in payload['files'].items():
        raw=row['text'].encode();assert sha(raw)==row['sha256'] and len(raw)==row['bytes']
        save(ROOT/name,raw)
        if name.endswith('.py'):ast.parse(raw)
    here=ROOT/'tools/current_runtime/successor_image16_v1'
    identity=load(here/'full35_archived_process_identity.py','archive8_identity_controls')
    adapter=load(here/'full35_archived_process_sources.py','archive8_source_controls')
    rewrite=load(ROOT/'rewrite.py','archive8_rewrite')
    preparer=load(here/'prepare_archived_process_sources.py','archive8_prepare')
    data,fixed=identity.basis()
    for kind,variant in identity.OBSERVERS.items():
        module=types.ModuleType('original_'+kind);module.__file__=str(ROOT/(kind+'.py'));sys.modules[module.__name__]=module
        raw=data['observers'][variant]['derived_text'];save(Path(module.__file__),raw.encode())
        exec(compile(raw,module.__file__,'exec'),module.__dict__)
        before=identity.pin_observer(module,variant);old_wire=module.wire
        identity.bind_observer(module,kind=kind,capture_root=ROOT/'future')
        assert identity.same(before,identity.pin_observer(module,variant,module._full35_archived_identity['replacements']))
        assert module.wire is old_wire and not (ROOT/'future').exists()
        identity.bind_observer(module,kind=kind,capture_root=ROOT/'future')
        refused('different-group-rebind-'+kind,lambda:identity.bind_observer(module,kind='sum32' if kind!='sum32' else 'bool27',capture_root=ROOT/'future'))
        base=getattr(module,data['observers'][variant]['class_name'])
        old=base.__dict__['__init__'];base.__init__=lambda self,*a,**k:None
        refused('changed-constructor-'+kind,lambda:identity.pin_observer(module,variant,module._full35_archived_identity['replacements']))
        base.__init__=old
        positive.append(dict(kind=kind,scope='complete loaded original methods and two surrounding hooks; no process'))
    profile=dict(source_sha256=adapter.SOURCE,native_sha256=adapter.IMAGE,functions=2831,units=54)
    fullproofs={}
    for relative in adapter.TARGETS:
        raw=(ROOT/'original'/relative).read_bytes()
        out,proof=adapter.derive(raw,relative,rewrite,profile=profile,
          identity_path=here/'full35_archived_process_identity.py',capture_root=ROOT/'future',
          policy_path=here/'archived-process-policy.json',original_raw=raw,prior_stages=[])
        assert adapter.inverse(out,proof)==raw and proof['whole_file_inverse_exact']
        ast.parse(out);save(ROOT/'derived'/relative,out);fullproofs[relative]=proof
        refused('changed-original-'+relative,lambda r=relative,b=raw:adapter.derive(b+b'\n',r,rewrite,profile=profile,
          identity_path=here/'full35_archived_process_identity.py',capture_root=ROOT/'future',
          policy_path=here/'archived-process-policy.json',original_raw=b,prior_stages=[]))
        positive.append(dict(subject=relative,scope='whole fixed original source inverse',sha256=sha(out)))
    # A fully disclosed synthetic transport, used only for pure-reader controls.
    reader=identity.resource();protocol=ROOT/'wire/protocol.py'
    wire=load(protocol,'archive8_original_wire')
    wirepin=reader.pin_wire(wire,None)
    kind='original76';module=types.ModuleType('synthetic_original');module.__file__='<original>'
    sys.modules[module.__name__]=module
    exec(compile(data['observers']['legacy']['derived_text'],module.__file__,'exec'),module.__dict__)
    observation=identity.pin_observer(module,'legacy')
    rawdir=ROOT/'synthetic-transport/raw';rawdir.mkdir(parents=True)
    body=b'HTORCH03'+struct.pack('<3Q',0,32,0)
    framed=b'HTOWNR01'+struct.pack('<Q',len(body))+body
    response=b'HTORSP03'+struct.pack('<3Q',3,0,0)
    responses=b'HTOWNS01'+struct.pack('<Q',len(response))+response
    save(rawdir/'requests.frames.bin',framed+framed)
    save(rawdir/'responses.frames.bin',responses+responses)
    pid=os.getpid();birthraw=Path('/proc/self/stat').read_bytes();parent=os.getppid()
    birth=reader.birth(birthraw,pid,parent)
    receipt=dict(pid=pid,frames=2,executable_sha256=identity.IMAGE,exit_code=0,responses_before_stdin_eof=True,
      rows=[dict(frame=i+1,pid=pid,response_bytes=32,stdin_open=True) for i in range(2)])
    save(rawdir/'transport.json',identity.encoded(receipt))
    image=Path('/data/heptatorch-view2831-c10d/cold-desktop-v1/native/heptatorch')
    if not image.is_file():image=Path('/data/heptatorch-view2831-c10d/cold-desktop-v1/heptatorch')
    _,image_row=identity.whole(image,None,identity.IMAGE)
    group,policy=identity.capture_policy(ROOT/'synthetic-capture',kind)
    target=group/identity.sha(str(rawdir).encode());target.mkdir();(target/'finishes').mkdir()
    identity.write(target/'birth.proc-stat.bin',birthraw)
    launch=dict(schema=identity.SCHEMA,kind=kind,capture_key=target.name,transport_directory=str(rawdir),
      pid=pid,parent_pid=parent,birth=birth,image=image_row,source_observer=observation,
      original_wire=wirepin,policy=policy,original_constructor_completed=True,frames_at_birth=0,
      original_constructor_and_wire_bodies_unchanged=True,hardware_trace_used=False)
    identity.dump(target/'launch.json',launch)
    session=types.SimpleNamespace(pid=pid,frames=2,exit_code=0,rows=receipt['rows'],directory=rawdir,
      executable=image,input=None,output=None,stderr=None,
      requests=types.SimpleNamespace(closed=True),responses=types.SimpleNamespace(closed=True))
    term=identity._terminal(types.SimpleNamespace(s=session),kind,reader,None)
    final=dict(schema=identity.SCHEMA,status='PASS_ORIGINAL_ARCHIVED_FINISH',index=0,original_return_is_None=True,
      original_finish_body_unchanged=True,original_wire_after=wirepin,observer_after=observation,terminal=term)
    identity.dump(target/'finishes/000000.json',final)
    classifier=load(here/'full35_entry_classifier.py','archive8_real_classifier')
    proof=identity.readback_capture(target,kind=kind,original_transport=rawdir,bind=None,
      classify_session_body=classifier.classify_session_body)
    assert proof['expected_native_process']['minimum_entry_calls']==2
    assert proof['expected_native_process']['wire_sha256_counts']=={sha(body):2}
    positive.append(dict(scope='synthetic full birth/source/raw/repeated-wire pure readback; no HIA executed'))
    before=(target/'finishes/000000.json').read_bytes()
    def changed_term(name,mutate):
        value=json.loads(before);mutate(value)
        (target/'finishes/000000.json').write_bytes(identity.encoded(value))
        refused(name,lambda:identity.readback_capture(target,kind=kind,original_transport=rawdir,bind=None,
          classify_session_body=classifier.classify_session_body))
        (target/'finishes/000000.json').write_bytes(before)
    changed_term('bool-finish-index',lambda v:v.update(index=False))
    changed_term('false-original-finish',lambda v:v.update(original_finish_body_unchanged=False))
    changed_term('dropped-request-occurrence',lambda v:v['terminal']['complete_request_frames'].pop())
    changed_term('missing-original-EOF',lambda v:v['terminal'].update(stdout_EOF=False))
    changed_term('mutated-observer-code-hash',lambda v:v['observer_after']['complete_loaded_method_codes'].update(wire='0'*64))
    changed_term('modified-original-wire-code',lambda v:v['original_wire_after']['original_loaded_method_codes']['Session'].update(__init__='0'*64))
    # Source and all immutable original inputs must still match, ignoring disclosed synthetic mutations.
    for name,row in payload['files'].items():assert sha((ROOT/name).read_bytes())==row['sha256']
    report=dict(status='PASS_ARCHIVE8_SOURCE_AND_SYNTHETIC_READER_CONTROLS',positives=positive,refusals=negative,
       positive_count=len(positive),refusal_count=len(negative),whole_source_proofs=fullproofs,
       all_producer_inputs_unchanged=True,native_executed=False,Torch_executed=False,
       real_original_numerical_qualification=False,synthetic_transport_not_actual_original35=True)
    save(ROOT/'report.json',identity.encoded(report))
    print(json.dumps(dict(status=report['status'],positive_count=len(positive),refusal_count=len(negative),
       report_sha256=sha((ROOT/'report.json').read_bytes())),sort_keys=True))
except BaseException:
    save(ROOT/'failure.json',(json.dumps(dict(status='FAIL',traceback=traceback.format_exc(),positives=positive,
      refusals=negative,native_executed=False,Torch_executed=False),indent=2)+'\n').encode())
    raise
