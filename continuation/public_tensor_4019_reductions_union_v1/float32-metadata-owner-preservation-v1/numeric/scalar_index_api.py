"""Actual separate scalar-index29 integration for the admitted single4019 Runtime.

This module constructs fresh original API instances for the retained29 hook.
The caller owns the complete native admission and fixed private Torch boundary,
closes the same Runtime, and records their complete terminal evidence. Original164
API state, progress, suite and comparator are never replaced or shared here.
SOURCE imports/compiles this module and checks its literal source routes only.
"""
import hashlib
import json
from pathlib import Path
import traceback

SELF_PATH = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/scalar_index_api.py"
FIXED = json.loads("{\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_driver\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py\",\"blob_sha\":\"55079e3768e01b9c362895c325a4bf1f966821a6\",\"bytes\":57391,\"sha256\":\"819ca004b86db4f203f48bd4c99b8eacf309792b5ae5945d3935d51f41c68be9\"},\"original_native_adapter\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"scalar_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/scalar_index_suite.py\",\"blob_sha\":\"c1889cc94e912bab65b599569aaf536e547df589\",\"bytes\":18969,\"sha256\":\"310cfb009be935c44fd8c3a30d2773515a173305a8c7717b400f931341aebb18\"},\"scalar_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/cases.json\",\"blob_sha\":\"caaf2e73030241933d28c938896e539f5992b1af\",\"bytes\":14767,\"sha256\":\"d081dd77420572b1127b3e2919249e0fc0439a841c65c38b3f15a81d2e814760\"},\"original_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},\"original_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},\"serialized_return\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"retained_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"dc38f8a75c7ce9fb4334e02229ce0bf990d79ba0\",\"bytes\":290720,\"sha256\":\"47a22598aa2e6f406f2e64e44e7abb2d0f355b946317224789309b804427656a\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"abddc2d501e5c994bc981a8bcd72530e5c3886f7\",\"bytes\":9753,\"sha256\":\"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0\"},\"previous_owner_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"},\"previous_owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"e8d303ae7482e25822bb081ac1a6adb33d24f955\",\"bytes\":79510,\"sha256\":\"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8\"}}")
FIXED_REFERENCE = json.loads("{\"version\":\"2.15.0+cpu\",\"wheel_source_commit\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\"}")
PAIRED_CASES = 29
NATIVE_CONTROLS = 3
NATIVE_EMPTY_PROOFS = 4


