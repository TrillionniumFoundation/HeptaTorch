"""Counted full-source transitions for the original 371/405 negation cases."""
import ast, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={'half_neg':'f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2',
 'wide_neg':'2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f'}
COUNTS={'half_neg':371,'wide_neg':405}
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {node.name:b''.join(lines[node.lineno-1:node.end_lineno]).rstrip(b'\n') for node in ast.parse(raw).body
            if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def derive(family):
    need(family in PINS,'one of the two complete original negation groups')
    raw=(HERE/('basis-'+family+'-run.py')).read_bytes()
    need(identity(raw)['sha256']==PINS[family],'every original negation driver byte')
    defs=definitions(raw);edits=[];text=raw.decode()
    def replace(before,after,count=1):
        nonlocal text
        need(before!=after and text.count(before)==count and after not in text,'exact counted original source edit')
        text=text.replace(before,after);edits.append(dict(before=before,after=after,count=count))
    old=defs['module'].decode()
    new=old.replace('    bind(path);spec=',
        "    if Path(path)==ROOT/'tools/current_runtime/qualification.py':\n"
        "        bind(path);return EXACT_QUALIFICATION\n    bind(path);spec=")
    need(new!=old,'complete original module admission site')
    replace(old,new)
    replace("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
            "struct.pack('<8Q',18446744073709551615,n.wire.reference(1),0,0,0,0,0,0)")
    replace('(125,source)','(18446744073709551615,source)')
    replace('    controls=0;typed_relu_successors=[]',
            '    controls=0;typed_relu_successors=[];unary_successors=[];native_leaf_controls=0')
    before="                typed_relu_successors.append(relu_controls.compare(n,row,source,result,generator,typed_relu_reference,'"+family+"'))\n            else:"
    after="                typed_relu_successors.append(relu_controls.compare(n,row,source,result,generator,typed_relu_reference,'"+family+"'))\n"+\
        "            elif operation in (11,12,13,14,15) and spec['input']['dtype'] in (4,5,6):\n"+\
        "                unary_successors.append(CONTROL_SUCCESSORS.unary(n,row,source,result,generator,typed_relu_reference,'"+family+"',operation))\n            else:"
    replace(before,after)
    if family=='wide_neg':
        before="        refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))\n        n.check('I64/F64 requires-grad factory remains an explicit boundary',refused,5);controls+=1"
        after="        if spec['input']['dtype']==4:\n            CONTROL_SUCCESSORS.native_leaf(n,row,source,result,generator,typed_relu_reference,factory_packet)\n            native_leaf_controls+=1\n        else:\n            refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))\n            n.check('I64 requires-grad factory remains an explicit boundary',refused,5)\n        controls+=1"
        replace(before,after)
    replace('allocation_control=allocation,typed_relu_successors=typed_relu_successors)',
            'allocation_control=allocation,typed_relu_successors=typed_relu_successors,\n        explicit_unary_successors=unary_successors,native_F64_leaf_structure_controls=native_leaf_controls)')
    replace('heptatorch.'+family.replace('_','-')+'.native-observation.v2',
            'heptatorch.'+family.replace('_','-')+'.unified2662.unary-and-leaf-successor.v1',2)
    inverse=text
    for row in reversed(edits):
        need(inverse.count(row['after'])==row['count'],'every inverse edit count')
        inverse=inverse.replace(row['after'],row['before'])
    need(inverse.encode()==raw,'whole original driver recovered byte for byte')
    derived=text.encode();current=definitions(derived)
    need(set(current)==set(defs),'whole original function and class population')
    changed=[name for name in defs if current[name]!=defs[name]]
    need(set(changed)=={'module','factory_packet','compare','qualify','main'},'only declared admission and control changes')
    need(current['Observer']==defs['Observer'] and current['read_reference']==defs['read_reference'],
         'original Observer and full actual reference reader are byte-identical')
    start=defs['compare'].index(b'    spec=row');end=defs['compare'].index(b'    controls=0')
    need(defs['compare'][start:end]==current['compare'][start:current['compare'].index(b'    controls=0')],
         'every original negation numerical, geometry, identity and Owner predicate retained')
    return derived,dict(schema='heptatorch.negation-unified2662.source-inverse.v1',family=family,cases=COUNTS[family],
        original=identity(raw),derived=identity(derived),edits=edits,whole_original_inverse=True,changed_definitions=changed,
        original_negation_expected_values_and_Owner_predicates_unchanged=True,original_Observer_and_actual_reference_reader_unchanged=True,
        actual_shared_ReLU776_reference_required=True,actual_shared_unary15_reference_required=True,
        explicit_unary_slots=10 if family=='half_neg' else 5,native_F64_leaf_structure_slots=int(family=='wide_neg'),
        F64_leaf_Torch_numerical_compatibility_claimed=False,protocol_control_slots=46,actual_allocation_controls=2,
        original_unknown_opcode=125,successor_unknown_opcode=(1<<64)-1,original_failures_reclassified=False,
        previous_image_PASS_transferred=False)
