"""Execute the fixed27 permute population against one admitted backend.

Input bytes are little-endian bytes from the frozen plan. Forward values and
VJPs are collected from the actual native image or the fixed Torch wheel.
Complete source, process, stream and Owner custody are enforced by the caller.
"""
import hashlib
import json
import math
import struct

POPULATION = json.loads("{\"schema\":\"heptatorch.native-permute.fixed-torch-case-plan.v1\",\"status\":\"PLAN_ONLY_NEW_IMAGE_BINDING_REQUIRED\",\"candidate_component\":{\"path\":\"tools/current_runtime/main3908_f64_permute_v1/component.json\",\"blob_sha\":\"9a0d13a4a6ecf5303132f91c63a809dff15f3580\",\"bytes\":79572,\"sha256\":\"bfcdbadeb826a0f4e11c773a6d00cfa928ed9eaa468ba887fbc6c4b7ec00dcd9\"},\"parent_source\":{\"role\":\"source\",\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json\",\"blob_sha\":\"c94d35bc60516b83316abdb89c28e8f8280645ee\",\"bytes\":174623,\"sha256\":\"2a3f0530ce07f749344b123b9bfd25dc525803015affcff346c0d1107bde1447\"},\"future_source_publication\":null,\"future_public_contract\":null,\"future_native_image\":null,\"population\":{\"cases\":27,\"successful_cases\":22,\"expected_local_refusals\":5,\"reference_collectors\":1,\"native_cold_collectors\":2,\"planned_cross_execution_case_comparisons\":54},\"dtype_word_encoding\":\"One element as exact raw little-endian byte hex; no decimal output or gradient oracle is embedded.\",\"cases\":[{\"ordinal\":0,\"name\":\"float32-original-swap\",\"dtype\":\"float32\",\"root\":{\"shape\":[2,3],\"requires_grad\":false,\"words\":[\"0000a0c0\",\"000070c0\",\"000020c0\",\"000000c0\",\"000040bf\",\"0000003f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":false,\"backward\":[],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":1,\"name\":\"float32-original-negative-tracked\",\"dtype\":\"float32\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"0000a0c0\",\"000070c0\",\"000020c0\",\"000000c0\",\"000040bf\",\"0000003f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-1,-2],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"0000803f\",\"000080bf\",\"00004040\",\"000000c0\",\"0000a040\",\"000040c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":2,\"name\":\"float64-scalar-empty-axis-list\",\"dtype\":\"float64\",\"root\":{\"shape\":[],\"requires_grad\":true,\"words\":[\"0000000000000080\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[],\"call_form\":\"list\"}],\"output\":\"v0\",\"declared_seed_shape\":[],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"0000000000000080\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":3,\"name\":\"float64-rank1-identity-tuple\",\"dtype\":\"float64\",\"root\":{\"shape\":[3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0],\"call_form\":\"tuple\"}],\"output\":\"v0\",\"declared_seed_shape\":[3],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":4,\"name\":\"float64-rank1-negative-raw-bits\",\"dtype\":\"float64\",\"root\":{\"shape\":[6],\"requires_grad\":true,\"words\":[\"0000000000000000\",\"0000000000000080\",\"420000000000f87f\",\"000000000000f07f\",\"000000000000f0ff\",\"0100000000000000\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-1],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[6],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"0100000000000000\",\"0000000000000080\",\"420000000000f87f\",\"000000000000f07f\",\"000000000000f0ff\",\"0000000000000000\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":5,\"name\":\"float64-rank2-swap\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":6,\"name\":\"float64-rank2-negative-axes\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-1,-2],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":7,\"name\":\"float64-rank3-mixed-negative\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-1,0,1],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":8,\"name\":\"float64-rank4-mixed-negative\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,1,2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-1,0,-2,1],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2,2,1],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":9,\"name\":\"float64-empty-rank1\",\"dtype\":\"float64\",\"root\":{\"shape\":[0],\"requires_grad\":true,\"words\":[]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[0],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":10,\"name\":\"float64-empty-rank3\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,0,3],\"requires_grad\":true,\"words\":[]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[2,0,1],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2,0],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":11,\"name\":\"float64-empty-rank4\",\"dtype\":\"float64\",\"root\":{\"shape\":[1,0,2,3],\"requires_grad\":true,\"words\":[]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[3,1,0,2],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,0,1,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":12,\"name\":\"float64-existing-noncontiguous-view\",\"dtype\":\"float64\",\"root\":{\"shape\":[6],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"kind\":\"as_strided\",\"shape\":[3,2],\"strides\":[1,3],\"storage_offset\":0,\"from\":\"root\",\"name\":\"v0\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[2,3],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":13,\"name\":\"float64-offset-view\",\"dtype\":\"float64\",\"root\":{\"shape\":[8],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\"]},\"stages\":[{\"kind\":\"as_strided\",\"shape\":[2,2],\"strides\":[3,1],\"storage_offset\":1,\"from\":\"root\",\"name\":\"v0\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[2,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":14,\"name\":\"float64-two-permutes-repeat-backward\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[2,3],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":true,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]},{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":15,\"name\":\"float64-three-permutes\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"},{\"name\":\"v2\",\"kind\":\"permute\",\"from\":\"v1\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v2\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":16,\"name\":\"float64-clone-then-permute\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"kind\":\"clone\",\"from\":\"root\",\"name\":\"v0\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":17,\"name\":\"float64-plain-offset-noncontiguous\",\"dtype\":\"float64\",\"root\":{\"shape\":[8],\"requires_grad\":false,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\"]},\"stages\":[{\"kind\":\"as_strided\",\"shape\":[2,2],\"strides\":[3,1],\"storage_offset\":1,\"from\":\"root\",\"name\":\"v0\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[2,2],\"retain_all_successful_intermediate_gradients\":false,\"backward\":[],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":18,\"name\":\"float64-plain-overlapping-view\",\"dtype\":\"float64\",\"root\":{\"shape\":[2],\"requires_grad\":false,\"words\":[\"00000000000014c0\",\"0000000000000ec0\"]},\"stages\":[{\"kind\":\"as_strided\",\"shape\":[2,2],\"strides\":[0,1],\"storage_offset\":0,\"from\":\"root\",\"name\":\"v0\"},{\"name\":\"v1\",\"kind\":\"permute\",\"from\":\"v0\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v1\",\"declared_seed_shape\":[2,2],\"retain_all_successful_intermediate_gradients\":false,\"backward\":[],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":19,\"name\":\"float64-tracked-256-elements\",\"dtype\":\"float64\",\"root\":{\"shape\":[16,16],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[16,16],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\",\"0000000000001c40\",\"000000000000e0bf\",\"0000000000000040\",\"000000000000f8bf\",\"0000000000001040\",\"00000000000004c0\",\"0000000000001840\",\"0000000000000cc0\",\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\"]}],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":20,\"name\":\"float64-plain-257-elements\",\"dtype\":\"float64\",\"root\":{\"shape\":[257],\"requires_grad\":false,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\",\"000000000000e0bf\",\"0000000000000000\",\"000000000000f43f\",\"0000000000000440\",\"0000000000000840\",\"0000000000001140\",\"0000000000001640\",\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\",\"000000000000f03f\",\"0000000000000240\",\"0000000000000c40\",\"0000000000001040\",\"0000000000001540\",\"00000000000012c0\",\"00000000000010c0\",\"00000000000006c0\",\"000000000000f8bf\",\"000000000000f0bf\",\"000000000000d03f\",\"000000000000f83f\",\"0000000000000040\",\"0000000000000a40\",\"0000000000001240\",\"0000000000001440\",\"00000000000013c0\",\"0000000000000cc0\",\"00000000000008c0\",\"000000000000fcbf\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[257],\"retain_all_successful_intermediate_gradients\":false,\"backward\":[],\"mutation_before_backward\":null,\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":21,\"name\":\"float64-permute-no-saved-value-mutation\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"v0\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[1,0],\"call_form\":\"variadic\"}],\"output\":\"v0\",\"declared_seed_shape\":[3,2],\"retain_all_successful_intermediate_gradients\":true,\"backward\":[{\"retain_graph\":false,\"gradient_words\":[\"000000000000f03f\",\"000000000000f0bf\",\"0000000000000840\",\"00000000000000c0\",\"0000000000001440\",\"00000000000008c0\"]}],\"mutation_before_backward\":{\"target\":\"root\",\"via\":\"detach().copy_\",\"replacement\":{\"shape\":[2,3],\"words\":[\"0000000000002640\",\"0000000000002840\",\"0000000000002a40\",\"0000000000002c40\",\"0000000000002e40\",\"0000000000003040\"]},\"require_same_storage_and_version_handle\":true,\"require_version_increment\":true},\"expected\":\"PINNED_TORCH_ACTUAL_OUTPUT_LAYOUT_AND_GRADIENT_WORDS\",\"expected_numerical_values\":null},{\"ordinal\":22,\"name\":\"duplicate-axis\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"refused\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0,0],\"call_form\":\"variadic\"}],\"expected\":\"COMPLETE_LOCAL_PERMUTE_REFUSAL\",\"reference_exception\":\"Capture the complete actual exception from this permute call; creation/import/custody failures are not this expected refusal.\",\"native_refusal\":{\"opcode\":116,\"status\":7,\"bind_exact_before_after_owner_window\":true},\"root_gradient_after_refusal\":null,\"expected_numerical_values\":null},{\"ordinal\":23,\"name\":\"axis-positive-out-of-range\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"refused\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[2,0],\"call_form\":\"variadic\"}],\"expected\":\"COMPLETE_LOCAL_PERMUTE_REFUSAL\",\"reference_exception\":\"Capture the complete actual exception from this permute call; creation/import/custody failures are not this expected refusal.\",\"native_refusal\":{\"opcode\":116,\"status\":2,\"bind_exact_before_after_owner_window\":true},\"root_gradient_after_refusal\":null,\"expected_numerical_values\":null},{\"ordinal\":24,\"name\":\"axis-negative-out-of-range\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"refused\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[-3,0],\"call_form\":\"variadic\"}],\"expected\":\"COMPLETE_LOCAL_PERMUTE_REFUSAL\",\"reference_exception\":\"Capture the complete actual exception from this permute call; creation/import/custody failures are not this expected refusal.\",\"native_refusal\":{\"opcode\":116,\"status\":2,\"bind_exact_before_after_owner_window\":true},\"root_gradient_after_refusal\":null,\"expected_numerical_values\":null},{\"ordinal\":25,\"name\":\"axis-count-mismatch\",\"dtype\":\"float64\",\"root\":{\"shape\":[2,3],\"requires_grad\":true,\"words\":[\"00000000000014c0\",\"0000000000000ec0\",\"00000000000004c0\",\"00000000000000c0\",\"000000000000e8bf\",\"000000000000e03f\"]},\"stages\":[{\"name\":\"refused\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0],\"call_form\":\"variadic\"}],\"expected\":\"COMPLETE_LOCAL_PERMUTE_REFUSAL\",\"reference_exception\":\"Capture the complete actual exception from this permute call; creation/import/custody failures are not this expected refusal.\",\"native_refusal\":{\"opcode\":116,\"status\":7,\"bind_exact_before_after_owner_window\":true},\"root_gradient_after_refusal\":null,\"expected_numerical_values\":null},{\"ordinal\":26,\"name\":\"scalar-requires-zero-axes\",\"dtype\":\"float64\",\"root\":{\"shape\":[],\"requires_grad\":true,\"words\":[\"00000000000014c0\"]},\"stages\":[{\"name\":\"refused\",\"kind\":\"permute\",\"from\":\"root\",\"dims\":[0],\"call_form\":\"variadic\"}],\"expected\":\"COMPLETE_LOCAL_PERMUTE_REFUSAL\",\"reference_exception\":\"Capture the complete actual exception from this permute call; creation/import/custody failures are not this expected refusal.\",\"native_refusal\":{\"opcode\":116,\"status\":7,\"bind_exact_before_after_owner_window\":true},\"root_gradient_after_refusal\":null,\"expected_numerical_values\":null}],\"reference_only_boundaries\":[{\"name\":\"tracked-overlapping-parent\",\"reason\":\"Fixed Torch supports it; this candidate deliberately refuses nonunique tracked parents because the inherited address-based inverse requires a unique direct-parent address map.\",\"native_claim\":false},{\"name\":\"tracked-257-elements\",\"reason\":\"The complete inherited F64 kind44 AD relation is bounded to256 elements; plain forward count257 is separately tested.\",\"native_claim\":false},{\"name\":\"rank5\",\"reason\":\"The public and native descriptor domain remains rank0..4.\",\"native_claim\":false}],\"required_observations\":[\"Every forward logical byte, full shape/strides/storage_offset/storage capacity, dtype, requires_grad, leaf identity and alias Storage/Version facts.\",\"Native returned capability and incarnation are fresh; parent/result Storage and Version capabilities are shared, and root hold and direct AD parent follow the source graph.\",\"Every tracked leaf gradient and retained intermediate gradient, including the complete shape and actual raw bytes, after each backward.\",\"All seed bytes before/after backward, complete primary and secondary exceptions, Owner frames, partial progress and reverse cleanup observations.\",\"For mutation, compare actual same-Storage/Version facts and version change; a permute backward must not invent a Saved-value dependency.\",\"For invalid axes, bind the exact failed opcode116 frame and status to the narrow operation window; never classify another pending native error as the intended refusal.\"],\"reference_custody\":\"Reuse the established unchanged fixed-wheel private interpreter and parent reference custody mechanism. Record the exact fixed-wheel provenance and complete environment. A caller-supplied Torch object or a model is not sufficient execution admission.\",\"oracle_rule\":\"Obtain expected values/layouts/gradients only by executing fixed Torch under that custody. Hosted JavaScript models are never native or Torch population results.\",\"future_binding_requirements\":[\"The final diagnostic declaration must bind the new exact HIA SOURCE/native template, public Spec/Runtime, candidate component, this plan, and all unchanged worker/Owner/reference readers.\",\"Do not bind an old image or parent Spec as a new permute qualification.\",\"No actual collector process count, execution status, or numerical pass is claimed by this plan.\"],\"actual_python\":false,\"actual_Torch\":false,\"actual_native\":false}")

