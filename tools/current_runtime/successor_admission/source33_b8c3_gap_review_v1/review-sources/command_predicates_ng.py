"""NG audit predicates: complete old-domain paths plus explicit kind premise."""
import itertools
from _heptatorch_original_command_v1_common import need,sha

def prove(a,previous,h,G,M,scan):
    old=M['predicates'].prove(previous,h,G)
    alias='scanad3845_previous_ranknmmad3128_audit_dtype'
    need(a[alias].replace(('fn '+alias+'(').encode(),b'fn ranknmmad3128_audit_dtype(',1)==previous['ranknmmad3128_audit_dtype'],'whole old audit alias inverse')
    need(a['u1542_rankn_adview_admit']==previous['u1542_rankn_adview_admit'],'whole second original audit root unchanged')
    geometry={name:M['lemmas'].f64_geometry_excludes_original_dtypes(a,G,name)for name in('f64ad_geometry','halfad2774_geometry','ranknmmad3128_basic','owned_rankn_adam_basic','ranknf64suffix_basic')}
    leaf={name:M['leaf'].prove(a,G,name)for name in('u1524_rankn_leaf_state_valid','typedviewinline2776_previous_header','typedviewinline2776_header')}
    added=scan.prove(a,previous,G);rows=[]
    for root,dtype,requires,kind_range in itertools.product(('ranknmmad3128_audit_dtype','u1542_rankn_adview_admit'),(1,2,3),(0,1),((0,63319),(63322,G.U64_MAX))):
        state=G.Symbol('state');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor')
        def dptr(args):need(args==(state,node),'exact current descriptor arguments');return pointer
        def getw(args):
            need(args[0]==state,'same current state');where=args[1]
            if type(where)is int:
                need(where in(0,8,4088),'explicit original header');return {0:0,8:65536,4088:0}[where]
            need(isinstance(where,G.Symbol)and where.name==pointer.name,'same actual descriptor')
            fields={0:G.Symbol('rank',minimum=0,maximum=4),8:G.Symbol('numel'),32:requires,40:G.Symbol('kind',minimum=kind_range[0],maximum=kind_range[1]),240:1,304:1,576:dtype,584:G.Symbol('arbitrary-field-584'),592:G.Symbol('arbitrary-field-592'),608:G.Symbol('arbitrary-field-608'),616:G.Symbol('arbitrary-field-616'),624:G.Symbol('arbitrary-field-624'),632:G.Symbol('arbitrary-field-632'),664:G.Symbol('arbitrary-field-664')}
            need(where.offset in fields,'explicit original descriptor word '+str(where.offset));return fields[where.offset]
        def f64(args):need(args==(state,node),'complete old-dtype exclusion arguments');return 0
        readers={'dptr':dptr,'getw':getw};delegates={name:f64 for name in geometry}
        def leaf_state(args):need(args[:2]==(state,node)and args[2]in(0,1),'complete original leaf-state arguments');return 0
        delegates['u1524_rankn_leaf_state_valid']=leaf_state
        delegates['typedviewinline2776_previous_header']=f64
        delegates['typedviewinline2776_header']=f64
        delegates['scanad3845_view_state']=f64
        def gradient(args):need(args==(state,node,0),'zero-scratch complete nonfloating gradient exclusion');return 0
        delegates['scanad3845_gradient']=gradient
        vm=G.GuardVM(a,readers=readers,delegates=delegates,inline=set(a)-set(readers)-set(delegates))
        result=vm.run(root,(state,node));need(result==0,'no new audit acceptance in original nonfloating kind domain')
        rows.append(dict(root=root,dtype=dtype,requires=requires,kind_domain=list(kind_range),evidence=vm.evidence()))
    need(len(rows)==24,'all original root/dtype/require cases and both non-scan kind intervals')
    return dict(status='PASS_CONDITIONAL_NG_NONFLOATING_AUDIT_PATHS',cases=24,rows=rows,predecessor_complete_proof=old,geometry_postcondition=geometry,leaf_postcondition=leaf,added_actual_source_postconditions=added,whole_alias_inverse=dict(alias=alias,actual_sha256=sha(a[alias]),previous_sha256=sha(previous['ranknmmad3128_audit_dtype']),complete=True),population_obligation=dict(status='PENDING_SEPARATE_CONSTRUCTOR_SOURCE_AND_ACTUAL_OWNER_PROOF',excluded_kinds=[63320,63321],old_arbitrary_kind_domain_silently_narrowed=False),native_executed=False,runtime_qualification_transferred=False)
