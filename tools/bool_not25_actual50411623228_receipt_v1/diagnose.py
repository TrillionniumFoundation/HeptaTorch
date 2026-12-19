"""Pure original-data Bool failure inspection. No Torch, subprocess or archived-code execution."""
import hashlib
import math

TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")


def need(ok, reason):
    if not ok:
        raise AssertionError("complete original Bool reference diagnosis: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def exact_same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(exact_same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(exact_same(a, b) for a, b in zip(left, right))
    return left == right


def raw_coordinate_bytes(tensor):
    need(tensor["dtype"] == "torch.bool" and tensor["element_size"] == 1
         and type(tensor["shape"]) is list and type(tensor["strides"]) is list
         and len(tensor["shape"]) == len(tensor["strides"])
         and all(type(x) is int and x >= 0 for x in tensor["shape"])
         and all(type(x) is int for x in tensor["strides"])
         and type(tensor["storage_offset_elements"]) is int
         and tensor["numel"] == math.prod(tensor["shape"]) == 6,
         "original six-element Bool coordinate geometry")
    physical = bytes.fromhex(tensor["storage_bytes_hex"])
    need(len(physical) == tensor["storage_bytes"] == 8, "entire original eight physical bytes")
    values, coordinates = bytearray(), []
    for ordinal in range(6):
        remainder, offset = ordinal, tensor["storage_offset_elements"]
        indices = [0] * len(tensor["shape"])
        for axis in range(len(indices) - 1, -1, -1):
            indices[axis] = remainder % tensor["shape"][axis]
            remainder //= tensor["shape"][axis]
            offset += indices[axis] * tensor["strides"][axis]
        need(remainder == 0 and 0 <= offset < len(physical), "each complete logical byte within original storage")
        values.append(physical[offset])
        coordinates.append(dict(ordinal=ordinal, indices=indices, physical_byte_offset=offset,
                                original_physical_byte=physical[offset]))
    return dict(complete_coordinates=coordinates, logical_bytes_hex=values.hex(),
                logical_bytes=len(values), source="full archived physical bytes and archived geometry only",
                Torch_reexecuted=False, physical_bytes_modified=False)


def diagnose(app, reference, process, stderr, fixtures, pins, absent):
    need(app["schema"] == "heptatorch.bool-not25.application.v1"
         and app["status"] == "FAIL_BOUNDED_ACTUAL_APPLICATION"
         and app["native_executed"] is False and app["native_launch_attempted"] is False
         and app["Torch_executed"] is True and app["reference_launch_attempted"] is True
         and app["qualification"] == "HOLD",
         "original failed application and unattempted native path remain unchanged")
    need(reference["schema"] == "heptatorch.bool-not25.reference.v1"
         and reference["status"] == "FAIL_ACTUAL_REFERENCE"
         and reference["Torch_executed"] is True and reference["native_executed"] is False
         and reference["Torch_import_attempted"] is True
         and reference["actual_version"] == "2.15.0+cpu"
         and reference["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["cpu_capability"] == reference["c10_cpu_capability"] == "AVX2"
         and reference["actual_threads"] == 1 and reference["qualification"] == "HOLD",
         "complete original actual pinned Torch failure report")
    need(reference["failure"]["type"] == "AssertionError"
         and reference["failure"]["message"] ==
             "complete actual fixed Torch shape/strides/offset/raw physical/logical bytes: bool-input-before"
         and reference["failure"]["message"].encode("utf-8") in stderr
         and app["failure"]["type"] == "ValueError"
         and app["failure"]["message"] == "complete successful exact original300-second reference child",
         "actual original error chain and complete original child stderr")
    need(len(fixtures["cases"]) == 1 and reference["trajectories"] == [],
         "unchanged one-case fixture, no completed reference trajectory")
    item = fixtures["cases"][0]
    recipe = item["recipe"]
    lifecycle = reference["complete_or_partial_publication_lifecycle"]
    need(lifecycle["name"] == recipe["name"] == "bool-not3435-public25"
         and lifecycle["status"] == "IN_PROGRESS"
         and len(lifecycle["observations"]) == len(lifecycle["complete_constructors"]) == 1
         and lifecycle["negative_events"] == lifecycle["complete_publication_release_roles"] == []
         and lifecycle["actual_fixed_Torch_executed"] is True,
         "entire original first-observation partial lifecycle, before bitwise_not")
    observation = lifecycle["observations"][0]
    constructor = lifecycle["complete_constructors"][0]
    need(observation["label"] == "bool-input-before" and constructor["role"] == "bool_input"
         and constructor["operations"] ==
             ["torch.frombuffer(bytearray(physical),dtype)", "backing.as_strided(shape,strides,offset)", "view.detach()"]
         and constructor["unsafe_version_setter_used"] is False
         and constructor["original_expected_values_modified"] is False,
         "whole original three-stage public Torch constructor")
    actual = observation["tensor"]
    input_row = recipe["bool_input"]
    expected = dict(dtype="torch.bool", element_size=1, shape=input_row["shape"],
        strides=input_row["strides"], numel=math.prod(input_row["shape"]),
        storage_bytes=input_row["storage_elements"], storage_offset_elements=input_row["offset"],
        version=0, requires_grad=False, is_leaf=True, is_view=False,
        logical_bytes=math.prod(input_row["shape"]), logical_bytes_hex=recipe["bool_input_logical_hex"],
        storage_bytes_hex=input_row["physical_hex"])
    need(set(expected) == set(TENSOR_FIELDS) and all(name in actual for name in TENSOR_FIELDS),
         "all original fourteen fields represented with no default values")
    fields = [dict(field=name, expected=expected[name], actual=actual[name],
                   exactly_equal=exact_same(actual[name], expected[name])) for name in TENSOR_FIELDS]
    predicate_order = ("shape", "strides", "storage_offset_elements", "storage_bytes_hex", "logical_bytes_hex")
    predicate = [dict(ordinal=i, field=name, expected=expected[name], actual=actual[name],
                      exactly_equal=exact_same(actual[name], expected[name]))
                 for i, name in enumerate(predicate_order)]
    differences = [row for row in fields if not row["exactly_equal"]]
    failed_predicates = [row for row in predicate if not row["exactly_equal"]]
    need(failed_predicates, "the complete saved actual values reproduce the original failed conjunction")
    need(actual["device"] == "cpu" and actual["grad_fn"] is None
         and actual["storage_bytes_hex"] == constructor["exact_input_bytes_hex"] == input_row["physical_hex"]
         and constructor["complete_backing"]["storage_identity"] ==
             constructor["complete_intermediate_view"]["storage_identity"] ==
             constructor["complete_leaf"]["storage_identity"] == actual["storage_identity"]
         and constructor["complete_intermediate_view"]["is_view"] is True
         and exact_same(constructor["complete_leaf"], actual),
         "all constructor/first-observation bytes, shared storage and unmodified complete leaf")
    physical = bytes.fromhex(actual["storage_bytes_hex"])
    logical = bytes.fromhex(actual["logical_bytes_hex"])
    need(actual["storage_sha256"] == hashlib.sha256(physical).hexdigest()
         and actual["logical_sha256"] == hashlib.sha256(logical).hexdigest()
         and actual["storage_bytes"] == len(physical) and actual["logical_bytes"] == len(logical),
         "complete recorded actual byte arrays and their original hashes")
    coordinates = raw_coordinate_bytes(actual)
    return dict(schema="heptatorch.bool25.complete-original-failure-diagnostic.v1",
        status="PASS_ORIGINAL_REFERENCE_FAILURE_DATA_RECEIVED_ONLY",
        original_run_id=50411623228, original_attempt=1,
        original_head="3ae87b3da2f15b868b42129f029454540bf30716",
        original_reports=pins,
        original_application_status=app["status"], original_reference_status=reference["status"],
        original_native_executed=False, original_Torch_executed=True,
        original_application_failure=app["failure"], original_reference_failure=reference["failure"],
        original_reference_process=process,
        complete_original_first_observation=observation,
        complete_original_three_stage_constructor=constructor,
        complete_original_partial_lifecycle=lifecycle,
        complete_original_input_fixture=input_row,
        complete_original_fourteen_field_comparison=fields,
        complete_original_five_predicates_in_evaluation_order=predicate,
        first_original_failed_predicate=failed_predicates[0],
        complete_differing_fields=differences,
        complete_archived_physical_coordinate_reconstruction=coordinates,
        raw_coordinate_bytes_equal_original_fixture=coordinates["logical_bytes_hex"] == recipe["bool_input_logical_hex"],
        archived_observer_logical_bytes_equal_raw_coordinates=
            actual["logical_bytes_hex"] == coordinates["logical_bytes_hex"],
        complete_original_reference_observations=1,
        original_bitwise_not_reached=False, original_native_launch_attempted=False,
        original_native_pure_and_qualification_report_absence=absent,
        original_qualification_report_available=False,
        current_Torch_executed=False, current_native_executed=False,
        original_qualifier_reexecuted=False, archived_code_executed=False,
        original_fixture_changed=False, original_expected_values_changed=False,
        original_failure_reclassified=False, runtime_qualified=False, qualification="HOLD")
