"""Complete counted inverses for original776, explicit15 unary, and current F64 leaf control."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def source(name,pin):
    raw=(HERE/name).read_bytes();need(identity(raw)['sha256']==pin,'whole frozen source '+name);return raw
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]).rstrip(b'\n') for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def apply(raw,edits):
    text=raw.decode()
    for old,new,count in edits:
        need(old!=new and text.count(old)==count and new not in text,'exact counted source replacement: '+old[:90]);text=text.replace(old,new)
    reverse=text
    for old,new,count in reversed(edits):
        need(reverse.count(new)==count,'whole inverse cardinality');reverse=reverse.replace(new,old)
    need(reverse.encode()==raw,'all original source bytes reconstructed')
    body=text.encode();ast.parse(body)
    return body,dict(original=identity(raw),derived=identity(body),whole_inverse_equal=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def original_contract():
    raw=source('basis-successor-entry.py','8de2e7f22f41c324a13fb4acdc5b306a3d92c99801fc87c20e4cd003814d7a9c')
    tree=ast.parse(raw);pins={};module=None
    for node in tree.body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id=='PINS':pins.update(ast.literal_eval(node.value))
                if isinstance(target,ast.Name) and target.id=='NEW_MODULE':module=ast.literal_eval(node.value)
        elif isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and isinstance(node.value.func.value,ast.Name) and node.value.func.value.id=='PINS' and node.value.func.attr=='update':pins.update(ast.literal_eval(node.value.args[0]))
    nodes=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='replacements' for t in n.targets)]
    need(len(pins)==30 and len(nodes)==1 and module is not None,'complete old successor contract')
    replacements=json.loads(ast.literal_eval(nodes[0].value.args[0]));need(set(replacements)=={'factory_packet','compare','qualify','main'},'complete original successor replacement census')
    return pins,module,replacements
def derive():
    raw=source('basis-run.py','4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf')
    pins,module,replacements=original_contract();defs=definitions(raw)
    edits=[(defs['module'].decode(),module.decode().rstrip('\n'),1)]+[(defs[k].decode(),replacements[k],1) for k in ('factory_packet','compare','qualify','main')]
    prior,prior_proof=apply(raw,edits)
    old="""        refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))
        n.check('typed requires-grad factory remains an explicit boundary',refused,5);controls+=1"""
    new="""        if spec['input']['dtype']==4:
            native_controls.f64_factory_leaf(n,row,source,result,generator,factory_packet)
        else:
            refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))
            n.check('typed requires-grad factory remains an explicit boundary',refused,5)
        controls+=1"""
    changes=[(old,new,1),
      ("heptatorch.typed-relu.unary15-dispatch-successor.native-observation.v1","heptatorch.typed-relu.unified2662.unary15-native-leaf.native-observation.v1",2),
      ("unary_successors=unary_successors,unknown_suffix_controls=2 if spec.get('controls') else 0)","unary_successors=unary_successors,unknown_suffix_controls=2 if spec.get('controls') else 0,\n        native_AD_structure_controls=int(bool(spec.get('controls')) and spec['input']['dtype']==4))",1),
      ("    inputs.recheck()\n    return dict(cases=776,frames=frames", "    require(sum(saved['result']['native_AD_structure_controls'] for saved in report['results'])==1,\n        'exactly one F64 factory structure-only control and no additional Torch numerical case')\n    inputs.recheck()\n    return dict(native_AD_structure_controls=1,AD_factory_control_Torch_compatibility_claimed=False,cases=776,frames=frames",1)]
    body,current_proof=apply(prior,changes);current=definitions(body)
    need(set(current)==set(defs),'whole original definition census')
    need(current['Observer']==defs['Observer'] and current['read_reference']==defs['read_reference'],'whole original Observer and strict776 reference reader unchanged')
    a=defs['compare'];b=current['compare']
    need(a[a.index(b"    spec=row"):a.index(b'    controls=0')]==b[b.index(b"    spec=row"):b.index(b'    controls=0')],'every original ReLU numerical bitwise geometry and Owner predicate unchanged')
    proof=dict(schema='heptatorch.typed-relu.unified2662.complete-source-inverse.v1',original_to_unary15=prior_proof,
      unary15_to_current_leaf=current_proof,original776_cases_unchanged=True,original_Observer_and_read_reference_whole_bytes_unchanged=True,
      all_original_ReLU_numerical_and_Owner_predicates_unchanged=True,original_control_slots=90,actual_allocation_controls=4,
      explicit_unary_Torch_cases=15,unknown_u64max_suffix_slots=8,native_F64_AD_leaf_structure_controls=1,
      AD_factory_Torch_numerical_compatibility_claimed=False,original_failure_reclassified=False,prior_image_PASS_transferred=False,
      original_i64_partial_support_boundary_retained=True,original_half_BF16_AD_refusals_and_all_AD_conversion_refusals_retained=True,
      original_reference_producers_unchanged=True,native_executed=False,Torch_executed=False)
    return body,proof
