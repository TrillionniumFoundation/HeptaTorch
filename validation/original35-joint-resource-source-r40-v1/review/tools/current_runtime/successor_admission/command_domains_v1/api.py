"""Explicit source-only successor for the two unchanged original command gates."""
from pathlib import Path
import ast,hashlib,json,sys,types

HERE=Path(__file__).resolve().parent
PREFIX='_heptatorch_original_command_v1_'
ACTUAL='891aff8766f2bf9d65f8db2fd2fc09a1013a2b74b34c18cff93b007e8d504782'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
OLD_HELPER='330e06e05dd5e09a5b642426e5aae3bfc05bbb66099dc172bb031e3a0d41679f'
ORDER=('common', 'guard', 'lemmas', 'current_delta', 'lookup', 'leaf', 'rank', 'argument', 'graph_delta', 'current_argument', 'prefix', 'unary_delta', 'command_prelude', 'current_prefix', 'publish', 'predicates', 'current_audit', 'audit', 'binary', 'entry', 'current_to', 'current_binary', 'current_audit_counters', 'current_audit_private', 'current_audit_effects', 'current_audit_view', 'current_audit_structure', 'current_audit_status', 'current_audit_controls', 'current_audit_complete')

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError('original command source domain: '+message)

def load(bind=None,bridge=None):
    def read(path,pin=None):
        path=Path(path).absolute();raw=bind(path,pin)if bind else path.read_bytes()
        need(pin is None or sha(raw)==pin,'complete source member '+str(path));return raw
    index=json.loads(read(HERE/'source-lock.json'))
    need(index['schema']=='heptatorch.original-command.complete-source.v1','explicit frozen source inventory')
    files=index['files'];need(len(files)==index['file_count'],'complete source member denominator')
    contents={}
    for name,row in files.items():
        p=Path(name);need(not p.is_absolute()and'..'not in p.parts,'relative source member')
        raw=read(HERE/p,row['sha256']);need(len(raw)==row['bytes']and(HERE/p).stat().st_mode&511==row['mode'],'complete source bytes and mode')
        contents[name]=raw
    bridge_inverse=json.loads(contents['bridge-inverse.json'])
    need(contents['bridge.py']==contents['basis/command_routes.py']+bytes.fromhex(bridge_inverse['appended_suffix_hex']),'entire original helper plus only the explicit dispatcher suffix')
    ledger=json.loads(contents['derivations.json'])
    for row in ledger['files']:
        original=contents[row['original']];derived=contents[row['derived']]
        if 'edits'in row:
            inverse=derived
            for edit in reversed(row['edits']):
                at=edit['new_offset'];before,after=bytes.fromhex(edit['before_hex']),bytes.fromhex(edit['after_hex'])
                need(inverse[at:at+len(after)]==after,'complete source inverse anchor')
                inverse=inverse[:at]+before+inverse[at+len(after):]
            need(inverse==original,'entire development-source inverse')
        else:
            def function(raw):
                text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='argument_domain']
                need(len(nodes)==1,'one original complete argument proof');return ast.get_source_segment(text,nodes[0])+'\n'
            need(function(original)==row['unchanged_function_ast'],'original entire argument function retained')
            need(function(original).replace('from command_domain_lemmas_v1 import ','from '+PREFIX+'lemmas import ')==function(derived),
                 'entire argument proof changed only by explicit package import binding')
    modules={}
    for name in ORDER:
        module=types.ModuleType(PREFIX+name);module.__file__=str(HERE/(name+'.py'));sys.modules[module.__name__]=module
        exec(compile(contents[name+'.py'],module.__file__,'exec',dont_inherit=True,optimize=0),module.__dict__);modules[name]=module
    raw=contents['basis/command_routes.py'];need(sha(raw)==OLD_HELPER,'whole original route helper and all its assertions')
    C=types.ModuleType(PREFIX+'original_routes');C.__file__=str(bridge or HERE.parent/'command_routes.py');sys.modules[C.__name__]=C
    exec(compile(raw,C.__file__,'exec',dont_inherit=True,optimize=0),C.__dict__)
    G=modules['guard'].derive(contents['basis/bounded_guard.py'],HERE/'basis/bounded_guard.py')
    return modules,C,G,contents

