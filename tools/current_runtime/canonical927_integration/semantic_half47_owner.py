"""Complete scoped owner contracts for the four exact old Half view requests.

All original snapshot validation still runs. Only half_role's obsolete no-view
restriction is replaced inside an exact old request's lifetime; the original
function is restored even when a comparison fails.
"""
import contextlib
import hashlib
import inspect
import types

sha=lambda raw:hashlib.sha256(raw).hexdigest()
HALF_ROLE_SHA256='63077a899944e9e78220b42d431e4d48cb8a96e356f0aac46334ec341be4d673'


def need(value,message):
    if not value:raise ValueError(message)


@contextlib.contextmanager
def role_scope(owner):
    original=owner.half_role
    raw=inspect.getsource(original).encode()
    need(sha(raw)==HALF_ROLE_SHA256,'exact original complete Half role predicate')
    changes=[
        ('not any(w(node,f) for f in HALF_ZERO_FIELDS)',
         'not any(w(node,f) for f in HALF_ZERO_FIELDS if f not in (408,600,640,648,656,664))'),
        ('    need(w(node,240)==1,"half-live-real-Tensor-row",node=index)',
         '    _semantic_half_exact_role_check(snapshot,index)\n    need(w(node,240)==1,"half-live-real-Tensor-row",node=index)'),
        ('"ViewInfo_absent":True,"Saved_absent":True',
         '"ViewInfo_absent":not bool(w(node,408)),"Saved_absent":True'),
    ]
    derived=raw
    for before,after in changes:
        a,b=before.encode(),after.encode();need(derived.count(a)==1,'one exact old Half role anchor')
        derived=derived.replace(a,b,1)
    inverse=derived
    for before,after in reversed(changes):
        a,b=before.encode(),after.encode();need(inverse.count(b)==1,'one exact Half role inverse')
        inverse=inverse.replace(b,a,1)
    need(inverse==raw,'every original no-AD, dtype, extent and dense-layout check preserved')
    def exact(snapshot,index):
        node=owner._live_node(snapshot,index,'explicit-half-view-or-root')
        w=owner.w
        need(w(node,408)==w(node,664) and w(node,664) in (0,1),'no-AD root/view flags agree exactly')
        if w(node,408):
            root=owner._live_node(snapshot,w(node,640),'explicit-half-view-true-root')
            need(w(root,408)==w(root,664)==0 and w(root,600)==1
                and w(node,600)==0 and w(node,648)==w(root,320)
                and w(node,216)==w(root,216) and w(node,224)==w(root,224)
                and w(node,576)==w(root,576) and w(node,656)==0,
                'view retains exact live original root, incarnation, Storage, Version and birth version')
        else:
            need(w(node,600) in (0,1) and not any(w(node,f) for f in (640,648,656)),
                 'ordinary Half root has only the exact single admitted child edge')
        if w(node,408) or w(node,600):
            need(w(node,0)==1 and w(node,8)==2 and list(node[12:16])==[2,0,0,0]
                and list(node[16:20])==[1,0,0,0] and w(node,232)==0
                and owner._live_row(snapshot,3,w(node,224),'explicit-view-Version')[2]==0,
                'this owner extension admits only the exact old dense2 offset0 version0 views')
    namespace=dict(original.__globals__);namespace['_semantic_half_exact_role_check']=exact
    exec(compile(derived,original.__code__.co_filename,'exec'),namespace)
    owner.half_role=namespace['half_role']
    try:
        yield dict(original_sha256=sha(raw),derived_sha256=sha(derived),whole_function_inverse_exact=True,
            substitutions=[dict(before=a,after=b,count=1) for a,b in changes],
            original_complete_snapshot_still_executed=True,original_no_AD_checks_removed=0)
    finally:
        owner.half_role=original


