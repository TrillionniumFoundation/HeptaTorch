#!/usr/bin/env python3
"""Controls for complete-Owner collection and actual original request-root binding."""
import copy,hashlib,struct,types
OWNER_SHA='e6459b9545b416a95a42b894094754d617c9b6abf5c20c4e4693fc2351674fb1'
BASE=139264
def sha(b):return hashlib.sha256(b).hexdigest()
def run(marker,original_owner_source):
    assert sha(original_owner_source)==OWNER_SHA
    bound=original_owner_source
    for before,after in ((b'HTVAD003',b'HTSINT02'),(b'HTOVAD03',b'HTOSIN02')):
        assert bound.count(before)==1
        bound=bound.replace(before,after,1)
    restored=bound.replace(b'HTOSIN02',b'HTOVAD03',1).replace(b'HTSINT02',b'HTVAD003',1)
    assert restored==original_owner_source
    module=types.ModuleType('complete_original_owner_for_source_controls')
    exec(compile(bound,'original-owner-state.py','exec',dont_inherit=True,optimize=0),module.__dict__)
    def handle(n):return (1<<32)|(1<<24)|n
    def fixture(role):
        slots=16;pool=256*672;data=BASE+144+552*slots
        raw=bytearray(data+pool)
        def put(offset,value):struct.pack_into('<Q',raw,offset,value)
        raw[64:72]=b'HTSINT02';raw[BASE:BASE+8]=b'HTOSIN02'
        put(BASE+16,slots);put(BASE+24,pool);put(8,5);put(24,5);put(4096,1<<63)
        for n in range(1,5):
            w=[0]*84;w[0]=1;w[1]=4;w[12]=4;w[16]=1;w[38]=1;w[40]=n;w[24]=handle(n);w[21]=1
            if role=='backward':
                w[1]=w[12]=65536
                if n==3:w[0]=0;w[1]=1;w[12]=0;w[72]=3
            if n==2:w[5]=3 if role=='backward' else 44;w[6]=1;w[7]=3 if role=='backward' else 0;w[9]=1
            struct.pack_into('<84Q',raw,data+n*672,*w)
            struct.pack_into('<8Q',raw,BASE+128+(n-1)*64,1,1,0,0,0,0,n,0)
        requests=dict(x=handle(1),y=handle(2),seed=handle(4),count=65536) if role=='backward' else dict(root=2,root_tensor=handle(2))
        return raw,requests,{1,2},data
    def word(raw,data,node,index,value):struct.pack_into('<Q',raw,data+node*672+index*8,value)
    def global_word(raw,offset,value):struct.pack_into('<Q',raw,offset,value)
    positives=[]
    for role in ('backward','r3'):
        raw,requests,nodes,data=fixture(role)
        full,result=marker.physical_domain(module.State(bytes(raw)),role,requests,nodes)
        assert full==raw and result['root']==2 and result['max_id']==4
        assert result['complete_scanned_descriptors']==4 and len(result['actual_live_descriptors'])==4
        assert result['actual_requested_root_verified_from_tensor_table'] and result['summaries_all_derived_from_same_full_owner']
        assert result['conditional_on_original_admission_workspace_and_old_marker_success']
        positives.append(dict(role=role,full_owner_bytes=len(raw),full_owner_sha256=sha(raw),root=2,complete_live_descriptors=4))
    controls=[]
    def reject(name,role,mutation):
        raw,requests,nodes,data=fixture(role)
        context=dict(raw=raw,requests=requests,nodes=nodes,data=data,state_overrides={})
        mutation(context)
        try:
            state=module.State(bytes(context['raw']))
            for key,value in context['state_overrides'].items():setattr(state,key,value)
            marker.physical_domain(state,role,context['requests'],context['nodes'])
        except (ValueError,AssertionError) as error:
            controls.append(dict(name=name,role=role,refused=True,error_type=type(error).__name__,
                mutated_owner_bytes=len(context['raw']),mutated_owner_sha256=sha(context['raw']),
                request_operands=context['requests'],reachable=sorted(context['nodes'])))
        else:raise AssertionError('invalid actual-Owner binding admitted: '+name)
    for name,node,index,value in [
        ('unscanned-extra-activation-node',3,5,81),('non-F32-active-node',1,72,3),
        ('future-live-epoch',3,21,6),('empty-active-root',2,1,0),('empty-active-target',1,1,0),
        ('transient-preserve-two',1,68,2),('pending-history-node52',1,52,1),('pending-history-node55',2,55,1),
        ('disabled-first-edge',2,9,0),('enabled-second-edge',2,10,1),('foreign-first-parent',2,6,4),
        ('nonzero-r3-right-parent',2,7,3),('nondecreasing-history-order',1,40,2),('bad-live-flag',3,38,2)]:
        reject(name,'r3',lambda c,n=node,i=index,v=value:word(c['raw'],c['data'],n,i,v))
    for name,offset,value in [('errno-not-zero',0,1),('pending-global-queue',3984,1),('epoch-overflow',24,(1<<64)-1),
                              ('untagged-descriptor-page',4096,0),('page-outside-owner',4096,(1<<63)|4096)]:
        reject(name,'r3',lambda c,o=offset,v=value:global_word(c['raw'],o,v))
    reject('wrong-explicit-root','r3',lambda c:c['requests'].update(root=1))
    reject('root-handle-points-to-leaf','r3',lambda c:c['requests'].update(root_tensor=handle(1)))
    reject('wrong-root-handle-generation','r3',lambda c:c['requests'].update(root_tensor=handle(2)+(1<<32)))
    reject('omitted-enabled-parent','r3',lambda c:c['nodes'].remove(1))
    reject('included-unreachable-descriptor','r3',lambda c:c['nodes'].add(4))
    reject('foreign-summary-next-bound','r3',lambda c:c['state_overrides'].update(next=4))
    reject('foreign-summary-data-offset','r3',lambda c:c['state_overrides'].update(data=c['data']+8))
    reject('truncated-full-owner','r3',lambda c:c.update(raw=c['raw'][:-8]))
    reject('wrong-full-owner-tag','r3',lambda c:c['raw'].__setitem__(slice(64,72),b'INVALID0'))
    reject('mismatched-public-tensor-reciprocal','r3',lambda c:word(c['raw'],c['data'],2,24,handle(1)))
    reject('saved-scalar-is-F32','backward',lambda c:word(c['raw'],c['data'],3,72,0))
    reject('wrong-original-resource-count','backward',lambda c:c['requests'].update(count=65535))
    reject('backward-request-root-substituted','backward',lambda c:c['requests'].update(y=handle(1)))
    assert len(controls)==32 and len({c['name'] for c in controls})==32
    return dict(status='PASS_SOURCE_ONLY_COMPLETE_OWNER_AND_REQUEST_ROOT_CONTROLS',positive_domains=positives,
        refusals=controls,refusal_count=32,original_owner_state_sha256=OWNER_SHA,
        complete_owner_state_body_inverse_exact=True,all_facts_derived_from_full_same_owner=True,
        original_resource_cases_or_numeric_budgets_modified=False,native_executed=False,Torch_executed=False,
        synthetic_inputs_grant_no_runtime_or_resource_PASS=True)
