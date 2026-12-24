"""Complete SOURCE structure and final public-client checks for the 53-unit union."""
import json
import re

NAME = r"[A-Za-z_][A-Za-z_0-9]*"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def global_structure(definitions, external_definitions, expected_counts):
    """Check whole SSA/control-flow/call ABIs; primitive op semantics stay with HIA."""
    def parts(value):
        return value.split(",") if value else []
    def typed(value):
        result = []
        for item in parts(value):
            match = re.fullmatch("(" + NAME + "):(" + NAME + ")", item)
            need(match is not None, "complete typed declaration")
            result.append(match.groups())
        return result
    headers = {}
    need(not (set(definitions) & set(external_definitions)), "distinct core and support exports")
    for name, raw in dict(external_definitions, **definitions).items():
        need(type(raw) is bytes, "complete original HIA bytes")
        first = raw.decode("ascii", "strict").split("\n", 1)[0]
        match = re.fullmatch("fn (" + NAME + r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((" + NAME + r")\)", first)
        need(match is not None and match[1] == name, "whole original function header")
        parameters, results, effects = typed(match[2]), parts(match[3]), parts(match[4])
        need(len(parameters) <= 16 and len(results) <= 3
             and len(set(effects)) == len(effects), "original parameter/result/effect limits")
        headers[name] = dict(parameters=[row[1] for row in parameters],
                             results=results, effects=effects, entry=match[5])
    counts = dict(functions=0, blocks=0, instructions=0, calls=0, branches=0, jumps=0,
                  returns=0, SSA=0, max_block_parameters=0, max_function_blocks=0)
    for name, raw in definitions.items():
        need(raw.endswith(b"\nend\n"), "complete whole function terminator")
        lines, signature = raw[:-5].decode("ascii").split("\n")[1:], headers[name]
        blocks, order, current = {}, [], None
        for line in lines:
            if not line:
                continue
            match = re.fullmatch("block (" + NAME + r")\(([^\n]*)\)", line)
            if match:
                need(match[1] not in blocks, "unique whole-function block")
                current = dict(parameters=typed(match[2]), lines=[])
                blocks[match[1]] = current
                order.append(match[1])
            else:
                need(current is not None, "instruction after a block header")
                current["lines"].append(line)
        need(0 < len(order) <= 256 and signature["entry"] in blocks, "original whole block limit")
        need([row[1] for row in blocks[signature["entry"]]["parameters"]] == signature["parameters"],
             "entry block exactly matches whole function ABI")
        counts["max_function_blocks"] = max(counts["max_function_blocks"], len(order))
        assigned = set()
        for block in blocks.values():
            for variable, _ in block["parameters"]:
                need(variable not in assigned, "globally unique block SSA")
                assigned.add(variable)
        def target(label, args, environment):
            need(label in blocks, "declared complete branch target")
            values = parts(args)
            need(all(value in environment for value in values), "defined branch operands")
            need([environment[value] for value in values] ==
                 [row[1] for row in blocks[label]["parameters"]], "complete branch parameter ABI")
        for label in order:
            block = blocks[label]
            environment = dict(block["parameters"])
            need(len(block["parameters"]) <= 16, "unchanged block parameter bound")
            counts["max_block_parameters"] = max(counts["max_block_parameters"], len(block["parameters"]))
            terminal = False
            for line in block["lines"]:
                need(not terminal, "no instructions after a terminal")
                match = re.fullmatch(r"  ret\(([^)]*)\)", line)
                if match:
                    values = parts(match[1])
                    need(all(value in environment for value in values)
                         and [environment[value] for value in values] == signature["results"],
                         "complete return operand ABI")
                    terminal = True
                    counts["returns"] += 1
                    continue
                match = re.fullmatch("  jump (" + NAME + r")\(([^)]*)\)", line)
                if match:
                    target(match[1], match[2], environment)
                    terminal = True
                    counts["jumps"] += 1
                    continue
                match = re.fullmatch("  branch (" + NAME + ") (" + NAME + r")\(([^)]*)\) (" + NAME + r")\(([^)]*)\)", line)
                if match:
                    need(environment.get(match[1]) == "bool", "typed boolean branch condition")
                    target(match[2], match[3], environment)
                    target(match[4], match[5], environment)
                    terminal = True
                    counts["branches"] += 1
                    continue
                match = re.fullmatch(r"  (" + NAME + ":" + NAME + r"|_) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (.*))?", line)
                need(match is not None, "fully parsed instruction")
                outputs = [] if match[1] == "_" else typed(match[1])
                operation, values, attribute = match[2], parts(match[3]), match[4]
                need(all(value in environment for value in values), "all operands belong to their current block")
                if operation == "call":
                    call = json.loads(attribute)
                    need(type(call) is dict and set(call) == {"function"}
                         and type(call["function"]) is str and call["function"] in headers,
                         "complete declared call target")
                    callee = headers[call["function"]]
                    need([environment[value] for value in values] == callee["parameters"]
                         and [row[1] for row in outputs] == callee["results"]
                         and set(callee["effects"]) <= set(signature["effects"]),
                         "all complete call parameter/result/effect ABIs")
                    counts["calls"] += 1
                for variable, kind in outputs:
                    need(variable not in assigned, "globally unique SSA result")
                    assigned.add(variable)
                    environment[variable] = kind
                counts["instructions"] += 1
            need(terminal, "every whole block terminates")
            counts["blocks"] += 1
        counts["functions"] += 1
        counts["SSA"] += len(assigned)
    need(counts == expected_counts, "complete independently fixed 4230-function structural census")
    return dict(complete_counts=counts, failure_count=0, every_operand_and_call_ABI_checked=True,
                primitive_instruction_semantics_are_not_claimed_by_this_structural_check=True,
                actual_HIA=False, actual_Torch=False, native_numeric_qualification=False)


def final_client_controls(A, U, root, UI, BI, OI, custody, before14, final14,
                          union_client_report, inputs_client_report):
    need(A.same({name: A.identity(raw) for name, raw in before14.items()}, UI["final_client14"])
         and A.same({name: A.identity(raw) for name, raw in final14.items()}, OI["expected_client14"]),
         "two complete fixed14 endpoints before any final public exercise")
    need(set(before14) == set(final14) and len(final14) == 14
         and all(before14[name] == final14[name] for name in final14 if name != U.TENSOR),
         "all other thirteen complete modules remain byte identical")
    FI = U.read_json(custody, root, UI["inputs"]["four_family_client"])
    EI = U.read_json(custody, root, FI["parent_input"])
    families = {name: U.read_json(custody, root, pin) for name, pin in EI["families"].items()}
    parent = U.module(custody, root, EI["parent_controls"], "operator_inputs_final_canonical_loader")
    before_bodies, final_bodies = parent.existing_bodies(before14), parent.existing_bodies(final14)
    changed = {key for key in before_bodies if before_bodies[key] != final_bodies.get(key)}
    added = set(final_bodies) - set(before_bodies)
    need(set(before_bodies) <= set(final_bodies)
         and changed == {(U.TENSOR, "Tensor", "backward", ())}
         and added == {(U.TENSOR, "Tensor", "_backward_inputs", ())},
         "one exact changed public method and one added helper; all other callable bodies unchanged")
    scalar = U.module(custody, root, families["scalar"]["controls"], "operator_inputs_final_scalar_controls")
    pairs = U.module(custody, root, families["scalar"]["tensor_controls"], "operator_inputs_final_pair_controls")
    unary = U.module(custody, root, families["unary"]["controls"], "operator_inputs_final_unary_controls")
    comparison = U.module(custody, root, families["comparison"]["controls"], "operator_inputs_final_comparison_controls")
    merged = dict(
        legacy_binary=parent.exercise_routes(final14, "operator_inputs_final_eight396"),
        tensor_pairs=pairs.exercise(parent, final14, "operator_inputs_final_pair95", repaired=True),
        scalar=scalar.exercise(parent, final14, "operator_inputs_final_scalar302", enabled=True),
        unary=unary.exercise(parent, final14, "operator_inputs_final_unary361", candidate=True),
        comparison=comparison.exercise(parent, final14, "operator_inputs_final_comparison469"))
    need(A.encode(merged) == A.encode(union_client_report["complete_final_four_family_controls"]),
         "every complete final four-family observation equals its full retained Union JSON report")
    metadata = U.module(custody, root, FI["controls"], "operator_inputs_final_empty_metadata")
    metadata_final = metadata.exercise(parent, final14, "operator_inputs_final_metadata214", repaired=True)
    need(A.encode(metadata_final) == A.encode(union_client_report["complete_final_metadata_controls"]),
         "all214 final metadata observations equal the retained complete Union observations")
    DI = U.read_json(custody, root, UI["inputs"]["dtype_client"])
    dtype_controls = U.module(custody, root, DI["programs"]["controls"], "operator_inputs_final_dtype_controls")
    clone_controls = U.module(custody, root, DI["programs"]["previous_controls"], "operator_inputs_final_clone_controls")
    dtype_final = dtype_controls.exercise(final14, parent, "operator_inputs_final_dtype558")
    clone_final = clone_controls.exercise(final14, parent, True, "operator_inputs_final_clone277", True)
    need(A.encode(dtype_final) == A.encode(union_client_report["complete_final_dtype_controls"])
         and A.encode(clone_final) == A.encode(union_client_report["complete_final_clone_controls"]),
         "all558 dtype and277 clone observations execute on the final inputs client14")
    NI = U.read_json(custody, root, BI["none_client"]["input"])
    loader = U.module(custody, root, NI["loader"], "operator_inputs_final_inputs_loader")
    old_controls = U.module(custody, root, NI["programs"]["controls"], "operator_inputs_final_None_controls")
    previous_controls = U.module(custody, root, BI["programs"]["controls"], "operator_inputs_frozen_inputs_controls")
    previous_tensor = custody.read(A.relative(root, BI["final_tensor"]["path"]), BI["final_tensor"], 1 << 20)
    controls = U.module(custody, root, OI["programs"]["controls"], "operator_inputs_ordered_final_controls")
    delta = U.read_json(custody, root, OI["client_delta"])
    inputs_final = controls.client_controls(A, root, before14, final14, loader, old_controls, delta,
                                             previous_controls, previous_tensor)
    need(A.encode(inputs_final["complete_predecessor64"]) == A.encode(inputs_client_report["complete_new64"])
         and A.encode(inputs_final["complete_original108"]) == A.encode(inputs_client_report["complete_original108"])
         and inputs_final["original_population"] == 108 and inputs_final["new_population"] == 64
         and inputs_final["mutant_total"] == 6 and inputs_final["ordered_target_population"] == 12
         and inputs_final["ordering_mutant_total"] == 3
         and inputs_final["total_current_client_observations"] == 184,
         "whole original172 observations preserved; explicit final184 ordered controls and all9 mutations")
    populations = dict(legacy_binary=merged["legacy_binary"]["all_controls"],
        tensor_pairs=merged["tensor_pairs"]["controls"], scalar=merged["scalar"]["controls"],
        unary=merged["unary"]["controls"], comparison=merged["comparison"]["all_controls"],
        metadata=metadata_final["controls"])
    need(populations == dict(legacy_binary=396, tensor_pairs=95, scalar=302,
                             unary=361, comparison=469, metadata=214)
         and sum(populations.values()) == 1837, "all original final1837 client observations")
    custody.stable()
    return dict(schema="heptatorch.current-operator-inputs-union.final-client-source.v1",
        status="PASS_COMPLETE_OPERATOR_INPUTS_FINAL_CLIENT14_SOURCE_ONLY",
        complete_final14={name: A.identity(raw) for name, raw in final14.items()},
        complete_union_before14={name: A.identity(raw) for name, raw in before14.items()},
        complete_four_family_controls=merged, complete_metadata_controls=metadata_final,
        complete_dtype_controls=dtype_final, complete_clone_controls=clone_final,
        complete_None_and_inputs_controls=inputs_final, four_family_population=populations,
        whole_observation_populations=dict(four_family_and_metadata=1837, dtype=558,
                                           clone=277, retained_None=108, inputs=64, ordered_targets=12),
        literal_derivation=OI["client_delta"], original_inputs_derivation=BI["client_delta"],
        original_e810_projection_fully_preserved=True, only_changed_callable=sorted(changed),
        only_added_callable=sorted(added),
        SOURCE_comparison_uses_entire_canonical_JSON_not_partial_rows=True,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