COUNTS = dict(reference_cases=27, native_per_cold=27, comparisons=54, processes=3,
              permute_calls_per_cold=30, as_strided_calls_per_cold=4,
              clone_calls_per_cold=1, backward_calls_per_cold=19,
              retain_calls_per_cold=24, mutations_per_cold=1,
              expected_refusals_per_cold=5)
SCHEMA = "heptatorch.permute.fixed27."
FIXED_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
COMPONENT = dict(bytes=175658, sha256="eecace3242c6bd6151c5665fc2ee543ed3193d5317cefa90c1d66810382f498b")
SNAPSHOT_KEYS = ("dtype", "shape", "stride", "storage_offset_decimal",
                 "version_decimal", "numel", "element_size", "storage_numel",
                 "requires_grad", "is_leaf", "logical_contiguous_raw_hex", "words")


def need(value, message):
    if not value:
        raise ValueError(message)


def check_population(value):
    need(value == POPULATION and len(value["cases"]) == 27
         and [c["ordinal"] for c in value["cases"]] == list(range(27))
         and all(c["expected_numerical_values"] is None for c in value["cases"]),
         "the complete unchanged fixed27 plan contains no numerical result oracle")
    need(value["population"] == dict(cases=27, successful_cases=22,
         expected_local_refusals=5, reference_collectors=1,
         native_cold_collectors=2, planned_cross_execution_case_comparisons=54),
         "one fixed Torch collector, two independent native collectors")


def input_bytes(dtype, specification):
    need(dtype in ("float32", "float64"), "explicit supported dtype")
    shape = specification["shape"]
    words = specification["words"]
    width = 4 if dtype == "float32" else 8
    need(type(shape) is list and len(shape) <= 4
         and all(type(n) is int and n >= 0 for n in shape)
         and math.prod(shape) == len(words)
         and type(specification["requires_grad"]) is bool,
         "complete shape, word population and explicit requires_grad")
    need(all(type(w) is str and len(w) == 2 * width
             and all(c in "0123456789abcdef" for c in w) for w in words),
         "exact little-endian element-byte lexemes")
    return b"".join(bytes.fromhex(w) for w in words)


