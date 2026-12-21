        source_interface = decode(bind(C["source_interface"]))
        need(source_interface["schema"] == "heptatorch.unified3963.complete-source-interface.v2"
             and source_interface["source"] == C["complete_source_identity"]
             and source_file_pin(source_interface["model"]) == C["complete_changed_function_model"]
             and source_file_pin(source_interface["manifest"]) == C["manifest"]
             and source_file_pin(source_interface["aggregate_reconstruction"]) == C["aggregate_reconstruction"]
             and source_file_pin(source_interface["complete_plan_storage_manifest"]) == C["complete_plan_manifest"]
             and source_file_pin(source_interface["complete_plan_identity"]) == C["complete_plan_identity"]
             and "aggregate_parts" not in source_interface
             and "aggregate_storage_manifest" not in source_interface
             and source_interface["native_execution_enabled"] is False
             and source_interface["native_image"] is None
             and source_interface["actual_CPython"] is False
             and source_interface["actual_native_compiler"] is False
             and source_interface["actual_native"] is False and source_interface["actual_Torch"] is False,
             "one exact v2 unit-reconstruction source interface without qualification transfer")
        pm = decode(bind(C["complete_plan_manifest"]))
        plan_raw = read_saved_parts(pm,C["complete_plan_identity"],7,
            "tools/current_runtime/main3908_unified_f64_cumsum_v1/complete-plan.json",bind)
        plan = decode(plan_raw)
        aggregate, reconstruction = reconstruct_current_aggregate(C,plan,builder,bind)
        report["complete_current_source_reconstruction"] = reconstruction
