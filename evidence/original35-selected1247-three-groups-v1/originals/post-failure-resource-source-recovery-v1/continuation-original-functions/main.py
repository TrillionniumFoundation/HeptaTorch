def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--torch-python", type=Path, default=Path(sys.executable))
    parser.add_argument("--tool-build", type=Path, required=True)
    parser.add_argument("--stack-build", type=Path, required=True)
    parser.add_argument("--f64-view-directory", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    args = parser.parse_args(argv)
    require(not sys.flags.optimize, "all original assertions must remain enabled")
    build, output = args.build_directory.resolve(), args.output.resolve()
    require(output != build and not output.is_relative_to(build), "qualification output must be separate from its build")
    tool_build, stack_build = args.tool_build.resolve(), args.stack_build.resolve()
    require(tool_build.is_dir() and stack_build.is_dir(), "physical entropy and stack tool builds are required")
    require(all(output != path and not output.is_relative_to(path)
                for path in (tool_build, stack_build)), "qualification output must be separate from tool inputs")
    output.mkdir(parents=True, exist_ok=False)
    inputs, suites, failures = Inputs(), [], []
    started = time.monotonic()
    result = {"schema": "heptatorch.current-runtime.qualification.v1", "status": "RUNNING",
              "source_sha256": SOURCE, "native_sha256": IMAGE, "functions": FUNCTIONS, "units": UNITS,
              "required_suites": list(GROUPS), "required_cases": {"bool27": 27, "original76": 76,
              "sum32": 32, "integral24": 24, "sum_f32_17": 17, "current35": 35, "base270": 270,
              "live32": 32, "logical147": 147, "resource7": 7, "asstrided16": 16, "cat4": 4, "metadata10": 10, "generator131": 131, "public_f64_logical192": 192,
              "f64_48": 48, "half47": 47, "half_logical264": 264, "half_transactions12": 12,
              "numeric_predicates": 485, "bf16_copy": 280, "half_mul": 312, "half_neg": 371, "half_addsub": 1006, "wide_neg": 405, "half_div": 1196, "public_f64_arithmetic": 2541, "same_f64_arithmetic": 5088, "typed_relu": 776, "signbit": 97, "typed_index_select": 866, "indexed_f32": 331, "forward_nograd": 462, "join_forward": 414, "spatial_forward": 344}, "required_cases_total": 16365,
              "generator_subgroups": {"oracle24": 24, "native11": 11, "entry59": 59, "dispatch37": 37},
              "image_scope": "All thirteen inherited groups and Generator production cases bind the current main image; "
                  "Generator131 also requires separately linked current-object ABI and reordered probe images. "
                  "Public F64 logical192, F64 48, Half47, Half logical264, Half transactions12 and numeric predicates "
                  "and BF16 copy280, Half multiplication312, Half negation371, Half addition/subtraction1006, I64/F64 negation405, Half true division1196 and mixed public F64 arithmetic2541, same-F64 arithmetic5088, typed ReLU776, signbit97, typed index_select866 and indexed F32 forward331, no-gradient forward462, cat/stack forward414 and spatial/norm/linear forward344 use the same current main image.",
              "half_mul_scope": {"actual_reference_cases": 312, "opcode": 2,
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_half47_refusals_with_explicit_successor": 22,
                  "original_half47_refusals_before_negation": 217,
                  "arithmetic_refusal_controls_with_explicit_successor": 4,
                  "division_refusal_controls_with_explicit_successor": 2,
                  "division_reference_group": "half_div",
                  "successor_reference_group": "half_addsub", "historical239_evidence_rewritten": False},
              "half_neg_scope": {"actual_reference_cases": 371, "opcode": 3, "operation": 6,
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_half47_refusals_with_explicit_successor": 2,
                  "original_half47_refusals_before_addsub": 215, "historical239_evidence_rewritten": False},
              "half_addsub_scope": {"actual_reference_cases": 1006, "opcode": 2, "operations": [1, 2],
                  "alpha": 1, "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_half47_refusals_with_explicit_successor": 42,
                  "original_half47_single_command_successors": 40,
                  "original_half47_same_frame_FE_successors": 2,
                  "original_half47_bool_subtraction_refusals": 4,
                  "original_half47_private_dtype3_refusals": 8,
                  "original_multiplication_refusals_with_explicit_successor": 4,
                  "division_refusal_controls_with_explicit_successor": 4,
                  "division_reference_group": "half_div",
                  "original_half47_other_refusals_before_division": 173, "historical239_evidence_rewritten": False},
              "wide_neg_scope": {"actual_reference_cases": 405, "opcode": 3, "operation": 6,
                  "source_dtype_codes": [2, 4], "cpu_capability": "AVX2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_f64_48_refusals_with_explicit_successor": 1,
                  "original_f64_48_refusals_before_mixed_arithmetic": 86,
                  "original_f64_48_retained_refusals": 60, "original_f64_48_view_successors": 2, "original_entry_requests_preserved": 87,
                  "additional_packet_controls": 46, "actual_allocation_recoveries": 2},
              "half_div_scope": {"actual_reference_cases": 1196, "opcode": 2, "operation": 4,
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_half47_refusals_with_explicit_successor": 22,
                  "original_half47_retained_refusals": 145,
                  "same_actual_reference_required_for": ["half47", "half_mul", "half_addsub", "half_div"],
                  "prior_unrecovered_native769_evidence_used": False,
                  "additional_packet_controls": 32, "actual_allocation_recoveries": 2},
              "public_f64_arithmetic_scope": {"actual_reference_cases": 2541, "opcode": 2,
                  "operations": [1, 2, 3, 4], "source_dtype_pairs": [[4, 0], [0, 4], [4, 1], [1, 4], [4, 2], [2, 4]],
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_f64_48_arithmetic_successors": 23, "original_f64_48_single_command_successors": 22,
                  "original_f64_48_FE_arithmetic_successors": 1, "original_f64_48_retained_refusals": 60, "original_f64_48_view_successors": 2,
                  "original_f64_48_retained_bool_subtraction_refusals": 2,
                  "same_actual_reference_required_for": ["f64_48", "public_f64_arithmetic"],
                  "same_f64_route_preserved": False, "same_f64_nan_payload_qualified": False,
                  "same_f64_successor_reference_group": "same_f64_arithmetic",
                  "direct_I64_to_F64_rounding": True, "intermediate_F32_rounding": False,
                  "additional_packet_controls": 82, "actual_allocation_recoveries": 4},
              "same_f64_arithmetic_scope": {"actual_reference_cases": 5088, "opcode": 2,
                  "operations": [1, 2, 3, 4], "source_dtype_pairs": [[4, 4]],
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "original_case_prefix": 3288, "appended_singleton_cases": 1800,
                  "original_case_sha256": "1d43f6550bb1b732004c77798caa593cde30a7b4234e63fd70cc725a8fe233c4",
                  "singleton_rank_pairs": 25, "singleton_maximum_rank": 4,
                  "NaN_payload_and_signed_zero_bits_required": True,
                  "same_f64_legacy_route_unchanged": False,
                  "actual_allocation_recoveries": 4, "additional_packet_controls": 88,
                  "private_dtype3_and_AD_refusals_preserved": True},
              "typed_relu_scope": {"actual_reference_cases": 776, "opcode": 3, "operation": 5,
                  "source_dtype_codes": [2, 4, 5, 6], "maximum_rank": 4, "ordinary_no_grad_only": True,
                  "cpu_capability": "AVX2", "requested_cpu_capability": "avx2", "torch_threads": 1,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "fresh_pinned_Torch_reference_required": True,
                  "same_actual_reference_required_for": ["half_neg", "wide_neg", "typed_relu"],
                  "original_half_neg_requests_with_explicit_successor": 2,
                  "original_wide_neg_requests_with_explicit_successor": 2,
                  "original_half239_and_f64_87_request_partitions_unchanged": True,
                  "additional_packet_controls": 90, "actual_allocation_recoveries": 4,
                  "signed_zero_and_NaN_payload_bits_required": True,
                  "vector_and_tail_NaN_conversion_checked": True},
              "bf16_copy_scope": {"actual_reference_cases": 280, "opcodes": [108, 109],
                  "memory_formats": [0, 1], "exact_raw_bytes_required": True,
                  "fresh_pinned_Torch_reference_required": True, "physical_replay_required": True,
                  "historical_predicate_and_Half_results_rewritten": False},
              "public_f64_scope": {"dense_no_grad_cases": 192, "native_boundary_controls": 2,
                  "outside_native_scope_torch_observations": 6,
                  "boundary_controls_counted_as_torch_compatibility": False, "original147_replaced": False},
              "f64_48_scope": {"numeric_groups": 33, "boundary_cases": 12, "entry_groups": 1,
                  "allocation_controls": 2, "original_entry_control_count": 87, "entry_refusals": 60,
                  "entry_negation_successors": 1, "entry_arithmetic_successors": 23,
                  "entry_sqrt_successors": 1, "entry_view_successors": 2, "entry_numeric_successors": 25,
                  "entry_single_command_arithmetic_successors": 22, "entry_FE_arithmetic_successors": 1,
                  "retained_Bool_subtraction_refusals": 2,
                  "successor_reference_groups": ["wide_neg", "public_f64_arithmetic", "public_f64_sqrt_controls", "f64_view"],
                  "malformed_Half_factory_expected_statuses_changed": 2,
                  "other58_refusal_expectations_unchanged": True,
                  "original_sqrt_refusal_credited": False,
                  "malformed_controls_counted_as_successful_torch_compatibility": False},
              "half47_scope": {"numeric_groups": 26, "boundary_cases": 16, "entry_groups": 1,
                  "allocation_controls": 4, "input_values": 908216, "entry_refusals": 145,
                  "entry_sqrt_successors": 2, "entry_view_successors": 4, "entry_new_semantic_successors": 6,
                  "entry_multiplication_successors": 22, "entry_negation_successors": 2,
                  "entry_addsub_successors": 42, "entry_division_successors": 22,
                  "entry_single_command_addsub_successors": 40,
                  "entry_FE_addsub_successors": 2, "original_entry_control_count": 239,
                  "historical239_evidence_rewritten": False,
                  "ordinary_half_AD_supported": False},
              "half_logical264_scope": {"actual_reference_cases": 264, "accepted": 222, "observed_errors": 42,
                  "exhaustive_encoding_cases": 6, "ordinary_dense_no_grad_only": True,
                  "additional_packet_controls": 52, "additional_allocation_recoveries": 6},
              "half_transactions12_scope": {"direct_successes": 6, "failed_FE_transactions": 6,
                  "successful_prefix_checked_before_invalid_suffix": True,
                  "historical_refusal12_report_rewritten": False, "original47_and239_replaced": False},
              "numeric_predicates_scope": {"actual_reference_cases": 485,
                  "operations": ["isnan", "isinf", "isfinite", "isposinf", "isneginf"],
                  "source_dtype_codes": [0, 1, 2, 3, 4, 5, 6],
                  "complete_f16_bf16_encoding_enumeration": True,
                  "original_dispatcher_body_preserved": True,
                  "additional_packet_controls": 56, "successful_FE_transactions": 5,
                  "failed_FE_transactions": 5, "actual_allocation_recoveries": 5},
              "signbit_scope": {"actual_reference_cases": 97, "opcode": 126,
                  "source_dtype_codes": [0, 1, 2, 3, 4, 5, 6],
                  "rank_range": [0, 4], "complete_f16_bf16_encoding_enumeration": True,
                  "fresh_pinned_Torch_reference_required": True, "original_provenance_checks_required": 11,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "additional_packet_controls": 13, "successful_FE_transactions": 6,
                  "failed_FE_transactions": 6, "actual_allocation_recoveries": 2,
                  "native_sessions": 106, "mapping_snapshots": 12,
                  "reserved_opcode125_remains_rejected": True,
                  "full_project_qualification_granted": False},
              "typed_index_select_scope": {"actual_reference_cases": 866, "opcode": 30,
                  "source_dtype_codes": [0, 1, 2, 4, 5, 6], "rank_range": [0, 4],
                  "fresh_pinned_Torch_reference_required": True, "original_provenance_checks_required": 11,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "source_strides_and_storage_offset_checked": True,
                  "original_f32_ad_function_preserved": True, "actual_autograd_cases": 5,
                  "additional_protocol_controls": 78, "actual_allocation_recoveries": 2,
                  "original_bool_packet_numerical_successors": 1,
                  "native_sessions": 869, "mapping_snapshots": 26,
                  "full_project_qualification_granted": False},
              "indexed_f32_scope": {"actual_reference_cases": 331, "opcodes": [31, 36, 37],
                  "source_dtype_codes": [0], "rank_range": [0, 4],
                  "fresh_pinned_Torch_reference_required": True, "original_provenance_checks_required": 11,
                  "exact_raw_bytes_required": True, "physical_replay_required": True,
                  "source_strides_and_storage_offset_checked": True,
                  "original_backward_functions_unchanged": True,
                  "original_requires_grad_dispatch_preserved": True, "actual_autograd_cases": 193,
                  "additional_protocol_controls": 56, "actual_allocation_recoveries": 3,
                  "additional_successful_FE_transactions": 3, "additional_failed_FE_transactions": 12,
                  "native_sessions": 334, "mapping_snapshots": 30,
                  "full_project_qualification_granted": False},
              'forward_nograd_scope': {'actual_reference_cases': 462,
                   'source_dtype_codes': [0],
                   'rank_range': [0, 4],
                   'fresh_pinned_Torch_reference_required': True,
                   'original_provenance_checks_required': 11,
                   'physical_replay_required': True,
                   'source_strides_and_storage_offset_checked': True,
                   'original_backward_functions_unchanged': True,
                   'original_requires_grad_dispatch_preserved': True,
                   'actual_autograd_cases': 243,
                   'native_sessions': 465,
                   'full_project_qualification_granted': False,
                   'additional_protocol_controls': 37,
                   'additional_allocation_recoveries': 3,
                   'additional_successful_FE_transactions': 3,
                   'additional_failed_FE_transactions': 12,
                   'native_resource_capacity_refusals': 2,
                   'mapping_snapshots': 30},
              'join_forward_scope': {'actual_reference_cases': 414,
                   'source_dtype_codes': [0],
                   'rank_range': [0, 4],
                   'fresh_pinned_Torch_reference_required': True,
                   'original_provenance_checks_required': 11,
                   'physical_replay_required': True,
                   'source_strides_and_storage_offset_checked': True,
                   'original_backward_functions_unchanged': True,
                   'original_requires_grad_dispatch_preserved': True,
                   'actual_autograd_cases': 274,
                   'native_sessions': 416,
                   'full_project_qualification_granted': False,
                   'additional_protocol_controls': 58,
                   'additional_allocation_recoveries': 2,
                   'additional_successful_FE_transactions': 2,
                   'additional_failed_FE_transactions': 10,
                   'actual_absent_gradients_checked': 194,
                   'native_rank_capacity_refusals': 2,
                   'mapping_snapshots': 24},
              'spatial_forward_scope': {'actual_reference_cases': 344,
                   'source_dtype_codes': [0],
                   'rank_range': [0, 4],
                   'fresh_pinned_Torch_reference_required': True,
                   'original_provenance_checks_required': 11,
                   'physical_replay_required': True,
                   'source_strides_and_storage_offset_checked': True,
                   'original_backward_functions_unchanged': True,
                   'original_requires_grad_dispatch_preserved': True,
                   'actual_autograd_cases': 186,
                   'actual_gradient_tensors': 258,
                   'native_sessions': 347,
                   'additional_protocol_controls': 28,
                   'additional_allocation_recoveries': 3,
                   'additional_successful_FE_transactions': 3,
                   'additional_failed_FE_transactions': 9,
                   'mapping_snapshots': 24,
                   'full_project_qualification_granted': False},
              "required_controls": {"historical_Bool_dtypes": 7, "historical_Integral_dtypes": 5,
                  "current_dtypes": 7, "F32_axes": 4, "entry_and_capability": 10,
                  "Bool_allocation": 1, "F32_allocation_stages": 2,
                  "original35_copied_positive": 4, "original35_copied_negative": 18,
                  "original270_actual_prefix_refusal_pairs": 14,
                  "logical_packet_controls": 18, "logical_allocation_stages": 2,
                  "inherited_resource_allocation_recoveries": 3, "cat_expanded_capacity": 1,
                  "public_f64_packet_controls": 18, "public_f64_allocation_stages": 2,
                  "public_f64_native_scope_controls": 2,
                  "f64_48_entry_refusals": 61, "f64_48_view_successors": 2, "f64_48_original_entry_requests": 87,
                  "f64_48_wide_neg_numeric_successors": 1, "f64_48_mixed_arithmetic_successors": 23,
                  "f64_48_FE_arithmetic_successors": 1, "f64_48_Bool_subtraction_refusals": 2,
                  "f64_48_allocation_recoveries": 2,
                  "half47_entry_refusals": 145, "half47_entry_sqrt_successors": 2, "half47_entry_view_successors": 4,
                  "half47_entry_new_semantic_successors": 6, "half47_entry_division_successors": 22, "half47_entry_multiplication_successors": 22,
                  "half47_entry_negation_successors": 2,
                  "half47_entry_addsub_successors": 42,
                  "half47_entry_single_command_addsub_successors": 40,
                  "half47_entry_FE_addsub_successors": 2,
                  "half47_actual_Bool_subtraction_errors": 4,
                  "half47_private3_addsub_protocol_refusals": 8,
                  "half47_private3_division_protocol_refusals": 4,
                  "half47_allocation_recoveries": 4,
                  "half_logical_packet_controls": 52, "half_logical_allocation_recoveries": 6,
                  "half_direct_successes": 6, "half_failed_FE_transactions": 6,
                  "predicate_packet_controls": 56, "predicate_successful_FE_transactions": 5,
                  "predicate_failed_FE_transactions": 5, "predicate_allocation_recoveries": 5,
                  "signbit_packet_controls": 13, "signbit_successful_FE_transactions": 6,
                  "signbit_failed_FE_transactions": 6, "signbit_allocation_recoveries": 2,
                  "typed_index_select_protocol_controls": 78, "typed_index_select_allocation_recoveries": 2,
                  "typed_index_select_original_bool_packet_successors": 1,
                  "typed_index_select_actual_autograd_cases": 5,
                  "indexed_f32_protocol_controls": 56, "indexed_f32_successful_FE_transactions": 3,
                  "indexed_f32_failed_FE_transactions": 12, "indexed_f32_allocation_recoveries": 3,
                  "indexed_f32_actual_autograd_cases": 193,
                  "half_div_packet_controls": 32, "half_div_allocation_recoveries": 2,
                  "public_f64_arithmetic_packet_controls": 82, "public_f64_arithmetic_allocation_recoveries": 4,
                  "same_f64_arithmetic_packet_controls": 88, "same_f64_arithmetic_allocation_recoveries": 4,
                  "typed_relu_packet_controls": 90, "typed_relu_allocation_recoveries": 4,
                  'forward_nograd_additional_protocol_controls': 37,
                  'forward_nograd_additional_allocation_recoveries': 3,
                  'forward_nograd_additional_successful_FE_transactions': 3,
                  'forward_nograd_additional_failed_FE_transactions': 12,
                  'forward_nograd_native_resource_capacity_refusals': 2,
                  'forward_nograd_mapping_snapshots': 30,
                  'forward_nograd_actual_autograd_cases': 243,
                  'join_forward_additional_protocol_controls': 58,
                  'join_forward_additional_allocation_recoveries': 2,
                  'join_forward_additional_successful_FE_transactions': 2,
                  'join_forward_additional_failed_FE_transactions': 10,
                  'join_forward_actual_absent_gradients_checked': 194,
                  'join_forward_native_rank_capacity_refusals': 2,
                  'join_forward_mapping_snapshots': 24,
                  'join_forward_actual_autograd_cases': 274,
                  'spatial_forward_actual_autograd_cases': 186,
                  'spatial_forward_actual_gradient_tensors': 258,
                  'spatial_forward_additional_protocol_controls': 28,
                  'spatial_forward_additional_allocation_recoveries': 3,
                  'spatial_forward_additional_successful_FE_transactions': 3,
                  'spatial_forward_additional_failed_FE_transactions': 9,
                  'spatial_forward_mapping_snapshots': 24,
                  "old_half_neg_ReLU_successors": 2, "old_wide_neg_ReLU_successors": 2},
              "suite_timeout_seconds": SUITE_TIMEOUT_SECONDS,
              "suites": suites, "failures": failures, "full_pytorch_rewrite_complete": False,
              "schema_closure": False, "full_project_status": "HOLD", "Torch_executed": False}

    def save():
        dump(output / "qualification.json", result)

    try:
        inputs.bind(Path(__file__).resolve())
        inputs.bind(Path(sys.executable).resolve(strict=True))
        for name in ("current_runtime_fixtures.py", "current_runtime_process.py", "current_runtime_admission.py",
                     "current_runtime_torch.py", "current_runtime_live32.py", "current_runtime_live32_readback.py",
                     "current_runtime_cat4/qualify.py", "current_runtime_metadata10/qualify.py",
                     "current_runtime_metadata10/common.py", "current_runtime_metadata10/worker.py",
                     "current_runtime_metadata10/readback.py", "current_runtime_metadata10/source.json",
                     "current_runtime_metadata10/frozen/native_v2.py",
                     "current_runtime_generator131.py", "current_runtime_generator_fixtures.py",
                     "current_runtime_generator_binding.py", "current_runtime_generator_binding.json",
                     "current_runtime_public_f64_logical192.py",
                     "current_runtime_half_fixtures.py", "current_runtime_half_readback.py",
                     "current_runtime_half_refusals12.py", "current_runtime_half_mul_successor.py", "current_runtime_half_neg_successor.py",
                     "current_runtime_half_addsub_successor.py", "current_runtime_half_fe_owner.py",
                     "current_runtime_half_div_successor.py", "current_runtime_half_div_controls.py",
                     "current_runtime_f64_fixtures.py",
                     "current_runtime_f64_readback.py", "current_runtime_f64_neg_successor.py",
                     "half_logical/__init__.py", "half_logical/reference.py", "half_logical/native.py", "half_logical/run.py",
                     "numeric_predicates/__init__.py", "numeric_predicates/cases.py", "numeric_predicates/reference.py",
                     "numeric_predicates/evidence.py", "numeric_predicates/native.py", "numeric_predicates/run.py",
                     "signbit/__init__.py", "signbit/cases.py", "signbit/reference.py",
                     "signbit/evidence.py", "signbit/native.py", "signbit/run.py",
                     "typed_index_select/__init__.py", "typed_index_select/cases.py",
                     "typed_index_select/reference.py", "typed_index_select/run.py",
                     "indexed_f32/__init__.py", "indexed_f32/cases.py", "indexed_f32/reference.py",
                     "indexed_f32/native.py", "indexed_f32/run.py",
                     'pinned_reference_custody.py',
                     'forward_nograd/__init__.py',
                     'forward_nograd/cases.py',
                     'forward_nograd/reference.py',
                     'forward_nograd/native.py',
                     'forward_nograd/run.py',
                     'join_forward/__init__.py',
                     'join_forward/cases.py',
                     'join_forward/reference.py',
                     'join_forward/native.py',
                     'join_forward/run.py',
                     'spatial_forward/__init__.py',
                     'spatial_forward/cases.py',
                     'spatial_forward/reference.py',
                     'spatial_forward/native.py',
                     'spatial_forward/run.py',
                     "bf16_copy/__init__.py", "bf16_copy/cases.py", "bf16_copy/reference.py", "bf16_copy/run.py",
                     "half_mul/__init__.py", "half_mul/cases.py", "half_mul/legacy_controls.py",
                     "half_mul/reference.py", "half_mul/run.py",
                     "half_neg/__init__.py", "half_neg/cases.py", "half_neg/reference.py", "half_neg/run.py",
                     "half_addsub/__init__.py", "half_addsub/cases.py", "half_addsub/reference.py", "half_addsub/run.py",
                     "wide_neg/__init__.py", "wide_neg/cases.py", "wide_neg/reference.py", "wide_neg/run.py",
                     "half_div/__init__.py", "half_div/cases.py", "half_div/reference.py", "half_div/run.py",
                     "public_f64_arithmetic/__init__.py", "public_f64_arithmetic/cases.py",
                     "public_f64_arithmetic/reference.py", "public_f64_arithmetic/run.py",
                     "current_runtime_f64_arithmetic_successor.py", "current_runtime_f64_arithmetic_fe_owner.py",
                     "same_f64_arithmetic/__init__.py", "same_f64_arithmetic/cases.py",
                     "same_f64_arithmetic/reference.py", "same_f64_arithmetic/run.py",
                     "typed_relu/__init__.py", "typed_relu/cases.py",
                     "typed_relu/reference.py", "typed_relu/run.py",
                     "current_runtime_typed_relu_controls.py",
                     "pytorch_cpu_generator_oracle.py"):
            inputs.bind(ROOT / "tests" / name)
        inputs.bind(ROOT / "tools/current_runtime/forward_source_transition.py")
        inputs.bind(ROOT / "tools/current_runtime/forward_source_delta.json")
        inputs.bind(ROOT / "tools/current_runtime/indexed_forward_source_transition.py")
        for name in ("half_addsub_fe_owner_contract.json", "half_addsub_fe_tombstone_contract.json"):
            inputs.bind(ROOT / "tools/current_runtime" / name)
        build_sha = build_binding(build, inputs)
        result["actual_build_sha256"] = build_sha
        result["cat_source_transition"] = cat_source_binding(build, inputs)
        result["public_f64_arithmetic_observer_transition"] = public_f64_arithmetic_observer_binding(inputs)
        result["same_f64_arithmetic_observer_transition"] = same_f64_arithmetic_observer_binding(inputs)
        result["typed_relu_observer_transition"] = typed_relu_observer_binding(inputs)
        result["half_mul_observer_transition"] = half_mul_observer_binding(inputs)
        result["half_addsub_observer_transition"] = half_addsub_observer_binding(inputs)
        tool_raw = inputs.bind(tool_build / "build.json")
        inputs.bind(tool_build / "generator-session-linker", LINKER)
        result["entropy_tool_build"] = {"path": str(tool_build / "build.json"),
            "bytes": len(tool_raw), "sha256": sha(tool_raw)}
        result["stack_build"] = str(stack_build)
        fixtures = Fixtures(output, inputs, args.torch_python)
        fixtures.cache["generator_tool_paths"] = (tool_build, stack_build)
        view_binding,view_evidence=public_f64_view_binding(args.f64_view_directory,build,build_sha,inputs)
        fixtures.cache["public_f64_view"]=view_binding
        result["mandatory_public_f64_view"]=view_evidence
        for name in GROUPS:
            execution = output / (name + "-execution")
            execution.mkdir()
            row = {"name": name, "status": "PREPARING", "qualified": False}
            suites.append(row); save()
            print(json.dumps({"suite": name, "status": row["status"]}), flush=True)
            suite_lock = args.oracle_lock.open("a+b")
            try:
                import fcntl
                oracle_wait_started = time.monotonic()
                fcntl.flock(suite_lock.fileno(), fcntl.LOCK_EX)
                row["oracle_lock_wait_seconds"] = time.monotonic() - oracle_wait_started
                directory = output / name
                command = runner_command(name, build, build_sha, directory, fixtures, inputs, args.torch_python.absolute())
                intent = None
                if name in ("f64_48", "half47", "half_logical264", "half_transactions12", "numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward"):
                    intent, row["execution_intent"] = observer_intent(command, execution, inputs)
                receipt = execute(command, execution, SUITE_TIMEOUT_SECONDS[name])
                suite_lock.close()
                row["runner"] = receipt
                report = None
                if (directory / "report.json").is_file():
                    raw = inputs.bind(directory / "report.json")
                    report = json.loads(raw)
                    row["original_report"] = {"path": str((directory / "report.json").relative_to(output)),
                                              "bytes": len(raw), "sha256": sha(raw)}
                    row["original_report_status"] = report.get("status")
                    if name in ("current35", "base270", "live32") and result["Torch_executed"] is not True:
                        result["Torch_executed"] = report.get("Torch_executed")
                    if name == "generator131" and result["Torch_executed"] is not True:
                        result["Torch_executed"] = report.get("Torch_executed")
                    if name in ("numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward") and result["Torch_executed"] is not True:
                        result["Torch_executed"] = report.get("Torch_executed")
                require(receipt["started"] is True and receipt["exit_code"] == 0
                        and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                        and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
                        and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
                        and not receipt.get("running_descendants_after_cleanup"),
                        "native suite runner failed or did not finish; report=" + str(row.get("original_report_status")))
                require(report is not None, "native suite produced no original report")
                require(report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE,
                        "suite source or native image identity changed")
                if intent is not None:
                    check_observer_intent(intent, receipt, execution, inputs)
                if name in ("bool27", "integral24"):
                    counts = qualify_historical(report, name, ROOT, build, build_sha, directory, inputs)
                elif name == "original76":
                    counts = qualify_legacy(report, build_sha)
                elif name == "sum32":
                    counts = qualify_sum32(report, build_sha)
                elif name == "sum_f32_17":
                    counts = qualify_f32(report, ROOT, build, build_sha, directory, inputs)
                elif name == "current35":
                    counts = qualify_current35(report, build_sha, directory, inputs)
                elif name == "base270":
                    counts = qualify_current270(report, build_sha, directory, inputs)
                elif name == "live32":
                    counts = qualify_live32(report, build_sha, directory, inputs)
                elif name == "logical147":
                    counts = qualify_logical(report, build_sha, directory, inputs)
                elif name == "resource7":
                    counts = qualify_resource7(report, build_sha, directory, inputs)
                elif name == "asstrided16":
                    counts = qualify_asstrided16(report, build_sha, directory, inputs)
                elif name == "cat4":
                    counts = qualify_cat4(report, ROOT, build, build_sha, directory, inputs)
                elif name == "generator131":
                    sources = fixtures.generator()
                    counts = qualify_generator131(report, ROOT, build, build_sha, directory, sources["package"],
                        sources["candidate"], sources["original26"], tool_build, stack_build, inputs)
                elif name == "public_f64_logical192":
                    source = fixtures.public_f64_logical192()
                    counts = public_f64_logical192.qualify_public192(report, ROOT, build, build_sha,
                        directory, source["root"], inputs, execution)
                elif name == "f64_48":
                    source = fixtures.f64_48()
                    proof = qualify_f64_48(report, ROOT, build, build_sha, directory,
                        source["source"], source["root"], inputs, execution)
                    counts = save_physical_qualification(name, proof, build_sha, directory, inputs)
                elif name == "half47":
                    source = fixtures.half47()
                    proof = qualify_half47(report, ROOT, build, build_sha, directory,
                        source["source"], source["root"], inputs, execution)
                    counts = save_physical_qualification(name, proof, build_sha, directory, inputs)
                elif name in ("half_logical264", "half_transactions12"):
                    counts = qualify_half_logical(report, ROOT, build, build_sha, directory, inputs)
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete independent physical Half readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_LOGICAL")
                elif name == "numeric_predicates":
                    counts = qualify_numeric_predicates(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 485, "all fixed independent predicate comparisons are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete independent predicate frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_NUMERIC_PREDICATES")
                elif name == "signbit":
                    counts = qualify_signbit(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 97 and counts["native_sessions"] == 106
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["additional_packet_controls"] == 13
                            and counts["additional_successful_FE_transactions"] == 6
                            and counts["additional_failed_FE_transactions"] == 6
                            and counts["additional_allocation_recoveries"] == 2
                            and counts["mapping_snapshots"] == 12,
                            "all97 signbit comparisons, original full wheel provenance and physical controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete signbit frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_SIGNBIT")
                elif name == "typed_index_select":
                    counts = qualify_typed_index_select(report, ROOT, build, build_sha, directory, inputs)
                    original_bool = report["results"][-1]["result"]
                    require(original_bool["original_request_bytes"] == 240
                            and original_bool["original_request_sha256"] ==
                                "db7d6cb9b3ccd954b154bc41191960ac18c8e1732ed5e686e089ab5af1a37198",
                            "the original523 Bool three-command request is retained byte for byte")
                    require(counts["cases"] == 866 and counts["native_sessions"] == 869
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["production_oracle_qualified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["native_executed_by_qualifier"] is False
                            and counts["Torch_executed_by_qualifier"] is False
                            and counts["host_expected_values_computed"] is False
                            and counts["original_f32_ad_function_preserved"] is True
                            and counts["additional_protocol_controls"] == 78
                            and counts["additional_allocation_recoveries"] == 2
                            and counts["original_bool_packet_numerical_successors"] == 1
                            and counts["actual_autograd_cases"] == 5
                            and counts["mapping_snapshots"] == 26,
                            "all866 index_select comparisons, strict Torch provenance, AD and resource controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete index_select frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_TYPED_INDEX_SELECT")
                elif name == "indexed_f32":
                    counts = qualify_indexed_f32(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 331 and counts["native_sessions"] == 334
                            and counts["frames"] == 9938 and counts["assertions"] == 37094
                            and counts["owner_snapshots"] == 2918 and counts["mapping_snapshots"] == 30
                            and counts["physical_replay"] is True
                            and counts["full_installation_provenance_verified"] is True
                            and counts["production_oracle_qualified"] is True
                            and counts["complete_ci_admission"] is True
                            and counts["native_executed_by_qualifier"] is False
                            and counts["Torch_executed_by_qualifier"] is False
                            and counts["host_expected_values_computed"] is False
                            and counts["original_backward_functions_unchanged"] is True
                            and counts["original_requires_grad_dispatch_preserved"] is True
                            and counts["additional_protocol_controls"] == 56
                            and counts["additional_successful_FE_transactions"] == 3
                            and counts["additional_failed_FE_transactions"] == 12
                            and counts["additional_allocation_recoveries"] == 3
                            and counts["actual_autograd_cases"] == 193,
                            "all331 indexed F32 comparisons, strict provenance, original AD and physical resource controls are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete indexed F32 frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_INDEXED_F32")
                elif name in FORWARD_PROOFS:
                    reader = {"forward_nograd": qualify_forward_nograd, "join_forward": qualify_join_forward, "spatial_forward": qualify_spatial_forward}[name]
                    counts = reader(report, ROOT, build, build_sha, directory, inputs)
                    reference_raw = inputs.bind(directory / "reference/report.json")
                    expected = dict(FORWARD_PROOFS[name], reference_sha256=sha(reference_raw))
                    if name == "spatial_forward":
                        import types as _spatial_types
                        census_path = ROOT / "tools/current_runtime/successor_admission/spatial_census.py"
                        census_raw = inputs.bind(census_path, "3e44d3119ceb49ffa6447cd34264849ae7ed7e6007f633aff46afa93cf53c3f4")
                        census = _spatial_types.ModuleType("actual_spatial_complete_protocol_census")
                        census.__file__ = str(census_path)
                        exec(compile(census_raw, str(census_path), "exec", dont_inherit=True, optimize=0), census.__dict__)
                        exact_counters, row["spatial_protocol_census"] = census.admit(
                            report, json.loads(reference_raw), counts, ROOT, directory, inputs.bind)
                        expected.update(exact_counters)
                    require(set(counts) == set(expected) and all(
                                type(counts[key]) is type(value) and counts[key] == value
                                for key, value in expected.items()),
                            "every fixed forward comparison, original backward, strict reference and physical control is mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete original forward frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_" + name.upper())
                elif name == "bf16_copy":
                    counts = qualify_bf16_copy(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 280 and counts["physical_replay"] is True,
                            "all independent BF16 conversion comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete BF16 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_BF16_COPY")
                elif name == "half_mul":
                    counts = qualify_half_mul(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 312 and counts["physical_replay"] is True,
                            "all independent Half multiplication comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half multiplication byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_MUL")
                elif name == "half_neg":
                    counts = qualify_half_neg(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 371 and counts["physical_replay"] is True
                            and counts["semantic_unary_control_successors"]["new_explicit_numerical_successors"] == 10
                            and counts["semantic_unary_control_successors"]["original_control_slots"] == 46
                            and counts["semantic_unary_control_successors"]["previous_explicit_relu_successors"] == 2
                            and counts["semantic_unary_control_successors"]["physical_replay"] is True,
                            "all independent Half negation comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half negation byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_NEG")
                elif name == "half_addsub":
                    counts = qualify_half_addsub(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 1006 and counts["physical_replay"] is True,
                            "all independent Half addition/subtraction comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half addition/subtraction byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_ADDSUB")
                elif name == "wide_neg":
                    counts = qualify_wide_neg(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 405 and counts["physical_replay"] is True,
                            "all independent I64/F64 negation comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete I64/F64 negation byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_WIDE_NEG")
                elif name == "half_div":
                    counts = qualify_half_div(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 1196 and counts["physical_replay"] is True,
                            "all independent Half true division comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete Half true division byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_HALF_DIV")
                elif name == "public_f64_arithmetic":
                    counts = qualify_public_f64_arithmetic(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 2541 and counts["physical_replay"] is True,
                            "all independent mixed public F64 comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete mixed public F64 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_PUBLIC_F64_ARITHMETIC")
                elif name == "same_f64_arithmetic":
                    counts = qualify_same_f64_arithmetic(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 5088 and counts["physical_replay"] is True
                            and counts["original_case_count"] == 3288 and counts["appended_cases"] == 1800
                            and counts["original_case_prefix_unchanged"] is True,
                            "all5088 independent same-F64 comparisons and complete physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete same public F64 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_SAME_F64_ARITHMETIC")
                elif name == "typed_relu":
                    counts = qualify_typed_relu(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 776 and counts["physical_replay"] is True
                            and counts["protocol_controls"] == 90
                            and counts["actual_allocation_refusals"] == counts["identical_request_recoveries"] == 4,
                            "all776 independent ReLU comparisons and four real allocation recoveries are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete ReLU byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_TYPED_RELU")
                else:
                    counts = qualify_metadata10(report, ROOT, build, build_sha, directory, inputs, execution)
                if name in ("signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward"):
                    require(all(type(counts.get(key)) is type(value) and counts[key] == value
                                for key, value in WHEEL_PROOF.items()),
                            "complete official wheel, independent members and actual mapped code remain mandatory")
                row.update(status="PASS", qualified=True, **counts)
            except Exception as error:
                row.update(status="FAIL", error={"type": type(error).__name__, "message": str(error),
                                                "traceback": traceback.format_exc()})
                failures.append(name + ": " + str(error))
            finally:
                suite_lock.close()
            save()
            print(json.dumps({"suite": name, "status": row["status"], "qualified": row["qualified"]}), flush=True)
    except Exception as error:
        failures.append("build/source admission: " + repr(error))
        result["admission_error"] = traceback.format_exc()
    finally:
        errors = inputs.recheck()
        if errors:
            failures.append("bound inputs changed during qualification")
        complete = len(suites) == len(GROUPS) and [row["name"] for row in suites] == list(GROUPS)
        counts_match = complete and all(row.get("cases") == result["required_cases"][row["name"]]
                                        for row in suites)
        observed_cases = sum(row.get("cases", 0) for row in suites)
        if complete and all(row["qualified"] is True for row in suites) and (
                not counts_match or observed_cases != result["required_cases_total"]):
            failures.append("the complete actual case denominator differs from the mandatory inventory")
        passed = complete and counts_match and observed_cases == result["required_cases_total"] and all(
            row["qualified"] is True and row["status"] == "PASS" for row in suites) and not failures
        result["executed_cases_total"] = observed_cases
        result.update(status="PASS_CURRENT_RUNTIME_FOCUSED" if passed else "FAIL",
                      all_suites_executed=complete and all(row.get("runner", {}).get("started") is True for row in suites),
                      all_inputs_unchanged=not errors, input_recheck_errors=errors,
                      checked_inputs=inputs.records, elapsed_seconds=time.monotonic() - started)
        save()
    print(json.dumps({"status": result["status"], "suites": {r["name"]: r["status"] for r in suites},
                      "failures": failures, "qualification": str(output / "qualification.json")}), flush=True)
    return 0 if result["status"] == "PASS_CURRENT_RUNTIME_FOCUSED" else 1