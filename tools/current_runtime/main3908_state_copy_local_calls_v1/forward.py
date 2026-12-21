"""Exact local forwarding transformation for the separate capacity profile.

Only call target tokens in the fixed unit change. Original providers, arguments,
results, effect lists and all other instructions remain byte-for-byte reversible.
"""
import collections
import re

TARGETS = {
    "getw": "state_copy60200_getw",
    "getr": "state_copy60200_getr",
    "putw": "state_copy60200_putw",
    "reply_error": "state_copy60200_reply_error",
}
KEPT = {"state_copy60200_getw", "state_copy60200_getr"}
CALL_TARGET = re.compile(rb'\{"function":"(getw|getr|putw|reply_error)"\}')


def signature(C, B, raw):
    head = B.HEADER.match(raw)
    C.need(head is not None, "complete typed function header")
    parameters = tuple(token.split(b":")[1] for token in head[2].split(b",") if token)
    results = tuple(token for token in head[3].split(b",") if token)
    effects = tuple(sorted(token for token in head[4].split(b",") if token))
    return parameters, results, effects


def forward(C, B, raw, target, declaration):
    C.need(signature(C, B, raw) == signature(C, B, declaration),
           "complete original target and forwarder typed ABI: " + target)
    head = B.HEADER.match(raw)
    names = [token.split(b":")[0] for token in head[2].split(b",") if token]
    calls = re.findall(rb'^  ([A-Za-z_0-9]+):u64 = call\(([^)]*)\) '
                       rb'\{"function":"([^"]+)"\}$', raw, re.M)
    C.need(len(calls) == 1 and len(re.findall(rb"^block ", raw, re.M)) == 1
           and len(re.findall(rb" = ", raw)) == 1
           and calls[0][1] == b",".join(names) and calls[0][2] == target.encode("ascii")
           and raw.endswith(b"  ret(" + calls[0][0] + b")\nend\n"),
           "one call forwards exact ordered arguments and its own result: " + target)


def census(B, raw, parsed):
    names = set(parsed["definitions"])
    calls = [n.decode("ascii") for body in parsed["definitions"].values()
             for n in B.CALL.findall(body)]
    return {"functions": len(names), "signatures": len(re.findall(rb"^fn ", raw, re.M)),
            "blocks": len(re.findall(rb"^block ", raw, re.M)),
            "instructions": len(re.findall(rb" = ", raw)),
            "all_calls": len(calls),
            "external_calls": sum(name not in names for name in calls)}


