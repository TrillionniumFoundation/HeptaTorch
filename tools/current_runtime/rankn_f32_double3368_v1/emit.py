"""Exact three-predicate F32 admission component for the fixed current3368 source."""
import hashlib
import re

NAMES = ("ranknf64double_inner", "ranknf64double_inner_node", "ranknmmad3128_node")
ORIGINALS = {
    "ranknf64double_inner": dict(bytes=911, sha256="d267e3471e4e5d7e9af0f0e247462f0cf771ede42d0f79d25f0de87aaef50174"),
    "ranknf64double_inner_node": dict(bytes=1454, sha256="9b57e3039eb3317ec4d7617275e303d7de1e417743da9715a842b64a8d6c6525"),
    "ranknmmad3128_node": dict(bytes=1468, sha256="f629d168c5e45299ca80b4218d6500737d0afc257ba44ace4db22df5a8a9da8e"),
}
TARGETS = {
    "ranknf64double_inner": ("v9", "v7", "v8"),
    "ranknf64double_inner_node": ("v12", "v10", "v11"),
    "ranknmmad3128_node": ("v12", "v10", "v11"),
}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def derive(old):
    changed, ledgers = {}, []
    for name in NAMES:
        original = old[name]
        need(pin(original) == ORIGINALS[name], "complete fixed original predicate: " + name)
        lhs, dtype, wide = TARGETS[name]
        before = ("  " + lhs + ":bool = compare.eq(" + dtype + "," + wide + ")\n").encode()
        after = (
            '  f32_zero:u64 = const() {"value":0}\n'
            "  f32_single:bool = compare.eq(" + dtype + ",f32_zero)\n"
            "  f32_wide:bool = compare.eq(" + dtype + "," + wide + ")\n"
            "  " + lhs + ":bool = bool.or(f32_single,f32_wide)\n"
        ).encode()
        need(original.count(before) == 1 and b"f32_" not in original, "unique guard and fresh SSA names")
        at = original.index(before)
        current = original.replace(before, after, 1)
        need(current.count(after) == 1 and current.replace(after, before, 1) == original,
             "complete predicate global inverse")
        need(current[:at] + before + current[at + len(after):] == original,
             "complete predicate coordinate inverse")
        calls = lambda body: re.findall(rb'call\([^\n]*?\) \{"function":"[^"]+"\}', body)
        need(calls(original) == calls(current), "all complete calls unchanged: " + name)
        changed[name] = current
        ledgers.append(dict(name=name, original=pin(original), derived=pin(current),
                            complete_original=original.decode(), complete_derived=current.decode(),
                            edits=[dict(position=at, before=before.decode(), after=after.decode(), occurrences=1)],
                            whole_forward_exact=True, whole_global_inverse=True,
                            whole_coordinate_inverse=True, all_calls_byte_equal=True))
    return changed, ledgers
