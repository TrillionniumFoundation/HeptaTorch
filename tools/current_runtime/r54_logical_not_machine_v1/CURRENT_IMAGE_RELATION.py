def verify_logical_not_complete_products(Q, CR, J, objects, link, image):
    request = SMALLINT_COLD_REQUEST
    TB = module("_logical_not_complete_current_header", request["tool_authority_module"],
                {'bytes': 33024, 'sha256': 'fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'})
    product = parse(read(Q["product_readback"]))
    need(len(objects) == len(J["units"]) == len(product["units"]) == 64,
         "all64 new objects retain their current actual65 products")
    for obj, unit, row, process in zip(objects, J["units"], product["units"], J["processes"][:64]):
        need(unit["name"] == row["name"] == process["name"]
             and pin(obj) == row["object"]
             == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
             == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]},
             "each newly decoded whole object is this actual compiler's complete stdout")
    need(product["link_payload"] == pin(link)
         == {"bytes": J["processes"][-1]["input_bytes"], "sha256": J["processes"][-1]["input_sha256"]}
         and product["native"] == Q["native"]
         and pin(image) == ident(Q["native"])
         == {"bytes": J["native_bytes"], "sha256": J["native_sha256"]},
         "whole64 current link payload and current executable, without an old byte-equality assumption")
    relation = TB.fresh_image_stack(read, request, image,
                                   J["stack"]["maximum_path_bytes"], J["stack"]["required_stack_bytes"])
    expected = {"path": request["output"] + "/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
                **pin(encode(relation))}
    need(CR["complete_current_image_startup_stack"] == expected
         and read(expected) == encode(relation)
         and relation["current_native"] == pin(image)
         and relation["whole_actual_HIA_header_executed"] is True
         and relation["complete64_machine_replay_required"] is True
         and CR["old_object_equality_required"] is False
         and CR["old_native_equality_required"] is False
         and CR["prior_native_execution_qualification_inherited"] is False,
         "complete current HIA header is freshly re-executed after all64 machine computations")
    return {"schema": "r54.logical-not.machine-complete-current-products-and-startup.v1",
            "actual_relation": expected, "complete_relation": relation,
            "current_source_index": Q["source_index"], "current_native": Q["native"],
            "whole_current64_decoder_completed": True,
            "all64_current_products_checked": True, "whole_current_link_checked": True,
            "old_object_equality_required": False, "old_native_equality_required": False,
            "native_executed": False, "previous_qualification_inherited": False,
            "full_SOURCE_admission": None, "original32_qualification": None,
            "full3043_qualification": None}


