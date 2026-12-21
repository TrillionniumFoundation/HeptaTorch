"""Join the original Owner and original probe without editing any function body."""
import re


def abi(value, C):
    C.need(type(value) is tuple and len(value) == 3
           and all(type(part) is tuple for part in value),
           "original parser ABI is exactly three tuples")
    result = []
    for part in value:
        row = []
        for token in part:
            C.need(type(token) is bytes, "original parser ABI token is bytes")
            name = token.decode("ascii", "strict")
            C.need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None,
                   "ASCII ABI token")
            row.append(name)
        result.append(row)
    return result


def abi_map(values, C):
    C.need(type(values) is dict, "complete ABI map")
    result = {}
    for name, value in values.items():
        C.need(type(name) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name),
               "complete ASCII ABI function name")
        result[name] = abi(value, C)
    return result


def split_source(builder, raw, C):
    parsed = builder.parse_source(raw, unit=True)
    first_end = raw.find(b"\n") + 1
    export_end = raw.find(b"\n", first_end) + 1
    C.need(first_end > 0 and export_end > first_end
           and raw[first_end:export_end].startswith(b"exports("),
           "complete original module and exports lines")
    cursor, records, saw_body = export_end, [], False
    while cursor < len(raw):
        match = builder.HEADER.match(raw, cursor)
        C.need(match is not None, "complete original declaration cursor")
        name = match[1].decode("ascii")
        external = match[5] == b"external()"
        if external:
            C.need(not saw_body, "original externals precede all bodies")
            end = match.end()
        else:
            saw_body = True
            marker = raw.find(b"\nend\n", match.end())
            C.need(marker >= 0, "complete original function terminator")
            end = marker + 5
        value = raw[cursor:end]
        if not external:
            C.need(value == parsed["definitions"][name],
                   "whole original body from the exact parser " + name)
        records.append({"kind": "external" if external else "definition",
                        "name": name, "start": cursor, "end": end, "raw": value,
                        "abi": parsed["signatures"][name]})
        cursor = end
    C.need(cursor == len(raw)
           and raw[:first_end] + raw[first_end:export_end]
           + b"".join(row["raw"] for row in records) == raw,
           "whole source partition has no omitted bytes")
    return {"parsed": parsed, "module": raw[:first_end],
            "exports": raw[first_end:export_end], "records": records}


