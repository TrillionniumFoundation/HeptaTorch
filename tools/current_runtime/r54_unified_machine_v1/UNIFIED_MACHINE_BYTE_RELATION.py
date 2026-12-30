def verify_unified_page_stack_bytes(Q, CR, J, objects, link, image):
    request = SMALLINT_COLD_REQUEST
    TB = module("_unified_complete_fresh65_product_relation", request["tool_authority_module"],
                {"bytes": 27481, "sha256": "eed5e48eea3d8bb5e6ebfb7c0457190186f4338eab0c32a783ef84adce11d84a"})
    relation = TB.identical_page_stack_products(
        read, request["previous_page_stack"], J, objects, link, image)
    expected = {"path": request["output"] + "/COMPLETE_PRIOR_DA4398_BYTE_RELATION.json",
                **pin(encode(relation))}
    need(CR["whole_prior_da4398_byte_relation"] == expected
         and read(expected) == encode(relation)
         and CR["fresh64_objects_all_byte_equal"] is True
         and CR["whole_prior_native_byte_equal"] is True
         and CR["prior_native_execution_qualification_inherited"] is False,
         "all64 objects, whole link and whole native freshly compared with genuine prior output")
    need(len(objects) == len(relation["all64_products"]) == 64
         and relation["native"] == pin(image) == ident(Q["native"])
         and relation["whole_link_byte_equal"] is True
         and relation["whole_native_byte_equal"] is True
         and relation["new_original65_must_execute"] is True
         and relation["previous_execution_qualification_inherited"] is False,
         "full byte equality is separate from the newly observed unified65 execution")
    return {"schema": "r54.unified-page-stack.machine-recomputed-prior-byte-relation.v1",
            "actual_relation": expected, "complete_relation": relation,
            "current_source_index": Q["source_index"], "current_native": Q["native"],
            "whole_current64_decoder_completed": True,
            "native_executed": False, "previous_qualification_inherited": False,
            "full_SOURCE_admission": None, "original32_qualification": None,
            "full3043_qualification": None}


