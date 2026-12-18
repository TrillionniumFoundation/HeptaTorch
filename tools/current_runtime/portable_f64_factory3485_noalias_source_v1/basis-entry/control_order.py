"""Deterministic DFS visitation only for the complete FE rejection controls.

The actual source admission still runs the original checker. A separate copy
for controls replaces one iteration expression and propagates its complete
source pin through the two unchanged loaders. No rejection predicate, output
comparison, exception text, or traceback is removed or normalized.
"""
import ast
import copy
from pathlib import Path

ORIGINAL_CONSUMERS={
    'common.py':{'bytes':7286,'sha256':'d6849fc78b0bce9861a4ac09863f208acc8a4745580eb8ad2d17de1401c236ec'},
    'source.py':{'bytes':19330,'sha256':'54a723f296c09ff64dbbd16b98a605d84a086142308cf63a8748e510c9f96814'},
    'layers.py':{'bytes':16043,'sha256':'84eddfd2b3da8fe602c3cb2e86c3756d165dd5cb248a395ae32d18a013f89f3f'},
}
CHECKER={'bytes':12760,'sha256':'2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51'}
FACTORY={'bytes':15231,'sha256':'ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956'}
OLD=b'        for target in edges[name]:\n'
NEW=b'        for target in sorted(edges[name]):\n'


def edit(K,raw,old,new,label):
    K.need(type(raw) is bytes and type(old) is bytes and type(new) is bytes and old!=new,
           'complete nonempty source edit')
    K.need(raw.count(old)==1,'one exact source edit: '+label)
    at=raw.index(old);derived=raw[:at]+new+raw[at+len(old):]
    K.need(derived[:at]+old+derived[at+len(new):]==raw,'entire one-edit inverse')
    return derived,dict(label=label,offset=at,before=old.decode(),after=new.decode())


def inverse(K,before,after,edits):
    current=after
    for row in reversed(edits):
        offset=row['offset'];old=row['before'].encode();new=row['after'].encode()
        K.need(type(offset) is int and offset>=0 and current[offset:offset+len(new)]==new,
               'entire exact reverse source span')
        current=current[:offset]+old+current[offset+len(new):]
    K.need(current==before,'entire original file reconstructed')
    return dict(original=K.pin(before),derived=K.pin(after),edits=edits,whole_inverse=True)


