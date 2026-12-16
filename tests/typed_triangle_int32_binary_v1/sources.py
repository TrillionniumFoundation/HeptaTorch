"""Admit all complete binary producers, original I64 bodies and explicit Int32 width changes."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "4a11ef35316f80a4930c097700f0d5cb2acd123ab34462597327957a2c40c499"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def transform(original, edits):
    current, positions = original, []
    for edit in edits:
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "every complete-source context has its exact positive multiplicity")
        cursor = 0
        for _ in range(count):
            at = current.index(a,cursor)
            positions.append((at,a,b))
            current = current[:at]+b+current[at+len(a):]
            cursor = at+len(b)
    inverse = current
    for at,a,b in reversed(positions):
        need(inverse[at:at+len(b)] == b,"every literal whole-source inverse offset")
        inverse = inverse[:at]+a+inverse[at+len(b):]
    need(inverse == original,"the entire original producer is restored byte for byte")
    return current

def verify_derivation(original, derived, item):
    need(identity(original) == item["original"] and identity(derived) == item["derived"],
         "both entire original and physical derived source identities")
    need(transform(original, item["edits"]) == derived, "all and only the declared literal changes")
    return dict(original=item["original"], derived=item["derived"],
                edits=item["edits"], complete_original_source_inverse=True)


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(code=code_record(value))
        if isinstance(value, bytes):
            return dict(bytes=value.hex())
        if isinstance(value, tuple):
            return dict(tuple=[constant(item) for item in value])
        if isinstance(value, frozenset):
            return dict(frozenset=sorted((constant(item) for item in value),
                                        key=lambda item: json.dumps(item, sort_keys=True)))
        if value is None or type(value) in (str, int, bool, float):
            return value
        raise AssertionError(("unsupported immutable code constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno",
              "co_names", "co_varnames", "co_freevars", "co_cellvars")
    value = {name: getattr(code, name) for name in fields}
    value.update(co_code=code.co_code.hex(),
                 co_consts=[constant(item) for item in code.co_consts],
                 co_linetable=code.co_linetable.hex(),
                 co_exceptiontable=code.co_exceptiontable.hex())
    return value


def live_code(module, path):
    """Compare every physical top-level function and every declared class method."""
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    tree = ast.parse(raw, filename=str(path))
    root = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    constants = {c.co_name: c for c in root.co_consts if isinstance(c, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            current = getattr(module, node.name)
            need(isinstance(current, types.FunctionType), "physical original function remains callable")
            expected, actual = code_record(constants[node.name]), code_record(current.__code__)
            need(actual == expected, "entire live function CodeType equals complete physical producer: " + node.name)
            facts[node.name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
        elif isinstance(node, ast.ClassDef):
            compiled = {c.co_name: c for c in constants[node.name].co_consts
                        if isinstance(c, types.CodeType)}
            current = getattr(module, node.name)
            for item in node.body:
                if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                method = getattr(current, item.name)
                if isinstance(method, types.MethodType):
                    method = method.__func__
                need(isinstance(method, types.FunctionType), "physical original class method remains callable")
                expected, actual = code_record(compiled[item.name]), code_record(method.__code__)
                name = node.name + "." + item.name
                need(actual == expected, "entire live method CodeType equals complete physical producer: " + name)
                facts[name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
    need(facts, "complete live numerical and observer callable census")
    return dict(source=identity(raw), callables=facts, entire_callable_CodeTypes_equal=True)


def check(inputs=None):
    need(__debug__, "unoptimized whole-source binary admission")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable producer path")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "all producers belong to the selected complete repository")
        raw = path.read_bytes()
        fact = identity(raw)
        if expected is not None:
            need(all(fact[key] == value for key,value in expected.items()),
                 "exact complete producer identity: "+str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw,filename=str(path))
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        need(records.setdefault(str(path),fact) == fact,"same complete producer bytes on every access")
        if inputs is not None:
            inputs.read(path,fact)
        return raw
    ledger_raw = read(HERE / "source-edits.json",dict(sha256=LEDGER_SHA))
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32-binary.complete-numerical-producer-derivations.v1"
         and ledger["original_I64_repository_sources_unchanged"]
         and ledger["original_I64_matrix_and_nonmain_Owner_bodies_preserved"]
         and ledger["original_I64_admission_explicitly_migrated"]
         and ledger["source_wire_words_remain64bit"]
         and ledger["source_singleton_and_empty_maximum_geometry_stride_remains_I64_MAX"]
         and not ledger["old_I64_numerical_qualification_transferred"],
         "explicit complete original and Int32 numerical scope")
    need(ledger["current_constructor_policy"] == {
        "rule": "u64-prefix-overflow-before-trailing-zero",
        "migrated_fixture": "trailing-zero-representable-C-strides",
        "original_expected_operation_status": 0,
        "expected_input_construction_status": 2,
        "fixtures_per_dtype": 7,
        "operator_actions_per_dtype": 18,
        "input_construction_refusals_per_dtype": 1,
        "current_Int32_successful_empty_outputs": 12,
        "current_I64_successful_empty_outputs": 12,
        "native_helpers": {
            "rankn_wire_geometry_count": {
                "path": "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_wire_geometry_count.hepta",
                "bytes": 8865,
                "sha256": "227e4875734acccd002bfeaaa5bb5ce18e051aded79ebfa6e88cb1ea5f9b11e0"
            },
            "rankn_geometry_count": {
                "path": "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_geometry_count.hepta",
                "bytes": 8843,
                "sha256": "9332b01baeb2b0c07f2b3b925342bfd2e48cf22fc254727cac2d2e1282375d7c"
            }
        }
    },
         "exact current input-construction migration and unchanged original fixture population")
    contract = ledger["empty_layout_contract_migration"]
    need(contract == {
    "schema": "heptatorch.binary2379.empty-boundary-contract-migration.v1",
    "original_geometry_fixture_inputs_preserved": True,
    "current_fresh_reference_and_native_required": True,
    "historical_I64_source_and_actual_receipts": {
        "native_report": {
            "path": "tools/current_runtime/rankn_i64_empty_layout_v1/evidence/corrected-native.json",
            "bytes": 25583,
            "sha256": "2e60d0d3e23ca09fce1f8f6ced92e1bc41a08604e8c1ed9c8b358a97a5cd1636"
        },
        "full_replay_report": {
            "path": "tools/current_runtime/rankn_i64_empty_layout_v1/evidence/corrected-replay.json",
            "bytes": 1021,
            "sha256": "d7fa65327bb9582fc6d4a39d2516453bf627712fc5a5bde981b8bdb145222149"
        },
        "archive_manifest": {
            "path": "tools/current_runtime/rankn_i64_empty_layout_v1/evidence/archive-manifest.json",
            "bytes": 1590,
            "sha256": "4c116b8a88752a813566b2e5ae9aaccdfc8541f1c6c2c06b7d388d2ae0a4ca12"
        },
        "source_sha256": "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8",
        "native_sha256": "480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b",
        "functions": 1396,
        "original_frames": 111,
        "original_Owner_observations": 183,
        "complete_compiled_helper_sources": {
            "tools/current_runtime/rankn_i64_empty_layout_v1/added/rankn_i64_empty_permuted_strides.hepta": {
                "bytes": 3273,
                "sha256": "6e327aadad42d8f7cfbc00522bfd327694acdb11e60cb8032ff58be123720a6c"
            },
            "tools/current_runtime/rankn_i64_empty_layout_v1/after/rankn_i64_default_permuted_strides.hepta": {
                "bytes": 4524,
                "sha256": "608ee880fe20354f996d6880d1757eb81a98e7262bf30192c041cddcf1daa0bc"
            },
            "tools/current_runtime/rankn_i64_empty_layout_v1/added/rankn_i64_empty_normalize_strides.hepta": {
                "bytes": 2954,
                "sha256": "5fe947450a2815f6ef46c684018623f37ef6557cebc79377c7b89d0ab3d13b0c"
            }
        },
        "actual_independent_archive_decode": {
            "path": "reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json",
            "bytes": 17247,
            "sha256": "068f5978cff48c34eafce57044d3954e8c47072053bbf1b6132251d32e95a134",
            "run_id": 49682329160,
            "job_id": 153034648805,
            "artifact_id": 16944519849,
            "artifact_bytes": 7697628,
            "artifact_sha256": "93c32843f0edf6fa50387e18c7f93703b29ba0a06cdf13719ea5ad7bbb36ad87"
        }
    },
    "fixed_actual_I64_observations_sha256": "e0c0dd3308384e244ba799e69bfe247ce59e767ea965ec45428d15e5482b395a",
    "fixed_actual_Int32_observations_sha256": "ff0a093413fda08dd2cc66acb25396e61739b37693502c8d5d2e4eba9be4e6bd",
    "explicit_migrations": [{
        "dtype": 7,
        "fixture": "generic-needed-byte-2pow64",
        "previous_status": 2,
        "current_status": 0,
        "previous_leading_stride": "2305843009213693952",
        "current_leading_stride": "262144",
        "actions": [1, 2, 3],
        "reason": "four-byte empty signed-wrap gateway and original normalizer"
    }, {
        "dtype": 2,
        "fixture": "generic-needed-byte-2pow63",
        "previous_status": 2,
        "current_status": 0,
        "previous_leading_stride": "1152921504606846976",
        "current_leading_stride": "262144",
        "actions": [1, 2, 3],
        "reason": "actual original1396 I64 boundary contract"
    }, {
        "dtype": 2,
        "fixture": "generic-needed-byte-2pow64",
        "previous_status": 2,
        "current_status": 0,
        "previous_leading_stride": "2305843009213693952",
        "current_leading_stride": "0",
        "actions": [1, 2, 3],
        "reason": "actual original1396 I64 boundary contract"
    }],
    "I64_native_function_bodies_unchanged": True,
    "full_current_geometry_per_dtype": 7,
    "current_operator_actions_per_dtype": 18,
    "current_empty_successes_per_dtype": 12,
    "current_operator_refusals_per_dtype": 6,
    "current_input_constructor_refusals_per_dtype": 1,
    "current_huge_reference_matches_per_dtype": 12,
    "current_huge_reference_both_reject_per_dtype": 3,
    "current_huge_reference_narrower_domain_per_dtype": 0,
    "current_constructor_refusal_and_complete_Owner_predicates_preserved": True,
    "historical_numerical_qualification_transferred": False,
    "historical_retained_code_executed_here": False,
    "default_layout_compatibility_universal": False
},
         "only the complete explicitly recorded empty-boundary contract migration")
    historical = contract["historical_I64_source_and_actual_receipts"]
    historical_native = json.loads(read(ROOT / historical["native_report"]["path"],
        {key:historical["native_report"][key] for key in ("bytes","sha256")}))
    historical_replay = json.loads(read(ROOT / historical["full_replay_report"]["path"],
        {key:historical["full_replay_report"][key] for key in ("bytes","sha256")}))
    historical_manifest = json.loads(read(ROOT / historical["archive_manifest"]["path"],
        {key:historical["archive_manifest"][key] for key in ("bytes","sha256")}))
    need(historical_native["status"] == "PASS_NATIVE_HUGE_EMPTY_CORRECTION"
         and historical_native["native_executed"] and not historical_native["parent_control"]
         and historical_native["frames"] == 111 and historical_native["matching_operations"] == 12
         and historical_native["both_reject_operations"] == 3 and historical_native["narrower_domain_operations"] == 0
         and historical_native["build"]["functions"] == 1396
         and historical_native["build"]["native_sha256"] == historical["native_sha256"]
         and historical_native["build"]["source_sha256"] == historical["source_sha256"]
         and historical_native["reference"]["observations_sha256"] == contract["fixed_actual_I64_observations_sha256"],
         "complete original1396 native receipt and its actual reference identity")
    need(historical_replay["status"] == "PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY"
         and historical_replay["native_report_sha256"] == historical["native_report"]["sha256"]
         and historical_replay["actual_native_sha256"] == historical["native_sha256"]
         and historical_replay["actual_source_sha256"] == historical["source_sha256"]
         and historical_replay["reference_sha256"] == contract["fixed_actual_I64_observations_sha256"]
         and historical_replay["frames"] == 111 and historical_replay["owner_observations"] == 183
         and historical_replay["all_frames_and_owners_replayed"]
         and historical_replay["original_native_execution_verified"]
         and not historical_replay["parent_control"] and not historical_replay["runtime_executed_here"],
         "complete original111-frame183-Owner independent replay receipt")
    need(historical_manifest["archive_bytes"] == 10870024
         and historical_manifest["archive_sha256"] == "ac383843305d8d8f88ef0bda6c8c23e39978f9263a4c10a819599c395638858f"
         and historical_manifest["members_sha256"] == "ded2c9741a3440b0978ed43ff02ce486aef6335498fa15f1437c89edf58b3e0b"
         and historical_manifest["files"] == 16292 and historical_manifest["original_bytes"] == 166514686,
         "entire fixed historical source-native-reference archive identity")
    by_case = {row["id"]:row for row in historical_native["cases"]}
    for label, leading, last in (("B-byte-2pow63",262144,1 << 52),("C-byte-2pow64",0,1 << 53)):
        actions = by_case[label]["actions"]
        need([row["action"] for row in actions] == [1,2,3], "all three original arithmetic actions")
        for row in actions:
            result = row["output"]
            need(row["native_status"] == 0 and row["torch_status"] == "success"
                 and row["input_regions_unchanged"] and row["all_result_owners_reclaimed"]
                 and row["temporary_geometry_hold_released"]
                 and result["dtype"] == 2 and result["width"] == 8
                 and result["strides"] == [leading,1,1 << 18,1 << 36,last]
                 and result["numel"] == result["storage_bytes"] == result["version"] == 0
                 and result["physical_hex"] == result["logical_hex"] == ""
                 and not result["requires_grad"] and not result["is_view"],
                 "all six original whole-receipt I64 B/C outputs and ownership predicates")
    decoded_fact = historical["actual_independent_archive_decode"]
    decoded = json.loads(read(ROOT / decoded_fact["path"],
                             {key:decoded_fact[key] for key in ("bytes","sha256")}))
    need(decoded["status"] == "PASS_READ_ONLY_ORIGINAL_I64_EMPTY_LAYOUT_CONTRACT"
         and decoded["every_archive_payload_and_mode_verified"]
         and decoded["all_original_files"] == 16292 and decoded["all_original_file_bytes"] == 166514686
         and decoded["original_archive"] == dict(bytes=10870024,sha256=historical_manifest["archive_sha256"])
         and decoded["original_source"]["sha256"] == historical["source_sha256"]
         and decoded["original_native"]["sha256"] == historical["native_sha256"]
         and decoded["original_native"]["bytes"] == 5931008 and decoded["original_native"]["mode"] == 320
         and decoded["original_frames"] == 111 and decoded["original_complete_Owner_observations"] == 183
         and decoded["independently_decoded_boundary_results"] == 6
         and decoded["original_Torch_report"]["observations_sha256"] == contract["fixed_actual_I64_observations_sha256"]
         and not decoded["retained_code_executed"] and not decoded["native_executed_here"]
         and not decoded["Torch_executed_here"] and not decoded["current2375_or2378_numerical_qualification_transferred"],
         "actual independent whole-archive111-frame183-Owner historical readback; no current qualification transfer")
    for label,leading in (("B-byte-2pow63",262144),("C-byte-2pow64",0)):
        boundary = decoded["boundary_summaries"][label]
        need([row["action"] for row in boundary] == [1,2,3], "six complete actual historical decoded results")
        for row in boundary:
            need(row["snapshot"]["strides"][0] == row["actual_Torch_snapshot"]["strides"][0] == leading
                 and row["snapshot"]["dtype"] == 2 and row["snapshot"]["width"] == 8
                 and row["Owner"]["bytes"] == 699024,
                 "actual retained full-Owner I64 B/C geometry agrees with the exact old Torch snapshot")
    historical_helpers = {path:identity(read(ROOT / path,fact))
                          for path,fact in historical["complete_compiled_helper_sources"].items()}
    expected = set(ledger["required_python"])
    need(len(expected) == len(ledger["required_python"]) == 20
         and {p.name for p in HERE.glob("*.py")} == expected,"all twenty complete Python producers")
    for name in sorted(expected):
        read(HERE / name)
    derivations = {}
    for name,item in ledger["files"].items():
        need(name in expected,"derived source belongs to the complete census")
        original = read(ROOT / item["path"],item["original"])
        derived = read(HERE / name,item["derived"])
        derivations[name] = verify_derivation(original,derived,item)
    need(len(derivations) == 15,"all fifteen complete source inverses or unchanged whole copies")
    originals = {path:identity(read(ROOT / path,fact))
                 for path,fact in ledger["original_I64_sources"].items()}
    need(len(originals) == 14,"all fourteen original I64 numerical package files remain unchanged")
    observer = ledger["observer"]
    observed = verify_derivation(read(ROOT / observer["original_path"],observer["original"]),
        read(ROOT / observer["path"],observer["derived"]),observer)
    for path,fact in ledger["fixed_dependencies"].items():
        read(ROOT / path,fact)
    prior = load(ROOT / "tests/rankn_int32_unary_v1/sources.py","binary_complete_inherited_observer_admission")
    inherited = prior.check(inputs)
    for path,fact in inherited["complete_inputs"].items():
        read(path,fact)
    binder = ledger["receiving_binding"]
    need(binder["functions"] == 2440 and binder["profile"] == "nestedint32publicadacquire_2440",
         "only the entire explicit2440 receiving source and cold pair")
    read(ROOT / binder["path"],{key:binder[key] for key in ("bytes","sha256")})
    previous = load(ROOT / "tests/rankn_int32_binary_v1/sources.py",
                    "complete_frozen2375_binary_producer_admission")
    previous_proof = previous.check(inputs)
    for path,fact in previous_proof["complete_inputs"].items():
        read(path,fact)
    frozen2378 = load(ROOT / "tests/rankn_int32_binary_layout_v1/sources.py",
                      "complete_frozen2378_binary_producer_admission")
    frozen2378_proof = frozen2378.check(inputs)
    for path,fact in frozen2378_proof["complete_inputs"].items():
        read(path,fact)
    frozen2379 = load(ROOT / "tests/rankn_int32_binary_empty_layout_v1/sources.py",
                      "complete_frozen2379_binary_producer_admission")
    frozen2379_proof = frozen2379.check(inputs)
    for path,fact in frozen2379_proof["complete_inputs"].items():
        read(path,fact)
    frozen2413 = load(ROOT / "tests/capacity_layout_int32_binary_v1/sources.py",
                      "complete_frozen2413_binary_producer_admission")
    frozen2413_proof = frozen2413.check(inputs)
    for path,fact in frozen2413_proof["complete_inputs"].items():
        read(path,fact)
    receiver = json.loads(read(HERE / "receiver-edits.json"))
    need(receiver["schema"] == "heptatorch.typed-triangle-binary2440.complete-receiving-producer-inverses.v1"
         and receiver["original_ref"] == "8816c3672d62c2e82fb4003282b48fc81e215145"
         and receiver["original_package"] == "tests/capacity_layout_int32_binary_v1/"
         and receiver["derived_package"] == "tests/typed_triangle_int32_binary_v1/"
         and set(receiver["files"]) == expected | {"source-edits.json"}
         and receiver["original_main_numerical_and_Owner_predicates_preserved"]
         and receiver["all_frozen2379_numeric_geometry_resource_and_private_predicates_preserved"]
         and receiver["frozen2379_geometry_expectations_unchanged"]
         and receiver["all_frozen2413_numeric_geometry_resource_and_private_predicates_preserved"]
         and receiver["frozen2413_geometry_expectations_unchanged"]
         and not receiver["geometry_expected_values_or_statuses_changed_here"]
         and receiver["full_binary_compatibility_contract"] == "HOLD",
         "every whole frozen2379 producer and ledger has an explicit complete receiving inverse")
    receiving = {}
    for name,item in receiver["files"].items():
        need(item["path"] == receiver["original_package"] + name,
             "the full original receiving producer uses its fixed physical repository path")
        receiving[name] = verify_derivation(read(ROOT / item["path"],item["original"]),
                                           read(HERE / name,item["derived"]),item)
    need(len(receiving) == 21 and ledger["receiving_scope"] == {
    "profile": "nestedint32publicadacquire_2440",
    "functions": 2440,
    "private_Int32_layout_helpers": 4,
    "modified_existing_Int32_tensor_calls": 1,
    "original_I64_geometry_expectations_unchanged": False,
    "original_I64_B_C_expectation_migration_explicit": True,
    "original_geometry_fixture_inputs_preserved": True,
    "current_Int32_C_expected_contract_extended": True,
    "historical_I64_contract_is_not_current_image_qualification": True,
    "full_binary_compatibility_contract": "HOLD",
    "Int32_empty_byte2pow63_result_domain_extended": True,
    "previous_failed2375_run": 49657116019,
    "previous_failed2378_run": 49676278575,
    "previous_failures_remain_failures": True,
    "frozen2379_complete_numeric_Owner_geometry_resource_predicates_preserved": True,
    "frozen2379_geometry_expectations_unchanged": True,
    "complete_capacity2409_and_empty2379_and_common2375_source_inverses_required": True,
    "complete_capacity_planner_and_Owner10_19_source_admission_required": True,
    "original_I64_F32_binary_layout_native_bodies_unchanged": True,
    "frozen2413_complete_numeric_Owner_geometry_resource_predicates_preserved": True,
    "frozen2413_geometry_expectations_unchanged": True,
    "complete_clone2413_typed2435_common2409_and_intermediate2439_inverses_required": True,
    "complete_clone_planner_and_four_private_binary_helpers_preserved": True,
    "full_current2440_native_and_private_Torch_execution_required": True,
    "typed_direct_first_version0_and_user_view_first_version1_source_required": True,
    "typed_and_original_unrelated_populations_not_qualified_by_binary_gate": True,
    "complete_original_typed2440_source_and_admission_reexecuted": True,
    "complete_public_acquire2440_source_inverse_required": True,
    "explicit_public_acquire_opcode221_version2_action12_preserves_existing_getters": True,
    "typed_and_acquire_ownership_populations_not_qualified_by_binary_gate": True
},
         "all twenty whole producers plus their complete source ledger; the frozen2379 boundary contract is unchanged")
    for path,fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact,"every original and derived producer remains byte-identical")
    return dict(schema="heptatorch.int32-binary.complete-source-proof.v1",
        complete_python_sources=20,complete_original_inverse_count=15,
        complete_original_I64_sources=originals,complete_producer_derivations=derivations,
        complete_observer_inverse=observed,inherited_complete_observer_and_wire_source_proof=inherited,
        receiving_binding=binder,complete_inputs=records,
        frozen2375_complete_source_proof=previous_proof,
        frozen2378_complete_source_proof=frozen2378_proof,
        frozen2379_complete_source_proof=frozen2379_proof,
        frozen2413_complete_source_proof=frozen2413_proof,
        frozen2413_numeric_Owner_geometry_and_resource_predicates_preserved=True,
        frozen2379_numeric_Owner_geometry_and_resource_predicates_preserved=True,
        complete_receiving_source_inverses=receiving,complete_receiving_inverse_count=21,
        receiving_scope=ledger["receiving_scope"],
        current_constructor_policy=ledger["current_constructor_policy"],
        original_geometry_fixture_inputs_preserved=True,
        empty_layout_contract_migration=contract,
        historical_complete_helper_inputs=historical_helpers,
        historical_native_or_reference_executed_here=False,
        historical_native_execution_replayed_by_this_source_check=False,
        historical_readonly_archive_decode_receipt_verified=True,
        original_I64_B_C_expectations_explicitly_migrated=True,
        input_constructor_refusal_and_complete_Owner_rollback_required=True,
        original_I64_matrix_and_nonmain_Owner_bodies_preserved=True,
        original_protocol_Owner_resource_and_nonmigrated_geometry_predicates_preserved=True,
        numerical_qualification_transferred=False,native_executed=False,actual_Torch_executed=False)


def source_check(inputs=None):
    return check(inputs)
