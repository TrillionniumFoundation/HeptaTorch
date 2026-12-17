"""Strict new low-rank Half view/base roles over the complete original84-word owner."""
import struct

def half_role(owner,snapshot,index,ordinary):
    node=owner._live_node(snapshot,index,'lowrank-half-live-node')
    w,need=owner.w,owner.need
    if not any(w(node,f) for f in (408,600,640,648,656,664)):
        return ordinary(snapshot,index)
    need(w(node,576) in (5,6) and w(node,0)==1 and w(node,8)==2
         and node[12:16]==[2,0,0,0] and node[16:20]==[1,0,0,0],
         'exact-half-rank1-shape2-and-all-four-stride-words',node=index)
    zero=tuple(f for f in owner.HALF_ZERO_FIELDS if f not in (408,600,640,648,656,664))
    need(not any(w(node,f) for f in zero+(280,296)) and w(node,240)==1,
         'exact-half-noAD-noSaved-real-Tensor-offset-zero',node=index)
    storage=owner._live_row(snapshot,2,w(node,216),'lowrank-half-Storage')
    version=owner._live_row(snapshot,3,w(node,224),'lowrank-half-Version')
    need(storage[3]==4 and w(node,232)==0,'exact-four-byte-complete-half-Storage',node=index)
    if w(node,664):
        need(w(node,664)==1 and w(node,408)==1 and w(node,600)==w(node,208)==0,
             'one-public-or-retained-lowrank-view-with-no-incoming-owner',node=index)
        base=owner._live_node(snapshot,w(node,640),'lowrank-view-actual-base')
        need(w(base,320)==w(node,648) and w(base,240)==1 and w(base,304)==1
             and w(base,576)==w(node,576) and w(base,408)==w(base,664)==0
             and w(base,216)==w(node,216) and w(base,224)==w(node,224)
             and w(base,600)==w(base,208)==1,
             'exact-same-dtype-Storage-Version-and-single-strong-base-root',node=index)
        need(w(node,656)<=version[2],'actual-ViewInfo-attribute-Version-not-in-future',node=index)
        role='single-view111'
        base_index=w(node,640)
    else:
        need(w(node,408)==w(node,640)==w(node,648)==w(node,656)==0
             and w(node,600)==w(node,208)==1,
             'exact-lowrank-base-with-single-view-root',node=index)
        views=[int(name) for name,value in snapshot['nodes'].items()
               if w(value,304) and w(value,664)==1 and w(value,640)==index
               and w(value,648)==w(node,320)]
        need(len(views)==1,'one-and-only-one-real-owning-view',node=index)
        role='single-view111-base'
        base_index=None
    return dict(node=index,dtype=w(node,576),width=2,storage=w(node,216),version=w(node,224),
        actual_version_value=version[2],storage_bytes=4,requires_grad=False,autograd_operation=0,
        Saved_absent=True,ViewInfo_absent=not bool(w(node,664)),role=role,
        actual_base_node=base_index,all_original_generic84_word_and_owner_chain_predicates_retained=True,
        new_scope='dtype5or6/rank1/shape2/strides1,0,0,0/offset0/single-view111')

def is_same_frame_half_view(commands):
    return (len(commands)==2 and len(commands[0])==len(commands[1])==8
            and commands[0][0]==97 and commands[0][1] in (5,6)
            and commands[1][0]==111 and commands[1][1]==0xFE000001)

def original_FE_packet(dtype):
    raw=struct.pack('<2H',1,2)
    config=struct.pack('<8Q',1,0,2,0,0,0,224,len(raw))
    first=struct.pack('<8Q',97,dtype,160,0,0,0,0,0)
    padding=bytes((-len(raw))%8)
    cfg_at=224+len(raw)+len(padding)
    view=struct.pack('<10Q',1,2,0,0,0,1,0,0,0,0)
    second=struct.pack('<8Q',111,0xFE000001,cfg_at,80,0,0,0,0)
    return b'HTORCH03'+struct.pack('<3Q',2,cfg_at+len(view),0)+first+second+config+raw+padding+view