def public_snapshot(value):
    if value is None:
        return None
    return {key: value[key] for key in SNAPSHOT_KEYS if key in value}


def unchanged(before, after):
    return public_snapshot(before) == public_snapshot(after)


def snapshots(backend, values):
    return {name: backend.observe(value) for name, value in values.items()}


def gradients(backend, values):
    return {name: backend.observe(backend.grad(value)) for name, value in values.items()}


def operation(backend, backend_name, row, call):
    if backend_name != "native":
        return call()
    runtime = backend.runtime
    first = runtime._session.frames + 1
    try:
        return call()
    finally:
        row["complete_native_operation_window"] = dict(
            owner_root=str(runtime._journal), first_frame=first,
            last_frame=runtime._session.frames)


def stage_call(backend, value, declaration):
    kind = declaration["kind"]
    if kind == "permute":
        dims = declaration["dims"]
        form = declaration["call_form"]
        if form == "variadic":
            return backend.keep(value.permute(*dims))
        need(form in ("tuple", "list"), "one explicit original public call form")
        return backend.keep(value.permute(tuple(dims) if form == "tuple" else list(dims)))
    if kind == "as_strided":
        return backend.keep(value.as_strided(tuple(declaration["shape"]),
            tuple(declaration["strides"]), storage_offset=declaration["storage_offset"]))
    need(kind == "clone", "known fixed precursor")
    return backend.keep(value.clone())


def native_factory(api, runtime, helper, scenario):
    class Native:
        def __init__(self):
            self.runtime = runtime
            self.owned = helper.Owned()
            self.cleanup_errors = []
            self.closed = False

        def keep(self, value):
            return self.owned.keep(value)

        def tensor(self, dtype, specification):
            raw = input_bytes(dtype, specification)
            return self.keep(runtime.from_bytes(raw, tuple(specification["shape"]),
                dtype=getattr(runtime._dtypes, dtype),
                requires_grad=specification["requires_grad"]))

        def observe(self, value):
            result = helper._observe(runtime, value)
            if result is None:
                return None
            result["storage_numel"] = result["complete_native_metadata"]["storage_numel"]
            return result

        def grad(self, value):
            return self.keep(value.grad)

        def default(self):
            helper._default_f32(runtime)
            return "torch.float32"

        def same_storage(self, left, right):
            return runtime._metadata(left)["storage"] == runtime._metadata(right)["storage"]

        def copy(self, destination, replacement):
            return destination.copy_(replacement, no_grad=True)

        def expected_refusal(self, error, case):
            return (isinstance(error, api.NativeError)
                and error.status == case["native_refusal"]["status"]
                and tuple(error.opcodes) == (116,))

        def local_error(self, error, row):
            result = helper._error(error)
            result["complete_native_failure_window"] = row["complete_native_operation_window"]
            return result

        def close(self, primary):
            need(not self.closed, "each native case cleanup is attempted exactly once")
            self.closed = True
            first = None
            values = list(reversed(self.owned.optimizers)) + list(
                reversed(list(self.owned.values.values())))
            for value in values:
                try:
                    value.close()
                except BaseException as error:
                    self.cleanup_errors.append(scenario.error_record(error))
                    if primary is not None:
                        try:
                            primary.add_note("permute case cleanup also failed: " + repr(error))
                        except BaseException as note_error:
                            self.cleanup_errors.append(scenario.error_record(note_error))
                    elif first is None:
                        first = error
            if first is not None:
                raise first.with_traceback(first.__traceback__)
            return self.cleanup_errors
    return Native


def reference_factory(torch, helper, scenario):
    class Reference:
        def __init__(self):
            self.values = {}
            self.closed = False
            self.cleanup_errors = []

        def keep(self, value):
            if value is not None:
                self.values.setdefault(id(value), value)
            return value

        def tensor(self, dtype, specification):
            raw = input_bytes(dtype, specification)
            kind = getattr(torch, dtype)
            if raw:
                value = torch.frombuffer(bytearray(raw), dtype=kind).clone().reshape(
                    specification["shape"]).detach()
            else:
                value = torch.empty(tuple(specification["shape"]), dtype=kind,
                                    device="cpu").detach()
            value.requires_grad_(specification["requires_grad"])
            need(value.device.type == "cpu" and value.dtype is kind and value.is_leaf,
                 "actual fresh fixed-wheel CPU leaf of the exact dtype")
            return self.keep(value)

        def observe(self, value):
            result = helper._observe(torch, value)
            if result is not None:
                size = value.untyped_storage().nbytes()
                need(size % value.element_size() == 0, "complete actual Torch storage extent")
                result["storage_numel"] = size // value.element_size()
            return result

        def grad(self, value):
            return self.keep(value.grad)

        def default(self):
            need(torch.get_default_dtype() is torch.float32, "unchanged fixed F32 default")
            return "torch.float32"

        def same_storage(self, left, right):
            # Empty allocations have equal data_ptr==0 without sharing Storage.
            return left.untyped_storage()._cdata == right.untyped_storage()._cdata

        def copy(self, destination, replacement):
            with torch.no_grad():
                return destination.copy_(replacement)

        def expected_refusal(self, error, case):
            return type(error) in (RuntimeError, IndexError)

        def local_error(self, error, row):
            return helper._error(error)

        def close(self, primary):
            need(not self.closed, "each reference case cleanup is attempted exactly once")
            self.closed = True
            self.values.clear()
            return []
    return Reference

def stable_snapshot(value):
    if value is None:
        return None
    return {key: item for key, item in value.items() if key != "complete_native_wire"}


def validate_stage(backend_name, declaration, row):
    before = row["complete_before"][declaration["from"]]
    after = row["complete_after"]
    need(row["returned"] is True and after is not None,
         "the requested operation returned one actual Tensor")
    for name, old in row["complete_before"].items():
        need(stable_snapshot(old) == stable_snapshot(row["complete_existing_after"][name]),
             "all original live values, layouts and Versions survive view creation")
    need(after["dtype"] == before["dtype"]
         and after["element_size"] == before["element_size"]
         and after["requires_grad"] == before["requires_grad"]
         and after["is_leaf"] is (not before["requires_grad"]),
         "actual returned dtype and public autograd flags")
    kind = declaration["kind"]
    if kind == "permute":
        rank = len(before["shape"])
        axes = [d + rank if d < 0 else d for d in declaration["dims"]]
        need(len(axes) == rank and sorted(axes) == list(range(rank)),
             "successful declared axis permutation")
        need(after["shape"] == [before["shape"][d] for d in axes]
             and after["stride"] == [before["stride"][d] for d in axes]
             and all(after[key] == before[key] for key in
                 ("storage_offset_decimal", "storage_numel", "version_decimal", "numel")),
             "the actual permutation publishes complete source-derived layout")
    elif kind == "as_strided":
        need(after["shape"] == declaration["shape"]
             and after["stride"] == declaration["strides"]
             and after["storage_offset_decimal"] == str(declaration["storage_offset"])
             and after["storage_numel"] == before["storage_numel"]
             and after["version_decimal"] == before["version_decimal"],
             "the exact original offset/stride precursor")
    else:
        need(kind == "clone" and after["shape"] == before["shape"]
             and after["logical_contiguous_raw_hex"] == before["logical_contiguous_raw_hex"],
             "independent actual clone preserves every original element byte")
    for name, alias in row["aliases"].items():
        expected_storage = False if kind == "clone" else row["source_aliases_before"][name]
        need(alias == dict(same_python_object=False, same_storage=expected_storage),
             "exact complete observed alias topology")
    if backend_name == "native":
        fact = after["complete_native_metadata"]
        pair = (after["complete_native_wire"]["tensor_identity"], fact["incarnation"])
        need(all(pair != (old["complete_native_wire"]["tensor_identity"],
                          old["complete_native_metadata"]["incarnation"])
                 for old in row["complete_before"].values()),
             "a fresh returned capability/incarnation pair against every live predecessor")
        if kind != "clone":
            old = before["complete_native_metadata"]
            need(all(fact[key] == old[key] for key in
                     ("storage", "version_handle", "storage_numel", "version",
                      "dtype_code", "dtype_width", "requires_grad")),
                 "complete native view Storage and Version object identity")


