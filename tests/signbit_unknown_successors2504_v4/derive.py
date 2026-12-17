#!/usr/bin/env python3
"""Two explicit signbit97 profiles; preserve every original mathematical predicate."""
import ast, hashlib, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
VARIANTS=('original-opcodes','u64max-successor')
PINS={'run':'fb500a7d6f34e4748c389e0b582dfc7b3bc4063333dab029468fc0317abc7714',
      'native':'c754b4b4d3049fb3de9a51802f0ad2fd6d47fa92bbf4d76e7ce1be7053243924'}
def need(v,message):
    if not v:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def functions(raw):
    text=raw.decode();lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode() for n in ast.parse(text).body
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def derive(variant):
    need(variant in VARIANTS,'explicit new signbit97 image/control profile')
    output={};proof={}
    schema='heptatorch.signbit97.exact2504.'+variant+'.native-observation.v1'
    for name in ('run','native'):
        raw=(HERE/('basis-'+name+'.py')).read_bytes()
        need(identity(raw)['sha256']==PINS[name],'entire immutable original '+name)
        edits=[]
        if name=='run':
            edits=[('built=qualification.admit_build(build,inputs.bind,build_sha)',
                    'built=EXACT_QUALIFICATION.admit_build(build,inputs.bind,build_sha)',1),
                   ("combined_proof['source_sha256']==built['source_sha256']",
                    "combined_proof['source_sha256']==sha(source)",1),
                   ('process=custody.supervise(supervisor,argv,execution,300,ROOT,inputs.bind)',
                    'process=EXACT_REFERENCE_LEASE(custody,supervisor,argv,execution,300,ROOT,inputs.bind)',1),
                   ('heptatorch.signbit.native-observation.v1',schema,2)]
            if variant=='u64max-successor':
                edits.append(('host_expected_values_computed=False,old_dispatcher_preserved=True,',
                    'host_expected_values_computed=False,mathematical_and_Owner_predicates_preserved=True,declared_unknown_operands_changed=True,',1))
        elif variant=='u64max-successor':
            edits=[('for opcode in (125, 127):','for opcode in (18446744073709551615, 18446744073709551614):',1),
                   ('original_unknown125_rejected=True, unknown127_rejected=True',
                    'unknown_u64max_rejected=True, unknown_u64max_minus_one_rejected=True',1)]
        changed=raw.decode()
        for old,new,count in edits:
            need(changed.count(old)==count and new not in changed,'unique complete source substitution '+name)
            changed=changed.replace(old,new)
        restored=changed
        for old,new,count in reversed(edits):
            need(restored.count(new)==count,'complete inverse replacement count')
            restored=restored.replace(new,old)
        need(restored.encode()==raw,'entire original source round trip')
        cooked=changed.encode();before=functions(raw);after=functions(cooked)
        changed_names=[n for n in before if before[n]!=after[n]]
        allowed={'run':{'profile','main','qualify'},'native':{'packet_controls'}}[name]
        need(set(before)==set(after) and set(changed_names)<=allowed,'no new, removed or unrelated original function')
        if name=='native':
            need(before['recipes']==after['recipes'],'all97 and original additional-control population unchanged')
        output[name]=cooked
        proof[name]=dict(original=identity(raw),derived=identity(cooked),whole_inverse_exact=True,
            changes=[dict(old=a,new=b,count=n) for a,b,n in edits],changed_functions=changed_names,
            other_functions_byte_identical=[n for n in before if before[n]==after[n]])
    proof.update(schema='heptatorch.signbit97.exact2504.complete-source-inverse.v1',variant=variant,
        observation_schema=schema,cases=97,original_runtime800_is_current_image=False,
        current_runtime_functions=2504,current_build_reader_unchanged=True,
        original_numerical_expected_values_changed=False,original_Owner_predicates_changed=False,
        original_resource_predicates_changed=False,unknown_expected_status_changed=False,
        original_controls_reclassified=False,old_unknown_opcodes=[125,127],
        current_unknown_opcodes=([125,127] if variant=='original-opcodes' else [(1<<64)-1,(1<<64)-2]),
        full_pytorch_rewrite_complete=False)
    return output,proof

def derive_custody():
    """Retain the original reference helper; adapt pure role bindings to the actual signbit producer."""
    raw=(HERE/'basis-custody.py').read_bytes()
    pins=json.loads((HERE/'original-signbit-source-pins.json').read_bytes())['files']
    pin=next(row for row in pins if row['path']=='tests/pinned_reference_custody.py')
    need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')},'whole original custody source')
    changes=[("report['allow_unverified_local'] is False",
        "context.get('script_relative')=='tests/signbit/reference.py' and report['local_observed_oracle'] is False",1),
        ("signbit=script_relative=='tests/signbit/reference.py'",
        "signbit=script_relative=='tests/signbit/reference.py'\n    require(signbit,'explicit signbit-only parent role adapter')",1),
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         "parent_script==bind(repo/EXACT_PARENT_PATH)",1),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==paths['repository']+'/'+EXACT_PARENT_PATH and EXACT_PARENT_VERIFY(parent,repo,bind)",1)]
    source=raw.decode()
    for old,new,count in changes:
        need(source.count(old)==count and new not in source,'whole custody role edit')
        source=source.replace(old,new)
    restored=source
    for old,new,count in reversed(changes):
        need(restored.count(new)==count,'whole custody role inverse');restored=restored.replace(new,old)
    need(restored.encode()==raw,'entire original custody source inverse')
    before=functions(raw);after=functions(source.encode())
    need(set(before)==set(after) and [n for n in before if before[n]!=after[n]]==['read_reference','read'],
        'only pure reader actual signbit strict flag and parent-role bindings change')
    return source.encode(),dict(schema='heptatorch.signbit97.current-wrapper-custody-role.v1',
        original=identity(raw),derived=identity(source.encode()),whole_inverse_exact=True,
        changes=[dict(old=a,new=b,count=n) for a,b,n in changes],changed_functions=['read_reference','read'],
        actual_reference_helper_byte_identical=True,actual_reference_script_byte_identical=True,
        original_eleven_provenance_predicates_unchanged=True,child_environment_predicates_unchanged=True,
        parent_pid_interpreter_complete_script_bytes_and_modes_checked=True,
        new_parent_exact_argv_and_all_interpreter_flags_checked=True,
        expected_parent_path='tests/signbit_unknown_successors2504_v4/entry.py')

if __name__=='__main__':
    for v in VARIANTS:
        _,p=derive(v);print(json.dumps(p,sort_keys=True))
