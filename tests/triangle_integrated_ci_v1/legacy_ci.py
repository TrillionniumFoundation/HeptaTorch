#!/usr/bin/env python3
"""Run the complete original2305 CI reader with exact common2322 image admission."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'triangle_captured_training_v1/ci_qualification.py'
ORIGINAL_SHA = '6f71f178bd420fd1df10956c342ab341b38cfe00bb55b54079cb4ba0fb10cc22'
SPEC_SHA = '12d62d255dab3b4721935acca16d0d3373636b024fa9e9c48217034e3757ceeb'
HELPER_SHA = 'c6a92190f154bccdafdb578dc5eafde3667f9a9862a4b0992d8a10be273eddee'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def derive():
    original = ORIGINAL.read_bytes()
    raw_spec = (HERE / 'legacy-edits.json').read_bytes()
    helper = (HERE / 'legacy_build.py').read_bytes()
    need(sha(original) == ORIGINAL_SHA and sha(raw_spec) == SPEC_SHA and sha(helper) == HELPER_SHA,
         'entire frozen original CI reader, exact edit list and complete new build admission')
    spec = json.loads(raw_spec)
    need(spec['parent_bytes'] == len(original) and spec['parent_sha256'] == ORIGINAL_SHA,
         'exact complete original reader identity')
    source = original
    for edit in spec['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(source.count(old) == edit['count'] and new not in source,
             'bounded complete admission edit: ' + edit['name'])
        source = source.replace(old, new)
    inverse = source
    for edit in reversed(spec['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(inverse.count(new) == edit['count'], 'exact original inverse: ' + edit['name'])
        inverse = inverse.replace(new, old)
    need(inverse == original and len(source) == spec['derived_bytes'] and sha(source) == spec['derived_sha256'],
         'every original byte is recovered by the full inverse')
    def methods(raw):
        text = raw.decode()
        node = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == 'Reader')
        return {n.name: ast.get_source_segment(text, n) for n in node.body if isinstance(n, ast.FunctionDef)}
    before, after = methods(original), methods(source)
    unchanged = sorted(set(before) - {'build', 'common_build', 'training'})
    need(set(before) == set(after) and all(before[name] == after[name] for name in unchanged),
         'all complete original reference, triangle, resource and private-custody predicates unchanged')
    need(before['common_build'].replace('functions=2305', 'functions=2322') == after['common_build'],
         'only the exact admitted image count changes in common_build')
    source_admission = next(e for e in spec['edits'] if e['name'] == 'retain-original-lock-source-identity')
    need(before['training'].replace(source_admission['before'], source_admission['after']) == after['training'],
         'all original training numeric, None, exception, Owner and replay predicates unchanged')
    need(ORIGINAL.read_bytes() == original and (HERE / 'legacy-edits.json').read_bytes() == raw_spec
         and (HERE / 'legacy_build.py').read_bytes() == helper, 'all complete derivation inputs unchanged')
    proof = dict(schema=spec['schema'], original=dict(bytes=len(original), sha256=ORIGINAL_SHA),
        derived=dict(bytes=len(source), sha256=sha(source)), complete_original_inverse=True,
        specification_sha256=SPEC_SHA, new_build_admission_sha256=HELPER_SHA,
        unchanged_complete_reader_methods=unchanged,
        original_training_source_lock_retained=True, original_numeric_owner_exception_predicates_unchanged=True,
        original_producers_modified=False, native_executed=False, torch_executed=False)
    return source, proof

source, proof = derive()
spec = importlib.util.spec_from_file_location('integrated_complete_legacy_build', HERE / 'legacy_build.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
namespace = dict(__name__='heptatorch_integrated_legacy_ci', __file__=str(HERE / 'legacy_ci.py'),
    INTEGRATED_BUILD=helper.bind, INTEGRATED_DERIVATION=proof,
    INTEGRATED_INPUTS=(ORIGINAL, HERE / 'legacy_ci.py', HERE / 'legacy_build.py', HERE / 'legacy-edits.json'))
exec(compile(source, str(HERE / 'derived-legacy-ci.py'), 'exec'), namespace)
Reader = namespace['Reader']
main = namespace['main']

if __name__ == '__main__':
    main()