def need(value, message):
    if not value:
        raise ValueError("single4019 scalar-index API: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete original source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}


def exact_original_adapter_edit_annotations(prior_edits, current_edits):
    need(type(prior_edits) is list and type(current_edits) is list
         and len(prior_edits) == len(current_edits) == 3,
         "exactly three complete original and cumulative adapter edits")
    original_fields = {"role", "before", "after", "offset_in_current_before_bytes",
                       "offset_in_current_after_bytes"}
    annotated_fields = original_fields | {"before_identity", "after_identity"}
    identity_fields = {"blob_sha", "bytes", "sha256"}
    for original, annotated in zip(prior_edits, current_edits, strict=True):
        need(type(original) is dict and set(original) == original_fields
             and type(annotated) is dict and set(annotated) == annotated_fields,
             "exact five original fields and exactly two complete identity annotations")
        for field in ("role", "before", "after"):
            need(type(original[field]) is str and type(annotated[field]) is str,
                 "complete literal text and role remain strings")
        for field in ("offset_in_current_before_bytes", "offset_in_current_after_bytes"):
            need(type(original[field]) is int and original[field] >= 0
                 and type(annotated[field]) is int and annotated[field] >= 0,
                 "exact nonnegative integer byte offsets")
        for field in ("before_identity", "after_identity"):
            fact = annotated[field]
            need(type(fact) is dict and set(fact) == identity_fields
                 and type(fact["blob_sha"]) is str and type(fact["sha256"]) is str
                 and type(fact["bytes"]) is int and fact["bytes"] >= 0,
                 "closed complete literal identity annotation")
        expected = dict(original,
                        before_identity=identity(original["before"].encode("utf-8")),
                        after_identity=identity(original["after"].encode("utf-8")))
        need(annotated == expected,
             "every original field and both full UTF-8 literal identities match exactly")
    return True


def source_check(read, self_pin):
    need(self_pin["path"] == SELF_PATH, "exact new integration source path")
    own = read(self_pin)
    need(identity(own) == wanted(self_pin), "whole caller-bound new integration source")
    bodies = {role: read(pin) for role, pin in FIXED.items()}
    for role, raw in bodies.items():
        need(identity(raw) == wanted(FIXED[role]), "whole fixed integration source " + role)
        if FIXED[role]["path"].endswith(".py"):
            compile(raw, FIXED[role]["path"], "exec", dont_inherit=True, optimize=0)
    original = bodies["original_native_adapter"]
    retained = bodies["retained_scalar_native_adapter"]
    scoped = bodies["scalar_native_adapter"]
    replacements = (
        (b"len(self.empty_checks) == 5", b"len(self.empty_checks) == 4"),
        (b"all five actual complete original empty Owner checks",
         b"all four actual complete original empty Owner checks"),
    )
    current = original
    for old, new in replacements:
        need(current.count(old) == 1, "one exact original empty-proof population literal")
        current = current.replace(old, new, 1)
    need(current == retained, "whole retained scalar adapter differs only at the two explicit fixed count literals")
    for old, new in reversed(replacements):
        need(current.count(new) == 1, "one exact scalar empty-proof population inverse literal")
        current = current.replace(new, old, 1)
    need(current == original, "whole original164 native adapter restored")
    derivation = json.loads(bodies["owner_adapter_derivation"])
    need(derivation["schema"] == "heptatorch.f64-metadata-owner-preservation.native-adapter-provenance-derivation.v1"
         and derivation["status"] == "COMPLETE_SOURCE_ROUTES_PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and derivation["terminal_provenance_source"] == FIXED["terminal_provenance_source"]
         and derivation["original_full_Owner_snapshot_and_CAS_predicates_unchanged"] is True
         and derivation["original_request_frames_and_journal_predicates_unchanged"] is True
         and derivation["original_lifecycle_and_EOF_predicates_unchanged"] is True
         and derivation["checkpoint_read_or_drain_added"] is False
         and derivation["numerical_suites_or_comparators_changed"] is False
         and derivation["original_5_and_4_scalar_scopes_unchanged"] is True
         and all(derivation[key] is False for key in
                 ("actual_CPython", "actual_HIA_compiler", "actual_native", "actual_Torch",
                  "full_PyTorch_qualification")),
         "exact source-only Owner successor derivation preserves all original evidence predicates")
    rows = [row for row in derivation["rows"] if row["role"] == "scalar_index29"]
    need(len(derivation["rows"]) == 7 and len(rows) == 1,
         "one scalar29 route in the whole fixed seven-adapter derivation")
    route = rows[0]
    need(route["before"] == FIXED["retained_scalar_native_adapter"]
         and route["after"] == FIXED["scalar_native_adapter"]
         and route["profile"] == "public4019-f64-metadata-owner-candidate-v1"
         and route["whole_forward_inverse"] is True
         and route["original_Owner_bytes_length_live_CAS_journal_frames_EOF_predicates_unchanged"] is True
         and route["original_empty_collection_scope_unchanged"] is True
         and route["unchanged_method_count"] == 9
         and len(route["edits"]) == 5
         and [edit["role"] for edit in route["edits"]] ==
             ["complete-fixed-Owner-provenance-helper",
              "accurate-terminal-Owner-source-provenance",
              "strict-full-current-profile-and-three-Owner-identity-join",
              "complete-provenance-helper-with-exact-separator",
              "exact-fixed-runtime-profile-at-original-after-close-1"],
         "explicit retained count-only parent to exact current Owner-provenance successor")
    previous = bodies["previous_owner_scalar_native_adapter"]
    parent_derivation = json.loads(bodies["previous_owner_adapter_derivation"])
    parent_rows = [row for row in parent_derivation["rows"] if row["role"] == "scalar_index29"]
    need(parent_derivation["schema"] ==
             "heptatorch.scalar-index-owner-repair.native-adapter-provenance-derivation.v1"
         and parent_derivation["status"] == "COMPLETE_SOURCE_ROUTES_PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and len(parent_derivation["rows"]) == 7 and len(parent_rows) == 1
         and derivation["parent_adapter_derivation"] == FIXED["previous_owner_adapter_derivation"],
         "whole fixed c7 adapter derivation is retained as exact source ancestry")
    parent_route = parent_rows[0]
    need(route["original_three_edit_route_retained"] == parent_route
         and parent_route["before"] == FIXED["retained_scalar_native_adapter"]
         and parent_route["after"] == route["immediate_predecessor"] ==
             FIXED["previous_owner_scalar_native_adapter"]
         and parent_route["profile"] == "public4019-scalar-owner-repair-candidate-v1"
         and parent_route["whole_forward_inverse"] is True
         and exact_original_adapter_edit_annotations(parent_route["edits"], route["edits"][:3]) is True
         and route["immediate_predecessor_edits"] == route["edits"][3:]
         and len(route["immediate_predecessor_edits"]) == 2
         and route["immediate_predecessor_whole_forward_inverse"] is True
         and len(route["complete_immediate_predecessor_method_regions"]) == 9,
         "exact original three edits followed only by the two current complete provenance literals")
    helper = derivation["complete_shared_helper"].encode("utf-8")
    need(identity(helper) == derivation["complete_shared_helper_identity"] == route["complete_shared_helper"]
         and len(helper) == 2616
         and bodies["terminal_provenance_source"].count(helper) == 1
         and scoped.count(helper) == 1,
         "complete exact shared terminal provenance function in source module and actual scalar adapter")
    region = derivation["complete_shared_helper_region"].encode("utf-8")
    separator = derivation["complete_shared_helper_separator"].encode("utf-8")
    need(separator == b"\n" and identity(separator) == derivation["complete_shared_helper_separator_identity"]
         and len(region) == 2617 and region == helper + separator
         and identity(region) == derivation["complete_shared_helper_region_identity"]
         and bodies["terminal_provenance_source"].count(region) == scoped.count(region) == 1,
         "whole helper region has the exact fixed body and one literal separator byte")
    current = retained
    for ordinal, edit in enumerate(route["edits"]):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_before_bytes"]
        need(type(offset) is int and offset >= 0 and offset <= len(current)
             and edit["offset_in_current_after_bytes"] == offset
             and current.count(before) == 1
             and current[offset:offset + len(before)] == before,
             "one complete fixed current Owner-provenance literal")
        current = current[:offset] + after + current[offset + len(before):]
        if ordinal == 2:
            need(current == previous, "first three whole literals reproduce the complete fixed c7 adapter")
    need(current == scoped, "whole current scalar adapter has exactly five declared provenance edits")
    for ordinal, edit in enumerate(reversed(route["edits"])):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit["offset_in_current_after_bytes"]
        need(current.count(after) == 1 and current[offset:offset + len(after)] == after,
             "one exact complete Owner-provenance inverse literal")
        current = current[:offset] + before + current[offset + len(after):]
        if ordinal == 1:
            need(current == previous, "inverse current two literals restore the complete fixed c7 adapter")
    need(current == retained, "whole retained count-only scalar adapter restored after provenance inverse")
    for before, after in reversed(replacements):
        need(current.count(after) == 1, "one exact inherited empty-proof inverse after Owner inverse")
        current = current.replace(after, before, 1)
    need(current == original, "both explicit routes restore the entire original164 adapter")
    plan = json.loads(bodies["scalar_plan"])
    original_plan = json.loads(bodies["original_plan"])
    need(plan["paired_case_count"] == len(plan["paired_cases"]) == PAIRED_CASES
         and len(plan["native_only_controls"]) == NATIVE_CONTROLS
         and plan["native_empty_owner_proofs_per_execution"] == NATIVE_EMPTY_PROOFS
         and plan["original_164_plan"] == FIXED["original_plan"]
         and plan["original_164_cases_and_comparisons_unchanged"] is True
         and original_plan["paired_case_count"] == len(original_plan["paired_cases"]) == 164
         and plan["whole_case_comparisons_across_two_cold_native_executions"] == 58
         and original_plan["whole_case_comparisons_across_two_cold_native_executions"] == 328,
         "the complete additional29 population preserves the entire separate original164")
    need(plan["same_Owner_actual_scope"] is True
         and plan["separate_Owner_lock_order_source_only"] is True
         and plan["actual_execution_here"] is False
         and plan["full_schema_qualification"] is False,
         "source route grants no actual numerical or complete schema qualification")
    return dict(schema="heptatorch.f64-metadata-owner-preservation.scalar-api-source-route.v1",
                status="PASS_COMPLETE_SOURCE_ROUTE_ONLY", integration=self_pin,
                complete_fixed_inputs=FIXED, full_adapter_forward_inverse=True,
                original_164_adapter_changed=False, scalar_adapter_only_empty_count_changed=False,
                retained_scalar_adapter_only_empty_count_changed=True,
                original_count_only_route_full_forward_inverse=True,
                current_owner_provenance_route_full_forward_inverse=True,
                previous_owner_provenance_route_full_forward_inverse=True,
                immediate_F64_owner_route_full_forward_inverse=True,
                complete_shared_owner_provenance_region=identity(region),
                exact_helper_separator_identity=identity(separator),
                helper_source_normalization_performed=False,
                current_scalar_adapter_changes_include_owner_provenance=True,
                complete_shared_owner_provenance_helper=identity(helper),
                original_Owner_snapshot_CAS_journal_frame_lifecycle_predicates_unchanged=True,
                current_owner_source_unchanged=False,
                paired_cases=PAIRED_CASES, native_controls=NATIVE_CONTROLS,
                native_empty_proofs=NATIVE_EMPTY_PROOFS, native_admission_owned_by_caller=True,
                actual_native=False, actual_Torch=False, numerical_qualification_claimed=False)


def load(repository, base, self_pin):
    root = Path(repository).absolute()
    need(root.resolve(strict=True) == root and root / SELF_PATH == Path(__file__).absolute()
         and Path(base.__file__).absolute() == root / FIXED["physical_common"]["path"],
         "canonical complete source repository and original physical helper")
    inputs = base.Inputs()
    def read(pin):
        path = base.relative(root, pin["path"])
        raw = inputs.read(path, pin)
        need(identity(raw) == wanted(pin), "all three complete fixed source identities")
        return raw
    source = source_check(read, self_pin)
    modules = {}
    for role in ("original_driver", "scalar_native_adapter", "scalar_suite", "serialized_return"):
        pin = FIXED[role]
        modules[role] = inputs.module(root / pin["path"], pin, "scalar4019_" + role)
    plan = base.decode(read(FIXED["scalar_plan"]))
    modules["scalar_suite"].validate_plan(plan)
    need(callable(modules["original_driver"].TorchAPI)
         and callable(modules["scalar_native_adapter"].NativeAPI)
         and callable(modules["scalar_suite"].run_scalar_index_suite)
         and callable(modules["scalar_suite"].validate_scalar_index_suite)
         and callable(modules["scalar_suite"].compare_scalar_index_suites)
         and callable(modules["serialized_return"].verify_serialized_return),
         "complete actual original API, suite, comparator and byte retention interfaces")
    return dict(repository=root, base=base, inputs=inputs, modules=modules,
                plan=plan, source=source, complete_initial_source_readback=inputs.recheck())


def fresh(output):
    output = Path(output).absolute()
    need(output.resolve() == output and not output.exists() and not output.is_symlink(),
         "fresh isolated supplemental output; original164 output cannot be reused")
    output.mkdir(parents=True, exist_ok=False)
    return output


def native(binding, output, runtime, observer):
    output = fresh(output)
    api = binding["modules"]["scalar_native_adapter"].NativeAPI(
        binding["base"], output / "native-adapter", runtime, observer)
    return dict(binding=binding, output=output, api=api, backend="native",
                suite_entered=False, after_close_returned=False, returned=None,
                original_164_API_reused=False)


def reference(binding, output, torch):
    need(torch.__version__ == FIXED_REFERENCE["version"]
         and torch.version.git_version == FIXED_REFERENCE["wheel_source_commit"],
         "the caller's actual fixed wheel version and built source commit")
    output = fresh(output)
    api_output = output / "torch-api"
    api_output.mkdir(exist_ok=False)
    api = binding["modules"]["original_driver"].TorchAPI(binding["base"], api_output, torch)
    return dict(binding=binding, output=output, api=api, backend="torch",
                suite_entered=False, after_close_returned=False, returned=None,
                original_164_API_reused=False)


def run(state):
    binding, api, output = state["binding"], state["api"], state["output"]
    base, hook = binding["base"], binding["modules"]["scalar_suite"]
    native_side = state["backend"] == "native"
    expected_type = (binding["modules"]["scalar_native_adapter"].NativeAPI if native_side
                     else binding["modules"]["original_driver"].TorchAPI)
    need(not state["suite_entered"] and state["returned"] is None
         and state["backend"] in ("native", "torch") and type(api) is expected_type
         and api.base is base and api.side == state["backend"]
         and state["original_164_API_reused"] is False,
         "one fresh actual original API for the independent29 hook")
    report = dict(schema="heptatorch.public4019-reductions-union.scalar-api-stage.v1",
                  status="ENTERED", backend=state["backend"], source=binding["source"],
                  actual_native=native_side, actual_Torch=not native_side,
                  native_admission_owned_by_caller=True, private_boundary_owned_by_caller=True,
                  original_Runtime_close_owned_by_caller=True,
                  original_164_suite_or_API_replaced=False, original_164_progress_modified=False,
                  Tensor_methods_simulated=False, full_schema_qualification=False,
                  full_PyTorch_qualification=False, complete_retention_errors=[])
    primary, returned = None, None
    try:
        state["suite_entered"] = True
        returned = hook.run_scalar_index_suite(api)
        hook.validate_scalar_index_suite(returned, binding["plan"])
        need(returned["backend"] == state["backend"], "complete returned actual backend")
        report["status"] = ("PASS_ACTUAL_SCALAR_SUITE_PENDING_ORIGINAL_CLOSE" if native_side
                            else "PASS_ACTUAL_SCALAR_SUITE_PENDING_PRIVATE_FINISH")
    except BaseException as error:
        primary = error
        returned = getattr(error, "complete_suite_report", None)
        report["status"] = "FAIL_ACTUAL_SCALAR_SUITE"
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
                                         traceback="".join(traceback.format_exception(error)),
                                         notes=list(getattr(error, "__notes__", ())))
    finally:
        state["returned"] = returned
        errors = []
        def retain(stage, operation):
            try:
                operation()
            except BaseException as error:
                errors.append((stage, error))
                if primary is not None:
                    primary.add_note("scalar-index " + stage + " also failed: " + repr(error))
        if returned is not None:
            def suite_return():
                expected = base.encode(returned)
                fact = base.write(output / "suite-report.json", returned)
                saved, actual = base.whole(output / "suite-report.json")
                value = binding["modules"]["serialized_return"].verify_serialized_return(
                    base, expected, saved, actual, fact, returned)
                state["complete_suite_report"] = dict(fact=fact, value=value)
                report["complete_suite_report"] = fact
            retain("whole-original-suite-return", suite_return)
            def progress_return():
                expected = base.encode(returned)
                path = api.output / "suite-progress.json"
                saved, fact = base.whole(path)
                retained, actual = base.whole(path, fact["identity"])
                need(retained == saved, "whole original progress bytes remain unchanged")
                value = binding["modules"]["serialized_return"].verify_serialized_return(
                    base, expected, retained, actual, fact, returned)
                state["complete_suite_progress"] = dict(fact=fact, value=value)
                report["complete_suite_progress"] = fact
            retain("whole-original-suite-progress", progress_return)
        def recheck():
            report["complete_fixed_source_readback"] = binding["inputs"].recheck()
        retain("complete-original-and-integration-source-readback", recheck)
        report["primary_present"] = primary is not None
        report["complete_retention_errors"] = [
            dict(stage=stage, type=type(error).__name__, message=str(error),
                 traceback="".join(traceback.format_exception(error))) for stage, error in errors]
        if errors and primary is None:
            report["status"] = "FAIL_COMPLETE_SCALAR_RETENTION"
        state["complete_stage_report"] = dict(
            value=report, fact=base.write(output / "suite-stage-report.json", report))
    if primary is not None:
        primary.complete_scalar_index_stage = report
        raise primary
    if errors:
        raise errors[0][1]
    return state["complete_suite_report"]


