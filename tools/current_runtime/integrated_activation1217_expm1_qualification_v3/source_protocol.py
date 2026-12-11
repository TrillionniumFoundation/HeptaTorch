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


COMMON1217_SOURCE = "00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"


def adapt_common1217(result, source_sha256, functions):
    """Add only the legacy false-credit spelling required by the frozen profile."""
    if not (source_sha256 == COMMON1217_SOURCE and type(functions) is int and functions == 1217):
        raise AssertionError("only the one explicitly bound common1217 proof schema")
    if type(result) is not tuple or len(result) != 2:
        raise AssertionError("the complete actual two-tuple is retained")
    canonical, proof = result
    if not isinstance(canonical, bytes) or hashlib.sha256(canonical).hexdigest() != CANONICAL:
        raise AssertionError("the original complete canonical800 bytes are retained")
    if type(proof) is not dict:
        raise AssertionError("the actual whole source proof dictionary")
    if ("numerical_qualification_transferred" in proof
            or "native_qualification_transferred" not in proof
            or proof["native_qualification_transferred"] is not False):
        raise AssertionError("one actual false native-credit declaration without a conflicting legacy key")
    adapted_proof = dict(proof)
    adapted_proof["numerical_qualification_transferred"] = proof["native_qualification_transferred"]
    adapted = (canonical, adapted_proof)
    validate(adapted, source_sha256, functions)
    if not (adapted[0] is result[0]
            and set(adapted_proof) == set(proof) | {"numerical_qualification_transferred"}
            and all(adapted_proof[key] is proof[key] for key in proof)
            and "numerical_qualification_transferred" not in proof):
        raise AssertionError("every original proof field and canonical byte object remain intact")
    return adapted


def common_adapter_refusal_controls(result, source_sha256, functions):
    import copy
    original_snapshot = copy.deepcopy(result[1])
    adapted = adapt_common1217(result, source_sha256, functions)
    if result[1] != original_snapshot or validate(adapted, source_sha256, functions) is not adapted:
        raise AssertionError("the actual original proof is unchanged and the original validator still returns its input")
    canonical, proof = result
    malformed = []
    for key, value, label in (
            ("native_qualification_transferred", True, "native-credit-true"),
            ("native_qualification_transferred", 0, "native-credit-integer-zero"),
            ("native_qualification_transferred", None, "native-credit-null"),
            ("native_qualification_transferred", "false", "native-credit-string"),
            ("numerical_qualification_transferred", False, "duplicate-legacy-false"),
            ("numerical_qualification_transferred", True, "conflicting-legacy-true"),
            ("source_sha256", "0" * 64, "wrong-proof-source"),
            ("functions", functions + 1, "wrong-proof-functions"),
            ("functions", True, "boolean-proof-functions"),
            ("whole_actual_to_original800_source_chain_verified", False, "missing-whole-inverse")):
        changed = dict(proof)
        changed[key] = value
        malformed.append((label, (canonical, changed), source_sha256, functions))
    deleted = dict(proof)
    del deleted["native_qualification_transferred"]
    malformed.append(("missing-native-credit-key", (canonical, deleted), source_sha256, functions))
    malformed.extend([
        ("wrong-expected-source", result, "0" * 64, functions),
        ("wrong-expected-functions", result, source_sha256, functions + 1),
        ("boolean-expected-functions", result, source_sha256, True)])
    refused = []
    for label, changed, expected_source, expected_functions in malformed:
        try:
            adapt_common1217(changed, expected_source, expected_functions)
        except (AssertionError, KeyError, TypeError):
            refused.append(dict(name=label, rejected=True))
        else:
            raise AssertionError("source proof adapter admitted corruption: " + label)
    if result[1] != original_snapshot or len(refused) != 14:
        raise AssertionError("all fourteen adapter refusals and original proof preservation")
    return dict(status="PASS_ACTUAL_COMMON_PROOF_FLAG_ADAPTER_AND14_REFUSALS_ONLY",
                source_sha256=source_sha256, functions=functions, refusals=refused,
                original_proof_fields_preserved=True, original_proof_not_mutated=True,
                canonical800_bytes_unchanged=True, only_legacy_false_credit_alias_added=True,
                original_source_validator_unchanged=True, native_executed=False,
                numerical_qualification_transferred=False)
