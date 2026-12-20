"""Portable complete original source-domain proof."""
import itertools,json
from _heptatorch_original_command_v1_common import need,sha
from _heptatorch_original_command_v1_lemmas import f64_geometry_excludes_original_dtypes

def prove(a,h,G):
    geometry={name:f64_geometry_excludes_original_dtypes(a,G,name)for name in('f64ad_geometry','halfad2774_geometry','ranknmmad3128_basic','owned_rankn_adam_basic','ranknf64suffix_basic')};rows=[]
    from _heptatorch_original_command_v1_leaf import prove as leaf_prove
    leaf={name:leaf_prove(a,G,name)for name in('u1524_rankn_leaf_state_valid','typedviewinline2776_previous_header','typedviewinline2776_header')}
    for root,dtype,requires,kind_bounds in itertools.product(('ranknmmad3128_audit_dtype','u1542_rankn_adview_admit'),(1,2,3),(0,1),((0,63319),(63320,63320),(63321,63321),(63322,G.U64_MAX))):
        state=G.Symbol('state');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor')
        def dptr(args):need(args==(state,node),'exact descriptor arguments');return pointer
        def getw(args):
            need(args[0]==state,'same state');where=args[1]
            if type(where)is int:
                need(where in(0,8,4088),'explicit state header');return{0:0,8:65536,4088:0}[where]
            need(isinstance(where,G.Symbol)and where.name==pointer.name,'same descriptor')
            fields={0:G.Symbol('rank',minimum=0,maximum=4),8:G.Symbol('numel'),32:requires,40:G.Symbol('kind',minimum=kind_bounds[0],maximum=kind_bounds[1]),240:1,304:1,576:dtype,584:G.Symbol('arbitrary-field-584'),592:G.Symbol('arbitrary-field-592'),608:G.Symbol('arbitrary-field-608'),616:G.Symbol('arbitrary-field-616'),624:G.Symbol('arbitrary-field-624'),632:G.Symbol('arbitrary-field-632'),664:G.Symbol('arbitrary-field-664')}
            need(where.offset in fields,'explicit field '+str(where.offset));return fields[where.offset]
        def f64(args):need(args==(state,node),'non-F64 proof');return 0
        readers={'dptr':dptr,'getw':getw};delegates={name:f64 for name in geometry}
        def leaf_state(args):need(args[:2]==(state,node)and args[2]in(0,1),'proven complete leaf-state arguments');return 0
        delegates['u1524_rankn_leaf_state_valid']=leaf_state
        delegates['typedviewinline2776_previous_header']=f64
        delegates['typedviewinline2776_header']=f64
        vm=G.GuardVM(a,readers=readers,delegates=delegates,inline=set(a)-set(readers)-set(delegates))
        try:result=vm.run(root,(state,node))
        except Exception as error:
            raise ValueError(json.dumps(dict(root=root,dtype=dtype,requires=requires,kind_bounds=kind_bounds,error=str(error),path=vm.path[-14:]),sort_keys=True))from error
        need(result==0,'no added audit admission for original nonfloating dtypes')
        rows.append(dict(root=root,dtype=dtype,requires=requires,kind_bounds=kind_bounds,evidence=vm.evidence()))
    need(len(rows)==48,'all 12 original partitions crossed with all 4 complete kind intervals')
    report=dict(status='PASS_CONDITIONAL_CURRENT_PREDICATE_FULL_KIND_PARTITION',original_cases=12,kind_regions=4,cases=len(rows),rows=rows,geometry_postcondition=geometry,leaf_postcondition=leaf)
    return report