def after_close(state):
    need(state["backend"] == "native" and state["suite_entered"]
         and not state["after_close_returned"], "one original readback after this actual native hook")
    binding, api = state["binding"], state["api"]
    result = api.verify_after_close()
    need(len(result["complete_empty_Owner_checks"]) == NATIVE_EMPTY_PROOFS
         and result["status"] == "PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK",
         "the complete original terminal/process/Owner checks and exactly four supplemental empty proofs")
    result_sources = binding["inputs"].recheck()
    state["after_close_returned"] = True
    state["complete_original_native_readback"] = result
    return dict(complete_original_native_readback=result,
                complete_fixed_source_readback=result_sources,
                original_164_readback_replaced=False, original_Runtime_overridden=False,
                actual_native=True, actual_Torch=False, full_schema_qualification=False)


def source_readback(binding):
    return binding["inputs"].recheck()


def compare(binding, native_report, reference_report, output):
    base = binding["base"]
    result = binding["modules"]["scalar_suite"].compare_scalar_index_suites(
        native_report, reference_report, base)
    need(len(result["comparisons"]) == PAIRED_CASES
         and result["original_164_comparison_replaced"] is False
         and result["full_schema_qualification"] is False,
         "all29 exact original encoded comparisons remain separate from original164")
    expected = base.encode(result)
    path = Path(output).absolute()
    fact = base.write(path, result)
    saved, actual = base.whole(path)
    value = binding["modules"]["serialized_return"].verify_serialized_return(
        base, expected, saved, actual, fact, result)
    return dict(fact=fact, value=value, complete_fixed_source_readback=binding["inputs"].recheck())

