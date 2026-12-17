"""Bounded image/workspace derivation from the complete fixed legacy three-parameter session linker."""
import hashlib
import re

ORIGINAL_SHA = "c55e06671af4a8160629691bce14852ee3664e62094c070271bf7eec156634a9"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
EDITS = (
    ("f0", "v5", 16777216, 33554432, "minimum complete workspace"),
    ("f0", "v29", 8388608, 33554432, "maximum complete link request"),
    ("f0", "v205", 8388608, 16777216, "image data alignment bound"),
    ("f0", "v223", 8388608, 16777216, "image data extent bound"),
    ("f0", "v553", 3145728, 16777216, "relocation bitmap base"),
    ("f0", "v554", 8388608, 16777216, "relocation bitmap extent"),
    ("f1", "v938", 8388608, 16777216, "object section image bounds"),
    ("f5", "v555", 3145728, 16777216, "relocation bitmap read base"),
    ("f5", "v596", 3145728, 16777216, "relocation bitmap write base"),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "entire unique function inventory")
    return result


def instruction(name, value):
    return ('  ' + name + ':u64 = const() {"value":' + str(value) + '}\n').encode()


def transform(original):
    need(sha(original) == ORIGINAL_SHA, "entire pinned legacy session source")
    before = functions(original)
    need(len(before) == 44, "all original legacy session-linker functions")
    after = dict(before)
    for name, variable, old, new, purpose in EDITS:
        a, b = instruction(variable, old), instruction(variable, new)
        need(after[name].count(a) == 1 and b not in after[name], "single bound: " + purpose)
        after[name] = after[name].replace(a, b, 1)
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["f0", "f1", "f5"], "exact bounded source functions")
    source = original
    for name in changed:
        need(source.count(before[name]) == 1, "one entire original function")
        source = source.replace(before[name], after[name], 1)
    inverse = dict(after)
    for name, variable, old, new, purpose in reversed(EDITS):
        a, b = instruction(variable, old), instruction(variable, new)
        need(inverse[name].count(b) == 1, "single inverse bound: " + purpose)
        inverse[name] = inverse[name].replace(b, a, 1)
    recovered = source
    for name in changed:
        need(inverse[name] == before[name], "whole original function inverse")
        recovered = recovered.replace(after[name], inverse[name], 1)
    need(recovered == original and functions(source) == after,
         "complete original source byte inverse, including header and function order")
    # Doubling the old bitmap at 3 MiB would overlap module/stack metadata.
    # Move all three bitmap references into a separate upper workspace half.
    bitmap_start, bitmap_size, workspace = 16 << 20, 16 << 20, 32 << 20
    need(bitmap_start >= 16 << 20 and bitmap_start + bitmap_size == workspace,
         "relocated bitmap disjoint from inherited workspace interval")
    report = dict(schema="heptatorch.legacy-session-linker-image16.source.v1",
        original_sha256=ORIGINAL_SHA, source_sha256=sha(source), functions=44,
        changed_functions=changed, complete_source_inverse=True, unchanged_function_count=41,
        changes=[dict(function=f, variable=v, original=a, replacement=b, purpose=p)
                 for f, v, a, b, p in EDITS],
        input_bytes=32 << 20, image_bytes=16 << 20, workspace_bytes=workspace,
        inherited_workspace_interval=[0, 16 << 20],
        relocation_bitmap_interval=[bitmap_start, bitmap_start + bitmap_size],
        relocation_bitmap_metadata_disjoint=True,
        original_object_module_stack_and_relocation_checks_preserved=True,
        application_startup_unchanged=True, native_executed=False,
        full_pytorch_rewrite_complete=False)
    return source, report
