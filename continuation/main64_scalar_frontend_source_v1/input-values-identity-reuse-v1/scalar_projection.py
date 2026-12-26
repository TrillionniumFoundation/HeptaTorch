"""Apply sealed item/len and __int__ SOURCE literals after the same-call C2 result.

Only component_document delegates physical reads to the caller's original
complete-file function. Projection has no filesystem, parent-run, cache,
client import, native, or numerical operation. C2/C3 are derived byte maps,
not extra output trees; final physical96 readback remains in the producer.
"""

BINDING_SCHEMA = "heptatorch.main64.scalar-frontend.source-binding.v1"
TENSOR = "heptatorch/_tensor.py"
SOURCE_TENSOR = "client/" + TENSOR
CLIENT_INPUTS = "CLIENT_INPUTS.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin3(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def identities(values, identity):
    need(type(values) is dict and all(type(name) is str and type(raw) is bytes
                                    for name, raw in values.items()),
         "complete named immutable bytes")
    return {name: identity(raw) for name, raw in values.items()}


def source13(values):
    result = {name: raw for name, raw in values.items()
              if name.startswith("client/heptatorch/")}
    need(len(result) == 13
         and all(name == "client/heptatorch/" + name.rsplit("/", 1)[-1]
                 for name in result)
         and "client/heptatorch/_functional_partition.py" not in result,
         "original thirteen SOURCE basenames, not the current fourteen-client domain")
    return result


def input_values(values, identity):
    result = {}
    for name, raw in sorted(values.items()):
        basename = name.rsplit("/", 1)[-1]
        fact = identity(raw)
        result[basename] = {key: fact[key] for key in ("bytes", "sha256")}
    return result


def component_document(take, R, descriptor, identity):
    """Read every fixed physical part afresh; never open the logical whole path."""
    manifest_raw = take(descriptor["manifest"])
    need(identity(manifest_raw) == pin3(descriptor["manifest"]),
         "entire physical component derivation manifest")
    manifest = R.decode(manifest_raw)
    need(manifest == descriptor["manifest_value"]
         and len(manifest["parts"]) == len(descriptor["parts"]) == 2
         and descriptor["offset_field"] in ("offset", "byte_offset"),
         "one of the two exact fixed component manifest contracts")
    chunks, offset = [], 0
    for ordinal, row in enumerate(manifest["parts"]):
        pin = descriptor["parts"][ordinal]
        need(row["ordinal"] == ordinal and row[descriptor["offset_field"]] == offset
             and row["pin"] == pin and type(pin["bytes"]) is int
             and 0 < pin["bytes"] <= 400000,
             "complete ordered original component parts and unchanged byte bound")
        raw = take(pin)
        need(type(raw) is bytes and identity(raw) == pin3(pin)
             and raw.decode("utf-8", "strict").encode("utf-8") == raw,
             "every original component part has complete UTF8 and three identities")
        chunks.append(raw)
        offset += len(raw)
    whole = b"".join(chunks)
    need(offset == descriptor["identity"]["bytes"]
         and identity(whole) == descriptor["identity"]
         and whole.decode("utf-8", "strict").encode("utf-8") == whole,
         "whole logical component exactly reconstructed from its two physical parts")
    return R.decode(whole)


def client_manifest(manifest, schema, before, after):
    need(manifest["schema"] == schema
         and manifest["changed_client"] == TENSOR
         and manifest["unchanged_client_count"] == 13
         and manifest["parent_client14_count"] == manifest["after_client14_count"] == 14,
         "fixed fourteen-client component manifest")
    old, new = manifest["before_client14"], manifest["after_client14"]
    need(type(old) is list and type(new) is list and len(old) == len(new) == 14
         and len({row["logical_path"] for row in old}) == 14
         and len({row["logical_path"] for row in new}) == 14
         and {row["logical_path"]: pin3(row["pin"]) for row in old} == before
         and {row["logical_path"]: pin3(row["pin"]) for row in new} == after
         and manifest["parent_client14_bytes"] == sum(pin["bytes"] for pin in before.values())
         and manifest["after_client14_bytes"] == sum(pin["bytes"] for pin in after.values()),
         "complete component C2/C3/C4 client maps and byte totals")
    need(sorted(name for name in before if before[name] != after[name]) == [TENSOR]
         and sum(before[name] == after[name] for name in before) == 13,
         "exactly one current Tensor successor and thirteen unchanged clients")


def apply_literals(raw, operations):
    need(type(raw) is bytes and type(operations) is list and operations,
         "whole byte input and nonempty ordered complete literals")
    current = raw
    for operation in operations:
        old, new = operation["before"].encode("utf-8"), operation["after"].encode("utf-8")
        need(operation["kind"] == "unique-complete-literal"
             and old and new and current.count(old) == 1 and current.count(new) == 0,
             "unique complete nonempty forward literal, no preinstalled successor")
        current = current.replace(old, new, 1)
    restored = current
    for operation in reversed(operations):
        old, new = operation["before"].encode("utf-8"), operation["after"].encode("utf-8")
        need(restored.count(new) == 1, "unique complete inverse literal")
        restored = restored.replace(new, old, 1)
    need(restored == raw, "whole inverse returns every original byte")
    return current


