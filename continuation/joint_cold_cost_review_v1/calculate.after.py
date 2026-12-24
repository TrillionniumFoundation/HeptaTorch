def calculate(repository, I, parent_source, parent_client, custody):
    packages = package_inputs(repository, I, custody)
    independent = {}
    for package in PACKAGES:
        item = packages[package]
        independent[package] = item["module"].calculate(
            repository, item["input"], parent_source, parent_client, custody)
    C, parent, original_client, _, _, old_summary, _ = independent["bool_clone"]
    need(len(parent) == 70 and len(original_client) == 14
         and same(C["counts"], I["original_counts"]), "complete shared original70 and14")
    for package in PACKAGES:
        value = independent[package]
        need(same(value[0], C) and value[1] == parent and same(value[5], old_summary),
             "every standalone calculation consumed exactly the same complete original source")
        if package != "i64":
            need(value[2] == original_client, "three source repairs retain the original recovered14")
    final_client = independent["i64"][2]
    need(same({name: {key: identity(raw)[key] for key in ("bytes", "sha256")}
               for name, raw in original_client.items()}, C["after_client14"])
         and same({name: identity(raw) for name, raw in final_client.items()}, I["expected_client14"])
         and same(I["expected_client14"], packages["i64"]["input"]["expected_client14"]),
         "recovered14 and separately derived eight-operation14 are explicitly distinguished")
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "joint_original_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
         and same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "complete original builder and all14 unmodified limits")
    old_parsed = builder.parse_source(parent[RUNTIME])
    old_manifest = decode(parent[MANIFEST])
    old_units = parsed_units(builder, parent, old_manifest)
    old_owners = {name: entry["name"] for entry, _, parsed in old_units
                  if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owners, proof["ownership"]) and len(old_owners) == 4211
         and external_calls(builder, old_units) == 22154,
         "all original4211 owners and all22154 original external source call sites")
    changed = dict(parent)
    expected_definitions = dict(old_parsed["definitions"])
    expected_calls = copy.deepcopy(old_parsed["calls"])
    routes, delta, source_counts = [], dict(functions=0, blocks=0, instructions=0), {}
    standalone_parsed_cache = {}
    for package in PACKAGES:
        standalone = independent[package][3]
        parsed = builder.parse_source(standalone[RUNTIME])
        standalone_parsed_cache[package] = (standalone[RUNTIME], parsed)
        for key in delta:
            delta[key] += parsed[key] - old_parsed[key]
        source_counts[package] = dict(
            runtime={key: parsed[key] for key in delta},
            external_call_sites=external_calls(builder, parsed_units(
                builder, standalone, decode(standalone[MANIFEST]))),
            changed_source_files=sorted(name for name in parent if parent[name] != standalone[name]),
            complete_after_source70={name: identity(raw) for name, raw in standalone.items()},
            original_manifest_object_expectations=independent[package][6])
    for item in runtime_routes(repository, packages, custody):
        route, package = item["route"], item["package"]
        name, unit = route["name"], route["owner_unit"]
        before = custody.read(relative(repository, route["before"]["path"]), route["before"], 1 << 20)
        after = custody.read(relative(repository, route["after"]["path"]), route["after"], 1 << 20)
        cached_raw, standalone = standalone_parsed_cache[package]
        need(cached_raw is independent[package][3][RUNTIME],
             "same immutable independently read aggregate object for local parse reuse")
        need(unit in RUNTIME_UNITS and old_owners[name] == unit
             and before == old_parsed["definitions"][name]
             and after == standalone["definitions"][name],
             "each complete replacement belongs to its exact original and independently calculated owner")
        need(name not in [row["name"] for row in routes], "no overlapping complete function replacement")
        expected_definitions[name] = after
        expected_calls[name] = standalone["calls"][name]
        for path in (RUNTIME, SOURCE_ROOT + "units/" + unit + ".hepta"):
            need(changed[path].count(before) == 1, "one complete function replacement site")
            changed[path] = changed[path].replace(before, after)
        routes.append(dict(package=package, family=item["family"], **copy.deepcopy(route),
                           whole_forward_inverse=True))
    need(same([row["name"] for row in routes], I["changed_functions"]),
         "all seven fixed complete aggregate routes in declared order")
    owner_candidate = independent["readonly_owner"][3]
    for path in (OWNER, BUILDER):
        changed[path] = owner_candidate[path]
        need(same(identity(changed[path]), I["expected_support_files"][path]),
             "exact independent Owner support and complete builder")
    need(owner_candidate[RUNTIME] == parent[RUNTIME]
         and set(name for name in parent if parent[name] != owner_candidate[name]) == {OWNER, BUILDER, MANIFEST},
         "Owner standalone changed no aggregate function or unrelated source")
    current_builder = load_module(changed[BUILDER], relative(parent_source, BUILDER),
                                  "joint_owner_current_builder")
    need(same(current_builder.LIMITS, C["limits"])
         and set(current_builder.SUPPORT) == set(builder.SUPPORT)
         and all(current_builder.SUPPORT[name] == builder.SUPPORT[name]
                 for name in builder.SUPPORT if name != "owners")
         and current_builder.SUPPORT["owners"] == identity(changed[OWNER])["sha256"],
         "only the complete Owner support hash changes, with all14 limits unchanged")
    parsed = current_builder.parse_source(changed[RUNTIME])
    need(same(identity(changed[RUNTIME]), I["expected_composed_runtime"])
         and list(parsed["definitions"]) == list(old_parsed["definitions"])
         and parsed["definitions"] == expected_definitions
         and parsed["signatures"] == old_parsed["signatures"]
         and parsed["calls"] == expected_calls,
         "whole aggregate identity, all4211 bodies/order/ABI and only approved call-site changes")
    for key in delta:
        need(type(I["composed_runtime_counts"][key]) is int
             and parsed[key] == old_parsed[key] + delta[key] == I["composed_runtime_counts"][key],
             "complete aggregate counts equal the independently calculated disjoint deltas")
    need(parsed["functions"] == 4211 and delta["functions"] == 0
         and len(routes) == 7, "seven complete changed functions and zero added functions")
    inverse = {path: changed[path] for path in (
        RUNTIME, *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in RUNTIME_UNITS))}
    for route in reversed(routes):
        before = custody.read(relative(repository, route["before"]["path"]), route["before"])
        after = custody.read(relative(repository, route["after"]["path"]), route["after"])
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            need(inverse[path].count(after) == 1, "one complete inverse replacement site")
            inverse[path] = inverse[path].replace(after, before)
    need(all(inverse[path] == parent[path] for path in inverse),
         "complete aggregate and all three changed runtime units restore every original byte")
    for unit in RUNTIME_UNITS:
        path = SOURCE_ROOT + "units/" + unit + ".hepta"
        before = builder.parse_source(parent[path], unit=True)
        after = current_builder.parse_source(changed[path], unit=True)
        need(before["imports"] == after["imports"] and before["exports"] == after["exports"]
             and before["signatures"] == after["signatures"]
             and list(before["definitions"]) == list(after["definitions"]),
             "all three original runtime unit imports/exports/ABIs/declaration order")
        need(same(identity(changed[path]), I["expected_composed_runtime_units"][unit]),
             "predetermined complete combined runtime-unit identity")
    old_owner = builder.parse_source(parent[OWNER], unit=True)
    new_owner = current_builder.parse_source(changed[OWNER], unit=True)
    need(list(old_owner["definitions"]) == list(new_owner["definitions"])
         and len(new_owner["definitions"]) == 10
         and [name for name in old_owner["definitions"]
              if old_owner["definitions"][name] != new_owner["definitions"][name]] == ["step_impl"]
         and all(old_owner["signatures"][name] == new_owner["signatures"][name]
                 for name in old_owner["signatures"])
         and old_owner["exports"] == new_owner["exports"]
         and set(new_owner["imports"]) - set(old_owner["imports"]) == {"so_slot_lookup", "dptr"},
         "ten existing support functions, one whole step_impl and two original read-only imports")
    need("expected_native_sha256" not in old_manifest,
         "original manifest has no native image expectation to transfer")
    manifest = copy.deepcopy(old_manifest)
    manifest["name"] += "-current-core-joint-repairs-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{key: parsed[key] for key in ("functions", "blocks", "instructions")})
    removed_objects = {}
    for entry in manifest["units"]:
        if entry["name"] in UNITS:
            if "expected_object_sha256" in entry:
                removed_objects[entry["name"]] = entry.pop("expected_object_sha256")
            entry["sha256"] = identity(changed[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])["sha256"]
    need(removed_objects == {"owners": "f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727"},
         "only the one actually present obsolete Owner object expectation is removed")
    changed[MANIFEST] = encode(manifest)
    need(same(identity(changed[MANIFEST]), I["expected_composed_manifest"]),
         "complete canonical common manifest identity")
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    for before, after in zip(old_manifest["units"], restored["units"]):
        if after["name"] in UNITS:
            after.clear()
            after.update(before)
        else:
            need(same(before, after), "every unchanged unit record and rng03 expectation retained")
    need(same(restored, old_manifest) and encode(restored) == parent[MANIFEST],
         "whole manifest inverse without dropping any original record")
    changed_paths = sorted([BUILDER, MANIFEST, RUNTIME,
                            *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in UNITS)])
    need(same(changed_paths, I["changed_source_files"])
         and sorted(name for name in parent if parent[name] != changed[name]) == changed_paths
         and len(changed_paths) == 7,
         "only seven complete source70 files change and the other63 remain identical")
    units = parsed_units(current_builder, changed, manifest)
    actual_calls = external_calls(current_builder, units)
    derived_calls = 22154 + sum(row["external_call_sites"] - 22154 for row in source_counts.values())
    need(type(I["composed_external_call_sites"]) is int
         and actual_calls == derived_calls == I["composed_external_call_sites"] == 22177,
         "every actual source external callsite and sum of independently derived package deltas")
    unchanged_units = sorted(entry["name"] for entry, raw, _ in units
                             if raw == parent[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])
    need(len(unchanged_units) == 48
         and set(entry["name"] for entry, _, _ in units) - set(unchanged_units) == set(UNITS),
         "exact four changed of52 units and48 complete unchanged source units")
    old_objects = {name + ".o": C["products"][name + ".o"] for name in unchanged_units}
    need(same(old_objects, I["future_unchanged_object_expectations"])
         and len(old_objects) == 48,
         "all48 complete original object expectations are future gates, not current compiled outputs")
    custody.stable()
    return C, parent, final_client, changed, routes, old_summary, dict(
        future_unchanged_objects=old_objects, standalone_complete_calculations=source_counts,
        removed_manifest_object_expectations=removed_objects)

