#!/usr/bin/env python3
"""Whole-source731 adapter for unchanged reused reference receipts on a new host."""
from pathlib import Path
import hashlib
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'tests/unified_isfinite_logical_not_v1/run.py'
ORIGINAL_SHA = '73aa31abd41b9a0b0361f49269ca1d6647519d995af7467dc7684ba654ce31df'
ORIGINAL_EFFECTIVE_SHA = '62e3d72e55ed6d76eac6af8461fc9a99e1ef0eeabece2b3feff3bf8f236e1337'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA, 'whole frozen common2671 native731 adapter')
original = load(ORIGINAL, 'hosted2671_whole_original731_gate')
portable = load(HERE / 'reference_portable.py', 'hosted2671_explicit_reference_mapping')
text = original.derived
need(sha(text.encode()) == ORIGINAL_EFFECTIVE_SHA, 'entire effective frozen731 source')
old_invocation = '''    s.need(process["argv"][1:] == ["-I", "-B", str(HERE / "reference.py"), "--output", str(directory.absolute())]
           and Path(process["argv"][0]).resolve() == Path(report["interpreter"]),
           "actual isolated collector invocation and interpreter")'''
new_invocation = '''    HOSTED_REFERENCE_CONTEXT["proof"] = HOSTED_VALIDATE_REFERENCE(process, report, directory, HERE, ROOT)'''
edits = [
    (old_invocation, new_invocation, 1),
    ('    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}',
     '    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n'
     '    names |= {str(path.relative_to(ROOT)) for path in HOSTED_SOURCE_PATHS()}', 1),
    ('dict(build=bound, sources=sources, initial_resources=initial_resources, derivations=',
     'dict(build=bound, sources=sources, initial_resources=initial_resources, hosted_reference_mapping=HOSTED_REFERENCE_CONTEXT["proof"], derivations=', 1),
]
derived = text
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, 'one explicit reference/path-custody adaptation')
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, 'one complete native731 inverse site')
    inverse = inverse.replace(after, before)
need(inverse == text, 'every original731 numerical, graph, Owner, OOM, rollback and EOF source byte restores')
DERIVATION = dict(schema='heptatorch.common2671.hosted731-reference-path-derivation.v1',
                  original_wrapper_sha256=ORIGINAL_SHA, original_effective_sha256=ORIGINAL_EFFECTIVE_SHA,
                  derived_effective_sha256=sha(derived.encode()), complete_original_source_inverse=True,
                  entire_original_execution_and_control_bodies_unchanged=True,
                  original_actual_reference_process_report_and_rows_unchanged=True,
                  historical_absolute_path_check_replaced_with_exact_capsule_mapping=True,
                  original_population_numerical_graph_Owner_OOM_EOF_predicates_unchanged=True,
                  fresh_Torch_reference_executed=False,
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
                  inherited_complete_derivation=original.DERIVATION)
REFERENCE_CONTEXT = {}
scope = dict(original.scope)
scope.update(__name__='hosted2671_complete_native731', DERIVATION=DERIVATION,
             HOSTED_REFERENCE_CONTEXT=REFERENCE_CONTEXT,
             HOSTED_VALIDATE_REFERENCE=portable.verify_original_invocation,
             HOSTED_SOURCE_PATHS=portable.source_paths)
exec(compile(derived, str(HERE / 'derived-native731.py'), 'exec'), scope)
read_reference, main = scope['read_reference'], scope['main']


if __name__ == '__main__':
    main()
