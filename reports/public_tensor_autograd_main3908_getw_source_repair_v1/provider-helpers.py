
def getw_definition(c, raw, row, offset, expected_body, label):
    """Read the one exported provider definition from the entire fixed unit."""
    header = "fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)"
    interface = [["mutbuf", "u64"], ["u64"], ["read", "trap", "write"]]
    c.need(type(raw) is bytes and c.identity(raw) == row["source"],
           "whole getw provider unit identity: " + label)
    text = raw.decode("ascii", "strict")
    c.need(text.startswith("hia-asm.v1 hepta.hia.program.v8 " + row["name"] + "\n"
               + "exports(" + ",".join(row["exports"]) + ")\n")
           and row["exports"].count("getw") == 1 and "getw" not in row["imports"],
           "actual exported getw provider, not the private RNG definition: " + label)
    definitions = re.findall(
        r"^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n",
        text, re.M)
    c.need(definitions == row["complete_defined_function_order"]
           and len(definitions) == row["functions"] and definitions.count("getw") == 1,
           "entire declared provider definition order: " + label)
    matches = list(re.finditer(r"^fn getw\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",
                              text, re.M | re.S))
    c.need(len(matches) == 1 and type(offset) is int and offset >= 0
           and matches[0].start() == offset,
           "unique complete provider definition at its original byte offset: " + label)
    body = matches[0].group(0)
    c.need(body.startswith(header + "\n")
           and c.identity(body.encode("ascii")) == expected_body
           and raw[offset:offset + expected_body["bytes"]] == body.encode("ascii")
           and re.findall(r'\{"function":"([A-Za-z0-9_]+)"\}', body) == ["object_address"],
           "complete getw typed header, direct call and whole body identity: " + label)
    return dict(body=body, ABI=interface, module=row["source"], offset=offset,
                header=header, direct_callees=["object_address"])


def verify_getw_providers(c, record, source_plan, source_plan_identity,
                         current_raw, original_abi, current_abi):
    """Keep getw separate from the unchanged 204/221 selected interfaces."""
    c.need(record["schema"] == "heptatorch.public.autograd.main3908-getw-providers.v1",
           "fixed whole getw provider source schema")
    old = record["original"]
    new = record["current"]
    old_plan_raw = old["complete_source_plan"].encode("utf-8")
    c.need(c.identity(old_plan_raw) == old["source_plan_identity"],
           "entire original plan bytes")
    old_plan = c.decode(old_plan_raw)
    c.need(old_plan["source"] == original_abi["source"] == old["source"]
           and source_plan["source"] == current_abi["source"] == new["source"]
           and source_plan_identity == new["source_plan_identity"]
           and len(old_plan["unit_roster"]) == old_plan["units_planned"] == 63
           and len(source_plan["unit_roster"]) == source_plan["units_planned"] == 64,
           "both original whole plans and exact runtime source identities")
    for label, plan, item, storage_key in (
            ("original", old_plan, old, "blob"),
            ("current", source_plan, new, "blob_sha")):
        row = item["unit"]
        ordinal = item["ordinal"]
        c.need(type(ordinal) is int and ordinal == 5
               and plan["unit_roster"][ordinal] == row
               and [candidate for candidate in plan["unit_roster"]
                    if "getw" in candidate["exports"]] == [row],
               "unique global exported provider in the complete plan: " + label)
        storage = plan["unit_storage_receipts"][ordinal]
        c.need(storage == item["storage"] and storage["ordinal"] == ordinal
               and storage["name"] == row["name"] and storage["path"] == row["path"]
               and {key: storage[key] for key in ("bytes", "sha256")} == row["source"]
               and storage[storage_key] == item["module_blob"]
               and storage["whole_readback"] is True,
               "complete original unit storage receipt: " + label)
        manifest_raw = plan["manifest_raw"].encode("utf-8")
        manifest = c.decode(manifest_raw)
        c.need(c.identity(manifest_raw) == plan["manifest_identity"]
               and manifest == plan["manifest"]
               and manifest["runtime"]["sha256"] == item["source"]["sha256"]
               and len(manifest["units"]) == plan["units_planned"]
               and manifest["units"][ordinal] ==
                   dict(name=row["name"], path=row["path"], sha256=row["source"]["sha256"]),
               "whole original manifest joins the runtime and provider unit: " + label)
    old_raw = old["complete_unit"].encode("ascii")
    before = getw_definition(c, old_raw, old["unit"], old["offset"], record["body"], "original")
    after = getw_definition(c, current_raw, new["unit"], new["offset"], record["body"], "current")
    c.need(record["ABI"] == before["ABI"] == after["ABI"]
           and before["body"] == after["body"],
           "whole original and actual current getw bodies and typed interfaces are equal")
    return dict(original_body=before["body"], current_body=after["body"],
        admission=dict(original_source=old["source"], current_source=new["source"],
            original_plan=old["source_plan_identity"], current_plan=new["source_plan_identity"],
            original_provider=before, current_provider=after,
            separate_from_original204_and_current221_selected_interfaces=True,
            original_selected_rows_modified=False, current_selected_rows_modified=False,
            complete_transitive_closure_reproved=False, actual_HIA_executed=False))


def bind_getw_providers(c, root, native, inputs, contract, source_plan,
                       current_spec, original_abi, current_abi):
    name = "tools/public_tensor_autograd_main3908_frontend_v1/getw-provider-sources.json"
    raw, fact = c.whole(root / name, contract["production_files"][name])
    inputs[fact["path"]] = fact
    record = c.decode(raw)
    item = record["current"]
    relative = "tools/current_runtime/main3884_call_forwarders_source_v1/" + item["unit"]["path"]
    c.need(relative == item["repository_path"]
           == "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_04.hepta",
           "fixed current provider path within the existing native source checkout")
    current_raw, current_fact = c.whole(native / relative, item["unit"]["source"])
    inputs[current_fact["path"]] = current_fact
    result = verify_getw_providers(c, record, source_plan,
        current_spec["helper_sources"]["source_plan"]["identity"],
        current_raw, original_abi, current_abi)
    result["admission"]["complete_current_physical_readback"] = current_fact
    return result

