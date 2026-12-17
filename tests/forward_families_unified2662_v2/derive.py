"""Whole-source inverses for five original families with exact2662 build admission."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
FAMILIES=('forward_nograd','join_forward','spatial_forward','indexed_f32','typed_index_select')
PARENT_PATH='tests/forward_families_unified2662_v2/entry.py'
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def functions(raw):
    source=raw.decode();lines=source.splitlines(keepends=True)
    return {node.name:''.join(lines[node.lineno-1:node.end_lineno]).encode() for node in ast.parse(source).body
        if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}
def apply(raw,changes):
    source=raw.decode()
    for before,after,count in changes:
        need(source.count(before)==count and after not in source,'unique complete source substitution')
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(changes):
        need(inverse.count(after)==count,'whole inverse cardinality');inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,'entire original source inverse')
    derived=source.encode();ast.parse(derived)
    return derived,dict(original=identity(raw),derived=identity(derived),whole_inverse_equal=True,
        edits=[dict(before=a,after=b,count=n) for a,b,n in changes])
def derive(family):
    need(family in FAMILIES,'fixed five-family population')
    lock=json.loads((HERE/'source-lock.json').read_bytes());fixed=lock['families'][family]
    result={};proof={};schema='heptatorch.'+family.replace('_','-')+'.unified2662-u64max.native.v1'
    for role,pin in fixed['files'].items():
        raw=(HERE/pin['local_name']).read_bytes();need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')},'complete original '+family+' '+role)
        original=functions(raw);changes=[]
        if role=='run':
            changes.extend([(original['profile'].decode(),
                'def profile(repository,build,build_sha,inputs):\n    return EXACT_BUILD_PROFILE(repository,build,build_sha,inputs)',1),
                ('process=custody.supervise(supervisor,argv,execution,300,ROOT,inputs.bind)',
                 'process=EXACT_REFERENCE_LEASE(custody,supervisor,argv,execution,300,ROOT,inputs.bind)',1),
                ('heptatorch.'+family.replace('_','-')+'.native.v1',schema,2)])
            for before,after in (
                ('original_backward_functions_unchanged=True','original_backward_comparison_predicates_unchanged=True'),
                ('original_requires_grad_dispatch_preserved=True','original_requires_grad_requests_and_predicates_preserved=True'),
                ('original_f32_ad_function_preserved=True','original_f32_ad_comparison_predicates_preserved=True')):
                if before in raw.decode():changes.append((before,after,1))
        if role=='native':
            suffix={'forward_nograd':'a','join_forward':'sources[0]','spatial_forward':'values[0]','indexed_f32':'a'}[family]
            changes.extend([('(125,n.wire.reference(1),0,0,0,0,0,0)','(18446744073709551615,n.wire.reference(1),0,0,0,0,0,0)',1),
                ('(125,'+suffix+')','(18446744073709551615,'+suffix+')',1)])
        elif family=='typed_index_select':
            changes.extend([("struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
                "struct.pack('<8Q',18446744073709551615,n.wire.reference(1),0,0,0,0,0,0)",1),
                ('(125,source)','(18446744073709551615,source)',1),
                ('(125,b)','(18446744073709551615,b)',1)])
        cooked,row=apply(raw,changes);after=functions(cooked)
        need(set(after)==set(original),'complete original function population')
        changed=[name for name in original if original[name]!=after[name]]
        allowed={'profile','main','qualify'} if role=='run' else {'transaction','controls'}
        if family=='typed_index_select':allowed|={'transaction','controls','original_bool_successor'}
        need(set(changed)<=allowed,'only declared admission, identity and unknown-suffix functions may differ')
        if 'recipes' in original:need(original['recipes']==after['recipes'],'entire original recipe population unchanged')
        row.update(changed_functions=changed,all_other_functions_byte_identical=[n for n in original if original[n]==after[n]])
        result[role]=cooked;proof[role]=row
    proof.update(schema='heptatorch.forward-families-unified2662.whole-source-inverse.v1',family=family,
        cases=fixed['cases'],sessions=fixed['sessions'],case_sha256=fixed['case_sha256'],observation_schema=schema,
        original_unknown_opcode=125,new_unknown_opcode=(1<<64)-1,unknown_expected_status_unchanged=True,
        original_numerical_predicates_unchanged=True,original_Owner_predicates_unchanged=True,
        original_resource_predicates_unchanged=True,old_800_function_source_is_current_image=False,
        current_complete_paired_build_reader_used=True,original_reference_producer_unchanged=True,
        original_125_controls_executed_in_this_successor=False,original_results_reclassified=False)
    return result,proof
def derive_custody(family):
    need(family in FAMILIES,'fixed reference role')
    lock=json.loads((HERE/'source-lock.json').read_bytes());raw=(HERE/'basis-custody.py').read_bytes()
    need(identity(raw)==lock['custody'],'complete original reference custody source')
    changes=[("signbit=script_relative=='tests/signbit/reference.py'",
        "signbit=script_relative=='tests/signbit/reference.py'\n    require(script_relative==EXACT_REFERENCE_PATH and allow is False and report['production_oracle_qualified'] is True,'exact strict family reference role')",1),
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         'parent_script==bind(repo/EXACT_PARENT_PATH)',1),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==paths['repository']+'/'+EXACT_PARENT_PATH and EXACT_PARENT_VERIFY(parent,repo,bind)",1)]
    cooked,proof=apply(raw,changes);before=functions(raw);after=functions(cooked)
    need(set(before)==set(after) and [n for n in before if before[n]!=after[n]]==['read'],'only original parent role adapter changes')
    need(before['read_reference']==after['read_reference'],'all eleven normalized core predicates unchanged')
    proof.update(family=family,changed_functions=['read'],normalized_core_reader_byte_identical=True,
        actual_reference_producer_and_helper_unchanged=True,exact_parent_source_argv_pid_flags_checked=True)
    return cooked,proof