def compose_sources(builder, owner_raw, probe_raw, C):
    owner = split_source(builder, owner_raw, C)
    probe = split_source(builder, probe_raw, C)
    old, test = owner["parsed"], probe["parsed"]
    C.need(len(old["definitions"]) == 10 and old["exports"] == ["step", "close"]
           and len(old["imports"]) == 21, "complete original10 Owner and21 imports")
    C.need(list(test["definitions"]) == ["probe"] and test["exports"] == ["probe"],
           "the complete original one-function exported probe")
    C.need(set(old["definitions"]).isdisjoint(test["definitions"])
           and "step" in test["imports"] and "step" in test["calls"]["probe"],
           "one new probe and its real imported step call")
    C.need(set(old["imports"]).isdisjoint(test["definitions"]),
           "new probe cannot change resolution of an original Owner import")
    retained, decisions, removed_local = [], [], []
    for row in probe["records"]:
        if row["kind"] != "external":
            continue
        name = row["name"]
        if name in old["definitions"]:
            C.need(row["abi"] == old["signatures"][name],
                   "exact ABI of locally defined imported function " + name)
            removed_local.append(name)
            action = "local_definition_replaces_external"
        elif name in old["imports"]:
            C.need(row["abi"] == old["imports"][name],
                   "complete shared external ABI " + name)
            action = "equal_ABI_shared_external"
        else:
            retained.append(row)
            action = "new_external_copied_verbatim"
        decisions.append({"name": name, "action": action,
                          "complete_original_declaration": row["raw"].decode("ascii"),
                          "source_start": row["start"], "source_end": row["end"],
                          "ABI": abi(row["abi"], C)})
    C.need(removed_local == ["step"], "only original probe step external becomes local")
    chunks, copied, cursor = [], [], 0

    def append(value, origin, label, source_start=None, source_end=None):
        nonlocal cursor
        chunks.append(value)
        copied.append({"output_start": cursor, "output_end": cursor + len(value),
                       "origin": origin, "label": label,
                       "source_start": source_start, "source_end": source_end,
                       "identity": C.identity(value)})
        cursor += len(value)

    append(owner["module"], "owners", "module", 0, len(owner["module"]))
    export = b"exports(step,close,probe)\n"
    append(export, "generated", "exports")
    for row in owner["records"]:
        if row["kind"] == "external":
            append(row["raw"], "owners", row["name"], row["start"], row["end"])
    for row in retained:
        append(row["raw"], "probe", row["name"], row["start"], row["end"])
    for source_name, source in (("owners", owner), ("probe", probe)):
        for row in source["records"]:
            if row["kind"] == "definition":
                append(row["raw"], source_name, row["name"], row["start"], row["end"])
    joint = b"".join(chunks)
    current = builder.parse_source(joint, unit=True)
    C.need(current["exports"] == ["step", "close", "probe"]
           and list(current["definitions"]) == list(old["definitions"]) + ["probe"],
           "all11 original bodies and complete export order")
    for source in (old, test):
        for name, body in source["definitions"].items():
            C.need(current["definitions"][name] == body
                   and current["signatures"][name] == source["signatures"][name]
                   and current["calls"][name] == source["calls"][name],
                   "whole body, ABI and call targets unchanged " + name)
    expected_imports = dict(old["imports"])
    expected_imports.update({row["name"]: row["abi"] for row in retained})
    C.need(current["imports"] == expected_imports and "step" not in current["imports"],
           "exact merged externals and no redundant local step external")
    coordinate_inverses = {}
    for source_name, source, original in (
            ("owners", owner, owner_raw), ("probe", probe, probe_raw)):
        pieces = [source["module"], source["exports"]]
        for row in source["records"]:
            matches = [part for part in copied if part["origin"] == source_name
                       and part["source_start"] == row["start"]
                       and part["source_end"] == row["end"]]
            if matches:
                C.need(len(matches) == 1, "unique coordinate inverse segment")
                part = matches[0]
                value = joint[part["output_start"]:part["output_end"]]
                C.need(value == row["raw"], "whole copied source interval")
            else:
                C.need(source_name == "probe" and row["kind"] == "external"
                       and row["name"] not in {item["name"] for item in retained},
                       "only recorded redundant probe imports omitted")
                value = row["raw"]
            pieces.append(value)
        restored = b"".join(pieces)
        C.need(restored == original, "complete coordinate source inverse " + source_name)
        coordinate_inverses[source_name] = C.identity(restored)
    global_inverses = {}
    for source_name, source, original in (
            ("owners", owner, owner_raw), ("probe", probe, probe_raw)):
        prefix = source["module"] + source["exports"]
        prefix += b"".join(row["raw"] for row in source["records"]
                           if row["kind"] == "external")
        bodies = []
        for row in source["records"]:
            if row["kind"] == "definition":
                C.need(joint.count(row["raw"]) == 1, "unique complete preserved body")
                start = joint.index(row["raw"])
                bodies.append(joint[start:start + len(row["raw"])])
        restored = prefix + b"".join(bodies)
        C.need(restored == original, "complete whole-body source inverse " + source_name)
        global_inverses[source_name] = C.identity(restored)
    source_values = {"owners": owner_raw, "probe": probe_raw, "joint": joint}
    ledger = {
        "schema": "heptatorch.main3908.generator-probe64.composition.v1",
        "source_only": True, "native_qualification": "HOLD",
        "complete_sources": {name: {"identity": C.identity(value),
                                   "complete_text": value.decode("ascii")}
                             for name, value in source_values.items()},
        "original_module_line_unchanged": True,
        "exports_before": owner["exports"].decode("ascii"),
        "exports_after": export.decode("ascii"),
        "complete_copy_ranges": copied,
        "complete_probe_external_decisions": decisions,
        "complete_coordinate_inverses": coordinate_inverses,
        "complete_whole_body_inverses": global_inverses,
        "all10_Owner_bodies_equal": True, "complete_probe_body_equal": True,
        "all11_ABIs_and_calls_equal": True,
        "joint_import_ABIs": abi_map(current["imports"], C),
        "original_Owner_import_ABIs": abi_map(old["imports"], C),
        "original_probe_import_ABIs": abi_map(test["imports"], C),
        "original_probe_step_calls": builder.CALL.findall(
            test["definitions"]["probe"]).count(b"step"),
    }
    return joint, current, ledger