def same_frame_half_view(owner,before,after,commands,frame_status,records,body,*,before_raw=None,after_raw=None):
    w,need=owner.w,owner.need
    need(frame_status==0 and is_same_frame_half_view(commands)
         and body==original_FE_packet(commands[0][1]) and len(records)==2,
         'whole exact original factory97-FE1-view111 transaction with original literal words1,2')
    # The complete original generic boundary/owner checks still execute.
    # Only the old single-command f64/half metadata scope is replaced by this
    # exact two-command successor; no intermediate owner is invented.
    original=owner._f64_original_verify_frame_boundary(before,after,commands,frame_status,records,body,
                 before_raw=before_raw,after_raw=after_raw)
    first=owner.half_command_metadata(before,after,commands[0],records[0])
    source=owner.public_node(after,records[0]['value'])
    result=owner.public_node(after,records[1]['value'])
    sn,rn=after['nodes'][str(source)],after['nodes'][str(result)]
    need(records[1]['opcode']==111 and source!=result and w(sn,320)!=w(rn,320)
         and w(sn,320)>before['header']['incarnation'] and w(rn,320)>w(sn,320),
         'two distinct actual newly allocated Tensor incarnations')
    for index in (source,result):
        need(str(index) not in before['nodes'] or not w(before['nodes'][str(index)],304),
             'both output nodes are actually newly live',node=index)
    role=owner.half_role(after,result)
    need(role['role']=='single-view111' and w(rn,640)==source and w(rn,648)==w(sn,320)
         and w(sn,216)==w(rn,216) and w(sn,224)==w(rn,224),
         'actual same-frame view owns precisely its actual factory base')
    need(isinstance(after_raw,bytes) and len(after_raw)==after['length'],
         'all actual resulting Owner bytes required')
    storage=owner._live_row(after,2,w(sn,216),'same-frame-complete-factory-Storage')
    start=owner.BASE+144+552*after['header']['slots']
    payload=after_raw[start+storage[2]:start+storage[2]+storage[3]]
    need(storage[3]==4 and payload==struct.pack('<2H',1,2)
         and owner._live_row(after,3,w(sn,224),'same-frame-factory-Version')[2]==0,
         'all four actual same-frame source bytes and initial Version0')
    return dict(**original,exact_half_same_frame_factory_metadata=first,
        exact_half_same_frame_view=dict(source=source,result=result,role=role,actual_payload_hex=payload.hex()),
        original_complete_generic_boundary_checks_executed=True,
        intermediate_Owner_observed=False,full_transition_recomputed=False,
        numerical_Torch_reference_compared_here=False)

def final_release(owner,snapshot):
    checked=owner.verify_snapshot(snapshot)
    owner.need(checked['live_nodes']==0 and checked['public_nodes']==[],
               'all real Tensor and history nodes released')
    tables=snapshot['tables']
    for kind in (1,3,4,5,7,8):
        owner.need(not any(row[1] for row in tables.get(str(kind),[])),
                   'no live ephemeral record after last alias/view release',kind=kind)
    page_holds={page['hold'] for page in snapshot['pages']}
    live_holds={owner.token(6,i,row):row for i,row in enumerate(tables.get('6',[]),1) if row[1]}
    owner.need(set(live_holds)==page_holds,'only original descriptor-page allocator Holds retained')
    storage_ids={row[2] for row in live_holds.values()}
    live_storages={owner.token(2,i,row) for i,row in enumerate(tables.get('2',[]),1) if row[1]}
    owner.need(live_storages==storage_ids,'only descriptor-page bookkeeping Storage remains')
    return dict(all_actual_Tensors_Versions_Weak_Saved_Generator_Optimizer_released=True,
        only_original_descriptor_page_allocator_records_retained=True,
        owner_allocator_backing_released_claimed=False,full_process_heap_released_claimed=False,
        complete_original_pool_partition_checked=True,original_owner_check=checked)
