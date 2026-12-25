def nll_client_contract(repository, P, custody, before_client14, after_client14,
                        after_source82, *, before_source_input):
    """Bind separate historical14/current14 and historical13/source13 domains."""
    before_pin = KNOWN["nll_client_before_input"]
    component_pin = KNOWN["nll_client_component_derivation"]
    before_raw = custody.read(repository / before_pin["path"], before_pin, 4 << 20)
    component_raw = custody.read(repository / component_pin["path"], component_pin, 4 << 20)
    before = P.decode(before_raw)
    component = P.decode(component_raw)
    changed = ("heptatorch/_functional.py", "heptatorch/_tensor.py", "heptatorch/nn.py")
    require(P.same(before_source_input, before)
            and P.same(component["fixed_current_source_input"], before_pin)
            and type(before_client14) is dict and type(after_client14) is dict
            and len(before_client14) == len(after_client14) == 14
            and set(before_client14) == set(after_client14)
            and P.same(before_client14, before["client14"])
            and P.same(after_client14, component["complete_client14_after"]),
            "whole original4400 client14 and exact NLL successor14 remain separate")
    rows = component["clients"]
    require(type(rows) is list and len(rows) == 3
            and [row["path"] for row in rows] == list(changed),
            "only the three fixed complete NLL client transformations")
    for row in rows:
        require(set(row) == {"path", "before", "after", "operations",
                             "whole_method_coverage"}
                and P.same(row["before"], before_client14[row["path"]])
                and P.same(row["after"], after_client14[row["path"]])
                and type(row["operations"]) is list and row["operations"],
                "each complete client transformation binds its actual before and after")
        for operation in row["operations"]:
            require(type(operation) is dict
                    and set(operation) == {"kind", "before", "after"}
                    and type(operation["before"]) is str
                    and type(operation["after"]) is str
                    and operation["after"]
                    and operation["kind"] in (
                        "unique-complete-literal",
                        "append-original-donor-body-to-current-EOF")
                    and ((operation["kind"] == "unique-complete-literal"
                          and operation["before"] and operation["before"] != operation["after"])
                         or (operation["kind"] == "append-original-donor-body-to-current-EOF"
                             and operation["before"] == "")),
                    "complete fixed literal operations, including exact EOF appends")
    unchanged = sorted(set(before_client14) - set(changed))
    require(len(unchanged) == 11
            and all(P.same(before_client14[name], after_client14[name])
                    for name in unchanged)
            and sorted(name for name in before_client14
                       if not P.same(before_client14[name], after_client14[name]))
                == sorted(changed),
            "all eleven other complete current client files remain unchanged")
    before_source13 = {path: pin for path, pin in before["source82"].items()
                       if path.startswith("client/heptatorch/")}
    after_source13 = {path: pin for path, pin in after_source82.items()
                      if path.startswith("client/heptatorch/")}
    require(len(before_source13) == len(after_source13) == 13
            and set(before_source13) == set(after_source13)
            and all(path == "client/heptatorch/" + Path(path).name
                    for path in before_source13),
            "complete historical thirteen-file SOURCE client domain is unchanged")
    changed_source = ["client/" + name for name in changed]
    unchanged_source = sorted(set(before_source13) - set(changed_source))
    require(len(unchanged_source) == 10
            and all(P.same(after_source13["client/" + name], after_client14[name])
                    for name in changed)
            and all(P.same(before_source13[path], after_source13[path])
                    for path in unchanged_source),
            "only three SOURCE client copies become complete NLL current files; ten stay historical")
    for mapping in (before_client14, after_client14, before_source13, after_source13):
        require(all(type(pin) is dict
                    and set(pin) == {"blob_sha", "bytes", "sha256"}
                    and type(pin["bytes"]) is int and pin["bytes"] >= 0
                    and type(pin["blob_sha"]) is str
                    and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None
                    and type(pin["sha256"]) is str
                    and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None
                    for pin in mapping.values()),
                "every old/new client identity retains all three exact fields")
    before_manifest = before["source82"]["CLIENT_INPUTS.json"]
    after_manifest = after_source82["CLIENT_INPUTS.json"]
    for pin in (before_manifest, after_manifest):
        require(type(pin) is dict and set(pin) == {"blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "both complete CLIENT_INPUTS authorities are explicit")
    require(P.same(before["original14_limits"], component["original_fourteen_limits"])
            and component["original_case_population_changed"] is False,
            "client succession changes no original limit or case population")
    return dict(
        schema="heptatorch.nll-client-succession.contract.v1",
        original4400_input=before_pin, nll_component_derivation=component_pin,
        before_client14=before_client14, after_client14=after_client14,
        changed_current_paths=list(changed), unchanged_current_paths=unchanged,
        operations=[dict(path=row["path"], before=row["before"], after=row["after"],
                         operations=row["operations"]) for row in rows],
        before_source_client13=before_source13, after_source_client13=after_source13,
        changed_source_paths=changed_source, unchanged_source_paths=unchanged_source,
        before_client_inputs=before_manifest, after_client_inputs=after_manifest,
        original14_limits=before["original14_limits"],
        qualification_transferred=False)


def nll_apply_client_literals(raw, operations, *, reverse=False):
    """Apply every fixed byte literal in order, or its complete inverse."""
    require(type(raw) is bytes and type(operations) is list and type(reverse) is bool,
            "explicit whole bytes and exact literal direction")
    value = raw
    sequence = list(reversed(operations)) if reverse else operations
    for operation in sequence:
        before = operation["before"].encode("utf-8")
        after = operation["after"].encode("utf-8")
        if operation["kind"] == "append-original-donor-body-to-current-EOF":
            require(before == b"" and after, "exact nonempty fixed EOF addition")
            if reverse:
                require(value.endswith(after), "complete fixed addition is at actual EOF")
                value = value[:-len(after)]
            else:
                value = value + after
        else:
            require(operation["kind"] == "unique-complete-literal"
                    and before and after, "exact nonempty complete replacement")
            old, new = (after, before) if reverse else (before, after)
            require(value.count(old) == 1, "complete literal has one actual source occurrence")
            value = value.replace(old, new, 1)
    return value


def nll_expected_client_readback(contract, parent_output):
    """Canonical result shape, admitted only after all physical gates below."""
    return dict(
        schema="heptatorch.nll-client-succession.readback.v1",
        status="PASS_COMPLETE_NLL_CLIENT_SUCCESSION_READBACK",
        contract=contract,
        historical_current_client_root=str(parent_output / "nll-public-4400-history/shared-ua-entry/client14"),
        historical_source_client_root=str(parent_output / "nll-public-4400-history/shared-ua-entry/source82"),
        final_current_client_root=str(parent_output / "shared-ua-entry/client14"),
        final_source_client_root=str(parent_output / "shared-ua-entry/source82"),
        historical_current14_whole_read=True, final_current14_whole_read=True,
        three_current_file_forward_and_inverse_complete=True,
        eleven_other_current_files_byte_equal=True,
        historical_source13_whole_read=True, final_source13_whole_read=True,
        three_source_replacements_equal_final_current_bytes=True,
        ten_other_source_files_byte_equal=True,
        both_CLIENT_INPUTS_complete_original13_schema=True,
        no_historical_value_relabelled=True,
        native_executed=False, numerical_qualification=False,
        qualification_transferred=False)


def nll_read_client_succession(old_M, P, custody, contract, parent_output,
                              final_sources, final_clients):
    """Read complete real files; preserve old14/new14 and source13 independently."""
    before_root = parent_output / "nll-public-4400-history/shared-ua-entry/client14"
    source_before_root = parent_output / "nll-public-4400-history/shared-ua-entry/source82"
    before_clients = old_M.whole_tree(P, custody, before_root, contract["before_client14"])
    require(set(final_clients) == set(contract["after_client14"])
            and all(identity(raw) == contract["after_client14"][path]
                    for path, raw in final_clients.items()),
            "entire actual final current14 tree retains every complete identity")
    for row in contract["operations"]:
        path = row["path"]
        before, after = before_clients[path], final_clients[path]
        require(identity(before) == row["before"] and identity(after) == row["after"]
                and nll_apply_client_literals(before, row["operations"]) == after
                and nll_apply_client_literals(after, row["operations"], reverse=True) == before,
                "each entire NLL client forwards and inverses to its exact current parent")
    require(all(before_clients[path] == final_clients[path]
                for path in contract["unchanged_current_paths"]),
            "all eleven unchanged current clients compare as complete bytes")
    before_source13, after_source13 = {}, {}
    for path, expected in sorted(contract["before_source_client13"].items()):
        before = custody.read(source_before_root / path, expected)
        after = final_sources[path]
        require(identity(before) == expected
                and identity(after) == contract["after_source_client13"][path],
                "both complete physical SOURCE client identities")
        before_source13[path] = before
        after_source13[path] = after
    require(all(after_source13["client/" + name] == final_clients[name]
                for name in contract["changed_current_paths"])
            and all(before_source13[path] == after_source13[path]
                    for path in contract["unchanged_source_paths"]),
            "three whole replacement copies and ten whole historical copies remain distinct")
    before_manifest_raw = custody.read(source_before_root / "CLIENT_INPUTS.json",
                                       contract["before_client_inputs"])
    after_manifest_raw = final_sources["CLIENT_INPUTS.json"]
    require(identity(after_manifest_raw) == contract["after_client_inputs"],
            "complete real successor CLIENT_INPUTS identity")
    for raw, source_map in (
            (before_manifest_raw, contract["before_source_client13"]),
            (after_manifest_raw, contract["after_source_client13"])):
        manifest = P.decode(raw)
        expected = {Path(path).name: dict(bytes=pin["bytes"], sha256=pin["sha256"])
                    for path, pin in source_map.items()}
        require(type(manifest) is dict and len(manifest) == 13
                and P.same(manifest, expected)
                and all(type(pin) is dict and set(pin) == {"bytes", "sha256"}
                        for pin in manifest.values()),
                "whole CLIENT_INPUTS keeps exactly thirteen basename keys and original two-field values")
    custody.stable()
    return nll_expected_client_readback(contract, parent_output)

