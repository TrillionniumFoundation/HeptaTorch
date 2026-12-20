"""Bind the complete historical Autograd lineage to the fixed main3908 core."""
import ast
import re


def transform(c, parent, current, edits, label):
    forward = parent
    for edit in edits:
        at, before, after = edit["offset"], edit["before"], edit["after"]
        c.need(type(at) is int and at >= 0 and forward[at:at + len(before)] == before,
               "exact forward coordinate: " + label)
        forward = forward[:at] + after + forward[at + len(before):]
    inverse = current
    for edit in reversed(edits):
        at, before, after = edit["offset"], edit["before"], edit["after"]
        c.need(inverse[at:at + len(after)] == after, "exact inverse coordinate: " + label)
        inverse = inverse[:at] + before + inverse[at + len(after):]
    c.need(forward == current and inverse == parent, "complete two-way source transform: " + label)


def methods(c, raw, name):
    tree = ast.parse(raw)
    node = next(item for item in tree.body if isinstance(item, ast.ClassDef) and item.name == name)
    rows, counts = {}, {}
    for item in node.body:
        if isinstance(item, ast.FunctionDef):
            ordinal = counts.get(item.name, 0)
            counts[item.name] = ordinal + 1
            rows[(item.name, ordinal)] = ast.get_source_segment(raw, item)
    c.need(bool(rows), "complete class methods: " + name)
    return node, rows


def historical_interfaces(c, original_abi, current_abi):
    """Bind all old typed interfaces, including the three original Owner rows."""
    old_rows = {row["name"]: row for row in original_abi["complete_selected_functions"]}
    new_rows = {row["name"]: row for row in current_abi["complete_selected_functions"]}
    owner_rows = {
        "step_impl": (
            "fn step_impl(s:readbuf,o:mutbuf,state:buffer,rw_b0:mutbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)",
            [["readbuf", "mutbuf", "buffer", "mutbuf"], ["buffer", "u32"],
             ["alloc", "read", "trap", "write"]]),
        "step": (
            "fn step(s0:readbuf,o0:mutbuf,st0:buffer,e0:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)",
            [["readbuf", "mutbuf", "buffer", "readbuf"], ["buffer", "u32"],
             ["alloc", "read", "trap", "write"]]),
        "close": (
            "fn close(state:buffer) -> () effects(alloc,trap) entry(b0)",
            [["buffer"], [], ["alloc", "trap"]]),
    }
    c.need(len(old_rows) == len(original_abi["complete_selected_functions"]) == 204
           and len(new_rows) == len(current_abi["complete_selected_functions"]) == 221
           and set(old_rows) <= set(new_rows)
           and all("ABI" in row for row in new_rows.values()),
           "all204 historical and221 current unique typed interface rows")
    c.need({name for name, row in old_rows.items() if "ABI" not in row} == set(owner_rows),
           "only the three original Owner rows lack serialized ABI")
    owner = original_abi["complete_support_module"]
    c.need(owner == current_abi["complete_support_module"]
           and c.identity(owner.encode("ascii")) == original_abi["Owner"] == current_abi["Owner"],
           "whole unchanged original Owner supplies the missing typed interfaces")
    interfaces = {name: row["ABI"] for name, row in old_rows.items() if "ABI" in row}
    for name, (header, interface) in owner_rows.items():
        old, new = old_rows[name], new_rows[name]
        body = old["body"]
        c.need(body.startswith(header + "\n") and body == new["body"]
               and type(old["offset"]) is int and old["offset"] >= 0
               and owner[old["offset"]:old["offset"] + len(body)] == body
               and owner.count(body) == 1
               and c.identity(body.encode("ascii")) ==
                   {key: old[key] for key in ("bytes", "sha256")} ==
                   {key: new[key] for key in ("bytes", "sha256")}
               and new["ABI"] == interface,
               "complete original Owner body and exact typed header: " + name)
        interfaces[name] = interface
    c.need(set(interfaces) == set(old_rows)
           and all(new_rows[name]["ABI"] == interface for name, interface in interfaces.items()),
           "all204 typed historical interfaces retained without omission")
    return old_rows, new_rows, interfaces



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