def retain_value(backend, backend_name, row, name, value):
    retained = dict(name=name, returned=False, complete_before=backend.observe(value))
    row["complete_retain_operations"].append(retained)
    result = operation(backend, backend_name, retained, lambda: value.retain_grad())
    retained["returned"] = True
    retained["result_is_none"] = result is None
    retained["complete_after"] = backend.observe(value)
    need(result is None and stable_snapshot(retained["complete_before"]) ==
         stable_snapshot(retained["complete_after"]),
         "actual retain_grad returns None and preserves the Tensor's public state")


def collect(factory, population, provenance, retained, backend_name, scenario):
    need(type(retained) is dict and not retained, "fresh complete caller-owned retention")
    retained.update(status="ENTERED", primary_present=False, secondary=[],
                    complete_observations=[], cleanup=[], progress=None)
    check_population(population)
    backend = None
    primary = None
    try:
        for case in population["cases"]:
            progress = dict(ordinal=case["ordinal"], name=case["name"], phase="BEFORE_CASE")
            retained["progress"] = progress
            backend = factory()
            row = dict(ordinal=case["ordinal"], name=case["name"], dtype=case["dtype"],
                       status="ENTERED", complete_stages=[], complete_retain_operations=[],
                       complete_backward_operations=[], complete_mutation=None)
            retained["complete_observations"].append(row)
            row["default_before"] = backend.default()
            progress["phase"] = "BEFORE_ROOT"
            root = backend.tensor(case["dtype"], case["root"])
            values = dict(root=root)
            row["complete_root_before"] = backend.observe(root)
            need(row["complete_root_before"]["logical_contiguous_raw_hex"] ==
                 input_bytes(case["dtype"], case["root"]).hex(),
                 "the original little-endian input bytes survive construction")
            expected_refusal = case["expected"] == "COMPLETE_LOCAL_PERMUTE_REFUSAL"
            for index, declaration in enumerate(case["stages"]):
                progress.update(phase="BEFORE_STAGE", stage=index)
                source = values[declaration["from"]]
                stage = dict(declaration=declaration, returned=False,
                             complete_before=snapshots(backend, values),
                             source_aliases_before={name: backend.same_storage(source, value)
                                                    for name, value in values.items()},
                             complete_after=None, complete_error=None)
                row["complete_stages"].append(stage)
                try:
                    value = operation(backend, backend_name, stage,
                                      lambda: stage_call(backend, source, declaration))
                except BaseException as error:
                    stage["complete_error"] = backend.local_error(error, stage)
                    if not (expected_refusal and index == len(case["stages"]) - 1
                            and declaration["kind"] == "permute"
                            and backend.expected_refusal(error, case)):
                        # Preserve the actual exception and traceback; the complete
                        # failed public-operation window has already been retained.
                        raise
                    stage["expected_local_refusal"] = True
                    stage["complete_existing_after"] = snapshots(backend, values)
                    for name, old in stage["complete_before"].items():
                        need(stable_snapshot(old) == stable_snapshot(
                            stage["complete_existing_after"][name]),
                            "expected local refusal preserves every original value and Version")
                    row["root_gradient_after_refusal"] = backend.observe(backend.grad(root))
                    need(row["root_gradient_after_refusal"] is None,
                         "a refused permutation attaches no root gradient")
                else:
                    need(not expected_refusal, "the declared invalid permute must not succeed")
                    stage["returned"] = True
                    stage["expected_local_refusal"] = False
                    stage["complete_after"] = backend.observe(value)
                    stage["complete_existing_after"] = snapshots(backend, values)
                    stage["aliases"] = {name: dict(same_python_object=value is old,
                        same_storage=backend.same_storage(value, old)) for name, old in values.items()}
                    validate_stage(backend_name, declaration, stage)
                    values[declaration["name"]] = value
                    if case["retain_all_successful_intermediate_gradients"]:
                        retain_value(backend, backend_name, row, declaration["name"], value)
            row["complete_constructed"] = snapshots(backend, values)
            if expected_refusal:
                row["status"] = "OBSERVED_COMPLETE_LOCAL_REFUSAL"
            else:
                output = values[case["output"]]
                row["initial_gradients"] = gradients(backend, values)
                need(all(g is None for g in row["initial_gradients"].values()),
                     "all actual graph gradient bindings start empty")
                mutation = case["mutation_before_backward"]
                if mutation is not None:
                    progress["phase"] = "BEFORE_MUTATION"
                    need(mutation["target"] == "root" and mutation["via"] == "detach().copy_",
                         "the one original public mutation scenario")
                    changed = dict(declaration=mutation, complete_before=snapshots(backend, values),
                                   returned=False)
                    row["complete_mutation"] = changed
                    detached_row = dict(complete_before=backend.observe(root), returned=False)
                    changed["complete_detach"] = detached_row
                    detached = operation(backend, backend_name, detached_row,
                                         lambda: backend.keep(root.detach()))
                    detached_row["returned"] = True
                    detached_row["complete_after"] = backend.observe(detached)
                    replacement_spec = dict(mutation["replacement"], requires_grad=False)
                    replacement = backend.tensor(case["dtype"], replacement_spec)
                    changed["complete_replacement"] = backend.observe(replacement)
                    changed["complete_destination_before"] = backend.observe(detached)
                    need(detached is not root and backend.same_storage(root, detached)
                         and all(backend.same_storage(root, v) for v in values.values()),
                         "the detached mutation aliases the root and every permuted view")
                    result = operation(backend, backend_name, changed,
                                       lambda: backend.copy(detached, replacement))
                    changed["returned"] = True
                    changed["returned_existing_destination"] = result is detached
                    changed["complete_destination_after"] = backend.observe(detached)
                    changed["complete_replacement_after"] = backend.observe(replacement)
                    changed["complete_after"] = snapshots(backend, values)
                    need(result is detached
                         and stable_snapshot(changed["complete_replacement"]) ==
                             stable_snapshot(changed["complete_replacement_after"]),
                         "copy preserves source and returns the original destination")
                    for name, before in changed["complete_before"].items():
                        after = changed["complete_after"][name]
                        need(int(after["version_decimal"]) == int(before["version_decimal"]) + 1,
                             "the actual shared Version increments exactly once")
                        need(all(after[key] == before[key] for key in
                             ("dtype", "element_size", "shape", "stride", "storage_numel",
                              "storage_offset_decimal", "numel", "requires_grad", "is_leaf")),
                             "in-place byte replacement preserves every original layout")
                        if backend_name == "native":
                            need(all(after["complete_native_metadata"][key] ==
                                     before["complete_native_metadata"][key] for key in
                                     ("storage", "version_handle", "incarnation")),
                                 "the mutation keeps each exact Storage, Version handle and incarnation")
                for index, declaration in enumerate(case["backward"]):
                    progress.update(phase="BEFORE_BACKWARD", backward=index)
                    seed_spec = dict(shape=case["declared_seed_shape"], requires_grad=False,
                                     words=declaration["gradient_words"])
                    seed = backend.tensor(case["dtype"], seed_spec)
                    backward = dict(ordinal=index, declaration=declaration, returned=False,
                        complete_before=snapshots(backend, values),
                        complete_seed_before=backend.observe(seed), complete_error=None)
                    row["complete_backward_operations"].append(backward)
                    try:
                        result = operation(backend, backend_name, backward, lambda: output.backward(
                            seed, retain_graph=declaration["retain_graph"]))
                    except BaseException as error:
                        backward["complete_error"] = backend.local_error(error, backward)
                        raise
                    backward["returned"] = True
                    backward["result_is_none"] = result is None
                    backward["complete_seed_after"] = backend.observe(seed)
                    backward["complete_after"] = snapshots(backend, values)
                    backward["complete_gradients"] = gradients(backend, values)
                    need(result is None and stable_snapshot(backward["complete_seed_before"]) ==
                         stable_snapshot(backward["complete_seed_after"]),
                         "actual explicit-seed backward returns None without mutating its seed")
                    for name, before in backward["complete_before"].items():
                        need(stable_snapshot(before) == stable_snapshot(backward["complete_after"][name]),
                             "actual backward preserves every original Tensor value and Version")
                        gradient = backward["complete_gradients"][name]
                        need(type(gradient) is dict and gradient["dtype"] == before["dtype"]
                             and gradient["shape"] == before["shape"]
                             and gradient["element_size"] == before["element_size"],
                             "every retained node and original leaf has its exact actual gradient shape")
                row["complete_final"] = snapshots(backend, values)
                row["final_gradients"] = gradients(backend, values)
                if not case["backward"]:
                    need(all(g is None for g in row["final_gradients"].values()),
                         "forward-only calls leave every gradient empty")
                row["status"] = "OBSERVED_COMPLETE_FORWARD_BACKWARD"
            row["default_after"] = backend.default()
            need(row["default_before"] == row["default_after"] == "torch.float32",
                 "each complete case preserves the original scalar dtype default")
            closing, backend = backend, None
            cleanup = dict(ordinal=case["ordinal"], secondary=[])
            retained["cleanup"].append(cleanup)
            try:
                cleanup["secondary"] = closing.close(None)
            except BaseException as error:
                cleanup["secondary"] = list(closing.cleanup_errors)
                cleanup["complete_cleanup_failure"] = scenario.error_record(error)
                raise
            need(cleanup["secondary"] == [], "complete once-only case cleanup")
            progress["phase"] = "COMPLETE_CASE"
        result = dict(schema=SCHEMA + backend_name + "-observations.v1",
            status="COMPLETE_FINITE_PERMUTE_OBSERVATIONS_ONLY", complete=True, backend=backend_name,
            complete_population=population, complete_observations=retained["complete_observations"],
            cleanup=retained["cleanup"], fatal_error=None,
            complete_parent_environment_provenance=provenance, numeric_qualified=False,
            full_PyTorch_qualified=False, included_in_core61=False, old_populations_replaced=False)
        retained.update(status="COMPLETE", complete_result=result)
        return result
    except BaseException as error:
        primary = error
        retained.update(status="FAILED", primary_present=True,
                        complete_primary=scenario.error_record(error))
        raise
    finally:
        if backend is not None:
            closing, backend = backend, None
            try:
                retained["secondary"].extend(closing.close(primary))
            except BaseException as error:
                retained["secondary"].extend(list(closing.cleanup_errors))
                retained["secondary"].append(scenario.error_record(error))
                if primary is not None:
                    try:
                        primary.add_note("permute cleanup also failed: " + repr(error))
                    except BaseException as note_error:
                        retained["secondary"].append(scenario.error_record(note_error))
                else:
                    retained.update(status="FAILED_CLEANUP", primary_present=True,
                                    complete_primary=scenario.error_record(error))
                    raise
        if primary is not None:
            retained["complete_primary"] = scenario.error_record(primary)


