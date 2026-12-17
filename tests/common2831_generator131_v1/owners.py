"""Original complete Owner-unit and parser proof for the fixed common2831 source."""
import ast
import hashlib
from pathlib import Path
import types

SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CURRENT = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
ORIGINAL = "tests/triangle_write_views_original_generator131_v1/owners.py"
ORIGINAL_SHA = "88f69967a59faacf87e97d5b1430b3e698c3b14af7345e41c267d6c64d7744f4"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(repository, inputs):
    path = Path(repository).resolve(strict=True) / ORIGINAL
    original = inputs.bind(path, ORIGINAL_SHA)
    edits = (
        ('SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"',
         'SOURCE = "' + SOURCE + '"', 1),
        ("entire actual2350 source for original Owner predicate proof",
         "entire actual2831 source for original Owner predicate proof", 1),
        ("len(bodies) == 2350", "len(bodies) == 2831", 1),
        ("all actual2350 function bodies", "all actual2831 function bodies", 1),
        ("generator131_original_owner_proof_on_actual2350",
         "generator131_original_owner_proof_on_actual2831", 1),
        ("dict(source_sha256=SOURCE, functions=2350)",
         "dict(source_sha256=SOURCE, functions=2831)", 1),
    )
    derived = original
    records = []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(derived.count(a) == count and b not in derived,
             "whole original Owner reader profile site: " + before)
        derived = derived.replace(a, b)
        records.append(dict(before=before, after=after, occurrences=count))
    recovered = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(recovered.count(b) == count, "whole original Owner reader inverse cardinality")
        recovered = recovered.replace(b, a)
    need(recovered == original and inputs.bind(path, ORIGINAL_SHA) == original,
         "every complete original Owner reader byte restores")
    definitions = lambda raw: {node.name: ast.dump(node, include_attributes=False)
        for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = definitions(original), definitions(derived)
    need(old.keys() == new.keys() and {name for name in old if old[name] != new[name]} == {"parser"},
         "only the explicit aggregate identity/count dependency changes")
    compile(derived, str(path) + ":common2831", "exec", dont_inherit=True, optimize=0)
    return path, derived, dict(schema="heptatorch.common2831.generator131.owner-reader-inverse.v1",
        original=dict(path=ORIGINAL, bytes=len(original), sha256=sha(original)),
        derived=dict(bytes=len(derived), sha256=sha(derived)), edits=records,
        complete_original_source_inverse=True,
        original_owner_proof_function_unchanged=True,
        original_scalar_protocol_predicate_evaluator_unchanged=True,
        entire_original_source_parser_functions_unchanged=True,
        original_native_generator_and_tensor_Owner_observations_required=True,
        native_or_Torch_executed_by_derivation=False)


def parser(repository, candidate, build, source, inputs):
    path, raw, inverse = derive(repository, inputs)
    module = types.ModuleType("generator2831_complete_original_owner_reader")
    module.__file__ = str(path)
    exec(compile(raw, str(path) + ":common2831", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    builder, proof = module.parser(repository, candidate, build, source, inputs)
    proof["whole_original_owner_reader_inverse"] = inverse
    return builder, proof
