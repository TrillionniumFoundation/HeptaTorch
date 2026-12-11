#!/usr/bin/env python3
"""Preserve the frozen profile's exact (canonical800 bytes, proof) protocol."""
import hashlib

CANONICAL = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'


def validate(result, source_sha256, functions):
    if type(result) is not tuple or len(result) != 2:
        raise AssertionError('source inverse returns the original complete two-tuple')
    canonical, proof = result
    if not isinstance(canonical, bytes) or hashlib.sha256(canonical).hexdigest() != CANONICAL:
        raise AssertionError('exact complete canonical800 source bytes are physically recovered')
    if not isinstance(proof, dict):
        raise AssertionError('complete explicit source proof dictionary')
    if not (proof['source_sha256'] == source_sha256 and type(proof['functions']) is int
            and proof['functions'] == functions
            and proof['whole_actual_to_original800_source_chain_verified'] is True
            and proof['numerical_qualification_transferred'] is False):
        raise AssertionError('exact actual source, functions and complete non-transferring inverse')
    return result


def refusal_controls(result, source_sha256, functions):
    canonical, proof = validate(result, source_sha256, functions)
    malformed = [('dictionary-instead-of-tuple', proof), ('missing-canonical', (proof,)),
        ('extra-return-value', (canonical, proof, None)), ('canonical-text-instead-of-bytes', (canonical.decode(), proof)),
        ('canonical-byte-tamper', (canonical + b'\0', proof)), ('swapped-return-roles', (proof, canonical))]
    for key, value, label in (
        ('source_sha256', '0' * 64, 'wrong-actual-source'),
        ('functions', functions + 1, 'wrong-function-count'),
        ('functions', True, 'boolean-function-count'),
        ('whole_actual_to_original800_source_chain_verified', False, 'missing-whole-inverse'),
        ('numerical_qualification_transferred', True, 'transferred-native-qualification')):
        changed = dict(proof)
        changed[key] = value
        malformed.append((label, (canonical, changed)))
    refusals = []
    for label, changed in malformed:
        rejected = False
        try:
            validate(changed, source_sha256, functions)
        except (AssertionError, KeyError, TypeError):
            rejected = True
        if not rejected:
            raise AssertionError('actual source-protocol mutation was admitted: ' + label)
        refusals.append(dict(name=label, rejected=True))
    if validate(result, source_sha256, functions) is not result:
        raise AssertionError('return the entire original tuple without rebuilding its roles')
    return dict(status='PASS_ACTUAL_SOURCE_TUPLE_AND_11_MUTATION_REFUSALS_ONLY',
        canonical800_source_sha256=hashlib.sha256(canonical).hexdigest(), canonical800_bytes=len(canonical),
        actual_source_sha256=source_sha256, functions=functions, refusals=refusals,
        complete_original_tuple_preserved=True, native_executed=False, numerical_qualification=False)