def collect_native(prepared, api, runtime, provenance, binding, retained):
    bound = prepared._binding(binding)
    M = prepared.modules
    S = M["scenario"]
    need(isinstance(runtime, api.Runtime) and runtime._proof["source"] == bound["source"]
         and runtime._proof["native"] == bound["native"]
         and runtime._spec["f64_mse_scalar_broadcast"] == bound["runtime_profile"]
         and prepared.profile_template["source"] is None
         and prepared.profile_template["function_component"] == COMPONENT
         and bound["runtime_profile"] == dict(prepared.profile_template, source=bound["source"]),
         "the actual separately admitted same-Owner image and complete runtime profile")
    def callback(keep):
        runtime._recheck()
        result = collect(native_factory(api, runtime, M["base_native"], S),
                         POPULATION, provenance, keep, "native", S)
        result.update(native_source=runtime._proof["source"], native_image=runtime._proof["native"],
                      complete_scalar_broadcast_profile=bound["runtime_profile"])
        keep["complete_result"] = result
        try:
            runtime._recheck()
        except BaseException as error:
            keep.update(status="FAILED_POST_OBSERVATION_RECHECK", primary_present=True,
                        complete_primary=S.error_record(error))
            raise
        return result
    return prepared._call(callback, retained)


def collect_reference(prepared, torch, provenance, retained, profile):
    M = prepared.modules
    S = M["scenario"]
    def callback(keep):
        keep.update(observer={}, profile={})
        def observe(t, population, parent):
            need(__import__("sys").byteorder == "little" and t.version.git_version == FIXED_GIT
                 and t.get_num_threads() == 1 and t.get_default_dtype() is t.float32,
                 "the complete fixed little-endian serial CPU reference")
            result = collect(reference_factory(t, M["base_reference"], S),
                             population, parent, keep["observer"], "reference", S)
            result.update(torch_git_version=t.version.git_version, torch_version=str(t.__version__),
                          CPU_capability=t.backends.cpu.get_cpu_capability(),
                          num_threads=t.get_num_threads(),
                          complete_Torch_configuration=t.__config__.show())
            keep["observer"]["complete_result"] = result
            return result
        return profile.collect_profiled_permute(torch, POPULATION, provenance, observe, keep["profile"])
    return prepared._call(callback, retained)

def _snapshot(value, dtype):
    need(type(value) is dict and value["dtype"] == "torch." + dtype,
         "one whole actual snapshot of the declared dtype")
    width = 4 if dtype == "float32" else 8
    raw = bytes.fromhex(value["logical_contiguous_raw_hex"])
    shape, stride = value["shape"], value["stride"]
    need(type(shape) is list and type(stride) is list and len(shape) == len(stride) <= 4
         and all(type(n) is int and n >= 0 for n in shape + stride)
         and value["element_size"] == width and value["numel"] == math.prod(shape)
         and len(raw) == value["numel"] * width
         and raw.hex() == value["logical_contiguous_raw_hex"]
         and type(value["storage_numel"]) is int and value["storage_numel"] >= 0
         and type(value["requires_grad"]) is bool and type(value["is_leaf"]) is bool,
         "complete logical bytes and typed shape/stride/storage extent")
    for key in ("storage_offset_decimal", "version_decimal"):
        text = value[key]
        need(type(text) is str and str(int(text)) == text and int(text) >= 0,
             "exact nonnegative decimal offset and Version")
    if dtype == "float64":
        need(value["words"] == [format(int.from_bytes(raw[i:i+8], "little"), "016x")
                               for i in range(0, len(raw), 8)],
             "every binary64 bit pattern is the actual little-endian byte sequence")
    else:
        need("words" not in value, "F32 observation retains its original full raw bytes")
    return value


