"""Complete original argument module retained; current source postcondition is additive."""
import sys,types,hashlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("current argument exact extension: "+m)
def prove(a,h,G,contents):
 C=sys.modules["_heptatorch_original_command_v1_original_routes"]
 L=sys.modules["_heptatorch_original_command_v1_lemmas"]
 D=sys.modules["_heptatorch_original_command_v1_graph_delta"]
 graph=D.prove(a,h,G,C,L)
 need(graph["status"]=="PASS_CURRENT_NON_F64_GRAPH_LEAF_POSTCONDITIONS"and"f64ad_node_valid"in graph["contracts"],"entire current callee source proof")
 before=contents["argument.py"];anchor=b"                delegates['f64ad_geometry']=f64_geometry\n"
 after=anchor+b"                delegates['f64ad_node_valid']=f64_geometry\n"
 need(before.count(anchor)==1 and after not in before,"only the added proven current callee")
 derived=before.replace(anchor,after,1)
 need(derived.replace(after,anchor,1)==before,"entire original module including all8568 partitions and all assertions preserved")
 module=types.ModuleType("_heptatorch_current_argument_proven_graph");module.__file__=str(Path(__file__).with_name("argument.py"))
 sys.modules[module.__name__]=module;exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 result=module.argument_domain(a,h,G)
 need(result["cases"]==8568 and result["numerical_execution"]is False,"exact complete original argument denominator")
 result["current_complete_graph_postcondition"]=graph
 result["original_whole_argument_module_inverse"]=dict(original_bytes=len(before),original_sha256=sha(before),derived_bytes=len(derived),derived_sha256=sha(derived),before=anchor.decode(),after=after.decode(),complete_inverse_exact=True,original_assertions_removed=False)
 return result
