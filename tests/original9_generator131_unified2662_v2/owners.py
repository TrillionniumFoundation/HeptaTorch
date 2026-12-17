"""Explicit current Owner-unit proof and unchanged original source-parser functions."""
import ast
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
OLD = "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
CURRENT = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
SCOPE = "0b3ebc02c724d14ba4cb1876e050617c5d16b030111e4eb544a71bb0afa7048d"
BUILDER = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def parser(repository, candidate, build, source, inputs):
    repository, candidate, build = map(Path, (repository, candidate, build))
    scope_path = HERE / "original_owner_scope.py"
    scope_raw = inputs.bind(scope_path, SCOPE)
    original = load(scope_path, scope_raw, "generator131_complete_frozen_owner_scope")
    def actual(raw):
        need(type(raw) is bytes and sha(raw) == SOURCE, "entire actual2662 source for original Owner predicate proof")
        bodies = original.functions(raw)
        need(len(bodies) == 2662, "all actual2662 function bodies")
        return bodies
    # Only the aggregate identity/count dependency is replaced. The entire
    # original Owner proof, scalar-predicate evaluator and parser remain exact.
    context = dict(original.original_owner_unit.__globals__, SOURCE=SOURCE, actual=actual)
    prove = types.FunctionType(original.original_owner_unit.__code__, context,
                               "generator131_original_owner_proof_on_actual2662")
    historical = inputs.bind(repository / "tools/current_runtime/source/units/owners.hepta", OLD)
    current = inputs.bind(build / "owners.hepta", CURRENT)
    restored, proof = prove(current, historical, source, repository, inputs.bind)
    need(restored == historical and proof["changed_functions"] == ["step_impl"]
         and proof["unchanged_complete_functions"] == 9
         and proof["complete_forward_bytes_equal"] and proof["complete_inverse_bytes_equal"]
         and proof["only_semantic_commit_opcode"] == 142
         and proof["ordinary_commit_and_refusal_arguments_unchanged"],
         "complete Owner-unit inverse and exact unchanged ordinary argument path")
    builder_path = candidate / "tools/current_runtime/build.py"
    raw = inputs.bind(builder_path, BUILDER)
    before, after = ('"owners": "' + OLD + '"').encode(), ('"owners": "' + CURRENT + '"').encode()
    need(raw.count(before) == 1 and after not in raw, "one exact original support-profile entry")
    derived = raw.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == raw,
         "whole source-parser inverse")
    definitions = lambda value: {node.name: ast.dump(node, include_attributes=False)
        for node in ast.parse(value).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    need(definitions(raw) == definitions(derived), "every original source-parser function body unchanged")
    result = load(builder_path, derived, "generator131_whole_parser_with_proven_current_owner")
    need(result.SUPPORT == dict(owners=CURRENT, rng03="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"),
         "only exact supported Owner-unit dependency replaced")
    proof.update(original_full_scope_sha256=SCOPE, original_parser_sha256=BUILDER,
        derived_parser_sha256=sha(derived), entire_parser_inverse_exact=True,
        every_original_parser_function_unchanged=True,
        original_owner_proof_function_unchanged=True,
        actual_aggregate_identity_dependency=dict(source_sha256=SOURCE, functions=2662),
        source_dependency_replacement_only=True,
        original_tensor_control_opcodes=[38,39],
        original_tensor_empty_and_invalid_requests_required=True,
        all_original_native_raw_Owner_ABI_and_refusal_assertions_required=True,
        generic_tensor_semantic_equivalence_claimed=False)
    need(inputs.bind(scope_path,SCOPE)==scope_raw and inputs.bind(builder_path,BUILDER)==raw,
         "whole frozen source dependencies remain unchanged")
    return result, proof