def _terminal(prepared, value, backend):
    check_population(value["complete_population"])
    need(backend in ("native", "reference") and value["schema"] ==
         SCHEMA + backend + "-observations.v1"
         and value["status"] == "COMPLETE_FINITE_PERMUTE_OBSERVATIONS_ONLY"
         and value["complete"] is True and value["backend"] == backend
         and value["fatal_error"] is None and value["numeric_qualified"] is False
         and value["full_PyTorch_qualified"] is False
         and value["included_in_core61"] is False
         and value["old_populations_replaced"] is False,
         "complete finite actual permute observation with unchanged qualification")
    rows = value["complete_observations"]
    need(type(rows) is list and len(rows) == 27
         and [r["ordinal"] for r in rows] == list(range(27))
         and [r["name"] for r in rows] == [c["name"] for c in POPULATION["cases"]]
         and value["cleanup"] == [dict(ordinal=i, secondary=[]) for i in range(27)],
         "every complete original case and its once-only successful cleanup")
    totals = dict(permute=0, as_strided=0, clone=0, retain=0, backward=0, mutation=0, refusal=0)
    for case, row in zip(POPULATION["cases"], rows):
        dtype = case["dtype"]
        need(row["dtype"] == dtype and
             row["default_before"] == row["default_after"] == "torch.float32",
             "original declared dtype and complete before/after scalar default")
        root = _snapshot(row["complete_root_before"], dtype)
        need(root["shape"] == case["root"]["shape"]
             and root["logical_contiguous_raw_hex"] == input_bytes(dtype, case["root"]).hex()
             and root["requires_grad"] is case["root"]["requires_grad"]
             and root["is_leaf"] is True and root["version_decimal"] == "0",
             "actual fresh original root bytes, shape and flags")
        refusal = case["expected"] == "COMPLETE_LOCAL_PERMUTE_REFUSAL"
        need(len(row["complete_stages"]) == len(case["stages"]),
             "no omitted or additional public layout stages")
        values = dict(root=root)
        retained_names = []
        for declaration, stage in zip(case["stages"], row["complete_stages"]):
            kind, name = declaration["kind"], declaration["name"]
            totals[kind] += 1
            need(stage["declaration"] == declaration
                 and set(stage["complete_before"]) == set(values)
                 and set(stage["complete_existing_after"]) == set(values)
                 and set(stage["source_aliases_before"]) == set(values)
                 and all(type(x) is bool for x in stage["source_aliases_before"].values()),
                 "whole exact stage declaration and every live predecessor")
            for old_name, old in values.items():
                observed = _snapshot(stage["complete_before"][old_name], dtype)
                after_existing = _snapshot(stage["complete_existing_after"][old_name], dtype)
                need(stable_snapshot(old) == stable_snapshot(observed)
                     and stable_snapshot(observed) == stable_snapshot(after_existing),
                     "stage custody keeps the complete original predecessor state")
            if refusal:
                error = stage["complete_error"]
                need(stage["returned"] is False and stage["complete_after"] is None
                     and stage["expected_local_refusal"] is True
                     and type(error) is dict and error["complete_traceback"]
                     and type(error["message"]) is str and type(error["repr"]) is str,
                     "complete locally observed original refusal and traceback")
                if backend == "native":
                    need(error["type_name"] == "NativeError"
                         and error["native_status"] == case["native_refusal"]["status"]
                         and error["native_opcodes"] == [116]
                         and error["complete_native_failure_window"] ==
                             stage["complete_native_operation_window"],
                         "exact original NativeError, opcode, status and complete frame window")
                else:
                    need(error["type_name"] in ("RuntimeError", "IndexError")
                         and error["type_module"] == "builtins",
                         "the actual fixed Torch public call supplies its original local exception")
                totals["refusal"] += 1
            else:
                need(stage["complete_error"] is None
                     and stage["expected_local_refusal"] is False
                     and set(stage["aliases"]) == set(values),
                     "whole successful original stage and alias observations")
                _snapshot(stage["complete_after"], dtype)
                validate_stage(backend, declaration, stage)
                values[name] = stage["complete_after"]
                if case["retain_all_successful_intermediate_gradients"]:
                    retained_names.append(name)
        need(set(row["complete_constructed"]) == set(values)
             and all(stable_snapshot(row["complete_constructed"][name]) == stable_snapshot(old)
                     for name, old in values.items()),
             "complete constructed graph state matches every observed stage")
        need([r["name"] for r in row["complete_retain_operations"]] == retained_names,
             "every requested intermediate retain_grad was actually performed once")
        for item in row["complete_retain_operations"]:
            totals["retain"] += 1
            before = _snapshot(item["complete_before"], dtype)
            after = _snapshot(item["complete_after"], dtype)
            need(item["returned"] is True and item["result_is_none"] is True
                 and stable_snapshot(before) == stable_snapshot(after)
                 and stable_snapshot(before) == stable_snapshot(values[item["name"]]),
                 "whole successful retain result and preserved intermediate state")
        if refusal:
            need(row["status"] == "OBSERVED_COMPLETE_LOCAL_REFUSAL"
                 and row["root_gradient_after_refusal"] is None
                 and row["complete_backward_operations"] == []
                 and row["complete_mutation"] is None
                 and row["complete_retain_operations"] == [],
                 "a local refused stage performs no backward or gradient retention")
            continue
        need(row["status"] == "OBSERVED_COMPLETE_FORWARD_BACKWARD"
             and set(row["initial_gradients"]) == set(values)
             and all(v is None for v in row["initial_gradients"].values()),
             "successful finite graph starts with every gradient absent")
        change = row["complete_mutation"]
        mutation = case["mutation_before_backward"]
        if mutation is None:
            need(change is None, "no undeclared in-place mutation")
        else:
            totals["mutation"] += 1
            need(case["ordinal"] == 21 and change["declaration"] == mutation
                 and change["returned"] is True and change["returned_existing_destination"] is True
                 and set(change["complete_before"]) == set(values)
                 and set(change["complete_after"]) == set(values),
                 "the exact one successful public detach/copy mutation")
            detach = change["complete_detach"]
            db = _snapshot(detach["complete_before"], dtype)
            da = _snapshot(detach["complete_after"], dtype)
            need(detach["returned"] is True
                 and stable_snapshot(db) == stable_snapshot(values["root"])
                 and da["requires_grad"] is False and da["is_leaf"] is True
                 and all(da[key] == db[key] for key in
                         ("dtype", "shape", "stride", "storage_offset_decimal", "version_decimal",
                          "numel", "element_size", "storage_numel", "logical_contiguous_raw_hex")),
                 "actual detached leaf preserves all shared-storage geometry and bytes")
            replacement = _snapshot(change["complete_replacement"], dtype)
            replacement_spec = dict(mutation["replacement"], requires_grad=False)
            need(replacement["shape"] == replacement_spec["shape"]
                 and replacement["logical_contiguous_raw_hex"] ==
                     input_bytes(dtype, replacement_spec).hex()
                 and stable_snapshot(replacement) == stable_snapshot(
                     change["complete_replacement_after"]),
                 "every actual replacement source byte is retained and unchanged")
            for name, before in values.items():
                need(stable_snapshot(change["complete_before"][name]) == stable_snapshot(before),
                     "whole graph before public copy")
                after = _snapshot(change["complete_after"][name], dtype)
                need(int(after["version_decimal"]) == int(before["version_decimal"]) + 1
                     and all(after[key] == before[key] for key in
                             ("dtype", "shape", "stride", "storage_offset_decimal", "numel",
                              "element_size", "storage_numel", "requires_grad", "is_leaf")),
                     "exactly one shared Version increment with all layouts preserved")
            need(change["complete_after"]["root"]["logical_contiguous_raw_hex"] ==
                 replacement["logical_contiguous_raw_hex"],
                 "the actual root contains the complete replacement bytes")
            values = change["complete_after"]
        need(len(row["complete_backward_operations"]) == len(case["backward"]),
             "all and only declared backward invocations")
        last_gradients = None
        for index, (declaration, item) in enumerate(zip(case["backward"],
                                                       row["complete_backward_operations"])):
            totals["backward"] += 1
            seed = _snapshot(item["complete_seed_before"], dtype)
            seed_spec = dict(shape=case["declared_seed_shape"], requires_grad=False,
                             words=declaration["gradient_words"])
            need(item["ordinal"] == index and item["declaration"] == declaration
                 and item["returned"] is True and item["result_is_none"] is True
                 and item["complete_error"] is None
                 and seed["shape"] == seed_spec["shape"]
                 and seed["logical_contiguous_raw_hex"] == input_bytes(dtype, seed_spec).hex()
                 and seed["requires_grad"] is False
                 and stable_snapshot(seed) == stable_snapshot(item["complete_seed_after"])
                 and set(item["complete_before"]) == set(item["complete_after"]) ==
                     set(item["complete_gradients"]) == set(values),
                 "whole actual explicit-seed backward, result and complete gradient population")
            for name, before in values.items():
                need(stable_snapshot(item["complete_before"][name]) == stable_snapshot(before)
                     and stable_snapshot(item["complete_after"][name]) == stable_snapshot(before),
                     "backward retains every original layout, value and Version")
                gradient = _snapshot(item["complete_gradients"][name], dtype)
                need(gradient["shape"] == before["shape"]
                     and gradient["element_size"] == before["element_size"],
                     "every original leaf and retained intermediate has its actual full gradient")
            last_gradients = item["complete_gradients"]
        need(set(row["complete_final"]) == set(row["final_gradients"]) == set(values)
             and all(stable_snapshot(row["complete_final"][name]) == stable_snapshot(before)
                     for name, before in values.items()),
             "the final public graph is completely retained")
        if last_gradients is None:
            need(all(v is None for v in row["final_gradients"].values()),
                 "forward-only actual calls create no gradients")
        else:
            need(all(stable_snapshot(row["final_gradients"][name]) == stable_snapshot(g)
                     for name, g in last_gradients.items()),
                 "final gradient values equal the last actual backward observation")
    need(totals == dict(permute=30, as_strided=4, clone=1, retain=24,
                        backward=19, mutation=1, refusal=5),
         "the complete unchanged finite invocation population")
    return rows