def unit_facts(builder, raw, parsed, name, path, C):
    all_calls = external_calls = 0
    bodies = []
    for function, body in parsed["definitions"].items():
        targets = [value.decode("ascii") for value in builder.CALL.findall(body)]
        C.need(len(targets) == body.count(b" = call("), "complete call-site parse")
        local = sum(target in parsed["definitions"] for target in targets)
        external = sum(target in parsed["imports"] for target in targets)
        C.need(local + external == len(targets), "every actual call resolved in unit")
        all_calls += len(targets)
        external_calls += external
        bodies.append({"name": function, "source": C.identity(body),
                       "ABI": abi(parsed["signatures"][function], C),
                       "all_call_sites": len(targets),
                       "external_call_sites": external,
                       "complete_callee_multiset": {
                           target: targets.count(target) for target in sorted(set(targets))}})
    row = {"name": name, "path": path, "source": C.identity(raw),
           "functions": parsed["functions"], "signatures": len(parsed["signatures"]),
           "blocks": parsed["blocks"], "instructions": parsed["instructions"],
           "exports": parsed["exports"], "imports": abi_map(parsed["imports"], C),
           "complete_defined_function_order": list(parsed["definitions"])}
    return row, {"name": name, "all_call_sites": all_calls,
                 "predicted_external_call_sites": external_calls}, bodies


def check_global(builder, records, C, packing, strict_limit):
    C.need(len(records) == 64 <= builder.LIMITS["objects"],
           "exact64 qualification compilation units")
    providers, rows, calls, body_bindings = {}, [], [], []
    names = [row["name"] for row in records]
    C.need(len(set(names)) == len(names), "unique complete unit names")
    for ordinal, record in enumerate(records):
        raw, parsed, name = record["raw"], record["parsed"], record["name"]
        row, metric, bodies = unit_facts(builder, raw, parsed, name, record["path"], C)
        C.need(row["functions"] <= packing["functions"]
               and row["blocks"] <= packing["blocks"]
               and row["instructions"] <= packing["instructions"],
               "original packing limits in " + name)
        rows.append(row)
        calls.append(metric)
        body_bindings.append({"ordinal": ordinal, "unit": name, "complete_bodies": bodies})
        for exported in parsed["exports"]:
            C.need(exported not in providers, "no duplicate global export " + exported)
            providers[exported] = {"unit": name, "ordinal": ordinal,
                                   "ABI": abi(parsed["signatures"][exported], C)}
    dependencies = {}
    for ordinal, record in enumerate(records):
        required = set()
        for name, signature in record["parsed"]["imports"].items():
            C.need(name in providers, "complete provider for " + name)
            provider = providers[name]
            C.need(provider["ABI"] == abi(signature, C)
                   and provider["ordinal"] < ordinal,
                   "exact complete import ABI and original forward module order " + name)
            required.add(provider["unit"])
        dependencies[record["name"]] = sorted(required)
    resolved = set()
    while len(resolved) < len(records):
        ready = {name for name, deps in dependencies.items()
                 if name not in resolved and set(deps) <= resolved}
        C.need(bool(ready), "complete acyclic module dependencies")
        resolved.update(ready)
    total = sum(row["all_call_sites"] for row in calls)
    external = sum(row["predicted_external_call_sites"] for row in calls)
    C.need(type(strict_limit) is int and strict_limit == 32768
           and external < strict_limit, "unchanged strict external calls <32768")
    return {"complete_unit_roster": rows, "complete_unit_call_metrics": calls,
            "complete_body_bindings": body_bindings,
            "complete_provider_ABIs": providers, "module_dependencies": dependencies,
            "total_native_defined_functions": sum(row["functions"] for row in rows),
            "global_exports": len(providers),
            "source_call_prediction": {"all_calls": total, "external_calls": external,
                                       "strict_limit": strict_limit,
                                       "actual_ELF_rows_received": False},
            "actual_objects_created": 0, "actual_image": None,
            "qualification": "HOLD"}


def check_inverse(joint, ledger, C):
    C.need(C.identity(joint) == ledger["complete_sources"]["joint"]["identity"],
           "whole joint source before reverse")
    cursor = 0
    for part in ledger["complete_copy_ranges"]:
        C.need(part["output_start"] == cursor
               and part["output_end"] > cursor
               and C.identity(joint[cursor:part["output_end"]]) == part["identity"],
               "all contiguous exact copied output intervals")
        cursor = part["output_end"]
    C.need(cursor == len(joint), "entire joint source covered")
    for source_name in ("owners", "probe"):
        original = ledger["complete_sources"][source_name]["complete_text"].encode("ascii")
        C.need(C.identity(original) == ledger["complete_sources"][source_name]["identity"],
               "complete original source in inverse ledger")
        C.need(ledger["complete_coordinate_inverses"][source_name]
               == ledger["complete_whole_body_inverses"][source_name]
               == C.identity(original), "both exact original source inverses")
    return True
