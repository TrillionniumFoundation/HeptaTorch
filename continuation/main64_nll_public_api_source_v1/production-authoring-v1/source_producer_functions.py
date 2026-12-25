def require(ok, message):
    if not ok:
        raise ValueError(message)



def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}



def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw



def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def require_bound():
    pins = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY,
            HOSTED_BINDING, PROJECTION, STRUCTURAL_AUDITOR, GRAPH,
            OBJECT_PROGRAM, OBJECT_CONTRACT, RETAINED_CONTRACT_INPUT,
            COMPONENT["ready"], COMPONENT["derivation"], COMPONENT["locators"]]
    for pin in pins:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "actual complete parent, component and SOURCE authorities")


def bind(repository, input_path, input_sha256):
    require_bound()
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "unchanged_complete_SOURCE4400_parent")
    binding4400 = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(binding4400) == 6 and binding4400[0] == root,
            "real complete six-slot SOURCE4400 binding")
    R = binding4400[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"), "fixed new production input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete actual input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE and I["execution_ready"] is True
            and R.same(I["parent_program"], PARENT) and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY)
            and R.same(I["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(I["hosted_source_binding"], HOSTED_BINDING)
            and R.same(I["component"], COMPONENT) and R.same(I["projection"], PROJECTION)
            and R.same(I["structural_auditor"], STRUCTURAL_AUDITOR) and R.same(I["graph"], GRAPH),
            "explicit whole SOURCE4400 parent and new NLL authorities")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "entire actually executing successor program")
    paths = [pin["path"] for pin in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in I["files"]) == I["python_files"],
            "whole runtime inventory, byte total and Python count")
    fixed = {pin["path"]: pin for pin in I["files"]}
    for pin in binding4400[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete original4400 dependency remains exact")
    roles = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY, HOSTED_BINDING,
             PROJECTION, STRUCTURAL_AUDITOR, GRAPH, OBJECT_PROGRAM, OBJECT_CONTRACT,
             RETAINED_CONTRACT_INPUT, I["derivation"], COMPONENT["ready"],
             COMPONENT["derivation"], COMPONENT["locators"]]
    for pin in roles:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every fixed role appears in the actual runtime")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    require(R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "all fourteen original toolchain limits unchanged")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, binding4400, I, input_fact


def services(P, binding4400):
    require(len(binding4400) == 6 and len(binding4400[3]) == 6,
            "actual SOURCE4400 and shared-UA bindings")
    return P.services(binding4400[1], binding4400[3])


def pin_occurs(value, pin, R):
    if type(value) is dict:
        if all(k in value for k in ("blob_sha", "bytes", "sha256")):
            if all(value[k] == pin[k] for k in ("blob_sha", "bytes", "sha256")):
                return True
        return any(pin_occurs(v, pin, R) for v in value.values())
    if type(value) is list:
        return any(pin_occurs(v, pin, R) for v in value)
    return False


def fixed_logical(take, R, descriptor):
    if "whole" in descriptor:
        raw = take(descriptor["whole"])
    else:
        manifest = R.decode(take(descriptor["parts_manifest"]))
        require(manifest["schema"] == "heptatorch.complete-utf8-parts.v1"
                and R.same(manifest["original"], descriptor["identity"])
                and R.same(manifest["parts"], descriptor["parts"]),
                "entire physical parts manifest matches the logical authority")
        pieces, offset = [], 0
        for ordinal, row in enumerate(descriptor["parts"]):
            require(row["ordinal"] == ordinal and row["byte_offset"] == offset,
                    "complete ordered logical byte coverage")
            part = take(row["pin"])
            require(len(part) == row["pin"]["bytes"], "whole physical part length")
            pieces.append(part)
            offset += len(part)
        raw = b"".join(pieces)
        require(offset == len(raw) == descriptor["identity"]["bytes"],
                "no missing, duplicated or trailing logical bytes")
    require(R.same(identity(raw), descriptor["identity"]), "all logical three identities")
    return raw


