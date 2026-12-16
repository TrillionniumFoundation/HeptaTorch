#!/usr/bin/env python3
"""Retain the entire original731 pure replay with the same explicit reference map."""
from pathlib import Path
import hashlib
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'tests/unified_isfinite_logical_not_v1/replay.py'
ORIGINAL_SHA = '5d2a7bbde280708e7022fe5ed04405e82d1cc7cd0bb5f84117e39943480acf34'
ORIGINAL_EFFECTIVE_SHA = '3d229225413138b0f5f41121fece311c044a2805f060da6016f9d8ac48661550'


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


def derive():
    need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA, 'whole frozen common2671 pure731 adapter')
    original = load(ORIGINAL, 'hosted2671_original_complete_pure731')
    text, previous_proof = original.derive()
    need(sha(text.encode()) == ORIGINAL_EFFECTIVE_SHA, 'entire original effective pure731 source')
    edits = [
        ("    gate = load(ADAPTER / 'run.py', 'common2671_complete_original_gate')",
         "    gate = load(CI_PACKAGE / 'logical_native.py', 'common2671_complete_original_gate')", 1),
        ("    source_before = {str(p): identity(p) for p in sorted(source_paths)}",
         "    source_paths.update(HOSTED_SOURCE_PATHS())\n"
         "    source_before = {str(p): identity(p) for p in sorted(source_paths)}", 1),
        ("    samples, references, reference_report = gate.read_reference(REFERENCE)",
         "    samples, references, reference_report = gate.read_reference(REFERENCE)\n"
         "    need(gate.REFERENCE_CONTEXT['proof'] == captured_inputs['hosted_reference_mapping']\n"
         "         and gate.DERIVATION == captured_inputs['derivations']['run']\n"
         "         and gate.DERIVATION['complete_original_source_inverse'] is True,\n"
         "         'native and pure execute the same whole reference mapping and full-source inverse')\n"
         "    save('hosted-reference-path-derivation.json', HOSTED_REPLAY_DERIVATION)\n"
         "    save('hosted-reference-path-mapping.json', gate.REFERENCE_CONTEXT['proof'])", 1),
    ]
    derived = text
    for before, after, count in edits:
        need(derived.count(before) == count and after not in derived, 'one complete pure731 path/custody adaptation')
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, 'one complete pure731 source inverse site')
        inverse = inverse.replace(after, before)
    need(inverse == text, 'every original pure731 frame, literal result, Owner, CAS, OOM and EOF predicate restores')
    proof = dict(schema='heptatorch.common2671.hosted731-pure-path-derivation.v1',
                 original_wrapper_sha256=ORIGINAL_SHA, original_effective_sha256=ORIGINAL_EFFECTIVE_SHA,
                 derived_effective_sha256=sha(derived.encode()), complete_original_source_inverse=True,
                 all_original_numeric_graph_Owner_CAS_resource_EOF_predicates_unchanged=True,
                 complete_native_source_census_extended_without_removing_any_original_member=True,
                 numerical_execution_added=False, native_or_Torch_execution_added=False,
                 edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
                 inherited_complete_derivation=previous_proof)
    return derived, proof, original, previous_proof


def main():
    source, proof, original, previous_proof = derive()
    portable = load(HERE / 'reference_portable.py', 'hosted2671_pure_reference_mapping')
    scope = dict(__name__='__main__', __file__=str(original.ORIGINAL), ADAPTER=original.HERE,
                 WORKSPACE=original.workspace, COMMON_REPLAY_DERIVATION=previous_proof,
                 CI_PACKAGE=HERE, HOSTED_SOURCE_PATHS=portable.source_paths,
                 HOSTED_REPLAY_DERIVATION=proof)
    exec(compile(source, str(HERE / 'derived-pure731.py'), 'exec'), scope)


if __name__ == '__main__':
    main()