def core_command(a,h,C,G):
    name='softmin_protocol_previous_command';body=a[name]
    normalized=body.replace(('fn '+name+'(').encode(),b'fn command(',1)
    after=b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
    before=b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
    need(normalized.count(after)==1,'one entire current publication call')
    ancestor=normalized.replace(after,before,1);old=C.command_guard(ancestor,h['command'])
    # Follow every incoming SSA identity for the added publication opcode.
    _,blocks=C.blocks(body);incoming={label:[]for label in blocks}
    for label,row in blocks.items():
        edge=G.EDGE.fullmatch(row['lines'][-1])
        if edge:
            pairs=[(edge[1],edge[2])]if edge[1]else[(edge[4],edge[5]),(edge[6],edge[7])]
            for target,spelling in pairs:incoming[target].append((label,spelling.split(',')if spelling else[]))
    seen=set();origins=[]
    def origin(label,value):
        key=(label,value)
        if key in seen:return
        seen.add(key);row=blocks[label]
        if value in row['params']:
            position=row['params'].index(value);need(incoming[label],'no unconstrained original entry argument is an opcode')
            for predecessor,args in incoming[label]:need(len(args)==len(row['params']),'full CFG argument arity');origin(predecessor,args[position])
        else:
            matches=[line for line in row['lines']if line.startswith('  '+value+':')]
            need(matches==['  v6:u64 = call(v0,v3) {"function":"getr"}\n']and label=='b0',
                 'all original publication opcode paths originate in the full64 original request word')
            origins.append((label,value))
    origin('b122','v1920');need(origins,'reachable original request opcode origin')
    return dict(actual_body_sha256=sha(body),explicit_alias_inverse=[name,'command'],
      publication_call_inverse=dict(actual=after.decode(),original=before.decode()),
      complete_old_guard_after_explicit_publication_inverse=old,all_publication_opcode_identity_edges=[list(x)for x in sorted(seen)],
      actual_compiled_body_unchanged=True,publication_semantics_require_separate_complete_proof=True)

def prove(source,canonical,group,bind=None,bridge=None):
    need(group in('asstrided16','resource7'),'unchanged original command group')
    need(sha(source)==ACTUAL and sha(canonical)==CANONICAL,'whole actual retained3950 and historical800 source identities')
    M,C,G,contents=load(bind,bridge);a,h=C.functions(source),C.functions(canonical)
    need(len(a)==3950 and len(h)==800,'whole source function denominators')
    unchanged=('getr','getw','dptr','scalar_peek_resolved','so_uget','tensor_dtype','typed_command','typed_fill')
    need(all(a[n]==h[n]for n in unchanged),'all other whole original lookup and typed bodies unchanged')
    lookup=M['lookup'].prove(a,h,G);argument=M['current_argument'].prove(a,h,G,contents)
    prefix=M['current_prefix'].prove(a,h,G,contents);publication=M['publish'].prove(a,h,G);entry=M['entry'].prove(a,h,G,C)
    command=core_command(a,h,C,G)
    route=dict(schema='heptatorch.original-command.complete-retained3950-domain.v1',domain=group,
      source_sha256=sha(source),functions=len(a),canonical_source_sha256=sha(canonical),
      actual_entry_sha256=sha(a['entry']),actual_command_sha256=sha(a['command']),
      actual_to_command_sha256=sha(a['to_command']),actual_predicate_command_sha256=sha(a['predicate_command']),
      entry_guard=entry,command_guard=command,actual_command_prefix=prefix,
      full_lookup_proof=lookup,full_argument_proof=argument,full_publication_proof=publication,
      predicate_delegations=C.predicate_routes(a),to_command_delegations=M['current_to'].prove(a,h,C),
      retained_logical_dispatch=C.logical_previous_route(a,h),
      unchanged_actual_helper_bodies={n:sha(a[n])for n in unchanged},
      all_declared_guards_and_delegations_verified=True,historical_body_substituted_for_actual_body=False,
      original_numeric_resource_and_owner_recipes_must_execute=True,native_execution_performed=False,
      Torch_executed=False,runtime_qualification_transferred=False)
    if group=='resource7':
        predicates=M['current_audit'].prove(a,h,G,contents)
        route['resource_specific_source_proofs']=dict(binary=M['current_binary'].prove(a,h,G,C,contents),
          audit=M['current_audit_complete'].prove(a,h,G,C,contents,M,HERE.parent,sha(source),sha(canonical),predicates,bind),
          owner=C.original_owner_offset_path(a,h))
    return route