def bind(c, root, package, contract, current_abi, current_api, current_spec,
         native, source_plan, inputs, *, negation=None, absolute=None, subtraction=None, division=None, square=None, sqrt=None, exp=None):

    if exp is not None:
        c.need(exp["schema"] == "heptatorch.public.exp-verified-beforeimages.v1"
               and exp["source_extension_identity"] == contract["exp_extension"]["source_extension"]
               and exp["current_source"] == contract["source"]
               and exp["current_native"] == contract["native"] is None
               and exp["native_variant"] == contract["native_variant"] == "main3908-exp"
               and exp["native_execution_enabled"] is contract["native_execution_enabled"] is False
               and exp["historical_source"] == current_abi["source"]
               and exp["admission"]["complete_public221_bodies_unchanged"] is True
               and exp["admission"]["old_image_qualification_transferred"] is False,
               "complete new Exp binding precedes this historical source layer")
        contract = dict(contract, source=exp["historical_source"], native=exp["historical_native"])

    namespace = root / "tools/public_tensor_autograd_main3908_frontend_v1"
    complete_raw = c.whole(namespace / "source-derivations.json", contract["source_derivations"])[0]
    record = c.decode(complete_raw)
    c.need(record["schema"] == "heptatorch.public.autograd.main3908-complete-lineage.v1",
           "explicit historical source and current binding schema")
    parent_raw = record["complete_parent_source_derivations"].encode("utf-8")
    c.need(c.identity(parent_raw) == record["parent_source_derivations_identity"],
           "whole corrected parent source-derivations bytes")
    parent = c.decode(parent_raw)
    integration = record["current3908_integration"]
    c.need(len(parent["complete_file_derivations"]) == 21
           and set(integration["complete_file_rebindings"]) == set(parent["complete_file_derivations"]),
           "all twenty-one original source derivations remain present")
    for path, old in parent["complete_file_derivations"].items():
        row = integration["complete_file_rebindings"][path]
        c.need(row["complete_parent"] == old["complete_current"]
               and row["parent_identity"] == old["current_identity"],
               "new source binding starts from the whole exact historical result: " + path)
        transform(c, row["complete_parent"], row["complete_current"], row["complete_edits"], path)
        c.need(c.identity(row["complete_parent"].encode("utf-8")) == row["parent_identity"]
               and c.identity(row["complete_current"].encode("utf-8")) == row["current_identity"]
               and c.whole(root / row["path"], row["current_identity"])[0]
                    == row["complete_current"].encode("utf-8"),
               "whole current production source and original before-image: " + path)
    core = c.decode(c.whole(namespace / "package-derivations.json")[0])
    original_api = core["complete_original_API"]
    original_profile = core["complete_original_profile"]
    original_abi_raw = core["complete_parent_ABI"].encode("utf-8")
    original_abi = c.decode(original_abi_raw)
    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]

    if exp is not None:
        c.need(sqrt is not None
               and c.identity(current_api) == exp["current_API_identity"]
               and c.identity(current_profile) == exp["current_profile_identity"]
               and c.decode(current_profile) == current_spec
               and exp["parent_API_identity"] == sqrt["current_API_identity"]
               and exp["parent_profile_identity"] == sqrt["current_profile_identity"],
               "entire Exp current bytes precede the complete Sqrt and historical layers")
        current_api = exp["complete_parent_API"].encode("ascii", "strict")
        current_profile = exp["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(current_api) == exp["parent_API_identity"]
               and c.identity(current_profile) == exp["parent_profile_identity"],
               "exact complete Sqrt beforeimages retain the original Owner and historical native source")
        current_spec = c.decode(current_profile)
    if sqrt is not None:
        c.need(square is not None and division is not None and subtraction is not None
               and absolute is not None and negation is not None
               and sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"
               and sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]
               and c.identity(current_api) == sqrt["current_API_identity"]
               and c.identity(current_profile) == sqrt["current_profile_identity"]
               and c.decode(current_profile) == current_spec
               and sqrt["parent_API_identity"] == square["current_API_identity"]
               and sqrt["parent_profile_identity"] == square["current_profile_identity"],
               "actual Sqrt bytes precede every complete Square/Div/Sub/Abs/Neg historical layer")
        current_api = sqrt["complete_parent_API"].encode("ascii", "strict")
        current_profile = sqrt["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(current_api) == sqrt["parent_API_identity"]
               and c.identity(current_profile) == sqrt["parent_profile_identity"],
               "complete Square beforeimages retain original source and Owner identities")
        current_spec = c.decode(current_profile)
    if square is not None:
        c.need(division is not None and subtraction is not None and absolute is not None and negation is not None
               and square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"
               and square["source_extension_identity"] == contract["square_extension"]["source_extension"]
               and c.identity(current_api) == square["current_API_identity"]
               and c.identity(current_profile) == square["current_profile_identity"]
               and c.decode(current_profile) == current_spec
               and square["parent_API_identity"] == division["current_API_identity"]
               and square["parent_profile_identity"] == division["current_profile_identity"],
               "actual Square bytes precede every complete Div/Sub/Abs/Neg historical layer")
        current_api = square["complete_parent_API"].encode("ascii", "strict")
        current_profile = square["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(current_api) == square["parent_API_identity"]
               and c.identity(current_profile) == square["parent_profile_identity"],
               "complete Div beforeimages retain original source and Owner identities")
        current_spec = c.decode(current_profile)
    if division is not None:
        c.need(subtraction is not None and absolute is not None and negation is not None
               and division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"
               and division["source_extension_identity"] == contract["division_extension"]["source_extension"]
               and c.identity(current_api) == division["current_API_identity"]
               and c.identity(current_profile) == division["current_profile_identity"]
               and c.decode(current_profile) == current_spec
               and division["parent_API_identity"] == subtraction["current_API_identity"]
               and division["parent_profile_identity"] == subtraction["current_profile_identity"],
               "actual Div bytes precede Sub/Abs/Neg and all complete historical layers")
        current_api = division["complete_parent_API"].encode("ascii", "strict")
        current_profile = division["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(current_api) == division["parent_API_identity"]
               and c.identity(current_profile) == division["parent_profile_identity"],
               "whole exact Sub beforeimages including original source and Owner bindings")
        current_spec = c.decode(current_profile)
    if subtraction is not None:
        c.need(absolute is not None and negation is not None
               and subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"
               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]
               and c.identity(current_api) == subtraction["current_API_identity"]
               and c.identity(current_profile) == subtraction["current_profile_identity"]
               and c.decode(current_profile) == current_spec
               and subtraction["parent_API_identity"] == absolute["current_API_identity"]
               and subtraction["parent_profile_identity"] == absolute["current_profile_identity"],
               "actual Sub production bytes precede all complete historical source layers")
        current_api = subtraction["complete_parent_API"].encode("ascii", "strict")
        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(current_api) == subtraction["parent_API_identity"]
               and c.identity(current_profile) == subtraction["parent_profile_identity"],
               "whole exact Abs beforeimages, including original source and Owner bindings")
        current_spec = c.decode(current_profile)
    if absolute is not None:
        c.need(absolute["schema"] == "heptatorch.public.abs-verified-beforeimages.v1"
               and absolute["source_extension_identity"] == contract["absolute_value_extension"]["source_extension"]
               and c.identity(current_api) == absolute["current_API_identity"]
               and c.identity(current_profile) == absolute["current_profile_identity"]
               and c.decode(current_profile) == current_spec,
               "abs source layer binds exact physical API/profile before both historical layers")
        current_api = absolute["complete_parent_API"].encode("utf-8")
        current_profile = absolute["complete_parent_profile"].encode("utf-8")
        c.need(c.identity(current_api) == absolute["parent_API_identity"]
               and c.identity(current_profile) == absolute["parent_profile_identity"],
               "entire independently verified Neg API/profile beforeimages")
        current_spec = c.decode(current_profile)
    if negation is not None:
        c.need(negation["schema"] == "heptatorch.public.neg-verified-beforeimages.v1"
               and negation["source_extension_identity"] == contract["negation_extension"]["source_extension"]
               and c.identity(current_api) == negation["current_API_identity"]
               and c.identity(current_profile) == negation["current_profile_identity"]
               and c.decode(current_profile) == current_spec,
               "neg source layer is bound to these exact current production bytes")
        current_api = negation["complete_parent_API"].encode("utf-8")
        current_profile = negation["complete_parent_profile"].encode("utf-8")
    c.need(current_api == core["complete_current_API"].encode("utf-8")
           and c.identity(current_api) == core["current_API_identity"]
           and c.identity(original_api.encode("utf-8")) == core["original_API_identity"]
           and current_profile == core["complete_current_profile"].encode("utf-8")
           and c.identity(current_profile) == core["current_profile_identity"]
           and c.identity(original_profile.encode("utf-8")) == core["original_profile_identity"]
           and c.identity(original_abi_raw) == current_abi["parent_complete_ABI_identity"],
           "entire frozen old and current Runtime, profiles and ABI")
    transform(c, original_api, current_api.decode("utf-8"), core["complete_API_edits"],
              "fixed core Runtime six edits")
    c.need(len(core["complete_API_edits"]) == 6
           and current_abi["source"] == contract["source"]
           and current_abi["Owner"] == original_abi["Owner"] == contract["Owner"],
           "fixed core source and unchanged complete Owner")
    original_tensor, original_tensor_methods = methods(c, original_api, "Tensor")
    current_tensor, current_tensor_methods = methods(c, current_api.decode("utf-8"), "Tensor")
    c.need(ast.get_source_segment(original_api, original_tensor) ==
               ast.get_source_segment(current_api.decode("utf-8"), current_tensor)
           and original_tensor_methods == current_tensor_methods,
           "whole original Tensor class remains byte-identical")
    unused, old_runtime_methods = methods(c, original_api, "Runtime")
    unused, new_runtime_methods = methods(c, current_api.decode("utf-8"), "Runtime")
    c.need(set(old_runtime_methods) == set(new_runtime_methods)
           and {key for key in old_runtime_methods if old_runtime_methods[key] != new_runtime_methods[key]}
               == {("_load", 0), ("_save", 0)},
           "only native admission and the saved profile literal change")
    c.need(old_runtime_methods[("_save", 0)].replace('profile="main3777-f32-autograd-v1"',
               'profile="main3908-f32-autograd-v1"') == new_runtime_methods[("_save", 0)]
           and "    " + new_runtime_methods[("_load", 0)] + "\n" == core["complete_new_autograd3908_admission_method"],
           "entire saved report method and complete new admission method")
    historical_runtime_path = "tools/public_tensor_autograd_frontend_v1/package/heptatorch/tensors.py"
    historical_profile_path = "tools/public_tensor_autograd_frontend_v1/package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json"
    c.need(parent["complete_file_derivations"][historical_runtime_path]["complete_current"] == original_api
           and parent["complete_file_derivations"][historical_profile_path]["complete_current"] == original_profile
           and parent["complete_current_profile"] == original_profile,
           "core before-images are exactly the corrected full historical lineage")
    old_rows, new_rows, old_interfaces = historical_interfaces(c, original_abi, current_abi)
    binding = current_abi["current3908_rebinding"]
    c.need(len(old_rows) == len(original_abi["complete_selected_functions"]) == 204
           and len(new_rows) == len(current_abi["complete_selected_functions"]) == 221
           and set(old_rows) <= set(new_rows)
           and all(new_rows[name]["ABI"] == old_interfaces[name] for name in old_rows)
           and binding["source"] == contract["source"] and binding["native"] == contract["native"]
           and binding["parent_source"] == original_abi["source"]
           and binding["parent_ABI"] == c.identity(original_abi_raw),
           "complete current names and all204 original typed interfaces")
    unchanged = [name for name, row in old_rows.items() if row["body"] == new_rows[name]["body"]]
    forwarded = {row["name"]: row for row in binding["complete_forwarder_target_inverse"]}
    forwarders = {row["name"]: row for row in binding["exact_transparent_forwarders"]}
    c.need(len(unchanged) == 172 and len(forwarded) == 31 and len(forwarders) == 13
           and set(unchanged) | set(forwarded) | {"entry"} == set(old_rows)
           and not set(unchanged) & set(forwarded),
           "exact172 unchanged plus31 transparent-call substitutions and one entry")
    for name, row in forwarders.items():
        expected = ("fn " + name + "(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
                    "block b0(v0:mutbuf,v1:u64)\n"
                    "  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n"
                    "  ret(v2)\nend\n")
        c.need(new_rows[name]["body"] == expected
               and c.identity(expected.encode("ascii")) == {key: row[key] for key in ("bytes", "sha256")}
               and new_rows[name]["callees"] == ["getw"], "whole exact forwarding body: " + name)
    sites = 0
    for name, row in forwarded.items():
        body = new_rows[name]["body"]
        c.need(row["original_identity"] == c.identity(old_rows[name]["body"].encode("ascii"))
               and row["current_identity"] == c.identity(body.encode("ascii")),
               "whole before/after HIA source for " + name)
        matches = list(re.finditer(r'\{"function":"(main3884calls_getw_[0-9]+)"\}', body))
        c.need([dict(offset=m.start() + 1, forwarder=m.group(1)) for m in matches] == row["replacements"],
               "all and only complete forwarding call-target coordinates: " + name)
        restored = body
        for match in reversed(matches):
            c.need(match.group(1) in forwarders, "known complete transparent getw forwarding body")
            restored = restored[:match.start(1)] + "getw" + restored[match.end(1):]
        c.need(restored == old_rows[name]["body"], "whole original HIA body recovered: " + name)
        sites += len(matches)
    getw = bind_getw_providers(c, root, native, inputs, contract, source_plan,
        current_spec, original_abi, current_abi)
    c.need(sites == 326 and getw["current_body"] == getw["original_body"],
           "all326 exact substitutions reach unchanged getw")
    wrappers = [
        ("entry", "adam_scalar67_previous_entry", "adam_scalar67_versioned_entry", 3978420459511174216),
        ("adam_scalar67_previous_entry", "adam_scalar66_previous_entry", "adam_scalar66_versioned_entry", 3906362865473246280),
        ("adam_scalar66_previous_entry", "adam_scalar65_previous_entry", "adam_scalar65_versioned_entry", 3834305271435318344),
        ("adam_scalar65_previous_entry", "adam_scalar64_previous_entry", "adam_scalar64_versioned_entry", 3762247677397390408)]
    normal_magic = int.from_bytes(b"HTORCH03", "little")
    for name, previous, selected, magic in wrappers:
        body = new_rows[name]["body"]
        c.need(magic != normal_magic and '{"value":' + str(magic) + '}' in body
               and new_rows[name]["callees"] == ["getr", selected, previous]
               and body.count('{"function":"' + previous + '"}') == 1
               and body.count('{"function":"' + selected + '"}') == 1,
               "exact non-HTORCH03 dispatch and its normal fallback: " + name)
        if name == "adam_scalar65_previous_entry":
            c.need("  branch v15 wide(v8,v9,v10,v11) old(v8,v9,v10,v11)\n" in body
                   and body.endswith('block old(v21:readbuf,v22:mutbuf,v23:mutbuf,v24:mutbuf)\n'
                       '  v25:u32 = call(v21,v22,v23,v24) {"function":"adam_scalar64_previous_entry"}\n'
                       '  ret(v25)\nend\n'), "complete original fourth fallback block")
        else:
            c.need("  branch p14 selected(p7,p8,p9,p10) previous(p7,p8,p9,p10)\n" in body
                   and body.endswith('block previous(p20:readbuf,p21:mutbuf,p22:mutbuf,p23:mutbuf)\n'
                       '  p24:u32 = call(p20,p21,p22,p23) {"function":"' + previous + '"}\n'
                       '  ret(p24)\nend\n'), "complete exact fallback block: " + name)
    terminal = new_rows["adam_scalar64_previous_entry"]["body"]
    c.need(terminal.replace("fn adam_scalar64_previous_entry(", "fn entry(", 1) == old_rows["entry"]["body"],
           "entire original HTORCH03 entry after the four bounded dispatch wrappers")
    c.need(current_abi["canonical_matmul_route"] == original_abi["canonical_matmul_route"]
           and binding["parent_canonical_matmul_route_retained"] is True
           and binding["complete_transitive_HIA_closure_reproved"] is False,
           "historical route identity remains separate from current body rebinding")
    route = original_abi["canonical_matmul_route"]
    for caller, callee in route["complete_direct_edges"]:
        c.need(callee in new_rows[caller]["callees"], "retained route edge in current source: " + caller)
    c.need(original_abi["complete_support_module"] == current_abi["complete_support_module"],
           "complete original Owner source is unchanged")
    return dict(parent=parent, integration=integration, original_api=original_api,
        original_profile=original_profile, original_abi=original_abi,
        admission=dict(original_interfaces=204, current_interfaces=221,
            whole_bodies_equal=172, exact_forwarded_bodies=31, exact_forwarded_calls=326,
            whole_forwarders=13, dispatch_wrappers=4, whole_original_entry_recovered=True,
            getw_source_binding=getw["admission"],
            historical_route_retained=True, complete_transitive_closure_reproved=False,
            actual_HIA_executed=False, actual_Tensor_executed=False))
