
def check_scalar_profile(package, public):
    source = C.decode(package["heptatorch/profiles/training-source-spec.json"])
    profile = source["f64_mse_scalar_broadcast"]
    C.need(profile == public["f64_mse_scalar_broadcast"]
           and profile["schema"] == "heptatorch.f64-mse.scalar-broadcast-profile.v1"
           and profile["source"] == public["candidate_source"]
           and profile["function_component"] == literal_assignment(
               package["heptatorch/tensors.py"], "_MSE_SCALAR_BROADCAST_COMPONENT")
           and profile["profile_id"] == "x86-avx2-f64-mse-scalar-broadcast-ilp4-serial-v1"
           and profile["effective_sum_lanes"] == 4 and profile["reference_threads"] == 1
           and profile["dtype_code"] == 4 and profile["dtype_width"] == 8
           and profile["ranks"] == [0, 1, 2, 3, 4]
           and profile["contiguous"] is True and profile["max_numel"] == 16777216
           and profile["opcodes"] == {"mean": 16, "none_sum": 60121}
           and profile["node_kind"] == 63292
           and profile["node_modes"] == {"mean": 0, "none": 1, "sum": 2}
           and profile["scalar_gradient"] == "direct-expanded-MSE-gradient-then-fixed-sum"
           and profile["public_wire_lane_argument"] is False,
           "SCALAR_BROADCAST_EXACT_COMPILED_PROFILE")
    C.need(source["scope"] == public["scope"], "whole new scalar scope matches Spec")
    return {"complete_profile": profile, "Python_tensor_arithmetic": False,
            "general_nonscalar_broadcasting": False, "actual_native": False,
            "actual_Torch": False, "qualification_granted": False}