def check_domain(source, clients, expected, identity):
    need(len(source) == 82 and len(clients) == 14
         and identities(source, identity) == expected["source82"]
         and identities(clients, identity) == expected["client14"]
         and identities(source13(source), identity) == expected["source13"]
         and source[SOURCE_TENSOR] == clients[TENSOR],
         "complete separate SOURCE82, current14, historical13 and matching Tensor bytes")


def make_successor(R, source, clients, tensor, inputs, expected, identity):
    old13 = source13(source)
    need(R.decode(source[CLIENT_INPUTS]) == input_values(old13, identity)
         and R.encode(R.decode(source[CLIENT_INPUTS])) == source[CLIENT_INPUTS],
         "whole canonical original thirteen-key CLIENT_INPUTS")
    after, current = dict(source), dict(clients)
    after[SOURCE_TENSOR], current[TENSOR] = tensor, tensor
    new13 = source13(after)
    encoded = R.encode(input_values(new13, identity))
    need(encoded == inputs, "whole canonical successor CLIENT_INPUTS carrier")
    after[CLIENT_INPUTS] = encoded
    check_domain(after, current, expected, identity)
    need(sorted(name for name in source if source[name] != after[name])
             == sorted((SOURCE_TENSOR, CLIENT_INPUTS))
         and sum(source[name] == after[name] for name in source) == 80
         and sorted(name for name in clients if clients[name] != current[name]) == [TENSOR]
         and sum(clients[name] == current[name] for name in clients) == 13
         and sum(old13[name] == new13[name] for name in old13) == 12,
         "two SOURCE paths, one current client and one historical13 copy only")
    return after, current