# The original FIXED/source_check/load remain exact historical F64 source APIs.
# Current native callers explicitly select load_current; all original numeric,
# close, serialization and comparison functions above remain unchanged.
CURRENT_FIXED = json.loads("{\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_driver\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py\",\"blob_sha\":\"55079e3768e01b9c362895c325a4bf1f966821a6\",\"bytes\":57391,\"sha256\":\"819ca004b86db4f203f48bd4c99b8eacf309792b5ae5945d3935d51f41c68be9\"},\"original_native_adapter\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"5832c042f1f302dc7c99a5f820256e0cd4cc2652\",\"bytes\":20285,\"sha256\":\"ecf024f21e4209501f5073e325b3c081cc25dc17053887ffc0020240acf81093\"},\"scalar_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/scalar_index_suite.py\",\"blob_sha\":\"c1889cc94e912bab65b599569aaf536e547df589\",\"bytes\":18969,\"sha256\":\"310cfb009be935c44fd8c3a30d2773515a173305a8c7717b400f931341aebb18\"},\"scalar_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/cases.json\",\"blob_sha\":\"caaf2e73030241933d28c938896e539f5992b1af\",\"bytes\":14767,\"sha256\":\"d081dd77420572b1127b3e2919249e0fc0439a841c65c38b3f15a81d2e814760\"},\"original_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},\"original_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},\"serialized_return\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"retained_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"22a63580fd54643eca3a247da2225f886969ceab\",\"bytes\":608637,\"sha256\":\"29f366d71d924ba3b51bc13fc7874b2aae4b7ec3a8f6fc020c0b43406e4e4ece\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"},\"previous_owner_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"},\"previous_owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"e8d303ae7482e25822bb081ac1a6adb33d24f955\",\"bytes\":79510,\"sha256\":\"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8\"},\"previous_f64_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"previous_f64_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"dc38f8a75c7ce9fb4334e02229ce0bf990d79ba0\",\"bytes\":290720,\"sha256\":\"47a22598aa2e6f406f2e64e44e7abb2d0f355b946317224789309b804427656a\"},\"current_adapter_method_regions\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/adapter-direct-method-regions.json\",\"blob_sha\":\"f6b86f1c3446467cc2d884ba1b2ade39223c461e\",\"bytes\":49337,\"sha256\":\"565008e1d9f5bfd08f1e3f911b14b0e63961f826f5a6b7c495f01c5e49339250\"},\"current_adapter_direct_routes\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/complete-current-adapter-routes.json\",\"blob_sha\":\"aff0c2ee52cc743916392aaf6ec3476dc70b5f9b\",\"bytes\":65748,\"sha256\":\"a63eaf8aef40e287f7b575b07ac09ba9dad95c697cb3838e4310e2de20ced60a\"},\"current_owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"current_owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"current_complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"current_public_runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/candidate-tensors.py\",\"blob_sha\":\"bc66f058a47a8b75a61bcb9ce07722b0df4033e3\",\"bytes\":151164,\"sha256\":\"4ad67bc74501302e15486f33ff7201829c0b5a9eeb48a53270551dac33c0e668\"},\"current_public_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"}}")

