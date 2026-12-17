"""Derive the bounded HIA runtime linker while preserving its application ABI."""
import hashlib
import re

ORIGINAL_SHA = 'b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9'
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
EDITS = (
    ('f0', 'v5', 16777216, 33554432, 'minimum complete workspace'),
    ('f0', 'v29', 8388608, 33554432, 'maximum complete link request'),
    ('f0', 'v174', 8388608, 16777216, 'image data alignment bound'),
    ('f0', 'v192', 8388608, 16777216, 'image data extent bound'),
    ('f0', 'v522', 3145728, 16777216, 'relocation bitmap base'),
    ('f0', 'v523', 8388608, 16777216, 'relocation bitmap extent'),
    ('f1', 'v938', 8388608, 16777216, 'object section image bounds'),
    ('f5', 'v555', 3145728, 16777216, 'relocation bitmap read base'),
    ('f5', 'v596', 3145728, 16777216, 'relocation bitmap write base'),
)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)),
         'complete unique function inventory')
    return result

def instruction(name, value):
    return ('  ' + name + ':u64 = const() {"value":' + str(value) + '}\n').encode()

def transform(original):
    need(sha(original) == ORIGINAL_SHA, 'whole pinned original runtime linker')
    before = functions(original)
    need(len(before) == 44, 'all 44 original runtime-linker functions')
    after = dict(before)
    for name, variable, old, new, purpose in EDITS:
        a, b = instruction(variable, old), instruction(variable, new)
        need(after[name].count(a) == 1 and b not in after[name], 'one exact bound: ' + purpose)
        after[name] = after[name].replace(a, b, 1)
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ['f0', 'f1', 'f5'], 'only the three capacity functions change')
    candidate = original
    for name in changed:
        need(candidate.count(before[name]) == 1, 'one whole original function')
        candidate = candidate.replace(before[name], after[name], 1)
    inverse = dict(after)
    for name, variable, old, new, purpose in reversed(EDITS):
        a, b = instruction(variable, old), instruction(variable, new)
        need(inverse[name].count(b) == 1, 'one exact inverse: ' + purpose)
        inverse[name] = inverse[name].replace(b, a, 1)
    recovered = candidate
    for name in changed:
        need(inverse[name] == before[name], 'whole original function recovered')
        recovered = recovered.replace(after[name], inverse[name], 1)
    need(recovered == original and functions(candidate) == after,
         'whole original source inverse including header, order, and every function')
    need(after['f6'] == before['f6'], 'whole original application startup and ABI')
    # Metadata remains in the inherited lower 16 MiB. The expanded bitmap must
    # move as a unit; retaining its old 3 MiB base would overlap that metadata.
    report = dict(schema='heptatorch.runtime-linker-image16.source.v1',
        original_sha256=ORIGINAL_SHA, candidate_sha256=sha(candidate),
        functions=44, changed_functions=changed, unchanged_functions=41,
        complete_original_source_inverse=True,
        changes=[dict(function=f, variable=v, original=a, replacement=b, purpose=p)
                 for f, v, a, b, p in EDITS],
        link_request_bytes=32 << 20, image_bytes=16 << 20, workspace_bytes=32 << 20,
        inherited_metadata_interval=[0, 16 << 20], relocation_bitmap_interval=[16 << 20, 32 << 20],
        bitmap_disjoint_from_inherited_metadata=True,
        application_header_function_sha256=sha(before['f6']),
        application_startup_and_packed_abi_unchanged=True,
        object_module_stack_and_relocation_checks_preserved=True,
        original_object_limit=64, native_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return candidate, report

def verify(original, candidate):
    expected, report = transform(original)
    need(candidate == expected, 'candidate differs from the exact nine-constant derivation')
    return report
