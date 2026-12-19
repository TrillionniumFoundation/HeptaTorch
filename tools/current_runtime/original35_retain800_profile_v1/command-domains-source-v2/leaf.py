"""Complete nonfloating leaf-state rejection after either read-only geometry outcome."""
import itertools,re,json
from _heptatorch_original_command_v1_lemmas import readonly_closure,need,sha

def prove(bodies,G,root='u1524_rankn_leaf_state_valid'):
    specs={'u1524_rankn_leaf_state_valid':'u1524_rankn_leaf_geometry_valid','typedviewinline2776_previous_header':'u1542_rankn_adview_geometry_valid','typedviewinline2776_header':'u1542_rankn_adview_geometry_valid'}
    need(root in specs,'explicit whole original nonfloating gate');geometry=specs[root]
    closure=readonly_closure(bodies,root,G)
    _,_,blocks=G.parse(bodies[geometry]);results=[]
    for _,lines in blocks.values():
        if not lines[-1].startswith('  ret('):continue
        name=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',lines[-1])[1]
        m=re.fullmatch(r'  '+re.escape(name)+r':u64 = const\(\) \{"value":([01])\}\n',lines[-2])
        need(m is not None,'complete geometry literal Boolean return');results.append(int(m[1]))
    need(set(results)=={0,1},'entire geometric outcome partition');rows=[]
    for dtype,requires,result in itertools.product((1,2,3),(0,1),(0,1)):
        state=G.Symbol('state');node=G.Symbol('node',minimum=1,maximum=65535);pointer=G.Symbol('descriptor')
        def geo(args):need(args==(state,node),'whole geometry arguments');return result
        def dptr(args):need(args==(state,node),'descriptor origin');return pointer
        def getw(args):
            need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==pointer.name,'only original descriptor fields')
            offset=args[1].offset;need(0<=offset<=664 and offset%8==0,'complete bounded descriptor')
            return dtype if offset==576 else G.Symbol('arbitrary-original-field-'+str(offset))
        vm=G.GuardVM(bodies,inline={root},readers={'dptr':dptr,'getw':getw},delegates={geometry:geo})
        got=vm.run(root,(state,node,requires)if root=='u1524_rankn_leaf_state_valid'else(state,node));need(got==0,'all nonfloating dtype words rejected independently of other descriptor fields')
        rows.append(dict(dtype=dtype,requires=requires,geometry_result=result,evidence=vm.evidence()))
    return dict(status='PASS_COMPLETE_NONFLOATING_LEAF_STATE_POSTCONDITION',root=root,
                complete_readonly_closure=closure,structural_results=results,rows=rows,
                arbitrary_other_descriptor_words=True,actual_runtime_tests_still_required=True)