def source_check_current(read, self_pin):
    original_report = source_check(read, self_pin)
    need(original_report["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY"
         and original_report["complete_fixed_inputs"] == FIXED
         and original_report["integration"] == self_pin
         and original_report["actual_native"] is False
         and original_report["actual_Torch"] is False,
         "the complete original F64 source route is executed and retained in its original scope")
    bodies = {}
    for role, pin in CURRENT_FIXED.items():
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["path"]) is str and pin["path"]
             and type(pin["bytes"]) is int and pin["bytes"] > 0
             and type(pin["blob_sha"]) is str and len(pin["blob_sha"]) == 40
             and type(pin["sha256"]) is str and len(pin["sha256"]) == 64,
             "closed complete current scalar source pin " + role)
        body = read(pin)
        need(type(body) is bytes and identity(body) == wanted(pin),
             "whole three identities for current scalar binding " + role)
        if pin["path"].endswith(".py"):
            compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
        bodies[role] = body
    before = bodies["previous_f64_scalar_native_adapter"]
    after = bodies["scalar_native_adapter"]
    original_derivation = json.loads(bodies["previous_f64_adapter_derivation"])
    derivation = json.loads(bodies["owner_adapter_derivation"])
    method_regions = json.loads(bodies["current_adapter_method_regions"])
    direct_routes = json.loads(bodies["current_adapter_direct_routes"])
    need(derivation["schema"] == "heptatorch.float32-metadata-owner-preservation.complete-native-adapters.v1"
         and derivation["status"] == "COMPLETE_SOURCE_ROUTES_PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and derivation["parent_adapter_derivation"] == CURRENT_FIXED["previous_f64_adapter_derivation"]
         and derivation["terminal_provenance_source"] == CURRENT_FIXED["terminal_provenance_source"]
         and derivation["current_complete_method_regions"] == CURRENT_FIXED["current_adapter_method_regions"]
         and derivation["current_direct_adapter_routes"] == CURRENT_FIXED["current_adapter_direct_routes"]
         and derivation["original_full_Owner_snapshot_and_CAS_predicates_unchanged"] is True
         and derivation["original_request_frames_and_journal_predicates_unchanged"] is True
         and derivation["original_lifecycle_and_EOF_predicates_unchanged"] is True
         and derivation["checkpoint_read_or_drain_added"] is False
         and derivation["numerical_suites_or_comparators_changed"] is False
         and derivation["original_5_and_4_scalar_scopes_unchanged"] is True
         and all(derivation[key] is False for key in
                 ("actual_CPython", "actual_HIA_compiler", "actual_native", "actual_Torch",
                  "full_PyTorch_qualification")),
         "fixed current complete source derivation cannot transfer native or numerical qualification")
    def select(value):
        rows = [row for row in value["rows"] if row["role"] == "scalar_index29"]
        need(len(value["rows"]) == 7 and len(rows) == 1, "one scalar29 in the exact complete seven rows")
        return rows[0]
    prior, route, methods, direct = (select(value) for value in
                                    (original_derivation, derivation, method_regions, direct_routes))
    need(prior["after"] == route["immediate_predecessor"] == methods["before"] == direct["before"]
         == CURRENT_FIXED["previous_f64_scalar_native_adapter"]
         and route["after"] == methods["after"] == direct["after"] == CURRENT_FIXED["scalar_native_adapter"]
         and route["before"] == FIXED["retained_scalar_native_adapter"]
         and route["complete_previous_f64_route"] == prior
         and route["original_five_edit_F64_route_retained"] is True
         and route["profile"] == "public4019-float32-metadata-owner-candidate-v1"
         and route["whole_forward_inverse"] is True
         and route["immediate_predecessor_whole_forward_inverse"] is True
         and route["original_Owner_bytes_length_live_CAS_journal_frames_EOF_predicates_unchanged"] is True
         and route["original_empty_collection_scope_unchanged"] is True
         and route["edits"][:5] == prior["edits"]
         and route["edits"][5:] == route["immediate_predecessor_edits"]
         and len(route["edits"]) == 8 and len(route["immediate_predecessor_edits"]) == 3,
         "complete original five edits and exactly three fixed current adapter bindings")
    current = before
    for edit in route["immediate_predecessor_edits"]:
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and at >= 0 and edit["offset_in_current_after_bytes"] == at
             and current.count(old) == 1 and current[at:at + len(old)] == old,
             "one whole current scalar adapter literal")
        current = current[:at] + new + current[at + len(old):]
    need(current == after, "complete F64-to-float32 scalar adapter forward")
    for edit in reversed(route["immediate_predecessor_edits"]):
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        at = edit["offset_in_current_after_bytes"]
        need(current.count(new) == 1 and current[at:at + len(new)] == new,
             "one whole current scalar adapter inverse")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete current inverse restores original F64 adapter")
    unchanged = []
    for method in methods["complete_methods"]:
        left, right = method["before"], method["after"]
        begin, finish = method["before_offset_bytes"], method["after_offset_bytes"]
        need(type(begin) is int and begin >= 0 and type(finish) is int and finish >= 0
             and type(left["bytes"]) is int and type(right["bytes"]) is int
             and left["bytes"] > 0 and right["bytes"] > 0,
             "typed complete scalar method interval")
        old = before[begin:begin + left["bytes"]]
        new = after[finish:finish + right["bytes"]]
        need(identity(old) == left and identity(new) == right
             and type(method["whole_equal"]) is bool and method["whole_equal"] == (old == new),
             "all bytes of each fixed original/current scalar method")
        if old == new:
            unchanged.append(method["name"])
    need(methods["complete_method_count"] == len(methods["complete_methods"]) == 10
         and methods["complete_unchanged_method_count"] == len(unchanged) == 9
         and methods["changed_complete_method_names"] == ["verify_after_close"]
         and route["complete_immediate_predecessor_method_regions"] == methods["complete_methods"],
         "all nine numerical and Owner methods unchanged; one close profile binding changed")
    helper = derivation["complete_shared_helper"].encode("utf-8")
    region = derivation["complete_shared_helper_region"].encode("utf-8")
    separator = derivation["complete_shared_helper_separator"].encode("utf-8")
    need(len(helper) == 2644 and len(region) == 2645 and separator == b"\n"
         and region == helper + separator
         and identity(helper) == derivation["complete_shared_helper_identity"] == route["complete_shared_helper"]
         and identity(region) == derivation["complete_shared_helper_region_identity"]
         and identity(separator) == derivation["complete_shared_helper_separator_identity"]
         and bodies["terminal_provenance_source"].count(region) == after.count(region) == 1,
         "complete fixed current terminal provenance helper plus exact separator")
    owner = json.loads(bodies["current_owner_component"])
    fixture = json.loads(bodies["current_public_fixture"])
    need(owner["candidate_owner"] == CURRENT_FIXED["current_owner_source"]
         and owner["complete_unit_inputs"] == CURRENT_FIXED["current_complete_units"]
         and fixture["owner_source"] == CURRENT_FIXED["current_owner_source"]
         and fixture["owner_component"] == CURRENT_FIXED["current_owner_component"]
         and fixture["complete_core_unit_inputs"] == CURRENT_FIXED["current_complete_units"]
         and fixture["programs"]["runtime_candidate"] == CURRENT_FIXED["current_public_runtime"]
         and owner["normal_native_expected_relocations_per_cold"] == 31889
         and owner["original_owner_probe_expected_relocations_per_cold"] == 31896
         and owner["public_probe_expected_relocations_per_cold"] == 31896
         and owner["strict_global_relocation_limit"] == 32768,
         "scalar current Runtime joins the exact current Owner and complete64 build")
    return dict(schema="heptatorch.float32-metadata-owner-preservation.scalar-api-source-route.v1",
        status="PASS_COMPLETE_SOURCE_ROUTE_ONLY", integration=self_pin,
        complete_original_F64_SOURCE_route=original_report,
        complete_fixed_inputs=CURRENT_FIXED, original_ancestry_fixed_inputs=FIXED,
        full_adapter_forward_inverse=True, immediate_float32_owner_route_full_forward_inverse=True,
        original_F64_route_preserved_and_reexecuted=True, retained_original_adapter_edits=5,
        current_adapter_literal_edits=3, complete_current_method_regions=methods,
        complete_shared_owner_provenance_helper=identity(helper),
        complete_shared_owner_provenance_region=identity(region),
        exact_helper_separator_identity=identity(separator), helper_source_normalization_performed=False,
        original_Owner_snapshot_CAS_journal_frame_lifecycle_predicates_unchanged=True,
        current_owner_source_unchanged=False, paired_cases=PAIRED_CASES,
        native_controls=NATIVE_CONTROLS, native_empty_proofs=NATIVE_EMPTY_PROOFS,
        native_admission_owned_by_caller=True, actual_native=False, actual_Torch=False,
        numerical_qualification_claimed=False)