def _layout_wire(snapshot):
    # A local argument for the payload binder. The saved original four-field wire
    # locator and the complete original snapshot are never changed.
    return dict(snapshot["complete_native_wire"], shape=snapshot["shape"],
                complete_native_metadata=snapshot["complete_native_metadata"])


def _walk_snapshots(C, wire, original, value, owners, path, bindings):
    if type(value) is dict:
        if "complete_native_metadata" in value:
            C.need(value["storage_numel"] == value["complete_native_metadata"]["storage_numel"],
                   "extra public storage extent is the complete original native metadata")
            legacy = {key: item for key, item in value.items() if key != "storage_numel"}
            result = wire._bind_observation(C, original, legacy, owners)
            bindings.append(dict(path=list(path), complete_observation=value,
                                 complete_original_binding=result))
            return
        C.need("complete_native_wire" not in value, "no unbound native wire locator")
        for key, child in value.items():
            _walk_snapshots(C, wire, original, child, owners, (*path, key), bindings)
    elif type(value) is list:
        for index, child in enumerate(value):
            _walk_snapshots(C, wire, original, child, owners, (*path, index), bindings)


def _bind_plain(C, interval, owners, row, reader, command, expected_value, *,
                inputs, after=None, metadata_before=(), metadata_after=()):
    window = row["complete_native_operation_window"]
    frames = interval(C, owners, window)
    wanted = tuple(command) + (0,) * (8 - len(command))
    C.need(len(wanted) == 8 and all(type(w) is int and 0 <= w < 1 << 64 for w in wanted)
           and all(f["status"] == 0 for f in frames),
           "complete successful scalar-argument operation window")
    C.need(inputs and all(x["complete_native_wire"]["owner_root"] == window["owner_root"]
           and x["complete_native_wire"]["query_last_frame"] < window["first_frame"] for x in inputs),
           "every exact native argument was fully observed before this window")
    if after is not None:
        C.need(after["complete_native_wire"]["owner_root"] == window["owner_root"]
               and after["complete_native_wire"]["query_first_frame"] > window["last_frame"],
               "the complete returned Tensor was observed after the entire window")
    positions = [i for i, frame in enumerate(frames)
                 if any(words[0] == wanted[0] for words in frame["commands"])]
    C.need(len(positions) == 1, "one exact operation frame in the entire local window")
    position = positions[0]
    target = frames[position]
    request = reader._request([wanted])
    response = reader._response([(wanted[0], expected_value, b"")])
    C.need(target["commands"] == [wanted]
           and target["records"] == [dict(opcode=wanted[0], value=expected_value, payload=b"")]
           and target["complete_request_body"] == request
           and target["request"] == C.identity(request)
           and target["response"] == C.identity(response),
           "all eight operation words and the entire original request/response")
    protected = {int(x["complete_native_wire"]["tensor_identity"]) for x in inputs}
    if after is not None:
        protected.add(int(after["complete_native_wire"]["tensor_identity"]))

    def metadata(frame, snapshot):
        wire = snapshot["complete_native_wire"]
        fact = snapshot["complete_native_metadata"]
        handle = int(wire["tensor_identity"])
        q, d = bytes.fromhex(fact["native_query"]), bytes.fromhex(fact["native_dtype_query"])
        commands = [(13, handle, 0, 0, 0, 0, 0, 0), (96, handle, 0, 0, 0, 0, 0, 0)]
        req = reader._request(commands)
        resp = reader._response([(13, handle, q), (96, fact["dtype_code"], d)])
        C.need(len(q) == 128 and len(d) == 32
               and frame["commands"] == commands
               and frame["records"] == [
                   dict(opcode=13, value=handle, payload=q),
                   dict(opcode=96, value=fact["dtype_code"], payload=d)]
               and frame["complete_request_body"] == req
               and frame["request"] == C.identity(req)
               and frame["response"] == C.identity(resp),
               "the complete exact wrapper metadata request and response")

    seen = 0
    for frame in frames[:position]:
        if [words[0] for words in frame["commands"]] == [13, 96]:
            C.need(seen < len(metadata_before), "no extra pre-operation metadata query")
            metadata(frame, metadata_before[seen])
            seen += 1
        else:
            C.need(seen == 0 and frame["commands"]
                   and len(frame["commands"]) == len(frame["records"]),
                   "only original deferred releases may precede wrapper metadata")
            releases = []
            for words, record in zip(frame["commands"], frame["records"]):
                op, handle = words[:2]
                C.need(op in (41, 66) and handle not in protected and 0 < handle < 1 << 64
                       and handle >> 32 and handle & 0xffffff
                       and (handle >> 24) & 255 == (1 if op == 41 else 7)
                       and words[2:] == (0, 0, 0, 0, 0, 0)
                       and record == dict(opcode=op, value=1, payload=b""),
                       "complete original deferred-release words and acknowledgement")
                releases.append((op, 1, b""))
            req, resp = reader._request(frame["commands"]), reader._response(releases)
            C.need(frame["complete_request_body"] == req
                   and frame["request"] == C.identity(req)
                   and frame["response"] == C.identity(resp), "whole original release frame bytes")
    C.need(seen == len(metadata_before)
           and len(frames) - position - 1 == len(metadata_after),
           "every wrapper metadata query is bound in its exact original order")
    for frame, snapshot in zip(frames[position+1:], metadata_after):
        metadata(frame, snapshot)
    return dict(window=window, complete_command=list(wanted), request=target["request"],
                response=target["response"], complete_frame_identities=[
                    dict(request=f["request"], response=f["response"], status=f["status"])
                    for f in frames])


