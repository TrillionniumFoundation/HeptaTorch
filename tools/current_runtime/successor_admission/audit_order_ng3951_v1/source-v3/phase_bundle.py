"""Complete audit phase projections with still-explicit modular premises."""
from _heptatorch_original_command_v1_common import need,sha
from _heptatorch_original_command_v1_lemmas import readonly_closure

def prove(a,h,G,P,E):
    def spec(name,result,effects,reason):
        return dict(result=result,effects=effects,source_sha256=sha(a[name]),required_lemma=reason)
    contracts={}
    for name in ('ranknmmad3128_audit_dtype','u1542_rankn_adview_admit'):
        contracts[name]=spec(name,'zero','readonly','Exact nonfloating dtype 1..3, requires 0/1 and NONSCAN source partitions; global constructor/owner premise remains separate.')
    contracts['scanad3845_view_state']=spec('scanad3845_view_state','zero','readonly','Exact nonfloating dtype 1..3 source exclusion; only reached through the unchanged nonzero-dtype view guard.')
    for name in ('private_tensor','rankn_adview_common_private_base'):
        contracts[name]=spec(name,'descriptor','readonly','Complete four-root private lemma; nullable return is dereferenced only after the original nonzero check.')
    for name in ('so_saved_live','so_version_live','so_slot_lookup','so_storage_live'):
        contracts[name]=spec(name,'owner','readonly','Complete actual read-only owner closure plus stable, disjoint owner table and successful nonzero guards.')
    contracts['typed_autograd217_gradient_structure']=spec('typed_autograd217_gradient_structure','word','readonly','Arbitrary returning pure structure validator; no particular result is assumed.')
    contracts['f64ad_geometry']=spec('f64ad_geometry','zero','readonly','Complete current nonfloating projection in this proof.')
    contracts['f64leafview_plain_state_v1']=spec('f64leafview_plain_state_v1','zero','readonly','Complete current nonfloating projection in this proof.')
    contracts['f64leafview_valid_v1']=spec('f64leafview_valid_v1','zero','readonly','Complete current nonfloating projection in this proof.')
    contracts['to_view_base_node']=spec('to_view_base_node','word','error9','Counter-independent base selection, complete projection in this proof; every error tail is terror(9).')
    contracts['tversion']=spec('tversion','word','version-live-readonly','PENDING: every reached view version handle is live after successful base selection, by descriptor/owner/version-link coherence.')
    contracts['binary_saved_base']=spec('binary_saved_base','data','error9','Complete projection in this proof; saved block is a disjoint 32-byte allocation or zero and guarded before use.')
    contracts['binary_saved_audit']=spec('binary_saved_audit','status09','counter-increments-and-error9','Complete two-parent phase projection in this proof.')
    contracts['terror']=spec('terror','zero','error9','Exact actual terror body writes only error word 0, only if clean, then returns zero.')
    projection=E.Projection(a,P,contracts)
    rows={}
    for name in ('f64ad_geometry','f64leafview_plain_state_v1','f64leafview_valid_v1'):
        rows[name]=projection.run(name)
        need(all(v==[[['constant',0]]] or v==[[('constant',0)]]for v in rows[name]['returns'].values()),'all current nonfloating returns are zero')
    rows['to_view_base_node']=projection.run('to_view_base_node')
    rows['binary_saved_base']=projection.run('binary_saved_base',incoming=(E.BUF,E.atom('descriptor',0)))
    rows['binary_saved_audit']=projection.run('binary_saved_audit',incoming=(E.BUF,E.atom('descriptor',0)))
    rows['to_view_audit']=projection.run('to_view_audit')
    rows['saved_edge_phase']=projection.run('halfclone2806_global_dtype_audit',entry='b9',incoming=(E.BUF,E.const(0)),terminal=('b14',))
    wanted={
        'binary_saved_audit':('b31',),
        'to_view_audit':('b41',),
        'saved_edge_phase':('b35',),
    }
    for name,blocks in wanted.items():
        found=rows[name]['direct_counter_writes']
        need(len(found)==len(blocks) and tuple(r[0]for r in found)==blocks,'all complete direct counter writers match their declared blocks')
        need(all(r[2:]==['descriptor',616]for r in found),'counter-only write addresses')
    need(all(not rows[n]['direct_counter_writes']for n in rows if n not in wanted),'no omitted direct scratch writer')
    closures={n:readonly_closure(a,n,G)for n in('typed_autograd217_gradient_structure','so_saved_live','so_version_live','so_slot_lookup','so_storage_live')}
    return dict(schema='heptatorch.ng-audit-phase-effects.v1',
        status='PASS_CONDITIONAL_COMPLETE_PHASE_PROJECTIONS',rows=rows,
        read_only_callee_closures=closures,all_contracts=contracts,
        explicit_remaining_obligations=[
            'Every reached dereferenced private/owner pointer is nonzero by its complete source guard.',
            'All source roles match valid, nonaliasing physical descriptor/owner/data regions.',
            'Every original descriptor rank is at most 4 and dtype is in 0..3; UA family is 0.',
            'NONSCAN source premise holds for all temporary as well as published descriptors.',
            'Successful view base selection implies a live view version handle (descriptor 224).',
            'Reached read-only validator calls terminate without a native trap.',
            'Counter phase reordering plus final cleanup/error normalization is proved separately.',
        ],native_executed=False,source33_qualified=False,original_guard_budget_unchanged=True)
