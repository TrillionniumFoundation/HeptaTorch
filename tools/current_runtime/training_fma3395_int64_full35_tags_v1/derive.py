import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

TASK = Path('/tmp/HeptaTorch-I64-full35-next-v1')
ROOT = TASK / 'repository'
REL = 'tools/current_runtime/training_fma3395_int64_full35_tags_v1'
DEST = ROOT / REL
sha = lambda b: hashlib.sha256(b).hexdigest()
enc = lambda o: (json.dumps(o, indent=2, sort_keys=True) + '\n').encode()

def write(name, raw):
    p = DEST / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        assert p.read_bytes() == raw, name
    else:
        p.write_bytes(raw)
    p.chmod(0o644)

def fn(raw, name):
    n, = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])

def derive(raw, edits):
    after = raw
    for row in edits:
        a, b = row['before'].encode(), row['after'].encode()
        assert after.count(a) == row['count'] == 1 and b not in after, row['label']
        after = after.replace(a, b, 1)
    restored = after
    for row in reversed(edits):
        a, b = row['before'].encode(), row['after'].encode()
        assert restored.count(b) == 1, row['label']
        restored = restored.replace(b, a, 1)
    assert restored == raw
    compile(after, '<whole-derived-source>', 'exec', dont_inherit=True, optimize=0)
    return after, dict(before_bytes=len(raw), before_sha256=sha(raw), after_bytes=len(after),
                      after_sha256=sha(after), edits=edits, whole_original_restored=True)

basis = (TASK / 'owner-tags/basis-observer.py').read_bytes()
assert len(basis) == 17827 and sha(basis) == 'fc54db55e73d75e89c20336c379b0c7aac722f498fffc88d3e6c8af308110770'
helper_path = DEST / 'source_tags.py'
helper = helper_path.read_bytes()
placeholder = b'REPLACE_ORIGINAL_TAG_FUNCTION_SHA'
if placeholder in helper:
    helper = helper.replace(placeholder, sha(fn(basis, 'source_tag')).encode())
    helper_path.write_bytes(helper)
helper_path.chmod(0o644)
capture = (TASK / 'owner-tags/complete-inputs.json').read_bytes()
assert sha(capture) == 'a34cda586d06c1535fed7b168655bce632fe5322c33f671ca8de3f45d2b643f8'
write('complete-inputs.json', capture)
write('basis-observer.py', basis)
helper_sha = sha(helper)
edits = [dict(label='original magic reader through entire proved actual read-only checker wrapper', count=1,
    before='    state = source_tag(bodies, "init_state", "state_header")\n    backing = source_tag(bodies, "so_state_init", "so_state_header")\n',
    after='    state_header_helper_path = ROOT / "'+REL+'/source_tags.py"\n'
          '    inputs.bind(state_header_helper_path, "'+helper_sha+'")\n'
          '    state_header_helper = load(state_header_helper_path, "actual_state_header_format_domain")\n'
          '    state, backing, state_header_format_proof = state_header_helper.checked_tags(\n'
          '        build, bodies, directory, inputs, source_tag, __file__)\n'),
    dict(label='record complete actual wrapper proof alongside original full Owner adaptation', count=1,
    before='        decoder_edits=edits, decoder_original_ast_sha256=sha(original_ast.encode()),\n',
    after='        decoder_edits=edits, decoder_original_ast_sha256=sha(original_ast.encode()),\n'
          '        complete_actual_state_header_format_proof=state_header_format_proof,\n'),
    dict(label='include the whole actual checker helper and capture in original dependency census', count=1,
    before='                "current_actual_build": directory / "build.json"}\n',
    after='                "current_actual_build": directory / "build.json",\n'
          '                "actual_state_header_format_helper": state_header_helper_path,\n'
          '                "actual_state_header_format_capture": state_header_helper_path.with_name("complete-inputs.json")}\n')]
observer, observer_proof = derive(basis, edits)
assert fn(observer, 'source_tag') == fn(basis, 'source_tag')
write('prepared-observer.py', observer)
write('observer-inverse.json', enc(observer_proof))

spec = importlib.util.spec_from_file_location('actual_owner_tag_proof', helper_path)
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
captured = json.loads(capture)
bodies = {k:v['body'].encode() for k,v in captured['selected_bodies'].items()}
proof = module.prove(bodies, captured)
scope = {'re': __import__('re'), 'require': module.need}
exec(compile(fn(basis, 'source_tag'), '<unchanged-original-source-tag>', 'exec'), scope)
try:
    scope['source_tag'](bodies, 'init_state', 'state_header')
except ValueError as e:
    old_failure = str(e)
else:
    raise AssertionError('must retain the real old source-tag failure')
