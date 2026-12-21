def reconstruct_current_aggregate(C, plan, builder, bind):
    need(C["aggregate_storage_mode"] == "complete64-unit-exact-body-reconstruction-v1"
         and "aggregate_parts" not in C
         and len(C["complete_units"]) == 64,
         "one strict current3963 unit-reconstruction mode; no part fallback")
    descriptor = decode(bind(C["aggregate_reconstruction"]))
    need(descriptor == C["complete_aggregate_reconstruction_descriptor"]
         and descriptor["schema"] == "heptatorch.unified3963.strict-unit-source-reconstruction.v1"
         and descriptor["storage"] == "exact-core-bodies-from-complete64-units"
         and descriptor["fixed_header"] == "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
         and descriptor["source"] == C["complete_source_identity"]
         and source_file_pin(descriptor["plan_manifest"]) == C["complete_plan_manifest"]
         and source_file_pin(descriptor["plan"]) == C["complete_plan_identity"]
         and source_file_pin(descriptor["source_roster"]) == C["source_roster"]
         and [dict(name=p["name"],**source_file_pin(p)) for p in descriptor["complete_units"]]
             == C["complete_units"]
         and descriptor["core_function_order_field"] == "whole_current_aggregate_definition_order"
         and descriptor["excluded_support_units"] == ["rng03","owners"]
         and descriptor["core_functions"] == 3963 and descriptor["native_definitions"] == 3991
         and descriptor["logical_GET"] is False and descriptor["logical_CREATE"] is False
         and descriptor["aggregate_parts_allowed"] is False,
         "entire exact immutable reconstruction descriptor and strict current storage mode")
    order = plan["whole_current_aggregate_definition_order"]
    need(len(order) == 3963 and len(set(order)) == 3963
         and plan["source"] == SOURCE
         and len({p["name"] for p in C["complete_units"]}) == 64
         and len({p["path"] for p in C["complete_units"]}) == 64,
         "complete exact3963 plan order and unique64 physical units")
    bodies, rows = {}, []
    for pin in C["complete_units"]:
        raw = bind(pin)
        parsed = builder.parse_source(raw, unit=True)
        rows.append(dict(name=pin["name"],source=full_identity(raw),
                         complete_definitions=list(parsed["definitions"])))
        if pin["name"] in builder.SUPPORT:
            need(builder.sha(raw) == builder.SUPPORT[pin["name"]],
                 "every original support whole source remains exact")
            continue
        for name, body in parsed["definitions"].items():
            need(name not in bodies, "one complete provider of each aggregate function")
            bodies[name] = body
    need(set(order) == set(bodies), "all and only3963 whole definitions in the plan")
    aggregate = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    aggregate += b"".join(bodies[name] for name in order)
    need(full_identity(aggregate) == C["complete_source_identity"]
         and identity(aggregate) == SOURCE,
         "complete reconstructed13100707-byte source EOF, SHA256 and Git identity")
    return aggregate, dict(storage_mode=C["aggregate_storage_mode"],
        reconstruction=C["aggregate_reconstruction"],source=full_identity(aggregate),
        complete_physical_units=rows,functions=len(order),
        complete_definition_order=order,logical_aggregate_GET=False,
        any_stream_decoder_called=False)