def load_current(repository, base, self_pin):
    root = Path(repository).absolute()
    need(root.resolve(strict=True) == root and root / SELF_PATH == Path(__file__).absolute()
         and Path(base.__file__).absolute() == root / CURRENT_FIXED["physical_common"]["path"],
         "canonical complete source repository and original physical helper")
    inputs = base.Inputs()
    def read(pin):
        path = base.relative(root, pin["path"])
        raw = inputs.read(path, pin)
        need(identity(raw) == wanted(pin), "all three complete fixed source identities")
        return raw
    source = source_check_current(read, self_pin)
    modules = {}
    for role in ("original_driver", "scalar_native_adapter", "scalar_suite", "serialized_return"):
        pin = CURRENT_FIXED[role]
        modules[role] = inputs.module(root / pin["path"], pin, "scalar4019_" + role)
    plan = base.decode(read(CURRENT_FIXED["scalar_plan"]))
    modules["scalar_suite"].validate_plan(plan)
    need(callable(modules["original_driver"].TorchAPI)
         and callable(modules["scalar_native_adapter"].NativeAPI)
         and callable(modules["scalar_suite"].run_scalar_index_suite)
         and callable(modules["scalar_suite"].validate_scalar_index_suite)
         and callable(modules["scalar_suite"].compare_scalar_index_suites)
         and callable(modules["serialized_return"].verify_serialized_return),
         "complete actual original API, suite, comparator and byte retention interfaces")
    return dict(repository=root, base=base, inputs=inputs, modules=modules,
                plan=plan, source=source, complete_initial_source_readback=inputs.recheck())


