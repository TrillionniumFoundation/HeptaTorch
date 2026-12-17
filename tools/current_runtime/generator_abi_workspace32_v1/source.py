"""Separate the original two ABI linkers' image16 bitmap from all old metadata."""
import hashlib
import re

ORIGINAL = {
    "runtime": "b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9",
    "session": "c55e06671af4a8160629691bce14852ee3664e62094c070271bf7eec156634a9",
}
IMAGE16 = {
    "runtime": "f875c30e2c9678447993d5324a7eab6e1ea7aef9dc7bb0e9fbea8e91c9820006",
    "session": "2bcdf87d218986d0d1ac4e5a7a8cb333ec5c8cf47d663f502ab9b9b49777ebc9",
}
FN = re.compile(rb"(?m)^fn (f[0-9]+)\(")
CONST = re.compile(rb'(?m)^  (v[0-9]+):u64 = const\(\) \{"value":([0-9]+)\}\n')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def split(raw):
    matches = list(FN.finditer(raw))
    need(len(matches) == 44, "all 44 complete original ABI functions")
    header = raw[:matches[0].start()]
    bodies = {
        match[1].decode(): raw[match.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw)]
        for i, match in enumerate(matches)
    }
    need(list(bodies) == ["f" + str(i) for i in range(44)], "unique original function order")
    need(header + b"".join(bodies.values()) == raw and all(x.endswith(b"end\n") for x in bodies.values()),
         "every original source byte covered exactly once")
    return header, bodies


def widen(original, label, original_image16_widen):
    need(label in ORIGINAL and sha(original) == ORIGINAL[label], "entire fixed original ABI source")
    image16, prior = original_image16_widen(original, label)
    need(sha(image16) == IMAGE16[label], "exact four-instruction predecessor including its bitmap layout")
    header, before = split(image16)
    after = dict(before)
    edits = []

    def change(function, old, new, count, purpose, variable=None):
        hits = [m for m in CONST.finditer(after[function])
                if int(m[2]) == old and (variable is None or m[1].decode() == variable)]
        need(len(hits) == count, "exact source-bound constant census: " + purpose)
        for match in hits:
            left = match[0]
            right = left.replace(b'"value":' + str(old).encode(), b'"value":' + str(new).encode(), 1)
            need(after[function].count(left) == 1 and right not in after[function], "one complete instruction")
            after[function] = after[function].replace(left, right, 1)
            edits.append(dict(function=function, variable=match[1].decode(), purpose=purpose,
                              before=left.decode(), after=right.decode(), original=old, replacement=new))

    change("f0", 16 << 20, 32 << 20, 1, "minimum complete linker workspace", "v5")
    change("f0", 3 << 20, 16 << 20, 1, "relocation bitmap initialization base")
    change("f0", 8 << 20, 16 << 20, 1, "relocation bitmap initialization extent")
    change("f5", 3 << 20, 16 << 20, 2, "relocation bitmap read and write bases")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["f0", "f5"] and len(edits) == 5, "exact five additional layout constants")
    derived = header + b"".join(after.values())
    inverse = derived
    for edit in reversed(edits):
        left, right = edit["before"].encode(), edit["after"].encode()
        # A variable number can also exist in another function; replace its whole function only.
        ih, ib = split(inverse)
        need(ib[edit["function"]].count(right) == 1, "one exact inverse instruction in its function")
        ib[edit["function"]] = ib[edit["function"]].replace(right, left, 1)
        inverse = ih + b"".join(ib.values())
    need(inverse == image16, "entire failed image16 predecessor recovered byte for byte")
    ih, ib = split(inverse)
    for edit in reversed(prior["changed_instructions"]):
        left, right = edit["before"].encode(), edit["after"].encode()
        need(ib[edit["function"]].count(right) == 1, "one original capacity inverse")
        ib[edit["function"]] = ib[edit["function"]].replace(right, left, 1)
    need(ih + b"".join(ib.values()) == original, "entire original 44-function source recovered")
    oh, ob = split(original)
    dh, db = split(derived)
    changed_from_original = [name for name in ob if ob[name] != db[name]]
    need(oh == dh and changed_from_original == ["f0", "f1", "f5"], "exact nine constants in three functions")
    unchanged = {name: sha(ob[name]) for name in ob if name not in changed_from_original}
    need(len(unchanged) == 41 and ob["f6"] == db["f6"], "all 41 remaining functions and application startup unchanged")
    need(all(3 << 20 != int(m[2]) for f in ("f0", "f5") for m in CONST.finditer(db[f])),
         "no remaining old bitmap address in its three original use sites")
    return derived, dict(
        schema="heptatorch.generator131.abi-image16-workspace32.source.v1",
        original_source_sha256=ORIGINAL[label], previous_image16_source_sha256=IMAGE16[label],
        derived_source_sha256=sha(derived), complete_original_source_inverse_exact=True,
        complete_previous_image16_source_inverse_exact=True, changed_functions=changed_from_original,
        changed_instructions=prior["changed_instructions"] + edits,
        new_layout_instruction_changes=edits, unchanged_complete_functions=unchanged,
        all_other_41_function_bytes_unchanged=True, output_application_startup_unchanged=True,
        ABI_signatures_and_noncapacity_refusal_rules_unchanged=True,
        original_object_module_stack_relocation_and_entry_checks_preserved=True,
        old_input_bytes=8 << 20, new_input_bytes=32 << 20, application_image_limit=16 << 20,
        original_bitmap_interval=[3 << 20, 11 << 20], original_workspace_bytes=16 << 20,
        inherited_metadata_workspace_interval=[0, 16 << 20], relocation_bitmap_interval=[16 << 20, 32 << 20],
        workspace_bytes=32 << 20, relocation_bitmap_metadata_disjoint=True,
        application_native_execution_performed=False, original131_qualified=False,
        original_failed_link_exit_reclassified=False, full_pytorch_rewrite_complete=False)