def scalar_profile_controls(package, public):
    import copy
    import json
    original = C.decode(package["heptatorch/profiles/training-source-spec.json"])
    rows = []
    for label, mutate in (
            ("scalar-profile-stale-source", lambda value: value["f64_mse_scalar_broadcast"].update(source=SOURCE)),
            ("scalar-profile-wrong-node-modes", lambda value: value["f64_mse_scalar_broadcast"].update(
                node_modes={"mean": 1, "none": 0, "sum": 2}))):
        spec = copy.deepcopy(original)
        mutate(spec)
        candidate = dict(package)
        candidate["heptatorch/profiles/training-source-spec.json"] = (
            json.dumps(spec, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        try:
            check_scalar_profile(candidate, public)
        except ValueError as error:
            C.need(str(error) == "Unified training source: SCALAR_BROADCAST_EXACT_COMPILED_PROFILE",
                   "exact scalar profile predicate refuses the substituted declaration")
            rows.append({"label": label, "classification": "EXPLICIT_NON_NATIVE_SOURCE",
                         "complete_error": str(error), "refused": True,
                         "Runtime_or_admit_executed": False})
        else:
            raise ValueError("missing scalar profile refusal: " + label)
    return rows


def check(args):
    public, inputs = C.sources(args.contract_sha256)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "new complete scalar public SOURCE output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.public-installation-source.v1", "status": "FAIL",
              "actual_Python_SOURCE": True, "actual_compiler": False, "actual_native": False,
              "actual_Torch": False, "actual_Owner_started": False, "installation_executed": False,
              "native_qualification_granted": False, "old_image_qualification_transferred": False,
              "full_training_qualified": False}
    primary = None
    try:
        packet = C.decode(read(inputs, public["scalar_identity_successor"]))
        ancestor, historical, backing, redirects = load_scalar_ancestor(inputs, public, packet)
        parent_output = output / "complete-parent-loan-public-source"
        report["parent_loan_SOURCE_attempted"] = {
            "complete_original_contract": packet["parent_public_contract"],
            "complete_original_checker": public["scalar_original_afterimages"][
                TESTS + "/check_installation_source.py"],
            "entry": "check_original_loan", "output": str(parent_output), "returned": False,
            "history_adapter_executes_modules": False}
        original_return = check_original_loan(types.SimpleNamespace(
            output=parent_output, contract_identity=packet["parent_public_contract"]["original"]),
            ancestor, historical, backing)
        report["parent_loan_SOURCE_attempted"]["returned"] = True
        original_return_raw = C.encode(original_return)
        report["complete_parent_loan_original_return_before_persistence"] = {
            "identity": C.identity(original_return_raw),
            "complete_utf8": original_return_raw.decode("utf-8")}
        original_path = output / "complete-parent-loan-original-return.json"
        report["complete_parent_loan_original_return"] = {
            "path": str(original_path), "identity": C.identity(original_return_raw)}
        C.write_bytes(original_path, original_return_raw)
        del report["complete_parent_loan_original_return_before_persistence"]
        saved_path = parent_output / "source.json"
        saved_raw = backing.read(saved_path)
        C.decode(saved_raw)
        report["complete_parent_loan_SOURCE_report"] = {
            "path": str(saved_path), "identity": C.identity(saved_raw)}
        C.need(saved_raw == original_return_raw, "whole original encoded loan SOURCE return equals saved report")
        frozen_return = C.decode(original_return_raw)
        C.need(frozen_return["status"] == "PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY"
               and frozen_return["source"] == ancestor["candidate_source"]
               and frozen_return["native_qualification_granted"] is False
               and frozen_return["actual_native"] is False,
               "complete original loan SOURCE succeeded without image qualification")
        report["parent_original_return_equals_complete_saved_report"] = True
        derivations = replay_scalar_identity_successor(inputs, public, packet, ancestor, historical)
        mapping = C.decode(read(inputs, public["source_native_consumer_map"]))
        source = C.decode(read(inputs, public["source_contract"]))
        parent = C.decode(read(inputs, public["parent_SOURCE_gate"]["contract"]))
        package = {name: read(inputs, pin) for name, pin in public["installed_package"].items()}
        native = C.decode(package["heptatorch/profiles/training-native-source-contract.json"])
        validate_scalar(public, parent, mapping, source, native)
        compiled = []
        for path, pin in public["production_files"].items():
            if path.endswith(".py"):
                raw = read(inputs, pin)
                compile(raw, str(C.relative(ROOT, path)), "exec", dont_inherit=True, optimize=0)
                compiled.append({"path": path, "identity": C.identity(raw)})
        C.need(len(compiled) == 23, "all current20 package Python plus installer/common/checker compiled")
        binding = check_scalar_bindings(package, public, native)
        scalar_profile = check_scalar_profile(package, public)
        installer_raw = read(inputs, public["production_files"][PUBLIC + "/install.py"])
        report["complete_installer_native_path"] = check_installer_native_path(installer_raw, public)
        report["complete_installer_path_refusal"] = installer_native_path_controls(installer_raw, public, ancestor)
        current_refusals = scalar_binding_controls(package, public, native, ancestor)
        profile_refusals = scalar_profile_controls(package, public)
        report.update(
            status="PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY",
            source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json")),
            source=public["candidate_source"], source_population=public["source_population"],
            probe_population=public["qualification_only_counts"],
            complete_compiled_sources=compiled, complete_scalar_identity_successor=derivations,
            complete_scalar_binding_checks=binding, complete_scalar_profile=scalar_profile,
            complete_scalar_binding_refusals=current_refusals,
            complete_scalar_profile_refusals=profile_refusals,
            complete_historical_source_reads=redirects,
            complete_historical_inputs_after=backing.recheck(),
            preserved_parent_obligations=public["preserved_parent_obligations"],
            new_image_actual_gates_pending=True, complete_inputs_after=inputs.recheck())
        return report
    except BaseException as error:
        primary = error
        report["complete_error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "source.json", report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("complete scalar public SOURCE report persistence also failed: " + repr(secondary))
            else:
                raise

