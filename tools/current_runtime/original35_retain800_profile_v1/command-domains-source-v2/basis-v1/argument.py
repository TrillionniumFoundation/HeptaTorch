"""Complete unchanged original argument-domain proof."""
import itertools,json
from _heptatorch_original_command_v1_common import need,sha
def argument_domain(a,h,G,*,keep_evidence=False):
    for n in ('getw','dptr','tensor_dtype','scalar_previous_command_argument','public_optional','terror','putw','resolve_handle'):
        need(a[n]==h[n],'complete unchanged primitive or old dispatch body: '+n)
    from _heptatorch_original_command_v1_lemmas import f64_geometry_excludes_original_dtypes
    geometry=f64_geometry_excludes_original_dtypes(a,G)
    rows=[];visited=set()
    for opcode,position,dtype,handle_case,error in itertools.product([x for x in range(120)if x!=3],(1,2,3),range(4),('zero','absent','live'),(0,9)):
        result=[]
        for role,bodies in [('actual',a),('canonical',h)]:
            s=G.Symbol('original-state');node=G.Symbol('original-node',minimum=1,maximum=65535)
            handle=0 if handle_case=='zero' else G.Symbol('original-handle',minimum=1)
            pointer=G.Symbol('original-descriptor');state={'error':error,'events':[]}
            def node_lookup(args):
                need(args==(s,handle),'exact original public lookup arguments')
                if state['error']:return 0
                if handle_case!='live':
                    state['error']=1;state['events'].append(('terror',1));return 0
                return node
            def valid(args):
                need(args==(s,node),'original valid node only')
                return 0 if state['error'] else 1
            def dptr(args):
                need(args==(s,node),'original descriptor origin');return pointer
            def getw(args):
                need(args[0]==s,'same original state buffer')
                where=args[1]
                if type(where)is int:
                    fields={0:state['error'],8:65536,4088:0}
                    need(where in fields,'explicit original header field: '+str(where));return fields[where]
                need(isinstance(where,G.Symbol)and where.name==pointer.name,'explicit original descriptor only')
                fields={0:G.Symbol('original-rank',minimum=0,maximum=4),8:G.Symbol('original-numel'),32:G.Symbol('original-requires',minimum=0,maximum=1),40:G.Symbol('original-kind'),304:1,576:dtype,584:G.Symbol('field584'),592:G.Symbol('field592'),608:G.Symbol('field608'),616:G.Symbol('field616'),624:G.Symbol('field624'),632:G.Symbol('field632'),664:G.Symbol('field664')}
                need(where.offset in fields,'explicit original descriptor field: '+str(where.offset))
                return fields[where.offset]
            def terror(args):
                need(args[0]==s and type(args[1])is int,'exact error arguments')
                state['error']=args[1];state['events'].append(('terror',args[1]));return 0
            delegates={'public_node':node_lookup,'rankn_previous_public_node':node_lookup,'valid':valid,'rankn_previous_valid':valid,'terror':terror}
            if role=='actual':
                def f64_geometry(args):
                    need(args==(s,node),'proven non-F64 geometry arguments');return 0
                delegates['f64ad_geometry']=f64_geometry
            readers={'getw':getw,'dptr':dptr}
            inline=set(bodies)-set(delegates)-set(readers)
            vm=G.GuardVM(bodies,readers=readers,inline=inline,delegates=delegates)
            try:value=vm.run('command_argument',(s,opcode,position,handle))
            except Exception as e:
                raise ValueError(json.dumps(dict(case=[opcode,position,dtype,handle_case,error],role=role,error=str(e),path=vm.path[-12:]),sort_keys=True))from e
            visited.update(vm.parsed)
            result.append((value,state['error'],state['events'],vm))
        left,right=result
        need(left[:3]==right[:3],'complete return/error effect mismatch '+repr((opcode,position,dtype,handle_case,error,left[:3],right[:3])))
        row=dict(opcode=opcode,position=position,dtype=dtype,handle=handle_case,initial_error=error,same_return_and_error_effects=True,actual_source_functions=sorted(left[3].parsed),canonical_source_functions=sorted(right[3].parsed))
        if keep_evidence:row.update(actual=left[3].evidence(),canonical=right[3].evidence())
        rows.append(row)
    return dict(status='PASS_DEVELOPMENT_ORIGINAL_COMMAND_ARGUMENT_DOMAIN',geometry_postcondition=geometry,cases=len(rows),actual_visited_bodies={n:sha(a[n])for n in sorted(visited)if n in a},rows=rows,numerical_execution=False)