state = scope['source_tag'](bodies, 'init_state', 'ua2019_state_header')
backing = scope['source_tag'](bodies, 'so_state_init', 'so_state_header')
controls=[]
for label, name, a, b in [
    ('wrong_public_callee','state_header',b'ua2019_state_header',b'so_state_header'),
    ('reject_bypass','state_header',b'previous(v1)',b'empty()'),
    ('wrong_family','state_header',b'{"value":217}',b'{"value":218}'),
    ('wrong_original_magic','ua2019_state_header',b'3616483195992888392',b'3616483195992888393'),
    ('wrong_producer_magic','init_state',b'3616483195992888392',b'3616483195992888393'),
    ('callee_write','getw',b'buffer.load',b'buffer.store'),
    ('dropped_closure','so_state_size',b'so_data_base',b'so_slot_at')]:
    bad = dict(bodies); assert a in bad[name]; bad[name] = bad[name].replace(a,b,1)
    try: module.prove(bad, captured)
    except ValueError as e: controls.append(dict(label=label, rejected=True, error=str(e)))
    else: raise AssertionError(label)
bad = dict(captured); bad['source'] = dict(bad['source'], sha256='0'*64)
try: module.prove(bodies,bad)
except ValueError as e: controls.append(dict(label='wrong_full_source_identity', rejected=True,error=str(e)))
else: raise AssertionError('wrong identity')

old_preparer=(ROOT/'tools/current_runtime/training_fma3395_int64_full35_tools_v1/prepare_execution.py').read_bytes()
assert len(old_preparer)==58005 and sha(old_preparer)=='dd46b572620ae41bd0494129da5d7717672a4702659020ac1d2bee6a1390a45b'
write('basis-prepare_execution.py', old_preparer)
pins={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in [('source_tags.py',helper),('complete-inputs.json',capture),('observer-inverse.json',enc(observer_proof))]}
addition='''    # Preserve every original format check through the complete actual read-only wrapper.
    state_header_helper_inputs = json.loads(PINS_LITERAL)
    state_header_helper_raw = {}
    for name, expected in sorted(state_header_helper_inputs.items()):
        relative = "PACKAGE/" + name
        need(relative not in originals and relative not in extra_files,
             "independent state-header proof is additive to every original observer")
        raw = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"], "entire state-header format proof input")
        extra_files[relative] = raw
        state_header_helper_raw[name] = raw
    state_header_observer_before = derived[CONSTRUCTOR_OBSERVER]
    state_header_observer_inverse = json.loads(state_header_helper_raw["observer-inverse.json"])
    need(sha(state_header_observer_before) == state_header_observer_inverse["before_sha256"]
         and len(state_header_observer_before) == state_header_observer_inverse["before_bytes"],
         "the entire already-adapted original observer is the exact prior source")
    state_header_observer_after, state_header_observer_proof = edits(rewrite, state_header_observer_before,
        [(row["label"], row["before"], row["after"]) for row in state_header_observer_inverse["edits"]])
    need(sha(state_header_observer_after) == state_header_observer_inverse["after_sha256"]
         and len(state_header_observer_after) == state_header_observer_inverse["after_bytes"]
         and records["files"][CONSTRUCTOR_OBSERVER]["derived_sha256"] == sha(state_header_observer_before),
         "whole original206 ledger and entire observer tag adapter independently agree")
    derived[CONSTRUCTOR_OBSERVER] = state_header_observer_after
    records["files"][CONSTRUCTOR_OBSERVER]["derived_sha256"] = sha(state_header_observer_after)
    records["files"][CONSTRUCTOR_OBSERVER]["stages"].append(state_header_observer_proof)
'''.replace('PINS_LITERAL',repr(json.dumps(pins,separators=(',',':'),sort_keys=True))).replace('PACKAGE',REL)
preparer, preparer_proof=derive(old_preparer,[dict(label='add whole actual-state-header proof before unchanged full206 inverse verifier',count=1,
    before='    preparer.verify_derivations(originals, derived, records)\n',after=addition+'    preparer.verify_derivations(originals, derived, records)\n'),
    dict(label='retain complete independent state-header derivation in the original preparation receipt',count=1,
    before='    report["complete_independent_generator_tool_source_inverse"] = generator_tool_proof\n',
    after='    report["complete_independent_generator_tool_source_inverse"] = generator_tool_proof\n'
          '    report["complete_actual_state_header_observer_inverse"] = state_header_observer_proof\n')])
write('prepare_execution.py',preparer)
write('prepare-inverse.json',enc(preparer_proof))
result=dict(schema='heptatorch.actual-state-header-source-preflight.v1',status='PASS_SOURCE_ONLY',
    full_symbolic_domain=proof, original_tag_failure_preserved=old_failure,
    original_complete_tag_reader_sha256=sha(fn(basis,'source_tag')),actual_original_reader_tags=dict(state=state.decode(),backing=backing.decode()),
    observer_whole_inverse=observer_proof,preparer_whole_inverse=preparer_proof,
    corruption_controls=controls,Torch_executed=False,native_executed=False,
    original206_or33_executed=False,qualification_transferred=False)
write('evidence/source-v1/result.json',enc(result))
print(json.dumps(dict(status=result['status'],partitions=len(proof['full_u64_equality_partitions']),controls=len(controls),observer=dict(bytes=len(observer),sha256=sha(observer)),preparer=dict(bytes=len(preparer),sha256=sha(preparer)),tags=result['actual_original_reader_tags']),sort_keys=True))