def descriptor(owner,snapshot,index,token,root_index,root_incarnation,storage,version,dtype,incarnation,*,view):
    """All84 words derived from unchanged constructors and root-retain code."""
    srow=owner._live_row(snapshot,2,storage,'explicit-Half-family-storage')
    wanted=[0]*84
    wanted[0:3]=[1,2,(1<<63)+srow[2]]
    wanted[8]=root_index;wanted[12]=2;wanted[16]=1
    wanted[24:31]=[token,1,0 if view else 1,storage,version,0,1]
    wanted[38]=1;wanted[40]=incarnation;wanted[72]=dtype
    if view:
        wanted[51]=1;wanted[80:84]=[root_index,root_incarnation,0,1]
    else:wanted[75]=1
    need(list(snapshot['nodes'][str(index)])==wanted,'all84 exact Half family descriptor words')
    expected=[token>>32,1,storage,version,0,4,index,0]
    need(list(owner._live_row(snapshot,1,token,'explicit-family-Tensor'))==expected,
         'complete eight-word Tensor row points at the exact shared physical extent')
    return wanted


def transition(owner,before,after,records,dtype,source,*,same_frame,before_raw,after_raw):
    """Check joint success without inventing any intermediate owner state."""
    need(sha(before_raw)==before['full_sha256'] and sha(after_raw)==after['full_sha256'],
         'complete physical before/after owners')
    prior={int(i) for i,n in before['nodes'].items() if owner.w(n,304)}
    final={int(i) for i,n in after['nodes'].items() if owner.w(n,304)}
    root_cap=records[0]['value'] if same_frame else source
    view_cap=records[-1]['value']
    root=owner.public_node(after,root_cap);view=owner.public_node(after,view_cap)
    first=before['header']['next'];added=[first,first+1] if same_frame else [first]
    expected_new={root,view} if same_frame else {view}
    need(view!=root and final==prior|expected_new and not(prior&expected_new)
        and set(added)==expected_new and view==added[-1]
        and after['header']['next']==first+len(added)
        and after['header']['incarnation']==before['header']['incarnation']+len(added),
        'exact one/two constructor allocations and no other live descriptor changes')
    root_node=after['nodes'][str(root)];view_node=after['nodes'][str(view)]
    storage,version=owner.w(root_node,216),owner.w(root_node,224)
    need(owner.w(root_node,576)==dtype and owner.w(view_node,576)==dtype,
         'old literal public Half dtype preserved')
    for index in prior:
        expected=list(before['nodes'][str(index)])
        if not same_frame and index==root:
            need(expected[26]==expected[75]==0,'old exact source begins without existing view children')
            expected[26]+=1;expected[75]+=1
        need(list(after['nodes'][str(index)])==expected,'all84 words of every old live descriptor and exact root retention')
    root_inc=owner.w(root_node,320)
    if same_frame:
        need(root==first and root_inc==before['header']['incarnation']+1,'exact factory descriptor/incarnation')
        descriptor(owner,after,root,root_cap,root,root_inc,storage,version,dtype,root_inc,view=False)
    view_expected=descriptor(owner,after,view,view_cap,root,root_inc,storage,version,dtype,
        before['header']['incarnation']+len(added),view=True)
    srow=owner._live_row(after,2,storage,'shared-Half-storage')
    vrow=owner._live_row(after,3,version,'shared-Half-version')
    need(srow[4]>=4 and list(srow)==[storage>>32,1,srow[2],4,srow[4],2,1,0]
        and list(vrow)==[version>>32,1,0,2,0,0,0,0],
        'complete shared Storage and Version rows, physical capacity and exact strong counts')
    existing_pages={p['page']:p for p in before['pages']}
    current_pages={p['page']:p for p in after['pages']}
    need(all(current_pages.get(k)==v for k,v in existing_pages.items()),'all old descriptor-page owners unchanged')
    new_pages=[p for k,p in current_pages.items() if k not in existing_pages]
    new_holds={(p['hold']&0xffffff)-1 for p in new_pages}
    new_page_storages={(owner._live_row(after,6,p['hold'],'new-page-Hold')[2]&0xffffff)-1 for p in new_pages}
    new_tensors={(cap&0xffffff)-1 for cap in ([root_cap,view_cap] if same_frame else [view_cap])}
    new_storage={(storage&0xffffff)-1} if same_frame else set()
    new_version={(version&0xffffff)-1} if same_frame else set()
    row_census={}
    for kind,rows in before['tables'].items():
        before_live={i for i,row in enumerate(rows) if row[1]}
        after_live={i for i,row in enumerate(after['tables'][kind]) if row[1]}
        added_rows=(new_tensors if kind=='1' else new_storage|new_page_storages if kind=='2'
            else new_version if kind=='3' else new_holds if kind=='6' else set())
        need(not(before_live&added_rows) and after_live==before_live|added_rows,
             'all live rows of all eight owner kinds and exact additions')
        for index in before_live:
            expected=list(rows[index])
            if not same_frame and kind=='2' and index==(storage&0xffffff)-1:expected[5]+=1
            if not same_frame and kind=='3' and index==(version&0xffffff)-1:expected[3]+=1
            need(list(after['tables'][kind][index])==expected,'every existing owner row and exact shared-reference increments')
        row_census[kind]=dict(before=len(before_live),added=len(added_rows),after=len(after_live))
    page_storages={owner._live_row(before,6,p['hold'],'old-page-Hold')[2]:p['page'] for p in before['pages']}
    before_start=owner.BASE+144+552*before['header']['slots']
    after_start=owner.BASE+144+552*after['header']['slots']
    allowed_descriptors=set(added)|({root} if not same_frame else set())
    storage_count=0
    for index,row in enumerate(before['tables']['2'],1):
        if not row[1]:continue
        token=owner.token(2,index,row);start,extent=row[2:4]
        old=bytearray(before_raw[before_start+start:before_start+start+extent])
        new=bytearray(after_raw[after_start+start:after_start+start+extent])
        need(len(old)==len(new)==extent,'complete prior Storage extents')
        if token in page_storages:
            page=page_storages[token]
            for changed in allowed_descriptors:
                if changed>>8==page:
                    at=(changed&255)*owner.DESCRIPTOR
                    old[at:at+owner.DESCRIPTOR]=new[at:at+owner.DESCRIPTOR]=bytes(owner.DESCRIPTOR)
        need(old==new,'every old physical Storage byte unchanged outside fully checked descriptor words')
        storage_count+=1
    need(before['generator_states']==after['generator_states'],'complete original Generator state')
    return dict(root=root,view=view,root_cap=root_cap,view_cap=view_cap,storage=storage,version=version,
        root_descriptor=list(root_node),view_descriptor=view_expected,old_live_descriptors=len(prior),
        owner_row_census=row_census,old_Storage_extents_checked=storage_count,
        new_internal_descriptor_pages=len(new_pages),original_complete_snapshot_predicates=True,
        intermediate_owner_states_inferred=False,host_expected_values_computed=False)


def exchange_view(driver,label,body,commands,dtype,source,*,same_frame):
    owner=driver.owner;original=owner.verify_frame_boundary
    baseline=owner._f64_original_verify_frame_boundary;observed=[]
    def boundary(before,after,actual_commands,status,records,actual_body,**kwargs):
        need(actual_body==body and actual_commands==commands and status==0
            and [r['opcode'] for r in records]==([97,111] if same_frame else [111])
            and all(r['payload']==b'' for r in records),'one exact old complete view packet and response')
        result=baseline(before,after,actual_commands,status,records,actual_body,**kwargs)
        detail=transition(owner,before,after,records,dtype,source,same_frame=same_frame,
            before_raw=kwargs['before_raw'],after_raw=kwargs['after_raw'])
        observed.append(detail)
        return dict(result,f64_command_details=None,half_command_details=None,
            frame_admission='explicit-old-Half-view-successor',explicit_view_successor=detail,
            numeric_expected_values_computed_here=False,full_transition_recomputed=False)
    owner.verify_frame_boundary=boundary
    try:
        status,records=driver.n.exchange(body,label)
        need(len(observed)==1,'exact one complete joint native view transition checked')
        return status,records,observed[0]
    finally:owner.verify_frame_boundary=original