def read_native(prepared, C, inputs, J, W, owner_root, complete, binding, *, layout_reader=None):
    need(layout_reader is not None, "the exact whole-file layout payload reader is required")
    bound = prepared._binding(binding)
    M = prepared.modules
    rows = _terminal(prepared, complete, "native")
    C.need(complete["native_source"] == bound["source"]
           and complete["native_image"] == bound["native"]
           and complete["complete_scalar_broadcast_profile"] == bound["runtime_profile"],
           "the exact same newly admitted source, native image and complete runtime profile")
    original, wire = M["base_original_reader"], M["base_wire"]
    owner = original.read_owner(C, inputs, J, W, owner_root, bound["native"], bound["source"])
    owners = {owner["root"]: owner}
    snapshot_bindings = []
    _walk_snapshots(C, wire, original, complete, owners, (), snapshot_bindings)
    C.need(snapshot_bindings, "all whole snapshots are bound through the unchanged original reader")
    interval = M["readback"]._interval
    permutes, strided, clones, retains, backwards, mutations, detaches = [], [], [], [], [], [], []
    refusal_frames = []
    for case, row in zip(POPULATION["cases"], rows):
        for index, (declaration, stage) in enumerate(zip(case["stages"], row["complete_stages"])):
            before = stage["complete_before"][declaration["from"]]
            after = stage["complete_after"]
            if declaration["kind"] in ("permute", "as_strided"):
                result = layout_reader.bind_layout_window(C, original, interval, owners,
                    stage["complete_native_operation_window"], case_spec=case, stage_index=index,
                    before_wire=_layout_wire(before),
                    after_wire=None if after is None else _layout_wire(after),
                    native_error=stage["complete_error"])
                (permutes if declaration["kind"] == "permute" else strided).append(result)
                if result["native_status"]:
                    refusal_frames.append(result["window"]["last_frame"])
            else:
                handle = int(before["complete_native_wire"]["tensor_identity"])
                output = int(after["complete_native_wire"]["tensor_identity"])
                clones.append(_bind_plain(C, interval, owners, stage, layout_reader, (18, handle), output,
                    inputs=(before,), after=after, metadata_before=(before,), metadata_after=(after, before)))
                old, new = before["complete_native_metadata"], after["complete_native_metadata"]
                C.need(old["storage"] != new["storage"] and old["version_handle"] != new["version_handle"]
                       and new["version"] == 0, "actual clone has independent Storage and fresh Version")
        for item in row["complete_retain_operations"]:
            before, after = item["complete_before"], item["complete_after"]
            handle = int(before["complete_native_wire"]["tensor_identity"])
            retains.append(_bind_plain(C, interval, owners, item, layout_reader, (93, handle), 1,
                                       inputs=(before,), after=after))
        change = row["complete_mutation"]
        if change is not None:
            detach = change["complete_detach"]
            before, after = detach["complete_before"], detach["complete_after"]
            bh, ah = (int(v["complete_native_wire"]["tensor_identity"]) for v in (before, after))
            detaches.append(_bind_plain(C, interval, owners, detach, layout_reader, (19, bh), ah,
                inputs=(before,), after=after, metadata_before=(before,), metadata_after=(after,)))
            b, a = before["complete_native_metadata"], after["complete_native_metadata"]
            C.need(bh != ah and b["storage"] == a["storage"]
                   and b["version_handle"] == a["version_handle"] and b["version"] == a["version"],
                   "actual detach keeps the original shared Storage and Version")
            destination, replacement = change["complete_destination_before"], change["complete_replacement"]
            following = change["complete_destination_after"]
            dh, rh = (int(v["complete_native_wire"]["tensor_identity"]) for v in (destination, replacement))
            mutations.append(_bind_plain(C, interval, owners, change, layout_reader,
                (60200, 1, 1, dh, rh, 1), dh, inputs=(destination, replacement), after=following,
                metadata_before=(destination, replacement), metadata_after=(following,)))
            for name, old in change["complete_before"].items():
                new = change["complete_after"][name]
                bm, am = old["complete_native_metadata"], new["complete_native_metadata"]
                C.need(all(bm[k] == am[k] for k in ("storage", "version_handle", "incarnation"))
                       and am["storage"] == a["storage"] and am["version_handle"] == a["version_handle"]
                       and am["version"] == bm["version"] + 1,
                       "all original live views share the one actual mutation Version")
        for item in row["complete_backward_operations"]:
            output = item["complete_before"][case["output"]]
            seed = item["complete_seed_before"]
            oh, sh = (int(v["complete_native_wire"]["tensor_identity"]) for v in (output, seed))
            backwards.append(_bind_plain(C, interval, owners, item, layout_reader,
                (57, oh, sh, int(item["declaration"]["retain_graph"])), 1, inputs=(output, seed)))
    C.need(tuple(map(len, (permutes, strided, clones, retains, backwards, mutations, detaches,
                           refusal_frames))) == (30, 4, 1, 24, 19, 1, 1, 5),
           "the complete original native operation population precedes comparison")
    C.need([i for i, f in enumerate(owner["rows"], 1) if f["status"] != 0] == refusal_frames,
           "only five exact local116 refusals occur in the complete original Owner")
    defaults = []
    for ordinal, frame in enumerate(owner["rows"], 1):
        for command, response in zip(frame["commands"], frame["records"]):
            if command[0] in (60080, 60081):
                C.need(frame["status"] == 0 and not response["payload"]
                       and (command == (60081, 0, 0, 0, 0, 0, 0, 0) and response["value"] == 0
                            or command == (60080, 0, 0, 0, 0, 0, 0, 0) and response["value"] == 1),
                       "all original scalar-default commands retain F32")
                if command[0] == 60081:
                    defaults.append(dict(frame=ordinal, request=frame["request"], response=frame["response"]))
    C.need(len(defaults) >= 54, "every complete case's original before/after default queries")
    return dict(schema=SCHEMA + "native-readback.v1", complete=True,
        source=bound["source"], native=bound["native"], complete_observation=complete,
        complete_snapshot_bindings=snapshot_bindings, complete_permute_bindings=permutes,
        complete_as_strided_bindings=strided, complete_clone_bindings=clones,
        complete_retain_bindings=retains, complete_backward_bindings=backwards,
        complete_mutation_bindings=mutations, complete_detach_bindings=detaches,
        complete_default_bindings=defaults, complete_original_Owner=wire.portable(owner),
        numeric_qualified=False, full_PyTorch_qualified=False, included_in_core61=False,
        old_populations_replaced=False)


def _project(prepared, value):
    excluded = prepared.modules["readback"].TRANSPORT_KEYS | {
        "complete_native_operation_window", "complete_native_failure_window", "complete_error"}
    if type(value) is dict:
        return {key: _project(prepared, item) for key, item in value.items() if key not in excluded}
    if type(value) is list:
        return [_project(prepared, item) for item in value]
    return value


def compare(prepared, reference, cold_a, cold_b, binding, retained):
    S = prepared.modules["scenario"]
    bound = prepared._binding(binding)
    need(type(retained) is dict and not retained, "fresh complete finite permute comparison retention")
    retained.update(status="ENTERED", primary_present=False, complete_checks=[])
    try:
        need(reference["schema"] == SCHEMA + "profiled-reference.v1"
             and reference["complete"] is True and reference["defaults_restored"] is True
             and reference["native_executed"] is False and reference["numeric_qualified"] is False,
             "complete actual fixed reference and verified original defaults restoration")
        p = reference["profile"]
        need(p["profile_id"] == "x86-avx2-f64-sum-ilp4-serial-v1"
             and p["reported_CPU_capability"] == "AVX2" and p["effective_sum_lanes"] == 4
             and p["num_threads"] == 1 and p["scalar_step_default"] == "torch.float32"
             and p["original_custody_ATEN_CPU_CAPABILITY"] == "avx2"
             and p["complete_original_provenance_requirements"] == 11
             and p["fixed_source_git"] == FIXED_GIT,
             "the original exact fixed-wheel dispatch and source profile")
        observed = reference["complete_observations"]
        expected = _terminal(prepared, observed, "reference")
        need(observed["torch_git_version"] == FIXED_GIT
             and observed["torch_version"] == "2.15.0+cpu"
             and observed["CPU_capability"] == "AVX2" and observed["num_threads"] == 1,
             "the full actual fixed CPU wheel and serial reference environment")
        provenance = observed["complete_parent_environment_provenance"]
        need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
             and all(type(x) is bool and x for x in provenance["checks"].values()),
             "all eleven original fixed-wheel provenance requirements")
        roots = []
        for side, value in (("a", cold_a), ("b", cold_b)):
            need(value["schema"] == SCHEMA + "native-readback.v1" and value["complete"] is True
                 and value["source"] == bound["source"] and value["native"] == bound["native"],
                 "both complete readers bind the same separately admitted new native image")
            roots.append(value["complete_original_Owner"]["root"])
            actual = _terminal(prepared, value["complete_observation"], "native")
            need(tuple(len(value[k]) for k in
                       ("complete_permute_bindings", "complete_as_strided_bindings",
                        "complete_clone_bindings", "complete_retain_bindings",
                        "complete_backward_bindings", "complete_mutation_bindings",
                        "complete_detach_bindings")) == (30, 4, 1, 24, 19, 1, 1),
                 "all whole native operation bindings accompany each cold population")
            for case, a, e in zip(POPULATION["cases"], actual, expected):
                ap, ep = _project(prepared, a), _project(prepared, e)
                retained["complete_checks"].append(dict(side=side, ordinal=case["ordinal"],
                    name=case["name"], equal=ap == ep, complete_native=ap, complete_Torch=ep,
                    complete_native_original=a, complete_Torch_original=e))
        need(len(set(roots)) == 2 and len(retained["complete_checks"]) == 54,
             "all27 exact cross-backend comparisons in two independent cold Owners")
        equal = all(item["equal"] for item in retained["complete_checks"])
        result = dict(schema=SCHEMA + "diagnostic-comparison.v1",
            status="MATCH_OBSERVED_DIAGNOSTIC_ONLY" if equal else "SEMANTIC_DIFFERENCE_OBSERVED",
            complete=True, complete_checks=retained["complete_checks"], counts=dict(COUNTS),
            source=bound["source"], native=bound["native"], numeric_qualified=False,
            included_in_core61=False, old_populations_replaced=False, full_PyTorch_qualified=False,
            boundary="27 finite public permute cases: exact observed bytes, layouts, aliases, Versions, "
                     "retained gradients, explicit-seed backward, and five local refusals")
        retained.update(status="COMPLETE", complete_return=result)
        return result
    except BaseException as error:
        retained.update(status="FAILED", primary_present=True, complete_primary=S.error_record(error))
        raise
