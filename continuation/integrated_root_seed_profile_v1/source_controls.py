#!/usr/bin/env python3
"""Retained integrated SOURCE controls with the explicit root-seed predecessor projection."""
import sys
import types


def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def verify_source(A, I, bodies, source, client, builder, units, repository, custody):
    A.need(__debug__ and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "integrated SOURCE runs under actual CPython3.12 -I -S -B")
    fixed = I["integrated_fixed"]
    delta = A.decode(bodies[fixed["source_composition"]["path"]])
    parent_input = A.decode(bodies[fixed["power_input"]["path"]])
    parent = module(bodies[fixed["power_build"]["path"]],
                    repository / fixed["power_build"]["path"], "integrated_fixed_power_profile")
    original = module(bodies[fixed["original_power_build"]["path"]],
                      repository / fixed["original_power_build"]["path"], "integrated_original_power_profile")
    original_input = A.decode(bodies[fixed["original_power_input"]["path"]])
    successor = A.decode(bodies[I["root_seed_fixed"]["source_binding"]["path"]])
    historical_source = dict(source)
    for route in reversed(successor["changed_functions"]):
        prior, following = route["before_body"].encode("ascii"), route["after_body"].encode("ascii")
        historical_source[A.RUNTIME] = parent.replace_whole(
            historical_source[A.RUNTIME], following, prior, "root-seed SOURCE runtime inverse")
        unit_path = A.SOURCE_ROOT + "units/" + route["unit"] + ".hepta"
        historical_source[unit_path] = parent.replace_whole(
            historical_source[unit_path], following, prior, "root-seed SOURCE unit inverse")
    historical_source[A.MANIFEST] = bodies[successor["manifest"]["before"]["path"]]
    A.need(historical_source[A.SOURCE_ROOT + "units/scan3920v1_18.hepta"]
               == bodies[successor["unit18"]["before"]["path"]]
           and A.same(A.identity(historical_source[A.RUNTIME]), successor["predecessor_integrated"])
           and set(historical_source) == set(successor["source71_before"])
           and all({key: A.identity(historical_source[name])[key] for key in pin} == pin
                   for name, pin in successor["source71_before"].items()),
           "whole historical integrated source projection from the current root-seed source")
    baseline = dict(historical_source)
    runtime = historical_source[A.RUNTIME]
    for route in reversed(delta["hia_routes"]):
        runtime = parent.replace_whole(runtime, route["after_body"].encode("ascii"),
                                       route["before_body"].encode("ascii"), "integrated SOURCE inverse")
    A.need(A.same(A.identity(runtime), delta["parent_runtime"]),
           "complete integrated runtime inverse before retained SOURCE")
    baseline[A.RUNTIME] = runtime
    baseline[A.MANIFEST] = bodies[delta["manifest"]["before"]["path"]]
    for route in delta["unit_routes"]:
        A.need(historical_source[route["name"]] == bodies[route["after"]["path"]],
               "complete historical integrated unit before original SOURCE inverse")
        baseline[route["name"]] = bodies[route["before"]["path"]]
    before_client = {name: bodies[pin["path"]] for name, pin in I["client_carriers"].items()}
    A.need(set(baseline) == set(original_input["parent_source71"])
           and all({key: A.identity(baseline[name])[key] for key in pin} == pin
                   for name, pin in original_input["parent_source71"].items())
           and {name: A.identity(raw) for name, raw in before_client.items()}
               == original_input["parent_client14"],
           "all fixed775ed source71 and original9bf client14 retained")
    historical = []
    try:
        original.apply_power(original_input, bodies, baseline, before_client)
    except ValueError as error:
        A.need(str(error) == "complete frozen775ed source71 and ordered9bf client14 before power",
               "original05bc rejects at its exact complete source-key guard")
        historical.append(dict(name="original05bc-before-source-key-shape",
            expected_rejection=True, error_type=type(error).__name__, error=str(error),
            complete_observed={name: A.identity(raw) for name, raw in baseline.items()},
            complete_declared=original_input["parent_source71"]))
    else:
        raise ValueError("original05bc source-key counterexample must reject")
    power_source, power_client = parent.apply_power(parent_input, bodies, baseline, before_client)
    observed = {name: A.identity(raw) for name, raw in power_source.items()}
    A.need(observed != original_input["source71"],
           "original05bc final three-key equality is false on the whole fixed power source")
    historical.append(dict(name="original05bc-after-source-key-shape",
        expected_rejection=True, original_equality=False,
        complete_observed=observed, complete_declared=original_input["source71"]))
    power_delta = A.decode(bodies[parent_input["power_fixed"]["derivation"]["path"]])
    for route in power_delta["client_routes"]:
        change = route["literal"]
        prior, following = change["before"].encode("utf-8"), change["after"].encode("utf-8")
        actual = power_client[route["name"]]
        A.need(following.count(prior) == 1 and actual.count(following) == 1
               and actual.replace(following, prior, 1) == before_client[route["name"]],
               "complete fixed insertion with exact whole-file inverse")
        try:
            original.replace_whole(actual, following, prior, "retained client inverse")
        except ValueError as error:
            A.need(str(error) == "one complete replacement preimage: retained client inverse",
                   "original inverse-helper counterexample rejects for its exact reason")
            historical.append(dict(name="original05bc-client-inverse:" + route["name"],
                expected_rejection=True, error_type=type(error).__name__, error=str(error),
                complete_after=A.identity(actual), complete_before=A.identity(before_client[route["name"]])))
        else:
            raise ValueError("original generic inverse helper must reject the fixed insertion")
    A.need(len(historical) == 5, "all two key-shape and three insertion counterexamples")
    control_pin = parent_input["programs"]["source_controls"]
    power = module(bodies[control_pin["path"]], repository / control_pin["path"],
                   "integrated_original_power_SOURCE")
    complete_power = power.verify_source(A, parent_input, bodies, source, client,
                                         builder, units, repository, custody)
    A.need(complete_power["status"] == "PASS_COMPLETE_I64_TENSOR_POWER_SOURCE_ONLY"
           and len(complete_power["complete_scalar_power_observations"]) == 437
           and len(complete_power["complete_ordinary_command_observations"]) == 8
           and len(complete_power["complete_ordinary_fill_observations"]) == 8
           and len(complete_power["complete_public_client_routes"]) == 9,
           "all original power controls execute against current complete sources and final client14")
    import_pin = parent_input["power_fixed"]["client_import"]
    importer = module(bodies[import_pin["path"]], repository / import_pin["path"],
                      "integrated_canonical_client_import")
    heaviside_pin = fixed["heaviside_controls"]
    heaviside = module(bodies[heaviside_pin["path"]], repository / heaviside_pin["path"],
                       "integrated_original_heaviside_SOURCE")
    complete_heaviside = heaviside.run(A, importer, before_client, client, repository)
    A.need(complete_heaviside["status"] == "PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY"
           and complete_heaviside["total"] == 19
           and len(complete_heaviside["controls"]) == 19,
           "all original nineteen public Heaviside controls execute on the final client14")
    actual_functions = {}
    for row, raw, parsed in units:
        if row["name"] not in builder.SUPPORT:
            for name in parsed["definitions"]:
                A.need(name not in actual_functions, "one actual parsed integrated function owner")
                actual_functions[name] = row["name"]
    functions = []
    for route in delta["hia_routes"][:2] + successor["changed_functions"]:
        owner = actual_functions[route["name"]]
        after = route["after_body"].encode("ascii")
        A.need(owner == route["unit"] and source[A.RUNTIME].count(after) == 1
               and source[A.SOURCE_ROOT + "units/" + owner + ".hepta"].count(after) == 1,
               "each complete integrated function in the aggregate and its sole physical owner")
        functions.append(dict(name=route["name"], owner=owner, identity=A.identity(after)))
    A.need(len(functions) == 4 and len(actual_functions) == 4230,
           "two retained I64 functions and two explicit root-seed functions within all4230 definitions")
    return dict(schema="heptatorch.integrated-operator-profile.source-controls.v1",
        status="PASS_COMPLETE_INTEGRATED_OPERATOR_PROFILE_SOURCE_ONLY",
        complete_original_power=complete_power,
        complete_original_heaviside=complete_heaviside,
        complete_original_source_counterexamples=historical,
        complete_integrated_functions=functions,
        complete_historical_integrated_source_projection={
            name: A.identity(raw) for name, raw in historical_source.items()},
        complete_root_seed_source_binding=I["root_seed_fixed"]["source_binding"],
        complete_final_client14={name: A.identity(raw) for name, raw in client.items()},
        actual_CPython=True, actual_HIA_compilation=False, actual_Torch=False,
        actual_native_application_executed=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, historical_qualification_transferred=False)