def function_bodies(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {node.name:''.join(lines[node.lineno-1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}


def checker_ast(K,before,after):
    tree=ast.parse(before);expected=copy.deepcopy(tree)
    functions=[node for node in expected.body if isinstance(node,ast.FunctionDef) and node.name=='check_calls']
    K.need(len(functions)==1,'one complete call checker')
    loops=[node for node in ast.walk(functions[0]) if isinstance(node,ast.For)
           and isinstance(node.target,ast.Name) and node.target.id=='target'
           and ast.dump(node.iter,include_attributes=False)=="Subscript(value=Name(id='edges', ctx=Load()), slice=Name(id='name', ctx=Load()), ctx=Load())"]
    K.need(len(loops)==1,'only one unordered adjacency loop')
    loops[0].iter=ast.Call(func=ast.Name(id='sorted',ctx=ast.Load()),args=[loops[0].iter],keywords=[])
    K.need(ast.dump(expected,include_attributes=False)==ast.dump(ast.parse(after),include_attributes=False),
           'only sorted adjacency iteration changes in the complete checker AST')
    K.need(before.count(b'\n')==after.count(b'\n'),'all original traceback line positions retained')
    left,right=function_bodies(before),function_bodies(after)
    K.need(set(left)==set(right) and [name for name in left if left[name]!=right[name]]==['check_calls'],
           'all other original checker functions remain whole and unchanged')
    # The complete AST equality above also fixes the root loop to source-order
    # dictionary iteration and retains every arity, external and cycle check.
    return dict(only_changed_function='check_calls',only_changed_expression='sorted(edges[name])',
        unchanged_complete_functions=sorted(set(left)-{'check_calls'}),
        original_root_dictionary_order_preserved=True,all_rejection_predicates_retained=True,
        original_traceback_line_positions_retained=True)


def pin_row(name,pin,spaced):
    if spaced:
        return ('    "'+name+'": {"bytes": '+str(pin['bytes'])+', "sha256": "'+pin['sha256']+'"},').encode()
    return ('    "'+name+'":{"bytes":'+str(pin['bytes'])+',"sha256":"'+pin['sha256']+'"},').encode()


def transform(K,originals):
    K.need(set(('basis-call-checker.py','basis-factory-source.py','static_gates.py'))<=set(originals),
           'all three complete checker and loader sources')
    checker=originals['basis-call-checker.py'];factory=originals['basis-factory-source.py']
    K.need(K.same(K.pin(checker),CHECKER) and K.same(K.pin(factory),FACTORY),'both fixed entire checker ancestors')
    changed,first=edit(K,checker,OLD,NEW,'deterministic adjacency visitation for controls only')
    ast_proof=checker_ast(K,checker,changed)
    new_factory,second=edit(K,factory,pin_row('basis-call-checker.py',CHECKER,False),
        pin_row('basis-call-checker.py',K.pin(changed),False),'complete derived checker pin')
    static=originals['static_gates.py'];new_static,third=edit(K,static,
        pin_row('basis-call-checker.py',CHECKER,True),pin_row('basis-call-checker.py',K.pin(changed),True),
        'independent derived checker pin')
    new_static,fourth=edit(K,new_static,pin_row('basis-factory-source.py',FACTORY,True),
        pin_row('basis-factory-source.py',K.pin(new_factory),True),'complete pin-propagating factory loader')
    K.need(function_bodies(factory)==function_bodies(new_factory)
        and function_bodies(static)==function_bodies(new_static),'all complete loader and predicate functions unchanged')
    replacements={'basis-call-checker.py':changed,'basis-factory-source.py':new_factory,'static_gates.py':new_static}
    proofs={name:inverse(K,originals[name],replacements[name],edits) for name,edits in (
        ('basis-call-checker.py',[first]),('basis-factory-source.py',[second]),('static_gates.py',[third,fourth]))}
    outputs=dict(originals,**replacements)
    return outputs,dict(schema='heptatorch.final3485.FE-controls-deterministic-DFS.whole-source-inverse.v1',
        original_inputs={name:K.pin(raw) for name,raw in originals.items()},
        derived_inputs={name:K.pin(raw) for name,raw in outputs.items()},changed_files=proofs,
        checker_AST=ast_proof,all_other_source_files_unchanged=True,controls_only=True,
        actual_source_admission_uses_original_checker=True,raw_outputs_normalized=False,
        old_control_report_relabelled=False,native_or_Torch_executed=False)


def derive(C,K,out,prepare=False):
    original=out/'fe-producer';target=out/'ordered-fe-controls-producer'
    original_rows=C.files(K,original,'fe',True)
    raw={name:K.read(original/name,row,0o644)[0] for name,row in original_rows.items()}
    outputs,proof=transform(K,raw)
    K.need(len(raw)==len(outputs)==33,'all thirty-three original and derived control sources')
    if prepare:
        K.need(not target.exists() and not target.is_symlink(),'fresh separate deterministic-control source root')
        target.mkdir()
        for name,data in outputs.items():K.save(target/name,data)
        K.save(out/'ordered-fe-controls-source-inverse.json',proof)
    rows=K.census(target);K.need(set(rows)==set(outputs),'complete derived control source population')
    for name,row in rows.items():K.need(K.read(target/name,row,0o644)[0]==outputs[name],'all complete control source bytes')
    K.need(K.same(K.parse_json(K.read(out/'ordered-fe-controls-source-inverse.json',mode=0o644)[0]),proof),
           'complete deterministic-control source inverse report')
    C.immutable(K,original_rows)
    return dict(original_inputs=original_rows,derived_inputs=rows,whole_source_inverse=proof)


def consumer_inverse(K,here):
    report=K.parse_json(K.read(here/'consumer-inverse.json',mode=0o644)[0])
    K.need(set(report['files'])==set(ORIGINAL_CONSUMERS),'all three explicitly derived consumer files')
    allowed={'common.py':{'bootstrap'},'source.py':{'prepare'},
             'layers.py':{'specifications','script_pin','complete'}}
    for name,want in ORIGINAL_CONSUMERS.items():
        before=K.read(here/('basis-v1-'+name),want,0o644)[0];after=K.read(here/name,mode=0o644)[0]
        proof=report['files'][name]
        K.need(K.same(inverse(K,before,after,proof['edits']),proof),'entire original consumer inverse')
        left,right=function_bodies(before),function_bodies(after)
        K.need(set(right)==set(left)|({'control_order'} if name=='layers.py' else set()),'complete original consumer functions retained')
        changed={n for n in left if left[n]!=right[n]}
        K.need(changed<=allowed[name],'only declared complete consumer functions change')
    K.need(report['original_output_comparison_unchanged'] is True and report['original_source_gates_unchanged'] is True,
           'original complete output comparison and actual source gates retained')
    return report
