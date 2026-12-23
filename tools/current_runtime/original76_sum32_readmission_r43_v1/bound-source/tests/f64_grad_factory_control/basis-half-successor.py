"""Two exact old control requests with full Half ownership and preserved support."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

from f64_view.native import Memory, indexed_node, live_rows, view_packet, require
from f64_half_controls.cases import CASES, CASE_SHA256, PACKET_CENSUS, SUCCESS_CENSUS
from f64_half_controls.owner import OwnerModel, admit as admit_owner

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def module(path,name,inputs):
    inputs.bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    require(Path(value.__file__).resolve()==path.resolve(),'actual bound two-control helper')
    return value


def admit(inputs):
    inputs.bind(Path(__file__).resolve())
    owner=admit_owner(inputs)
    admission=module(ROOT/'tools/current_runtime/canonical933_admission/runtime.py',
        'f64_half_controls_actual_source_admission',inputs)
    policy_path=ROOT/'tools/current_runtime/successor_admission/source_policy.py'
    policy=module(policy_path,'f64_half_controls_registered_conv_admission',inputs)
    inputs.bind(ROOT/'tools/current_runtime/canonical927_integration/native-policy.json')
    source=admission.actual_source(inputs.bind)
    parameters=policy.verify_policy(source,ROOT,inputs.bind)
    return dict(schema='heptatorch.canonical933.f64-half-control-admission.v1',
        owner_model=owner,registered_parameter_policy=parameters,
        source_sha256=sha(source),native_execution_performed=False,
        old_control_slots=19,old_unchanged_refusals=15,registered_conv_dtype_refusals=2,
        new_explicit_Half_view_successes=2,original19_refusals_all_passed=False)


def counters(n):
    session=n.s
    if session.replay:
        return dict(frames=session.at,owner_reads=session.owner_at,mapping_reads=session.maps_at)
    return dict(frames=session.s.frames,owner_reads=len(session.owners),mapping_reads=len(session.maps_reads))


def difference(after,before):
    require(set(after)==set(before)=={'frames','owner_reads','mapping_reads'},'complete native transport census')
    return {key:after[key]-before[key] for key in before}


def support_unchanged(n,original,model,label):
    """Check every old Tensor descriptor and Storage payload, including Generator."""
    old=Memory(original['bytes']);actual=n.s.owner();current=Memory(actual['bytes'])
    tensors=live_rows(old,1)
    for token,row in tensors.items():
        n.check(label+'/all84-existing-Tensor-'+str(token),
            indexed_node(current,row[6]),indexed_node(old,row[6]))
    pages={}
    for page_index in range((old.q(8)+255)//256):
        hold=old.q(6144+page_index*8)
        pages[old.row(6,hold)[2]]=page_index
    family={item['index'] for item in model.known.values()}
    storages=live_rows(old,2)
    for token,row in storages.items():
        target=current.row(2,token)
        n.check(label+'/existing-Storage-geometry-'+str(token),target[2:5],row[2:5])
        before=bytearray(original['bytes'][old.start+row[2]:old.start+row[2]+row[3]])
        after=bytearray(actual['bytes'][current.start+target[2]:current.start+target[2]+target[3]])
        require(len(before)==len(after)==row[3],'complete existing owned Storage extents')
        if token in pages:
            page=pages[token]
            for index in family:
                if index>>8==page:
                    offset=(index&255)*672
                    require(offset+672<=len(before),'new fully checked family descriptor inside original page')
                    before[offset:offset+672]=after[offset:offset+672]=bytes(672)
        n.check(label+'/all-existing-Storage-bytes-'+str(token),bytes(after),bytes(before))
    return current,dict(existing_Tensors=len(tensors),existing_Storage_extents=len(storages),
        complete_existing_descriptor_words_checked=True,complete_Generator_Storage_bytes_preserved=True,
        only_exact_new_family_descriptor_slots_excluded_from_old_page_comparison=True)


def begin_half_view(n,dtype,root,before,start):
    original=n.reference;reference=original['f64_half_controls_reference']
    row=next(value for value in reference['report']['rows'] if value['native_dtype']==dtype)
    spec=next(value for value in CASES if value['native_dtype']==dtype)
    require(all(row[key]==value for key,value in spec.items()),'all exact original Half factory/view input fields')
    n.reference=reference
    try:
        stages=row['stages'];previous=Memory(before['bytes']).q(120)
        handles={'root':root};model=OwnerModel(n,root,stages[0]['tensors']['root'],previous)
        model.observe(n,handles,stages[0]);_,support0=support_unchanged(n,before,model,'Half-base')
        counter=Memory(n.s.owner()['bytes']).q(120)
        request=view_packet(n.wire,root,dict(shape=[1],strides=[1],offset=0))
        exact=(b'HTORCH03'+struct.pack('<3Q',1,176,0)+struct.pack('<8Q',111,root,96,80,0,0,0,0)
            +struct.pack('<10Q',1,1,0,0,0,1,0,0,0,0))
        n.check('all unchanged original Half view envelope/config/capability bytes',request,exact)
        status,records,_,_=n.issue(request)
        n.check('original Half view request matches independently observed Torch success',status,0)
        n.check('one view capability for the exact unchanged request',[r['opcode'] for r in records],[111])
        n.check('exact successful view response payload',records[0]['payload'],b'')
        handles['view']=records[0]['value']
        model.register(n,'view',handles['view'],stages[1]['tensors']['view'],counter)
        model.observe(n,handles,stages[1]);_,support1=support_unchanged(n,before,model,'Half-view')
        n.one(12,handles['view'],row['mutation']['index'],row['mutation']['raw_word'])
        model.observe(n,handles,stages[2]);_,support2=support_unchanged(n,before,model,'Half-view-write')
        return dict(dtype=dtype,row=row,reference=reference,original_reference=original,model=model,
            handles=handles,before=before,start=start,request=request,support=[support0,support1,support2])
    finally:n.reference=original


def finish_half_view(n,state):
    require(n.reference is state['original_reference'],'original F64 reference restored around original root-release request')
    n.reference=state['reference']
    try:
        row,model,handles=state['row'],state['model'],state['handles']
        root=handles.pop('root')
        model.observe(n,handles,row['stages'][3])
        _,support3=support_unchanged(n,state['before'],model,'Half-public-root-released')
        view=handles.pop('view');n.one(41,view)
        model.observe(n,handles,row['stages'][4])
        memory,support4=support_unchanged(n,state['before'],model,'Half-view-finally-released')
        descriptor=indexed_node(memory,model.root_index)
        n.check('released Half root and every retained-root edge are zero',[descriptor[38],descriptor[75]],[0,0])
        n.check('released Half family Storage and Version are retired',
            [model.storage in live_rows(memory,2),model.version in live_rows(memory,3)],[False,False])
        n.check('both successful Half capabilities are explicitly released',handles,{})
        census=difference(counters(n),state['start'])
        n.check('complete predeclared successful original Half slot census',census,SUCCESS_CENSUS)
        return dict(name=row['name'],native_dtype=state['dtype'],reference_sha256=state['reference']['report_sha256'],
            case_sha256=CASE_SHA256,original_expected_status=7,actual_status=0,original_request_unchanged=True,
            original_factory_input=row['factory'],original_request_fields=row['original_request'],
            actual_request_hex=state['request'].hex(),actual_request_sha256=sha(state['request']),
            root_capability=root,view_capability=view,actual_scope_census=census,
            all84_family_descriptor_and_all8_owner_table_inventories_checked=True,
            five_full_support_checks=state['support']+[support3,support4],
            mutation_alias_and_shared_version_checked=True,true_root_lifetime_checked=True,
            original_root_release_request_preserved=True,successful_view_explicitly_released=True,
            descriptor_only_finish_called=False,original_refusal_counted_as_pass=False,
            host_expected_values_computed=False)
    finally:n.reference=state['original_reference']


def finish_controls(n,results,start):
    n.check('all and only the two explicit old Half slots executed in original order',
        [row['name'] for row in results],[row['name'] for row in CASES])
    n.check('both successful original request slots retain exact numerical/owner census',
        [row['actual_scope_census'] for row in results],[SUCCESS_CENSUS,SUCCESS_CENSUS])
    census=difference(counters(n),start)
    n.check('full original19 control session has its predeclared physical census',census,PACKET_CENSUS)
    return dict(schema='heptatorch.canonical933.f64-packet-control-successors.v1',
        original_control_positions=19,retained_original_refusals=15,registered_conv_bias_dtype_refusals=2,
        actual_successful_Half_views=2,original_nineteen_refusals_all_passed=False,
        explicit_changed_outcomes=4,case_sha256=CASE_SHA256,records=results,census=census,
        reference_sha256=n.reference['f64_half_controls_reference']['report_sha256'],
        reference_locator_sha256=n.reference['f64_half_controls_reference']['locator_sha256'],
        actual_source_admission=n.reference['f64_half_controls_source_admission'],
        original_full_rollback_mapping_and_EOF_checks_preserved=True)
