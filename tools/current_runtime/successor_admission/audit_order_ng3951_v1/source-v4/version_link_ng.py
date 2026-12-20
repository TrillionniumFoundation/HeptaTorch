"""Exact local version-chain implication; global ownership remains pending."""
import re
from _heptatorch_original_command_v1_common import need,sha

def prove(a,P,G):
    names=('to_view_base_node','rankn_previous_private_tensor','so_tensor_live','so_version_live')
    definitions={('actual',n):b for n,b in a.items()};resolutions={}
    for n in names:
        for c in re.findall(rb'\{"function":"([^"]+)"\}',a[n]):
            c=c.decode();resolutions[(('actual',n),c)]=('actual',c)
    trace=P.Trace(definitions,resolutions)
    proofs={n:trace.run(('actual',n))for n in names}
    S=('buffer',0);node=('parameter',1);view=('descriptor',S,node)
    base_id=('read','getw',S,('add',view,640),0)
    base_inc=('read','getw',S,('add',view,648),0)
    key=('actual','to_view_base_node')
    parent=('call_result',key,'b4',6,0,('actual','rankn_adview_common_private_base'),S,base_id,base_inc)
    view_version=('read','getw',S,('add',view,224),1)
    base_version=('read','getw',S,('add',parent,224),1)
    view_storage=('read','getw',S,('add',view,216),1)
    base_storage=('read','getw',S,('add',parent,216),1)
    positive=[]
    for row in proofs['to_view_base_node']['returns']:
        if row['values']==(0,):continue
        need(row['values']==(base_id,),'only complete successful view-base return')
        conditions=dict(row['conditions'])
        need(conditions.get(('compare','eq',parent,0))is False,'successful private base is nonzero')
        need(conditions.get(('compare','ne',view_version,base_version))is False,'whole success path forces version equality')
        need(conditions.get(('compare','ne',view_storage,base_storage))is False,'whole success path forces storage equality')
        need(not any(proofs['to_view_base_node']['events'][i]['target']==['actual','terror']for i in row['events']),'successful base has no error writer')
        positive.append(row)
    need(len(positive)==1 and len(proofs['to_view_base_node']['returns'])==11,'all base return paths')
    handle=('parameter',1);tensor_row=('slot',S,1,handle)
    row_version=('read','so_uget',S,('add',tensor_row,24),1)
    version_call=('call_result',('actual','so_tensor_live'),'b3',3,1,('actual','so_version_live'),S,row_version)
    tensor_positive=0
    for row in proofs['so_tensor_live']['returns']:
        if row['values']==(0,):continue
        need(dict(row['conditions']).get(('compare','eq',version_call,0))is False,'every possible nonzero tensor-owner return passed live version')
        tensor_positive+=1
    need(tensor_positive>0,'actual tensor-owner success path exists')
    descriptor=('descriptor',S,('parameter',1))
    tensor_handle=('read','getw',S,('add',descriptor,192),0)
    tensor_call=('call_result',('actual','rankn_previous_private_tensor'),'b12',3,0,('actual','so_tensor_live'),S,tensor_handle)
    private_positive=0
    for row in proofs['rankn_previous_private_tensor']['returns']:
        if row['values']==(0,):continue
        need(dict(row['conditions']).get(('compare','eq',tensor_call,0))is False,'every possible private acceptance passed live tensor owner')
        private_positive+=1
    need(private_positive>0,'actual canonical private acceptance exists')
    version_row=('slot',S,3,('parameter',1))
    refs=('read','so_uget',S,('add',version_row,24),0)
    expected=('select',('compare','eq',refs,0),0,version_row)
    version_positive=[r for r in proofs['so_version_live']['returns']if r['values']!=(0,)]
    need(len(version_positive)==1 and version_positive[0]['values']==(expected,),
         'exact live-version expression: refs24 must be NONZERO, not zero')
    state=G.Symbol('same-state');view_node=G.Symbol('view-node',minimum=1,maximum=65535)
    pointer=G.Symbol('view-descriptor');version=G.Symbol('live-version-handle',minimum=1)
    row=G.Symbol('live-version-row',minimum=1);counter=G.Symbol('actual-version-counter')
    def dptr(av):need(av==(state,view_node),'same view descriptor');return pointer
    def getw(av):need(av==(state,G.add(pointer,224)),'exact view version field');return version
    def live(av):need(av==(state,version),'same live version handle');return row
    def read_counter(av):need(av==(state,G.add(row,16)),'exact version count');return counter
    vm=G.GuardVM(a,inline={'tversion'},readers={'dptr':dptr,'getw':getw,'so_uget':read_counter},delegates={'so_version_live':live})
    need(vm.run('tversion',(state,view_node))==counter,'actual live tversion never reaches terror1')
    return dict(status='PASS_CONDITIONAL_LOCAL_VERSION_CHAIN',
        whole_ssa_type_maps={k[1]:v for k,v in trace.type_proofs.items()},
        complete_path_projections=proofs,view_base_success_paths=len(positive),
        tensor_owner_possible_success_paths=tensor_positive,canonical_private_possible_success_paths=private_positive,
        live_version_refs24_condition='nonzero',live_version_return_expression=expected,
        tversion_success=vm.evidence(),
        minimal_owner_premise=('Every accepted private descriptor224 equals row24 of the live family1 tensor row '
            'selected by descriptor192; the relationship remains stable and scratch616 cannot alias it.'),
        companion_storage_premise='descriptor216 equals tensor-owner row16 under the original storage contract.',
        source_proved_implication=('Private acceptance entails a nonzero tensor owner; every possible nonzero tensor-owner '
            'return passed so_version_live(row24). The complete successful view-base path forces view224==base224. '
            'Together with the explicit owner relation, the actual tversion path excludes terror1.'),
        whole_program_owner_relation_proved_here=False,source33_qualified=False,native_executed=False,
        original_guard_limits=dict(max_steps=4096,max_depth=128),
        separate_typed_projection_limits=dict(max_states=200000,max_steps=12000))
