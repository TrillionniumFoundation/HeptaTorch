"""One actual old factory request, with full Tensor, gradient and ownership checks."""
import ast,hashlib,json,re,stat,struct
from pathlib import Path
from f64_view.native import Memory,indexed_node,live_rows,require
from f64_grad_factory_control.cases import CASE,CASE_SHA256,SUCCESS_CENSUS,ORIGINAL_SLOT_CENSUS,PREVIOUS_PACKET_CENSUS,PACKET_CENSUS
from f64_grad_factory_control.owner import OwnerModel,admit as admit_owner
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def admit(inputs):
    lockraw=inputs.bind(HERE/'source-lock.json');lock=json.loads(lockraw)
    require({p.name for p in HERE.iterdir()if p.is_file()}==set(lock['files'])|{'source-lock.json'},'complete separately frozen constructor package')
    for name,want in lock['files'].items():
        p=HERE/name;b=inputs.bind(p,want['sha256'])
        require(len(b)==want['bytes'] and stat.S_IMODE(p.stat().st_mode)==want['mode'],'complete package bytes and physical modes')
    contract=json.loads(inputs.bind(HERE/'source-contract.json'))
    import importlib.util
    path=ROOT/'tools/current_runtime/successor_admission/runtime.py';inputs.bind(path)
    spec=importlib.util.spec_from_file_location('f64_grad_factory_actual_source',path)
    runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime)
    cfg,_original_inventory=runtime.configuration(inputs.bind)
    require(cfg['helper_inputs']['tests/f64_grad_factory_control/source-lock.json']==sha(lockraw),'outer complete source configuration binds this exact constructor package')
    source=runtime.actual_source(inputs.bind)
    delta_path=HERE/"current_source_domain.py"
    delta_spec=importlib.util.spec_from_file_location("f64_factory_complete_actual_source_domain",delta_path)
    delta=importlib.util.module_from_spec(delta_spec)
    exec(compile(inputs.bind(delta_path),str(delta_path),"exec",dont_inherit=True,optimize=0),delta.__dict__)
    current_source_proof=delta.admit(inputs,source)
    require(sha(source)==contract['source_sha256'],'whole actual retained800 source identity')
    text=source.decode();marks=list(re.finditer(r'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(',text))
    bodies={m[1]:text[m.start():marks[i+1].start()if i+1<len(marks)else len(text)] for i,m in enumerate(marks)}
    for name,want in contract['source_functions'].items():
        actual=bodies[name].encode()
        require(len(actual)==want['bytes']and sha(actual)==want['sha256']and bodies[name]==want['text'],'complete actual constructor/gradient/rollback body '+name)
    extension=bodies['unifiedhalf2876_previous_typed_descriptor']
    require(extension.count('"function":"putw"')==1
            and '  v14:u64 = const() {"value":32}' in extension
            and '  v9:u64 = call(allocate_s,allocate_rank,allocate_shape,v8,allocate_own,allocate_dtype) {"function":"f64ad_previous_typed_descriptor"}' in extension,
            'only admitted requires-grad word is changed after the complete existing F64 constructor')
    owner=admit_owner(inputs)
    original=inputs.bind(HERE/'basis-half-successor.py')
    node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)and n.name=='finish_controls')
    old=b''.join(original.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    current=inputs.bind(Path(__file__).resolve());node=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef)and n.name=='finish_controls')
    actual=b''.join(current.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    recipe=json.loads(inputs.bind(HERE/'half-finish-inverse.json'))
    require(sha(old)==recipe['original_sha256']and sha(actual)==recipe['derived_sha256'],'complete prior and new control finish functions')
    recovered=actual
    for e in reversed(recipe['replacements']):
        before,after=e['before'].encode(),e['after'].encode()
        require(recovered.count(after)==e['count'],'unique complete finish-function inverse')
        recovered=recovered.replace(after,before,e['count'])
    require(recovered==old,'all prior Half numerical and owner assertions recovered')
    require({k:PACKET_CENSUS[k]-SUCCESS_CENSUS[k]+ORIGINAL_SLOT_CENSUS[k]for k in PACKET_CENSUS}==PREVIOUS_PACKET_CENSUS,
            'exact declared additional physical trace contribution; no omitted frames')
    return dict(schema='heptatorch.original35.f64-grad-factory-source-admission.v1',
        source_sha256=sha(source),native_sha256=contract['native_sha256'],source_functions={k:{q:v[q]for q in('bytes','sha256')}for k,v in contract['source_functions'].items()},
        complete_current_original13_source_domain=current_source_proof,
        original_owner_model_inverse=owner,original_control_positions=19,retained_original_refusals=14,
        registered_conv_dtype_refusals=2,actual_Half_successor_slots=2,actual_F64_requires_grad_slot=1,
        original_nineteen_refusals_all_passed=False,original1124_cases_unchanged=True,original1175_sessions_unchanged=True,
        original_expected_status=5,explicit_new_Torch_supported_outcome=True,old_refusal_counted_as_pass=False,
        native_executed=False,Torch_executed=False)

def factory(n,row,request,half_controls):
    original=n.reference;reference=original['f64_grad_factory_reference'];observed=reference['report']['rows'][0]
    require(all(observed[k]==v for k,v in CASE.items()),'every frozen control input field')
    require(row['spec']['legacy_label']=='unsupported-F64-view-111'
            and row['spec']['base']['shape']==[2],'one exact original control source')
    expected=(b'HTORCH03'+struct.pack('<3Q',1,176,0)+struct.pack('<8Q',97,4,96,0,0,0,0,0)
              +struct.pack('<8Q',1,1,2,0,0,0,160,16)+bytes.fromhex(CASE['factory']['raw_hex']))
    n.check('complete unchanged original requires-grad request bytes',request,expected)
    start=half_controls.counters(n)
    status,records,before,after=n.issue(request)
    n.check('same old request has independently observed supported Torch outcome',status,0)
    n.check('one exact typed factory publication',[r['opcode']for r in records],[97])
    n.check('empty successful constructor response payload',records[0]['payload'],b'')
    token=records[0]['value'];handles={'root':token}
    n.reference=reference
    try:
        model=OwnerModel(n,token,observed['stages'][0]['tensors']['root'],Memory(before['bytes']).q(120))
        model.observe(n,handles,observed['stages'][0])
        memory,support0=half_controls.support_unchanged(n,before,model,'F64-requires-grad-base')
        grad=n.one(91,token)
        n.check('actual public gradient absence equals real Torch',grad['value']==0,observed['stages'][0]['gradient_is_none']['root'])
        n.check('absent public gradient response has no payload',grad['payload'],b'')
        retained=n.one(94,token)
        n.check('actual public retain flag equals real Torch',bool(retained['value']),observed['stages'][0]['tensors']['root']['retains_grad'])
        n.check('retain query has no payload',retained['payload'],b'')
        n.check('all absent private gradient bindings',[memory.node(token)[i]for i in(45,48,49)],[0,0,0])
        n.one(41,token);handles.pop('root')
        model.observe(n,handles,observed['stages'][1])
        memory,support1=half_controls.support_unchanged(n,before,model,'F64-requires-grad-release')
        descriptor=indexed_node(memory,model.root_index)
        n.check('released root has no live or retained-root edges',[descriptor[38],descriptor[75]],[0,0])
        n.check('released independent Storage and Version are absent',[model.storage in live_rows(memory,2),model.version in live_rows(memory,3)],[False,False])
        n.check('the extra successful public Tensor was explicitly released',handles,{})
        census=half_controls.difference(half_controls.counters(n),start)
        n.check('entire predeclared positive constructor trace census',census,SUCCESS_CENSUS)
        return dict(name=CASE['name'],case_sha256=CASE_SHA256,original_expected_status=5,actual_status=0,
            original_request_unchanged=True,actual_request_hex=request.hex(),actual_request_sha256=sha(request),
            reference_sha256=reference['report_sha256'],reference_locator_sha256=reference['locator_sha256'],
            public_handle=token,source_scope_census=census,all84_descriptor_words_and_all8_owner_tables_checked=True,
            public_gradient_and_retain_queries_checked=True,actual_Torch_requires_grad_leaf_and_absent_gradient_checked=True,
            Tensor_Storage_Version_release_checked=True,all_preexisting_Tensor_and_Storage_bytes_preserved=[support0,support1],
            original_refusal_counted_as_pass=False,host_expected_values_computed=False,
            numerical_AD_backward_qualification_claimed=False)
    finally:n.reference=original

def finish_controls(n,half_controls,results,start,constructor):
    n.check('all and only the two explicit old Half slots executed in original order',
        [row['name'] for row in results],[row['name'] for row in half_controls.CASES])
    n.check('both successful original request slots retain exact numerical/owner census',
        [row['actual_scope_census'] for row in results],[half_controls.SUCCESS_CENSUS,half_controls.SUCCESS_CENSUS])
    census=half_controls.difference(half_controls.counters(n),start)
    n.check('full original19 control session has its predeclared physical census',census,PACKET_CENSUS)
    return dict(schema='heptatorch.original35.f64-packet-constructor-successor.v1',
        original_control_positions=19,retained_original_refusals=14,registered_conv_bias_dtype_refusals=2,
        actual_successful_Half_views=2,original_nineteen_refusals_all_passed=False,
        explicit_changed_outcomes=5,case_sha256=half_controls.CASE_SHA256,records=results,census=census,
        constructor_case_sha256=CASE_SHA256,constructor_record=constructor,
        actual_successful_F64_requires_grad_factory=1,
        constructor_source_admission=n.reference['f64_grad_factory_source_admission'],
        reference_sha256=n.reference['f64_half_controls_reference']['report_sha256'],
        reference_locator_sha256=n.reference['f64_half_controls_reference']['locator_sha256'],
        actual_source_admission=n.reference['f64_half_controls_source_admission'],
        original_full_rollback_mapping_and_EOF_checks_preserved=True)