def original_command_route(bind,bridge,group):
    _,C,_,_=load(bind,bridge);rt=C.runtime(bind)
    source=rt.actual_source(bind);canonical,inverse=rt.restore_canonical(source,bind)
    result=prove(source,canonical,group,bind,bridge)
    result['actual_current_source_inverse']=inverse
    return result

def resource_original_domain(bind,bridge):
    _,C,_,_=load(bind,bridge);rt=C.runtime(bind)
    source=rt.actual_source(bind);canonical,inverse=rt.restore_canonical(source,bind)
    actual,historical=C.functions(source),C.functions(canonical)
    helper_path=C.HERE.parent/'fusion_resource_transition.py';raw=rt.read(helper_path,bind=bind)
    helper=types.ModuleType(PREFIX+'complete_original_resource_paths');helper.__file__=str(helper_path)
    exec(compile(raw,str(helper_path),'exec',dont_inherit=True,optimize=0),helper.__dict__)
    historical_proof=helper.prove(canonical,bind)
    route=prove(source,canonical,'resource7',bind,bridge);specific=route['resource_specific_source_proofs']
    changed=('command_argument','dtype_audit','to_command','typed_command','typed_fill')
    need(tuple(historical_proof['changed_R4_obligations'])==changed,'all five complete original R4 obligations')
    obligations={}
    for name in changed:
        old=historical_proof['obligations'][name]
        if name=='command_argument':
            need(route['full_argument_proof']['cases']==8568 and route['full_argument_proof']['numerical_execution']is False,
                 'complete unchanged original argument-domain partition remains required')
        elif name!='to_command':need(actual[name]==historical[name],'complete actual original R4 wrapper remains exact: '+name)
        obligations[name]=dict(name=name,original_sha256=old['original_sha256'],
          actual_sha256=sha(actual[name]),actual_bytes=len(actual[name]),conditional_dtype_domain=[0,1,2,3],
          canonical800_historical_obligation=old,canonical800_body_sha256=sha(historical[name]),
          relation='complete actual original-domain proof and explicitly retained canonical obligation',
          historical_body_substituted_for_actual_body=False)
    return dict(schema='heptatorch.canonical-current.actual-resource7-source-paths.v1',
      source_sha256=sha(source),functions=len(actual),actual_current_source_inverse=inverse,
      canonical800_source_paths=historical_proof,actual_original_command_route=route,
      actual_owner_offset_route=specific['owner'],actual_binary_original_domain_route=specific['binary'],
      actual_dtype_audit_original_domain=specific['audit'],changed_R4_obligations=list(changed),obligations=obligations,
      original_dtype_domain=[0,1,2,3],original_resource_requests_must_exclude_unary_opcode=3,
      original_numeric_or_resource_assertions_modified=False,historical_bodies_substituted_for_actual_bodies=False,
      native_executed=False,Torch_executed=False,runtime_qualification_transferred=False)
