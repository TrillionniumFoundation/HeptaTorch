"""Validate complete actual three-Tensor records without predicting operator results."""
import re


def state(value, fields, need):
    need(set(value) == {"snapshots", "identities", "relations"}, "whole actual public state")
    snapshots, identities, relations = value["snapshots"], value["identities"], value["relations"]
    need(set(snapshots) == set(identities), "each observed Tensor has its original identity")
    for name, row in snapshots.items():
        need(set(row) == set(fields), "all17 fields with no normalization")
        fact = identities[name]
        need(set(fact) == {"python_object", "storage_object", "storage_data_ptr", "storage_bytes"}
             and all(type(v) is int and v >= 0 for v in fact.values())
             and fact["python_object"] > 0 and fact["storage_object"] > 0
             and fact["storage_bytes"] == row["storage_bytes"], "actual public object and Storage identities")
        need(type(row["version"]) is int and row["version"] >= 0
             and all(type(row[k]) is bool for k in ("is_view", "requires_grad", "is_leaf", "has_grad")),
             "literal observed Version and boolean fields")
    wanted = {(a, b) for a in snapshots for b in snapshots if a != b}
    actual = set()
    for row in relations:
        need(set(row) == {"left", "right", "same_tensor", "same_storage", "left_version", "right_version"},
             "all four ordered relation values")
        key = row["left"], row["right"]
        need(key in wanted and key not in actual, "one observation of every directed pair")
        actual.add(key)
        a, b = identities[key[0]], identities[key[1]]
        need(type(row["same_tensor"]) is bool and type(row["same_storage"]) is bool
             and row["same_tensor"] == (a["python_object"] == b["python_object"])
             and row["same_storage"] == (a["storage_object"] == b["storage_object"])
             and row["left_version"] == snapshots[key[0]]["version"]
             and row["right_version"] == snapshots[key[1]]["version"],
             "relations reconstructed from actual public object identities and Versions")
    need(actual == wanted, "no missing or additional directed relation")
    return len(snapshots), len(relations)


def argument(observed, wanted, fixtures, need):
    need(observed["input"] == wanted and observed["status"] in ("error", "returned"),
         "entire original argument and actual outcome")
    before, after = observed["live_before"], observed["live_after"]
    state(before, fixtures.FIELDS, need);state(after, fixtures.FIELDS, need)
    need(set(before["snapshots"]) == set(after["snapshots"])
         and observed["live_before_sha256"] == fixtures.digest(before)
         and observed["live_after_sha256"] == fixtures.digest(after)
         and type(observed["live_tensors_unchanged"]) is bool
         and observed["live_tensors_unchanged"] == (before == after),
         "whole actual pre/post live states and their exact digests")
    if observed["status"] == "error":
        need(all(isinstance(observed[k], str) for k in ("exception_type", "message", "traceback")),
             "verbatim actual exception and traceback")
    else:
        returned = observed["returned_state"]
        state(returned, fixtures.FIELDS, need)
        need(set(returned["snapshots"]) == set(before["snapshots"]) | {"observed_control_output"}
             and observed["snapshot"] == returned["snapshots"]["observed_control_output"]
             and type(observed["returned_public_object_released"]) is bool,
             "whole actual returned output and all original input relations")


def validate(rows, report, fixtures, public, need):
    population = public.population(fixtures)
    need(len(rows) == len(population) == 356, "all260 accepted and96 control lifecycles")
    total = dict(accepted_recipes=130, accepted_lifecycles=260, separate_control_recipes=48,
                 separate_control_lifecycles=96, lifecycles=0, captured=0, captured_exceptions=0,
                 snapshots=0, fields=0, relations=0, relation_values=0,
                 argument_observations=0, domain_observations=0, control_observations=0)
    for index, (row, (control, sample, order)) in enumerate(zip(rows, population)):
        need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
             and row["release_order"] == order and row["control"] is control
             and row["operator_schema"] == public.OPERATOR_SCHEMA, "unchanged complete recipe, order and operator")
        need(row["status"] in ("captured", "exception"), "actual lifecycle outcome retained")
        total["lifecycles"] += 1
        total["captured" if row["status"] == "captured" else "captured_exceptions"] += 1
        snapshots = relations = 0
        for event in row["observations"]:
            need(set(event) == {"stage", "snapshots", "identities", "relations"}, "complete original checkpoint")
            n, r = state({k: event[k] for k in ("snapshots", "identities", "relations")}, fixtures.FIELDS, need)
            snapshots += n;relations += r
        need(row["snapshots"] == snapshots and row["fields"] == snapshots * 17
             and row["relations"] == relations and row["relation_values"] == relations * 4,
             "all actual raw field and relation counts recomputed")
        total["snapshots"] += snapshots;total["fields"] += snapshots * 17
        total["relations"] += relations;total["relation_values"] += relations * 4
        wanted = [] if control else public.recipes(fixtures, sample)
        need(len(row["errors"]) <= len(wanted), "no invented public-error recipe")
        for item, expected in zip(row["errors"], wanted):
            argument(item, expected, fixtures, need)
        total["argument_observations"] += len(row["errors"])
        if row["control_observation"] is not None:
            need(control, "only a declared control has a primary control outcome")
            argument(row["control_observation"], public.control(sample), fixtures, need)
            total["control_observations"] += 1
            total["domain_observations"] += int(public.control(sample)["relation"] == public.DOMAIN)
        if row["status"] == "captured":
            counts = fixtures.counts(sample, control)
            need([x["stage"] for x in row["observations"]] == public.stages(sample, order, control)
                 and all(row[k] == counts[k] for k in ("snapshots", "fields", "relations", "relation_values")),
                 "all original supported or control checkpoints and denominators")
            need(len(row["errors"]) == len(wanted) and (row["control_observation"] is not None) is control,
                 "every ordinary original public call observed")
            roles = ["base", "src"] + ([] if control else ["output"])
            need(len(row["releases"]) == len(roles), "every declared public object release")
            live = list(roles)
            for release, role in zip(row["releases"], order.split("_")):
                live.remove(role)
                need(set(release) == {"role", "live_public_roles", "weakref_alive"}
                     and release["role"] == role and release["live_public_roles"] == live
                     and set(release["weakref_alive"]) == set(roles)
                     and all(type(x) is bool for x in release["weakref_alive"].values()),
                     "actual ordered release and weak-reference observations")
            need(type(row["all_public_objects_released"]) is bool
                 and row["all_public_objects_released"] == (not any(row["releases"][-1]["weakref_alive"].values()))
                 and row["intermediate_python_wrapper_retention_is_observed_not_native_handle_equivalence"] is True,
                 "final wrapper release with explicit cross-runtime lifetime boundary")
        else:
            need(all(isinstance(row[k], str) for k in ("exception_type", "message", "traceback")),
                 "unexpected lifecycle exception retained in full")
    need(report["snapshots"] == total["snapshots"] and report["fields"] == total["fields"]
         and report["relations"] == total["relations"] and report["relation_values"] == total["relation_values"]
         and report["captured_exceptions"] == total["captured_exceptions"]
         and report["coverage"]["public_arguments"] == public.coverage(fixtures),
         "complete producer report equals every actual row")
    return total