def project_scalar(R, source2, clients2, binding, item_derivation, item_manifest,
                   int_derivation, int_manifest, bodies, identity):
    """Return C4 and separate exact C2->C3 / C3->C4 proofs with fresh containers."""
    need(binding["schema"] == BINDING_SCHEMA
         and binding["status"] == "BOUND_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
         and binding["qualification_transferred"] is False,
         "fixed SOURCE-only scalar succession")
    domains, operations = binding["domains"], binding["client_operations"]
    check_domain(source2, clients2, domains["C2"], identity)
    need(clients2[TENSOR] == bodies["C2_tensor"]
         and source2[CLIENT_INPUTS] == bodies["C2_inputs"],
         "complete same-call requires_grad C2 equals fixed original SOURCE carriers")
    client_manifest(item_manifest, "heptatorch.current4403.item-len.source-component.v1",
                    domains["C2"]["client14"], domains["C3"]["client14"])
    client_manifest(int_manifest, "heptatorch.current4403.int-scalar.source-component.v1",
                    domains["C3"]["client14"], domains["C4"]["client14"])
    need(item_manifest["original14_limits"] == int_manifest["original14_limits"]
             == binding["original14_limits"],
         "all fourteen limits remain exact across both component manifests")

    need(item_derivation["schema"] ==
             "heptatorch.current4403.item-len.complete-source-derivation.v1"
         and item_derivation["before"]["complete_source"].encode("utf-8") == bodies["C2_tensor"]
         and item_derivation["after"]["complete_source"].encode("utf-8") == bodies["C3_tensor"]
         and pin3(item_derivation["before"]["pin"]) == domains["C2"]["client14"][TENSOR]
         and pin3(item_derivation["after"]["pin"]) == domains["C3"]["client14"][TENSOR]
         and [row["name"] for row in item_derivation["exact_operations"]] == ["item", "len"]
         and len(item_manifest["donors"]) == len(item_derivation["donor_sources"]) == 2,
         "entire fixed item/len component and its two original donor methods")
    for ordinal, operation in enumerate(operations["item_len"]):
        row = item_derivation["exact_operations"][ordinal]
        donor = item_manifest["donors"][ordinal]
        donor_source = item_derivation["donor_sources"][ordinal]
        need(operation == {"name": row["name"], "kind": "unique-complete-literal",
                           "before": row["before"], "after": row["after"]}
             and donor["name"] == row["name"]
             and donor["complete_before"] == row["before"]
             and donor["complete_after"] == row["after"]
             and row["before_occurrences"] == row["after_occurrences"] == 1
             and row["original_after_occurrences"] == 0
             and donor_source["complete_source"].encode("utf-8")
                  == bodies[row["name"] + "_donor"]
             and pin3(donor_source["pin"]) == identity(bodies[row["name"] + "_donor"])
             and pin3(donor["carrier"]) == identity(bodies[row["name"] + "_donor"]),
             "both original complete donor sources and exact ordered method literals")
    need(len(operations["item_len"]) == 2, "only item and len operations")
    tensor3 = apply_literals(clients2[TENSOR], operations["item_len"])
    need(tensor3 == bodies["C3_tensor"] and len(tensor3) == len(clients2[TENSOR]) + 30,
         "whole fixed C2 to C3 endpoint and thirty-byte delta")
    source3, clients3 = make_successor(
        R, source2, clients2, tensor3, bodies["C3_inputs"], domains["C3"], identity)

    change, donor = int_derivation["tensor_transformation"], int_derivation["donor"]
    need(int_derivation["schema"] ==
             "heptatorch.current4403.int-scalar.complete-source-derivation.v1"
         and change["complete_before"].encode("utf-8") == tensor3
         and change["complete_after"].encode("utf-8") == bodies["C4_tensor"]
         and pin3(change["before"]) == domains["C3"]["client14"][TENSOR]
         and pin3(change["after"]) == domains["C4"]["client14"][TENSOR]
         and donor["complete_raw"].encode("utf-8") == bodies["int_donor"]
         and pin3(donor["preserved_source"]) == identity(bodies["int_donor"])
         and len(change["ordered_regions"]) == len(operations["int"]) == 1,
         "entire fixed int component, original donor and full C3/C4 endpoints")
    operation, row = operations["int"][0], change["ordered_regions"][0]
    need(operation == {"name": "__int__", "kind": "unique-complete-literal",
                       "before": row["before"], "after": row["after"]}
         and int_manifest["change"]["before"] == row["before"] == donor["ANCHOR"]
         and int_manifest["change"]["after"] == row["after"]
         and row["after"] == donor["ANCHOR"] + "\n" + donor["METHOD"]
         and donor["addition"] == "\n" + donor["METHOD"]
         and len(donor["METHOD"].encode("utf-8")) == 727
         and len(donor["addition"].encode("utf-8")) == change["inserted_bytes"] == 728
         and row["occurrences"] == 1 and change["before_integer_slot_count"] == 0
         and change["after_integer_slot_count"] == 1
         and tensor3.count(b"    def __int__(self):") == 0,
         "one original 727-byte method plus one LF at the unique unchanged item anchor")
    tensor4 = apply_literals(tensor3, operations["int"])
    need(tensor4 == bodies["C4_tensor"] and len(tensor4) == len(tensor3) + 728
         and tensor4.count(b"    def __int__(self):") == 1,
         "whole fixed C3 to C4 endpoint and one integer conversion slot")
    source4, clients4 = make_successor(
        R, source3, clients3, tensor4, bodies["C4_inputs"], domains["C4"], identity)

    inverse = tensor4
    for operation in reversed(operations["item_len"] + operations["int"]):
        old, new = operation["before"].encode("utf-8"), operation["after"].encode("utf-8")
        need(inverse.count(new) == 1, "whole combined scalar inverse literal")
        inverse = inverse.replace(new, old, 1)
    inverse_source, inverse_clients = dict(source4), dict(clients4)
    inverse_source[SOURCE_TENSOR] = inverse
    inverse_source[CLIENT_INPUTS] = source2[CLIENT_INPUTS]
    inverse_clients[TENSOR] = inverse
    need(inverse_source == source2 and inverse_clients == clients2,
         "whole combined C4 to C2 inverse, including all unchanged bodies")
    check_domain(source2, clients2, domains["C2"], identity)

    proofs = {}
    for name, before_name, after_name in (("item_len", "C2", "C3"), ("int", "C3", "C4")):
        proofs[name] = {
            "schema": "heptatorch.main64.scalar-frontend.component-projection.v1",
            "component": name, "before_domain": before_name, "after_domain": after_name,
            "client14_before": domains[before_name]["client14"],
            "client14_after": domains[after_name]["client14"],
            "SOURCE13_before": domains[before_name]["source13"],
            "SOURCE13_after": domains[after_name]["source13"],
            "complete_operations": operations[name],
            "CLIENT_INPUTS_before": domains[before_name]["source82"][CLIENT_INPUTS],
            "CLIENT_INPUTS_after": domains[after_name]["source82"][CLIENT_INPUTS],
            "whole_forward_and_inverse": True,
            "source82_changed": 2, "source82_unchanged": 80,
            "current14_changed": 1, "current14_unchanged": 13,
            "source13_changed": 1, "source13_unchanged": 12,
            "intermediate_extra_output_tree_created": False,
            "physical_output_readback_performed_in_this_projection": False,
            "physical_output_readback_required_in_caller": True,
            "new_parent_stage_or_run": False, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "complex_branch_qualification": False, "qualification_transferred": False,
        }
    return source4, clients4, proofs