def read_components(root, A, R, I, D, facts):
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every whole authority is in the actual runtime")
        return A.fixed(root, R, pin, facts)

    ready = R.decode(take(COMPONENT["ready"]))
    CD = R.decode(take(COMPONENT["derivation"]))
    require(pin_occurs(ready, COMPONENT["derivation"], R)
            and R.same(CD["fixed_current_source_input"], PARENT_INPUT)
            and R.same(CD["original_fourteen_limits"], ORIGINAL_LIMITS)
            and CD["original_case_population_changed"] is False,
            "exact existing component and unchanged original case/limit domains")
    for pin in CD["original_sources"].values():
        take(pin)
    for pin in D["component_runtime_files"]:
        take(pin)
    K = A.module(take(PROJECTION), root / PROJECTION["path"],
                 "complete_NLL_public_API_forward_inverse")
    T = A.module(take(STRUCTURAL_AUDITOR), root / STRUCTURAL_AUDITOR["path"],
                 "unchanged_complete_HIA_SSA_edge_auditor")
    G = A.module(take(GRAPH), root / GRAPH["path"],
                 "unchanged_complete_unpruned_source_graph")
    return CD, K, T, G, take


def construct(root, P, R, binding4400, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    parent = P.read_stage(*binding4400, *previous, parent4400_output)
    require(parent["status"] == P.READ_STATUS and parent["profile"] == P.PROFILE
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete SOURCE4400 stage reader runs first")
    A, C = services(P, binding4400)
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    SD = R.decode(A.fixed(root, R, HOSTED_BINDING, facts))
    SR = R.decode(A.fixed(root, R, SOURCE_ARTIFACT_READY, facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT) and R.same(D["parent_ready"], PARENT_READY)
            and R.same(D["hosted_source_binding"], HOSTED_BINDING)
            and R.same(D["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(D["parent_derivation"], binding4400[4]["derivation"])
            and R.same(SD["parent"]["program"], PARENT)
            and R.same(SD["parent"]["input"], PARENT_INPUT)
            and R.same(SD["parent"]["ready"], PARENT_READY)
            and R.same(SD["parent"]["derivation"], D["parent_derivation"]),
            "entire original parent and independently constructed SOURCE bindings")
    expected_keys = sorted(set(SD) - {"schema", "status",
                                     "production_SOURCE_program", "production_input"})
    require(D["retained_hosted_binding_keys"] == expected_keys,
            "all complete hosted binding fields retained")
    for key in expected_keys:
        require(R.same(D[key], SD[key]), "entire fixed SOURCE field " + key)
    require(SR["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and SR["source_artifact_complete"] is True and SR["execution_ready"] is False
            and R.same(SR["complete_source_binding"], HOSTED_BINDING)
            and R.same(SR["after_runtime"], D["after_runtime"])
            and R.same(SR["after_counts"], D["after_counts"])
            and R.same(SR["source82"], D["source82_after"])
            and R.same(SR["client14"], D["client14_after"])
            and R.same(SR["original14_limits"], ORIGINAL_LIMITS),
            "complete pure-source artifact is exact and gives no execution qualification")
    require(R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14_before"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(PD["after_counts"], D["before_counts"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14_before"])
            and R.same(binding4400[4]["client14"], D["client14_before"]),
            "whole original4400 source and old14 remain actual historical authorities")
    before = A.whole_tree(R, parent4400_output / "source82", D["source82_before"])
    old_client = A.whole_tree(R, parent4400_output / "client14", D["client14_before"])
    require(len(before) == 82 and len(old_client) == 14
            and set(before) == set(D["source82_after"])
            and set(old_client) == set(D["client14_after"]),
            "complete actual before/after source and client domains")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14_after"])
            and R.same(D["client14"], D["client14_after"])
            and R.same(D["original14_limits"], ORIGINAL_LIMITS)
            and D["manifest_name_suffix"] == MANIFEST_SUFFIX,
            "actual input, component successor and all original limits agree")
    B = A.module(before[BUILDER], parent4400_output / "source82" / BUILDER,
                 "NLL_unchanged_original_builder")
    require(R.same(B.LIMITS, ORIGINAL_LIMITS), "entire original builder limits")
    CD, K, T, G, take = read_components(root, A, R, I, D, facts)
    F = R.decode(fixed_logical(take, R, D["complete_finding"]))
    require(F["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and F["profile"] == PROFILE and F["qualification_transferred"] is False,
            "whole hosted finding with explicit source-only scope")
    for key in ("source82_before", "source82_after", "client14_before", "client14_after",
                "before_counts", "after_counts", "module_plan", "changed_functions",
                "added_functions", "source_deltas", "current_complete_callers",
                "full_logical_call_edge_changes", "original_object_domain_before",
                "original_object_domain_after"):
        require(R.same(F[key], D[key]), "whole original finding field " + key)
    after, client, projection = K.project_components(
        B, R, before, old_client, CD, take, identity, MANIFEST_SUFFIX)
    def canonical_operations(rows, unit):
        fields = ("kind", "path", "before", "after", "body", "name") if unit else (
            "kind", "before", "after", "body")
        return [{key: row[key] for key in fields if key in row} for row in rows]
    require(R.same(canonical_operations(projection["whole_unit_operations"], True),
                   canonical_operations(F["complete_forward_and_inverse"]["unit_edits"], True))
            and R.same(canonical_operations(projection["whole_aggregate_operations"], False),
                       canonical_operations(F["complete_forward_and_inverse"]["aggregate_edits"], False)),
            "all complete native forward operations match independent whole construction")
    require(R.same({n: identity(raw) for n, raw in after.items()}, D["source82_after"])
            and R.same({n: identity(raw) for n, raw in client.items()}, D["client14_after"])
            and sorted(n for n in before if before[n] != after[n]) == D["changed_source_paths"]
            and sum(before[n] == after[n] for n in before) == 73
            and sorted(n for n in old_client if old_client[n] != client[n]) == D["changed_clients"]
            and sum(old_client[n] == client[n] for n in old_client) == 11,
            "every whole successor identity with exactly nine source and three current client changes")
    require(set(D["candidate_carriers"]) == set(D["changed_source_paths"]),
            "complete nine-path candidate domain")
    for name, carrier in D["candidate_carriers"].items():
        require(R.same(carrier["identity"], D["source82_after"][name])
                and fixed_logical(take, R, carrier) == after[name],
                "whole fixed candidate carrier equals recomputed current bytes")
    for row in F["complete_forward_and_inverse"]["source82_client_whole_replacements"]:
        require(before[row["source_path"]] == row["before_source82_body"].encode("utf-8")
                and after[row["source_path"]] == row["after_body"].encode("utf-8")
                and after[row["source_path"]] == client[row["current_client_path"]],
                "full original13 and current14 replacement endpoints remain separate")
    retained = R.decode(take(RETAINED_CONTRACT_INPUT))
    require(R.same(D["retained68"]["input"], RETAINED_CONTRACT_INPUT)
            and retained["retained_commit"] == D["retained68"]["commit"]
            and retained["retained_tree"] == D["retained68"]["tree"]
            and R.same(retained["retained_files"], D["retained68"]["files"])
            and len(retained["retained_files"]) == 68
            and R.same(retained["limits"], ORIGINAL_LIMITS),
            "entire original retained68 descriptors and cold limits unchanged")
    return before, after, client, D, PD, (CD, K, T, G, take, F), parent, facts, projection


def complete_callers(B, units, targets):
    result = {name: {} for name in targets}
    logical = {}
    for unit, _, parsed in units:
        for caller, body in parsed["definitions"].items():
            counts = {}
            for raw_target in B.CALL.findall(body):
                target = raw_target.decode("ascii")
                logical.setdefault(target, set()).add(unit["name"] + "::" + caller)
                if target in result:
                    counts[target] = counts.get(target, 0) + 1
            for target, count in counts.items():
                sig = parsed["signatures"][caller]
                result[target][unit["name"] + "::" + caller] = {
                    "function": identity(body), "call_count": count,
                    "typed_ABI": [[t.decode("ascii") for t in sig[0]],
                                  [t.decode("ascii") for t in sig[1]],
                                  sorted(t.decode("ascii") for t in sig[2])]}
    return result, logical


def verify_source_maps(R, B, before, after, D, PD, components, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    CD, K, T, G, take, F = components
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and external == expected["external_calls"],
                "both whole source counts including every support-unit call")
    require(old_summary["functions"] == 4400 and new_summary["functions"] == 4403
            and R.same(identity(old_raw), D["before_runtime"])
            and R.same(identity(new_raw), D["after_runtime"]), "actual SOURCE4400 to4403 identities")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(new_owners == dict(old_owners, **{n: LAYER for n in HELPERS})
            and list(new["definitions"]) == list(old["definitions"]) + HELPERS
            and set(new["signatures"]) == set(old["signatures"]) | set(HELPERS),
            "all original owners/order and only three new internal definitions")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(old["signatures"][name] == new["signatures"][name]
                and body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0]
                and ((body != following) == (name in TARGETS)),
                "every original ABI/effect header and all4397 other whole bodies")
    require([r["name"] for r in D["changed_functions"]] == TARGETS
            and [r["name"] for r in D["added_functions"]] == HELPERS,
            "fixed three original changes and three ordered helpers")
    for row in D["changed_functions"]:
        name, sig = row["name"], old["signatures"][row["name"]]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == old_owners[name] == new_owners[name]
                and row["source_path"] == SOURCE + "units/" + row["owner"] + ".hepta"
                and R.same(identity(old["definitions"][name]), row["before"])
                and R.same(identity(new["definitions"][name]), row["after"])
                and R.same(abi, row["original_ABI"]) and R.same(abi, row["current_ABI"]),
                "every whole changed function, physical owner and exact ABI")
    for row in D["added_functions"]:
        name, sig = row["name"], new["signatures"][row["name"]]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == LAYER and row["source_path"] == SOURCE + "units/" + LAYER + ".hepta"
                and R.same(identity(new["definitions"][name]), row["identity"])
                and R.same(abi, row["ABI"]), "every full new helper and actual typed ABI")
    for row in PD["changed_functions"] + PD["added_functions"]:
        name = row["name"]
        expected = row["after"] if "after" in row else row["identity"]
        require(name not in TARGETS + HELPERS
                and old["definitions"][name] == new["definitions"][name]
                and R.same(identity(new["definitions"][name]), expected),
                "all original4400 four-component functions remain exact")

    old_map = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_map = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_map) == list(new_map) and len(old_map) == 64, "all64 original unit names/order")
    import_rows = CD["import_additions"]
    import_names = [r["name"] for r in import_rows]
    import_abi = {row["name"]: new_map[row["owner"]][2]["signatures"][row["name"]]
                  for row in import_rows}
    records, changed = [], []
    for name, (_, body, parsed) in old_map.items():
        unit, following, current = new_map[name]
        additions = HELPERS if name == LAYER else []
        added_imports = import_names if name == LAYER else []
        require(list(current["definitions"]) == list(parsed["definitions"]) + additions
                and current["exports"] == parsed["exports"] + additions
                and list(current["imports"]) == list(parsed["imports"]) + added_imports,
                "entire old unit definition/export/import order and fixed additions")
        for symbol, sig in parsed["signatures"].items():
            require(current["signatures"][symbol] == sig, "all original unit ABI/effect declarations")
        for symbol in added_imports:
            require(symbol not in parsed["signatures"]
                    and current["imports"][symbol] == import_abi[symbol],
                    "new import binds actual complete provider ABI")
        for symbol in HELPERS:
            require(symbol not in parsed["signatures"] and symbol not in parsed["exports"]
                    and all(v != symbol.encode("ascii") for fn in parsed["definitions"].values()
                            for v in B.CALL.findall(fn)),
                    "all64 original definitions/imports/exports/calls collision domain")
        require((body != following) == (name in CHANGED_UNITS),
                "exact three changed whole units and61 preserved")
        if body != following:
            changed.append(name)
        external = sum(target.decode("ascii") in current["imports"]
                       for fn in current["definitions"].values() for target in B.CALL.findall(fn))
        records.append({
            "name": name, "path": unit["path"], "identity": identity(following),
            "counts": {"functions": len(current["definitions"]),
                       "signatures": len(current["signatures"]), "imports": len(current["imports"]),
                       "blocks": current["blocks"], "instructions": current["instructions"],
                       "source_bytes": len(following)}, "external_calls": external})
    require(sorted(changed) == sorted(D["changed_units"]) and len(changed) == 3
            and R.same(records, D["module_plan"]["units"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "entire64 records and complete module graph match actual physical source")
    expected_dependencies = copy.deepcopy(old_summary["module_dependencies"])
    expected_dependencies[LAYER] = sorted(set(expected_dependencies[LAYER])
                                         | {row["owner"] for row in import_rows})
    require(R.same(expected_dependencies, new_summary["module_dependencies"]),
            "only the declared import providers may extend the old module dependencies")
    manifest = R.decode(after[MANIFEST])
    done, layers = set(), []
    dependencies = new_summary["module_dependencies"]
    while len(done) < 64:
        row = [u["name"] for u in manifest["units"]
               if u["name"] not in done and set(dependencies[u["name"]]) <= done]
        require(row, "complete module graph is acyclic")
        layers.append(row)
        done.update(row)
    require(R.same(layers, D["module_plan"]["topological_layers"]),
            "all actual complete module topological layers")

    tracked = TARGETS + HELPERS
    actual_before, logical_before = complete_callers(B, old_units, tracked)
    actual_after, logical_after = complete_callers(B, new_units, tracked)
    require(R.same(actual_before, F["current_complete_callers"]["before"])
            and R.same(actual_after, F["current_complete_callers"]["after"]),
            "every complete current caller, multiplicity and actual typed ABI")
    for row in D["added_functions"]:
        require(not logical_before.get(row["name"])
                and R.same(actual_after[row["name"]], row["complete_callers"]),
                "new-helper complete caller domain and no earlier collision")
    edge_changes = {}
    for name in sorted(set(logical_before) | set(logical_after)):
        earlier = sorted(logical_before.get(name, ()))
        following = sorted(logical_after.get(name, ()))
        if earlier != following:
            edge_changes[name] = {"before": earlier, "after": following,
                                 "added": sorted(set(following) - set(earlier)),
                                 "removed": sorted(set(earlier) - set(following))}
    require(R.same(edge_changes, F["full_logical_call_edge_changes"]),
            "all logical caller changes without pruning unrelated targets")
    for units, expected in ((old_units, old_external), (new_units, new_external)):
        counted = sum(target.decode("ascii") in p["imports"] for _, _, p in units
                      for body in p["definitions"].values() for target in B.CALL.findall(body))
        require(counted == expected, "all64 external calls including support units")
        require(all(target.decode("ascii") != caller for _, _, p in units
                    for caller, body in p["definitions"].items() for target in B.CALL.findall(body)),
                "all complete functions have no direct self-call before graph comparison")
    deltas = {
        "runtime_bytes": len(new_raw) - len(old_raw),
        "functions": new_summary["functions"] - old_summary["functions"],
        "blocks": new_summary["blocks"] - old_summary["blocks"],
        "instructions": new_summary["instructions"] - old_summary["instructions"],
        "external_calls": new_external - old_external,
        "call_instructions": sum(len(B.CALL.findall(body)) for body in new["definitions"].values())
                             - sum(len(B.CALL.findall(body)) for body in old["definitions"].values())}
    require(R.same(deltas, D["source_deltas"]), "all actual whole-source deltas")

    structural = {"before": {}, "after": {}}
    for label, mapping in (("before", old_map), ("after", new_map)):
        for owner in CHANGED_UNITS:
            parsed = T.parse_unit(mapping[owner][1].decode("ascii"))
            for name in tracked:
                if name in parsed["definitions"]:
                    structural[label][name] = T.audit_function(
                        parsed["definitions"][name], parsed["signatures"], R.decode)
    require(set(structural["before"]) == set(TARGETS)
            and set(structural["after"]) == set(tracked),
            "complete original/current SSA, edge and call checks for all six functions")
    return {
        "source_summary": new_summary, "external_calls": new_external, "source_deltas": deltas,
        "actual_all64_before_callers": actual_before, "actual_all64_after_callers": actual_after,
        "complete_caller_edge_changes": edge_changes,
        "selected_full_SSA_edge_call_checks": structural,
        "all4400_original_ABIs_and_owners_preserved": True,
        "all4397_other_runtime_bodies_unchanged": True, "all61_other_whole_units_unchanged": True,
        "new_internal_HIA_definitions_and_exports": HELPERS,
        "complete_new_import_provider_ABIs_verified": import_names,
        "whole82_inverse_and_current14_gate_completed": True,
        "complete_original4400_stage_read_before_transform": True,
        "all_ancestor_capsule_scope_and_effect_gates_retained_in_original_parent": True,
        "new_component_whole_forward_inverse_recomputed": True,
        "original_new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "original14_limits": ORIGINAL_LIMITS,
        "actual_machine_code_size_or_stack_not_inferred": True}


def verify_global_authorities(root, A, R, B, I, D, components,
                              before, after, old_state, new_state, facts):
    CD, K, T, G, take, F = components
    inspector_pin = D["original_authorities"]["stack_inspector"]
    inspector = take(inspector_pin)
    require(inspector == before["tools/stack_budget/inspect_stack.py"]
            == after["tools/stack_budget/inspect_stack.py"],
            "unchanged entire physical stack inspector and direct-self edge rule")
    graphs = {}
    for label, state in (("before", old_state), ("after", new_state)):
        pin = D["complete_static_call_graphs"][label]
        expected = R.decode(fixed_logical(take, R, pin))
        actual = G.complete_graph(B, state[1])
        require(R.same(actual, expected)
                and actual["node_count"] == len(actual["complete_acyclic_topological_resolution"])
                and actual["mode_specialization_used_for_graph"] is False
                and actual["compiled_frames_or_stack_bytes_supplied"] is False,
                "complete all-branch graph and acyclic resolution recomputed")
        graphs[label] = {
            "whole_graph": pin, "canonical_complete_graph_identity": identity(R.encode(actual)),
            "node_count": actual["node_count"], "edge_count": actual["edge_count"],
            "all_graph_values_compared": True, "acyclic": True,
            "direct_self_call_exclusion_matches_original_inspector": True,
            "mode_specialization_used_for_graph": False,
            "actual_physical_object_inspect_and_longest_still_required": True}
    O = A.module(take(OBJECT_PROGRAM), root / OBJECT_PROGRAM["path"],
                 "unchanged_pure_original52_object_domain")
    contract = R.decode(take(OBJECT_CONTRACT))
    require(R.same(contract["limits"], ORIGINAL_LIMITS), "original complete object-domain limits")
    domains = {}
    for label, source in (("before", before), ("after", after)):
        actual = O.derive_domain(contract, {n: identity(raw) for n, raw in source.items()},
                                 R.decode(source[MANIFEST]))
        require(R.same(actual, D["original_object_domain_" + label])
                and actual["counts"]["original_units"] == 52
                and actual["counts"]["current_units"] == 64
                and actual["all_eligible_original_object_gates_retained"] is True
                and actual["qualification_transferred"] is False,
                "complete original52 partition from actual whole source82")
        domains[label] = actual
    require(domains["after"]["counts"]["unchanged_original_objects"] == 22
            and domains["after"]["counts"]["changed_original_units"] == 30
            and domains["after"]["counts"]["new_units"] == 12
            and domains["after"]["counts"]["without_original_object_equality"] == 42,
            "actual NLL successor object domain without reusing changed original objects")
    return {"complete_source_graphs": graphs, "original_object_domains": domains,
            "source82_whole_read_before_domain_derivation": True,
            "separate_O_physical_admission_executed": False,
            "compiled_stack_metadata_or_maximum_path_measured": False,
            "fresh_two_cold_required": True, "qualification_transferred": False}


def calculate(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output, output):
    before, after, client, D, PD, components, parent, facts, projection = construct(
        root, P, R, binding4400, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, parent4400_output)
    A, C = services(P, binding4400)
    files = {**{("source82", n): raw for n, raw in after.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete final products and one report; no hidden parent subtree")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "every complete physical successor file equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "NLL_complete_original_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "whole unchanged original builder and all fourteen limits")
    prior = A.check_sources(B, R, parent4400_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_source_maps(R, B, before, after, D, PD, components, prior, candidate)
    global_proof = verify_global_authorities(
        root, A, R, B, I, D, components, before, after, prior, candidate, facts)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14_after"])
    require(type(imports) is dict,
            "complete new client14 imported through the unchanged source-only importer")
    return {
        "schema": "heptatorch.main64.nll-public.production-report.v1",
        "status": REPORT_STATUS, "profile": PROFILE,
        "input": input_fact, "derivation": I["derivation"],
        "source_artifact_ready": SOURCE_ARTIFACT_READY, "hosted_source_binding": HOSTED_BINDING,
        "parent4400_output": str(parent4400_output),
        "parent_complete4400_source_readback": parent,
        "complete_parent_history_preserved": True,
        "source_runtime": D["after_runtime"], "source_checks": proof,
        "complete_component_projection": projection,
        "complete_global_source_authorities": global_proof,
        "source82_count": 82, "source82_changed": 9, "source82_unchanged": 73,
        "whole_client14": D["client14_after"], "client14_count": 14,
        "historical_client14": D["client14_before"], "client14_changed": 3, "client14_unchanged": 11,
        "all14_clients_whole_unchanged": False,
        "source13_and_current14_remain_separate": True, "actual_python_source_import": imports,
        "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
        "retained68_descriptors_preserved": D["retained68"],
        "retained68_physical_checkout_read_in_this_SOURCE": False,
        "original_retained68_and_tool_physical_read_required_before_cold": True,
        "public_source_merge_complete": True, "cold_build_executed": False,
        "native_executed": False, "Torch_executed": False,
        "numerical_qualification": False, "compatibility_qualification": False,
        "qualification_transferred": False,
        "new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "component_template_savings_are_not_image_or_stack_measurements": True,
        "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output,
                remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
                parent4400_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, binding4400, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, parent4400_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independently recomputed report bytes and complete JSON value")
    return {"status": READ_STATUS, "report": {"fact": fact, "value": value},
            "profile": PROFILE, "public_source_merge_complete": True,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False}


def run_source(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
               parent4400_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output, batchnorm_output, closed_round_output,
                                 parent4400_output)),
            "fresh independent final output outside every retained parent root")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, binding4400, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, parent4400_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, binding4400, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, parent4400_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, binding4400, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output,
                       batchnorm_output, closed_round_output, parent4400_output, output)


def stage_history(root, previous, output, creating):
    require(len(previous) == 14 and output.name == STAGE_BASENAME
            and output == output.resolve() and not output.is_symlink(),
            "actual final stage root and all fourteen previous directories")
    container = output.parent / HISTORY_BASENAME
    history = container / STAGE_BASENAME
    require(container.parent == output.parent and history.parent == container
            and history == history.resolve() and container == container.resolve()
            and not history.is_symlink() and not container.is_symlink()
            and all(base != container and base not in container.parents and container not in base.parents
                    for base in (root, output, *previous)),
            "disjoint parent container preserves both4400 and its4397 historical outputs")
    if creating:
        require(not container.exists() and not history.exists() and not output.exists(),
                "fresh parent history container and final output")
    else:
        require(container.is_dir() and history.is_dir() and output.is_dir(),
                "read-only stage requires the complete preserved parent histories")
    return history


def run_stage(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, True)
    saved_parent = P.run_stage(*binding4400, *previous, history)
    independently_read_parent = P.read_stage(*binding4400, *previous, history)
    require(R.same(saved_parent, independently_read_parent)
            and independently_read_parent["status"]
                == P.READ_STATUS,
            "entire original parent run equals its real independent read before new projection")
    del saved_parent, independently_read_parent
    return run_source(root, P, R, binding4400, I, input_fact, *previous, history, output)


def read_stage(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, False)
    # The natural reader invokes the unchanged complete P70 stage reader; no run or repair.
    return read_source(root, P, R, binding4400, I, input_fact, *previous, history, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "fourteen-output",
                 "conv-output", "remaining-output", "parameters-output", "pool-output",
                 "dropout-output", "gather-output", "pure-shrink-output",
                 "batchnorm-output", "closed-round-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output",
                             "dropout_output", "gather_output", "pure_shrink_output",
                             "batchnorm_output", "closed_round_output")]
    output = Path(args.output).resolve()
    result = (run_stage if args.mode == "run" else read_stage)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