def rewrite_unit(C, B, before, forwarders):
    old = B.parse_source(before, unit=True)
    wanted_before = {"functions": 57, "signatures": 131, "blocks": 460,
                     "instructions": 1992, "all_calls": 445, "external_calls": 350}
    C.need(census(B, before, old) == wanted_before, "fixed complete57-body unit60")
    added = B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 forwarders\n" + forwarders)
    C.need(list(added["definitions"]) ==
           ["state_copy60200_putw", "state_copy60200_reply_error"]
           and not set(added["definitions"]) & set(old["definitions"]),
           "exactly two new forwarding definitions")
    bodies = dict(old["definitions"])
    bodies.update(added["definitions"])
    for target, local in TARGETS.items():
        prefix = b"fn " + target.encode("ascii") + b"("
        headers = [line for line in before.splitlines(keepends=True) if line.startswith(prefix)]
        C.need(len(headers) == 1 and headers[0].endswith(b"external()\n"),
               "one unchanged complete original external header: " + target)
        forward(C, B, bodies[local], target, headers[0])

    changes, totals, replacements = [], collections.Counter(), {}
    for name, body in old["definitions"].items():
        if name in KEPT:
            replacements[name] = body
            continue
        sites = []
        for match in CALL_TARGET.finditer(body):
            target = match[1].decode("ascii")
            line_start = body.rfind(b"\n", 0, match.start()) + 1
            line_end = body.index(b"\n", match.start())
            line = body[line_start:line_end]
            C.need(re.fullmatch(rb'  [^=\n]+ = call\([^)\n]*\) '
                               rb'\{"function":"[^"]+"\}', line) is not None,
                   "the edited token belongs to a complete call instruction")
            after = b'{"function":"' + TARGETS[target].encode("ascii") + b'"}'
            sites.append({"start": match.start(), "end": match.end(),
                          "before": match[0].decode("ascii"), "after": after.decode("ascii"),
                          "complete_instruction_before": line.decode("ascii"),
                          "complete_instruction_after": line.replace(match[0], after, 1).decode("ascii")})
            totals[target] += 1
        after = CALL_TARGET.sub(lambda m: b'{"function":"' +
            TARGETS[m[1].decode("ascii")].encode("ascii") + b'"}', body)
        if sites:
            changes.append({"name": name, "before": C.identity(body), "after": C.identity(after),
                            "complete_call_target_edits": sites})
        replacements[name] = after
    C.need(dict(totals) == {"getr": 49, "getw": 70, "putw": 74, "reply_error": 20}
           and sum(totals.values()) == 213 and len(changes) == 49,
           "all213 target-only edits and49 changed existing bodies")
    old_exports = ("exports(" + ",".join(old["exports"]) + ")\n").encode("ascii")
    new_exports = ("exports(" + ",".join(old["exports"] + list(added["definitions"]))
                   + ")\n").encode("ascii")
    C.need(before.count(old_exports) == 1, "one complete unit export header")
    first = next(iter(old["definitions"].values()))
    start = before.index(first)
    prefix = before[:start]
    C.need(prefix + b"".join(old["definitions"].values()) == before,
           "all original body bytes and order consumed")
    after = prefix.replace(old_exports, new_exports, 1) + b"".join(replacements.values()) + forwarders
    current = B.parse_source(after, unit=True)
    wanted_after = {"functions": 59, "signatures": 133, "blocks": 462,
                    "instructions": 1994, "all_calls": 447, "external_calls": 139}
    C.need(census(B, after, current) == wanted_after
           and old["imports"] == current["imports"],
           "exact59-body result and every original external ABI declaration")
    for name, body in old["definitions"].items():
        new = current["definitions"][name]
        C.need(new == replacements[name] and signature(C, B, new) == signature(C, B, body),
               "complete original signature and only declared changes: " + name)
        old_calls = [value.decode("ascii") for value in B.CALL.findall(body)]
        new_calls = [value.decode("ascii") for value in B.CALL.findall(new)]
        C.need(new_calls == [n if name in KEPT else TARGETS.get(n, n) for n in old_calls],
               "all ordered call multiplicities and arguments preserved: " + name)
    original_prefix = after[:after.index(next(iter(current["definitions"].values())))]
    inverse = original_prefix.replace(new_exports, old_exports, 1) + b"".join(
        old["definitions"][name] for name in current["definitions"] if name not in added["definitions"])
    C.need(inverse == before and len(after) <= 1048576
           and wanted_after["functions"] <= 65 and wanted_after["blocks"] <= 1000
           and wanted_after["instructions"] <= 3600,
           "whole inverse and unchanged original packing/source limits")
    ledger = {"schema": "heptatorch.state-copy60200.local-forwarders.unit.v1",
              "before_ascii": before.decode("ascii"), "after_ascii": after.decode("ascii"),
              "complete_changes": changes, "new_forwarders_ascii": forwarders.decode("ascii"),
              "before": C.identity(before), "after": C.identity(after),
              "before_census": wanted_before, "after_census": wanted_after,
              "call_target_edits": 213, "changed_old_bodies": 49, "external_reduction": 211,
              "new_real_call_instructions": 2, "whole_inverse": True,
              "native_executed": False}
    return after, ledger


def rewrite_aggregate(C, B, before, unit_before, unit_after, forwarders):
    original = B.parse_source(before)
    left, right = B.parse_source(unit_before, unit=True), B.parse_source(unit_after, unit=True)
    added = B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 forwarders\n" + forwarders)
    C.need(len(original["definitions"]) == 3917
           and not set(added["definitions"]) & set(original["definitions"]),
           "complete parent3917 and absent two new definitions")
    for name, raw in left["definitions"].items():
        C.need(original["definitions"][name] == raw, "complete parent aggregate/unit body: " + name)
    first = next(iter(original["definitions"].values()))
    header = before[:before.index(first)]
    C.need(header + b"".join(original["definitions"].values()) == before,
           "whole parent source grammar and original definition order")
    parts = [right["definitions"].get(name, raw) for name, raw in original["definitions"].items()]
    after = header + b"".join(parts) + forwarders
    candidate = B.parse_source(after)
    C.need(len(candidate["definitions"]) == 3919
           and list(candidate["definitions"])[-2:] == list(added["definitions"]),
           "complete3919 aggregate with only two appended definitions")
    inverse = header + b"".join(left["definitions"].get(name, raw)
        for name, raw in candidate["definitions"].items() if name not in added["definitions"])
    C.need(inverse == before, "entire candidate aggregate inverse")
    return after, {"schema": "heptatorch.state-copy60200.local-forwarders.aggregate.v1",
                   "before": C.identity(before), "after": C.identity(after),
                   "original_functions": 3917, "candidate_functions": 3919,
                   "all_original_order_preserved": True, "whole_inverse": True,
                   "only_unit60_definition_bodies_changed": True,
                   "native_executed": False}
