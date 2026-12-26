"""Apply only the fixed requires_grad property insertion after complete NLL projection.

The input byte maps are the same call's verified NLL intermediate, not a new
physical output tree. There is no file I/O, parent execution, cache, or native
operation here. The caller supplies freshly read fixed source authorities.
"""

BINDING_SCHEMA = "heptatorch.main64.requires-grad-attribute.source-binding.v1"
TENSOR = "heptatorch/_tensor.py"
SOURCE_TENSOR = "client/" + TENSOR
CLIENT_INPUTS = "CLIENT_INPUTS.json"
NLL_CLIENTS = ("heptatorch/_functional.py", TENSOR, "heptatorch/nn.py")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin3(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def identities(values, identity):
    need(type(values) is dict and all(type(name) is str and type(raw) is bytes
                                    for name, raw in values.items()),
         "complete named immutable byte maps")
    return {name: identity(raw) for name, raw in values.items()}


def source13(values):
    return {name: raw for name, raw in values.items()
            if name.startswith("client/heptatorch/")}


def input_values(values, identity):
    return {name.rsplit("/", 1)[-1]:
            {key: identity(raw)[key] for key in ("bytes", "sha256")}
            for name, raw in sorted(values.items())}


def project_attribute(R, original_source82, original_client14, original_component,
                      binding, component, manifest, transformer, bodies, identity):
    """Return fresh dictionaries and a source-only proof after complete byte checks."""
    need(binding["schema"] == BINDING_SCHEMA
         and binding["status"] == "BOUND_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
         and binding["qualification_transferred"] is False,
         "explicit fixed attribute source binding")
    before_source = identities(original_source82, identity)
    before_clients = identities(original_client14, identity)
    need(len(before_source) == 82 and len(before_clients) == 14
         and before_source == binding["source82_before"]
         and before_clients == binding["client14_before"]
         and original_component["complete_client14_after"] == before_clients,
         "entire original NLL intermediate remains the original D3967 result")
    rows = original_component["clients"]
    need(type(rows) is list and tuple(row["path"] for row in rows) == NLL_CLIENTS
         and set(bodies["nll_clients"]) == set(NLL_CLIENTS),
         "all three original NLL client source authorities")
    for row in rows:
        name = row["path"]
        need(identity(original_client14[name]) == row["after"]
             and original_client14[name] == bodies["nll_clients"][name]
             and original_source82["client/" + name] == original_client14[name],
             "complete original NLL derived client equals its whole physical SOURCE carrier")
    old13 = source13(original_source82)
    need(len(old13) == 13
         and all(name == "client/heptatorch/" + name.rsplit("/", 1)[-1] for name in old13)
         and identities(old13, identity) == binding["source13_before"],
         "separate complete original NLL SOURCE13 domain")
    need(manifest["schema"] ==
             "heptatorch.current4403.requires-grad-attribute.client14-source-component.v1"
         and manifest["status"] == "SOURCE_CANDIDATE_NOT_EXECUTED"
         and manifest["changed_clients"] == [TENSOR]
         and manifest["unchanged_client_count"] == 13
         and len(manifest["clients"]) == 14,
         "fixed client-only component manifest")
    manifest_before = {row["logical_path"]: pin3(row["before"])
                       for row in manifest["clients"]}
    manifest_after = {row["logical_path"]: pin3(row["after"])
                      for row in manifest["clients"]}
    need(manifest_before == before_clients
         and manifest_after == binding["client14_after"],
         "component fourteen-client endpoints are current NLL and final attribute bytes")
    edit = component["exact_client_edit"]
    operation = binding["client_operation"]
    anchor, addition = transformer.ANCHOR, transformer.ADDITION
    need(type(anchor) is str and type(addition) is str
         and anchor == edit["unique_anchor"]
         and addition == edit["after_literal"]
         and edit["before_literal"] == ""
         and len(addition.encode("utf-8")) == edit["inserted_bytes"] == 1584
         and bodies["main_client"].decode("utf-8").count(addition) == 1,
         "entire unchanged fixed main insertion and original transformer")
    need(operation == {
             "path": TENSOR,
             "before": before_clients[TENSOR],
             "after": binding["client14_after"][TENSOR],
             "operations": [{"kind": "unique-complete-literal",
                             "before": anchor, "after": anchor + addition}]}
         and pin3(edit["source_before"]) == before_clients[TENSOR]
         and pin3(edit["after"]) == binding["client14_after"][TENSOR],
         "one nonempty full literal operation, never an empty replacement search")
    before_raw = original_client14[TENSOR]
    need(before_raw == original_source82[SOURCE_TENSOR]
         and before_raw == bodies["nll_clients"][TENSOR],
         "the two original Tensor domains are complete identical bytes")
    before_text = before_raw.decode("utf-8", "strict")
    need(before_text.encode("utf-8") == before_raw
         and before_text.count(anchor) == 1
         and "@requires_grad.setter" not in before_text
         and "@requires_grad.deleter" not in before_text,
         "unique complete original getter and no earlier attribute setter or deleter")
    after_text = transformer.transform(before_text)
    after_raw = after_text.encode("utf-8")
    need(transformer.inverse(after_text) == before_text
         and after_text.count(addition) == 1
         and after_text.replace(addition, "", 1) == before_text
         and after_raw == bodies["after_tensor"]
         and identity(after_raw) == binding["client14_after"][TENSOR],
         "whole fixed1584 forward and inverse with exact final SOURCE carrier")
    after_source = dict(original_source82)
    after_clients = dict(original_client14)
    after_source[SOURCE_TENSOR] = after_raw
    after_clients[TENSOR] = after_raw
    before_inputs = original_source82[CLIENT_INPUTS]
    need(before_inputs == bodies["before_inputs"]
         and R.decode(before_inputs) == input_values(old13, identity)
         and R.encode(R.decode(before_inputs)) == before_inputs,
         "entire original canonical thirteen-key CLIENT_INPUTS")
    new13 = source13(after_source)
    after_inputs = R.encode(input_values(new13, identity))
    need(after_inputs == bodies["after_inputs"]
         and identity(after_inputs) == binding["source82_after"][CLIENT_INPUTS],
         "entire final CLIENT_INPUTS retains original13 basename and two-field schema")
    after_source[CLIENT_INPUTS] = after_inputs
    need(identities(after_source, identity) == binding["source82_after"]
         and identities(after_clients, identity) == binding["client14_after"]
         and identities(new13, identity) == binding["source13_after"],
         "all complete successor82/current14/source13 identities")
    need(sorted(name for name in after_source
                if original_source82[name] != after_source[name])
             == sorted((SOURCE_TENSOR, CLIENT_INPUTS))
         and sum(original_source82[name] == after_source[name] for name in after_source) == 80
         and [name for name in after_clients
              if original_client14[name] != after_clients[name]] == [TENSOR]
         and sum(original_client14[name] == after_clients[name] for name in after_clients) == 13
         and sum(old13[name] == new13[name] for name in old13) == 12,
         "exact two SOURCE paths, one current client and one SOURCE13 copy change")
    inverse_source, inverse_clients = dict(after_source), dict(after_clients)
    restored = transformer.inverse(after_source[SOURCE_TENSOR].decode("utf-8")).encode("utf-8")
    inverse_source[SOURCE_TENSOR] = restored
    inverse_source[CLIENT_INPUTS] = before_inputs
    inverse_clients[TENSOR] = restored
    need(inverse_source == original_source82 and inverse_clients == original_client14,
         "complete source82/current14 inverse returns the original verified NLL intermediate")
    proof = {
        "schema": "heptatorch.main64.requires-grad-attribute.projection.v1",
        "original_NLL_three_clients_verified_first": True,
        "intermediate_origin": "same-call original NLL projection and whole fixed SOURCE carriers",
        "intermediate_extra_output_tree_created": False,
        "original_NLL_client14": before_clients,
        "original_NLL_SOURCE13": identities(old13, identity),
        "final_client14": identities(after_clients, identity),
        "final_SOURCE13": identities(new13, identity),
        "attribute_client_operation": operation,
        "whole1584_forward_and_inverse": True,
        "whole_source82_and_client14_inverse_to_NLL": True,
        "source82_changed": 2, "source82_unchanged": 80,
        "current14_changed": 1, "current14_unchanged": 13,
        "source13_changed": 1, "source13_unchanged": 12,
        "CLIENT_INPUTS_before": identity(before_inputs),
        "CLIENT_INPUTS_after": identity(after_inputs),
        "all_HIA_and_runtime_manifest_bytes_unchanged": True,
        "existing_command90_client_semantics_only": True,
        "new_parent_stage_or_run": False,
        "physical_output_readback_performed_in_this_projection": False,
        "physical_output_readback_required_in_caller": True,
        "native_executed": False, "Torch_executed": False,
        "numerical_qualification": False, "qualification_transferred": False,
    }
    return after_source, after_clients, proof
