#!/usr/bin/env python3
"""Actual finite public any/all collector behind the complete current source/build gate.

All original numerical, Owner, error and supervision bodies remain. The static
composition starts unadmitted; only the actual same-job whole prerequisite
can bind it for this process. SOURCE remains a separate unadmitted code check.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/"
EXECUTION_INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/native-execution-input.json"
CURRENT_ACTIVATION = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/activation_guard.py","blob_sha":"8ec657af215da75672a1805443c61948326ecef5","bytes":36631,"sha256":"14ec3db3a797558085734ea6f47240fa29bf2b6d1a8e4f66afc24e5f7dcd534b"}''')
CURRENT_CONTEXT = None
CURRENT_PREREQUISITE = None
CURRENT_CONTEXT_PROOF = None
CURRENT_CONTEXT_FLOW = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/context_flow.py","blob_sha":"d96e823665a364a2328a0e8ac39d1b0fd0857939","bytes":19583,"sha256":"6bfc4d18f21bfb4a23ae5e77c5688c772437578fbbb6ba2f1d36c8ad09499c8f"}''')
PARENT = json.loads(r'''{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/driver.py","blob_sha":"541787e82e4103c3467fb2c28f5e7843780e2551","bytes":108657,"sha256":"20a88f1a5d5d0bba74e8b5cb329a276aba307efb76e94ba3572b8e130cf591e2"}''')
SOURCE = None
PROFILE = "public4019-logical-reductions-complete-owner-v1"
ADMITTED_COMPOSITION = None
OPERATIONS = {"any":118,"all":119}
FAMILIES = ("logical147","public_f64_192","half264","public_parser")


def bind_current_activation(args):
    """Create a live composition only from the full current same-job prerequisite."""
    global ADMITTED_COMPOSITION, SOURCE, CURRENT_CONTEXT, CURRENT_PREREQUISITE, CURRENT_CONTEXT_PROOF
    need(ADMITTED_COMPOSITION is None and SOURCE is None
         and CURRENT_CONTEXT is None and CURRENT_PREREQUISITE is None and CURRENT_CONTEXT_PROOF is None,
         "one fresh actual process-native composition admission")
    root = args.repository.absolute()
    path = root / EXECUTION_INPUT_PATH
    raw = path.read_bytes()
    pin = dict(path=EXECUTION_INPUT_PATH, **identity(raw))
    need(pin["sha256"] == args.native_execution_input_sha256 and fixed(root, pin)[1] == raw,
         "whole caller-bound current execution declaration")
    config = decode(raw)
    flow = module(root, CURRENT_CONTEXT_FLOW, "whole_current_finite_context_flow")
    if args.mode == "collect":
        request_pin, context_proof = flow.create_collect_context(args, pin, config)
    else:
        request_pin, context_proof = flow.child_context(args)
    context = dict(schema="heptatorch.public-logical.current-native-context.v1",
                   execution_input=pin, supervised_context=request_pin)
    activation = module(root, CURRENT_ACTIVATION, "complete_current_logical_native_prerequisite")
    reference = args.mode == "child" and args.backend == "torch"
    prerequisite = activation.require_current_native_context(context, reference_only=reference)
    config = decode(raw)
    need(prerequisite["execution_input"]["identity"] == identity(raw)
         and prerequisite["context"]["roots"]["canonical"] == str(root)
         and prerequisite["composition"] == config["composition"]
         and prerequisite["reference_child_only"] is reference
         and config["activation_guard"] == CURRENT_ACTIVATION
         and config["numeric_driver"]["path"] == PREFIX + "driver.py"
         and fixed(root, config["numeric_driver"])[1] == Path(__file__).resolve(strict=True).read_bytes(),
         "whole actual current driver and source/build prerequisite")
    numeric_pin = config["numeric_fixtures"][args.operation + "/" + args.family]
    need(numeric_pin["path"] == PREFIX + args.operation + "/" + args.family + "/fixture-input.json"
         and numeric_pin["sha256"] == args.fixture_sha256,
         "one exact current family input from the final execution declaration")
    built = prerequisite["current_common_build"]
    for name, wanted in (("native_repository", built["native_repository"]),
                         ("build", built["build_root"]), ("source", built["source"]),
                         ("base_source", built["base_source"]),
                         ("original_native", built["original_native_contract"]["path"])):
        need(str(getattr(args, name).absolute()) == wanted,
             "every parent and child exact shared native path " + name)
    need(args.active_native_sha256 == built["active_native_sha256"],
         "every parent and child exact active original contract identity")
    if args.mode == "collect":
        need(str(args.admission_source_report.absolute()) ==
             prerequisite["canonical_source"]["complete_original_report"]["path"],
             "exact current canonical SOURCE report consumed by the original f58 function")
    CURRENT_CONTEXT = copy.deepcopy(context)
    CURRENT_CONTEXT_PROOF = copy.deepcopy(context_proof)
    CURRENT_PREREQUISITE = prerequisite
    ADMITTED_COMPOSITION = copy.deepcopy(prerequisite["composition"])
    SOURCE = copy.deepcopy(prerequisite["canonical_fixture"])
    return copy.deepcopy(prerequisite)


def admitted():
    need(type(ADMITTED_COMPOSITION) is dict,
         "HELD: no complete logical frontend/profile/Owner composition is admitted")
    return copy.deepcopy(ADMITTED_COMPOSITION)


def need(value,message):
    if not value:
        raise ValueError("tensor frontend reference: "+message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical fixed source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw


def module(root,pin,name,register=False):
    path,raw=fixed(root,pin)
    need(name not in sys.modules,"fresh source module")
    value=types.ModuleType(name)
    value.__file__=str(path)
    if register:
        sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return value


def complete_error(error):
    return dict(type_module=type(error).__module__,type=type(error).__name__,
        message=str(error),traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))


def fresh(path):
    path=path.absolute()
    need(path.resolve()==path and not path.exists(),"fresh canonical output")
    path.mkdir(parents=True)
    return path


def decode(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"no duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON "+value)))



def original(root):
    return module(root, PARENT, "isfinite_original_complete_custody_parent")


def load(root, args):
    expected = admitted()
    global SOURCE
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True) and root.is_dir(),
         "one immutable canonical producer checkout")
    need(args.operation in OPERATIONS and args.family in FAMILIES, "closed exact operation/family")
    name = PREFIX+args.operation+"/"+args.family+"/fixture-input.json"
    raw = (root/name).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256, "whole caller-bound numeric input")
    I,pin = decode(raw),dict(path=name,**identity(raw))
    need(fixed(root,pin)[1] == raw
         and I["schema"] == "heptatorch.public-logical.finite-native-input.v1"
         and I["status"] == "PENDING_ACTUAL_COMPOSED_FINITE_NATIVE_AND_TORCH"
         and I["operation"] == args.operation and I["opcode"] == OPERATIONS[args.operation]
         and I["family"] == args.family and I["composition"] == expected
         and I["plan"]["path"] == PREFIX+args.operation+"/"+args.family+"/finite-plan.json"
         and I["staging_parent_driver"] == PARENT
         and I["programs"]["driver"]["path"] == PREFIX+"driver.py"
         and fixed(root,I["programs"]["driver"])[1] == Path(__file__).resolve(strict=True).read_bytes(),
         "complete exact numeric driver/family and future composition")
    binding = module(root,I["programs"]["binding_contract"],"logical_exact_complete_binding_contract")
    composition = binding.require_composition(expected)
    SOURCE = composition["canonical_fixture"]
    need(I["public_source_fixture"] == SOURCE, "separate exact canonical SOURCE fixture")
    S = decode(fixed(root,SOURCE)[1])
    for key in ("candidate","component","runtime_loading_component","common_build_fixture",
                "source_construction","union_source_inputs","complete_core_unit_inputs",
                "owner_source","owner_component","profile_contract","public_contract",
                "values_source","public_binding","native_observer","original_journal",
                "fixed_reference","private_boundary","original_roles","logical_frontend_component",
                "tracked_metadata_source"):
        need(I[key] == S[key], "complete canonical/numeric role join "+key)
    for role in ("runtime_candidate","qualifier","package_verifier","initializer","stage_package",
                 "bind_public_package","logical_reductions"):
        need(I["programs"][role] == S["programs"][role], "exact complete execution program "+role)
    for field,role in (("runtime","runtime_candidate"),("initializer","initializer"),
                       ("functional","logical_reductions")):
        need(composition[field] == S["programs"][role], "future exact source identity "+field)
    need(composition["logical_frontend_component"] == S["logical_frontend_component"]
         and composition["owner_source"] == S["owner_source"]
         and composition["owner_component"] == S["owner_component"]
         and composition["complete_core_unit_inputs"] == S["complete_core_unit_inputs"]
         and composition["component"] == S["runtime_loading_component"]
         and composition["common_build_fixture"] == S["common_build_fixture"]
         and I["child_timeout_seconds"] == 600 and I["native_children"] == 2 and I["reference_children"] == 1
         and I["old_ATen_qualification_transferred"] is False
         and I["original485_qualification_transferred"] is False
         and I["full_domain_qualification"] is False and I["canonical_installation_modified"] is False,
         "full explicit lineage and unchanged finite process/scope bounds")
    return I,pin,S


def helpers(root,I,base,custody,env):
    modules = {}
    for role in ("suite","predicate_native_adapter","stopped_output_verifier","binding_contract"):
        modules[role] = custody.module(env,root/I["programs"][role]["path"],"logical_current_"+role)
    plan = decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
    originals = modules["suite"].load_originals(lambda pin:env["inputs"].read(root/pin["path"],pin),plan)
    need(plan["operation"] == I["operation"] and plan["opcode"] == I["opcode"] and plan["family"] == I["family"]
         and plan["paired_case_count"] == I["paired_cases_per_child"]
         and plan["public_recipe_count"] == I["original_public_recipes"]
         and plan["native_reference_comparisons"] == I["native_reference_comparisons"]
         and plan["native_cold_consistency_checks"] == I["native_cold_consistency_checks"]
         and plan["native_empty_Owner_checks_per_child"] == I["native_empty_Owner_checks_per_child"],
         "same complete original/new recipes and finite counts")
    originals["binding"] = modules["binding_contract"]
    originals["composition"] = modules["binding_contract"].require_composition(admitted())
    return modules,plan,originals


def actual_binding(base,S,copied,runtime,side):
    composition = admitted()
    proof = runtime._proof
    expected_source = {key:copied["candidate_profile"]["source"][key] for key in ("bytes","sha256")}
    need(runtime._spec["profile"] == PROFILE == composition["profile"]
         and proof["schema"] == composition["admission_schema"]
         and proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
         and proof["fixture"] == SOURCE and proof["build_fixture"] == S["common_build_fixture"]
         and proof["source_construction"] == S["source_construction"]
         and proof["union_source_inputs"] == S["union_source_inputs"]
         and proof["public_runtime_component"] == S["runtime_loading_component"]
         and proof["logical_frontend_component"] == S["logical_frontend_component"]
         and proof["tracked_metadata_source"] == S["tracked_metadata_source"] == composition["owner_source"]
         and proof["whole_public_refusal_owner_scope"] == composition["tracked_refusal_whole_call_scope"]
         and proof["actual_native_application"] is False and proof["actual_Torch"] is False
         and proof["old_image_qualification_transferred"] is False
         and proof["cold_side"] == side and proof["source"] == expected_source
         and proof["native"] == runtime._spec["native"] == copied["candidate_profile"]["native"]
         and proof["public_parent_routes_replayed"] == composition["source_control_contract"]["whole_parent_routes"]
         and proof["original_Owner_source_unchanged"] is False and proof["exact_owner_successor_verified"] is True
         and proof["all63_predecessor_non_owner_units_unchanged"] is True
         and proof["owner_source"] == S["owner_source"] and proof["owner_component"] == S["owner_component"]
         and proof["complete_unit_inputs"] == S["complete_core_unit_inputs"],
         "complete real future Runtime proof, never an old profile or numerical qualification")
    return dict(source=expected_source,native=copy.deepcopy(runtime._spec["native"]),cold_side=side,
        public_source_fixture=SOURCE,build_fixture=S["common_build_fixture"],
        source_construction=S["source_construction"],union_source_inputs=S["union_source_inputs"],
        public_runtime_component=S["runtime_loading_component"],
        complete_admission_identity=identity(base.encode(proof)),actual_Runtime_constructor_returned=True,
        source_only_qualification_transferred=False,numerical_qualification_granted_by_admission=False)


def verify_admission_source(base,custody,env,root,S,path):
    composition = admitted()
    path = path.absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_relative_to(root),
         "whole same-job separately written canonical SOURCE")
    raw,fact = base.whole(path)
    report = decode(raw)
    need(report["schema"] == composition["source_report_schema"]
         and report["status"] == composition["source_report_status"]
         and report["fixture"] == SOURCE and report["actual_CPython"] is True
         and report["source_only"] is True and report["primary_present"] is False
         and report["complete_retention_errors"] == [] and report["all_complete_inputs_unchanged"] is True
         and report["exact_final_method_source_executed"] is True
         and report["manual_package_exports_assigned"] is False
         and report["source_transport_replies_are_explicit_fixtures"] is True,
         "complete exact current canonical SOURCE report, never stdout or prior scope")
    for field in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed",
                  "Tensor_constructed","Owner_constructed","numerical_qualification_claimed",
                  "old_image_qualification_transferred","full_PyTorch_qualification"):
        need(report[field] is False, "SOURCE-only scope "+field)
    contract = composition["source_control_contract"]
    for key,value in contract["fields"].items():
        need(report[key] == value, "every fixed complete canonical report field "+key)
    for key,expected in contract["complete_control_groups"].items():
        rows = report[key]
        need(type(rows) is list and len(rows) == len(expected)
             and [(row["name"],row["status"]) for row in rows] == [tuple(row) for row in expected],
             "every complete actual canonical control, no missing group "+key)
    need(report["whole_parent_routes"] == contract["whole_parent_routes"]
         and report["complete_runtime_component"] == S["runtime_loading_component"]
         and report["actual_staging_source_path_read"] == dict(source=SOURCE,status="PASS")
         and report["complete_file_count"] == len(S["files"])
         and report["compiled"] == [pin for pin in S["files"] if pin["path"].endswith(".py")]
         and report["complete_python_count"] == len(report["compiled"]),
         "full actual canonical program, source paths, compiles and parent routes")
    before,after = report["complete_inputs_before"],report["complete_inputs_after"]
    expected = {str(root/pin["path"]):pin for pin in S["files"]}
    need(before == after and set(after) == set(expected), "entire fixed canonical before/after inventory")
    source = custody.module(env,root/S["programs"]["source_controls"]["path"],"logical_canonical_source_reader")
    for path,pin in expected.items():
        row = after[path]
        need(set(row) == {"pin","fact"} and row["pin"] == pin
             and source.whole(Path(path),pin)[1] == row["fact"],
             "whole exact canonical physical fact and its original reader")
        env["inputs"].read(Path(path),pin)
    env["inputs"].bind(Path(fact["path"]),fact["identity"])
    return dict(fact=fact,status=report["status"],fixture=SOURCE,complete_report_recomputed=True,
        complete_inputs=len(after),complete_Python=len(report["compiled"]),source_only=True,
        actual_native=False,actual_Torch=False,whole_parent_routes=report["whole_parent_routes"])


def program_source_routes(base,env,root,I):
    proof = decode(env["inputs"].read(root/I["program_derivation"]["path"],I["program_derivation"]))
    checked = []
    for route in proof["routes"]:
        before = env["inputs"].read(root/route["before"]["path"],route["before"])
        after = env["inputs"].read(root/route["after"]["path"],route["after"])
        current = before
        for change in route["edits"]:
            left,right = change["before"].encode(),change["after"].encode()
            need(current.count(left) == 1 and current.find(left) == change["offset_bytes"],
                 "exact whole finite program forward literal")
            current = current.replace(left,right,1)
        need(current == after, "entire fixed source successor")
        for change in reversed(route["edits"]):
            left,right = change["before"].encode(),change["after"].encode()
            need(current.count(right) == 1, "unique whole source inverse")
            current = current.replace(right,left,1)
        need(current == before, "complete unchanged original source restored")
        for protected in route["protected_complete_definitions"]:
            body = protected["complete_body"].encode()
            need(identity(body) == {key:protected[key] for key in ("bytes","sha256","blob_sha")}
                 and before.count(body) == after.count(body) == 1, "whole original protected definition")
        checked.append(dict(before=route["before"],after=route["after"],whole_forward_inverse=True))
    need(proof["original_comparison_sources_modified"] is False
         and proof["new_public_comparison_scope"] == "complete-row-and-raw-byte-equality-with-explicit-refusals"
         and proof["no_tolerance_or_host_truth_oracle"] is True, "explicit independent new comparison scope")
    return dict(routes=checked,source_only=True,original_numeric_oracle_executed=False)


def adapter_source_route(base,custody,env,root,I):
    proof = program_source_routes(base,env,root,I)
    return dict(whole_program_routes=proof,exact_empty_scope=I["native_empty_Owner_checks_per_child"],
                complete_original_Owner_journal_CAS_frame_and_EOF_predicates_retained=True)


def source(args):
    root = args.repository.absolute()
    name = PREFIX+"source-input.json"
    raw = (root/name).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256, "complete SOURCE-only input")
    I,pin = decode(raw),dict(path=name,**identity(raw))
    controls = module(root,I["programs"]["source_controls"],"logical_complete_source_controls")
    return controls.run(root,I,pin,args.output)


def child(args):
    admitted()
    root = args.repository.absolute()
    I,pin,S = load(root,args)
    P = original(root)
    out = fresh(args.output)
    reference = args.backend == "torch"
    name = "torch" if reference else "native-" + args.side
    base,custody,env,private = P.boundary_environment(root,I,pin,name,reference)
    script = Path(__file__).resolve(strict=True)
    report = dict(schema="heptatorch.public-logical.actual-finite-child.v1",status="ENTERED",
        fixture=pin,public_source_fixture=SOURCE,backend=args.backend,
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],logical_family=I["family"],
        side=None if reference else args.side,plan=I["plan"],suite=I["programs"]["suite"],
        candidate=I["candidate"],component=I["component"],
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
        complete_current_native_prerequisite=copy.deepcopy(CURRENT_PREREQUISITE),
        complete_initial_parent_context=copy.deepcopy(CURRENT_CONTEXT_PROOF),
        actual_native=False,actual_Torch=False,classification_in_Python=False,
        Tensor_methods_simulated=False,canonical_installation_modified=False,
        candidate_installation_admitted=False,full_PyTorch_qualification=False,
        original485_qualification_transferred=False,source_only_qualification_transferred=False,
        private_boundary=P.BOUNDARY if reference else None,
        boundary_begin_returned=False,boundary_finish_returned=False,
        suite_entered=False,suite_returned=False,complete_retention_errors=[])
    primary = state = runtime = api = returned = registered = observer_inputs = None
    expected_suite = None
    try:
        M,plan,originals = helpers(root,I,base,custody,env)
        suite = M["suite"]
        if reference:
            state = private.begin(env,out,script)
            report["boundary_begin_returned"] = True
            report["actual_Torch"] = True
            report["complete_boundary_binding"] = copy.deepcopy(state["binding"])
            report["complete_original_provenance"] = copy.deepcopy(state["provenance"])
            torch = state["torch"]
            need(torch.__version__ == I["fixed_reference"]["version"]
                 and torch.version.git_version == I["fixed_reference"]["wheel_source_commit"],
                 "actual unchanged fixed Torch version and wheel source commit")
            progress = P.ProgressAPI(base,out)
            api = suite.TorchAPI(base,out/"reference-adapter",torch,originals,progress.save_progress)
            report["suite_entered"] = True
            returned = suite.run_suite(api,plan,originals)
        else:
            stage = custody.module(env,root/S["programs"]["stage_package"]["path"],
                                   "isfinite_actual_whole_package_staging")
            binder = custody.module(env,root/S["programs"]["bind_public_package"]["path"],
                                    "isfinite_original_public_initializer")
            registered = {}
            tensors,registered,copied,copy_fact = stage.load_candidate(
                base,env,root,S,args.candidate_manifest.absolute(),args.candidate_sha256,registered,
                canonical_source_context=CURRENT_CONTEXT)
            report["complete_candidate_copy"] = dict(fact=copy_fact,value=copied)
            binding = {}
            report["complete_public_binding"] = binding
            package = stage.execute_public_package(base,root,S,tensors,registered,binder,binding,
                canonical_source_context=CURRENT_CONTEXT)
            logical_module = sys.modules.get(package.__name__+".logical_reductions")
            need(logical_module is not None and getattr(package,args.operation) is getattr(logical_module,args.operation)
                 and logical_module.Tensor is tensors.Tensor
                 and callable(getattr(tensors.Tensor,args.operation)),
                 "real initializer exports the separate logical module without shadowing Python builtins")
            installed = copied["candidate_profile"]
            observer,observer_inputs = P.initialize_observer(root,I)
            report["native_Runtime_constructor_entered"] = True
            report["actual_native"] = None
            runtime = tensors.Runtime(Path(installed["build"]),
                dtype_runtime=Path(installed["dtype_runtime_directories"][0 if args.side == "a" else 1]),
                repository=Path(installed["native_repository"]),side=args.side,
                journal=out/"original-runtime", canonical_source_context=CURRENT_CONTEXT)
            report["actual_native"] = True
            report["actual_native_image"] = copy.deepcopy(runtime._spec["native"])
            report["complete_actual_binding"] = actual_binding(base,S,copied,runtime,args.side)
            report["complete_actual_admission"] = copy.deepcopy(runtime._proof)
            with runtime:
                api = suite.native_api_class(M["predicate_native_adapter"],originals)(
                    base,out/"native-adapter",runtime,observer,package)
                report["suite_entered"] = True
                returned = suite.run_suite(api,plan,originals)
        report["suite_returned"] = True
        suite.validate_operation(returned,plan,originals)
        suite.validate_suite(returned,plan,not reference)
        report["status"] = "PASS_COMPLETE_ACTUAL_FINITE_LOGICAL_CHILD"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_FINITE_LOGICAL_CHILD"
        report["complete_primary"] = complete_error(error)
        if reference and state is None:
            found,trace = [],error.__traceback__
            while trace is not None:
                frame = trace.tb_frame
                if frame.f_code.co_name == "begin" and frame.f_code.co_filename == str(root/P.BOUNDARY["helper"]["path"]):
                    found.append({key:copy.deepcopy(frame.f_locals[key]) for key in
                                  ("initial","actual","receipt","updates") if key in frame.f_locals})
                trace = trace.tb_next
            report["complete_failed_private_begin_records"] = found
    finally:
        failures = []
        def retain(label, action):
            try:
                action()
            except BaseException as error:
                failures.append((label,error))
                if primary is not None:
                    primary.add_note("isfinite " + label + " also failed: " + repr(error))
        if state is not None:
            def finish_reference():
                private.finish(state)
                report["boundary_finish_returned"] = True
            retain("original-private-finish",finish_reference)
        if runtime is not None:
            if not runtime.closed:
                retain("original-native-Runtime-close",runtime.close)
            if runtime._dtypes is not None and not runtime._dtypes._native._closed:
                retain("original-qualified-dtype-close",runtime._dtypes._native.close)
            report["original_Runtime_closed"] = runtime.closed
            report["original_dtype_closed"] = runtime._dtypes is not None and runtime._dtypes._native._closed
            if api is not None:
                def native_readback():
                    report["complete_original_native_readback"] = api.verify_after_close()
                retain("complete-original-native-readback",native_readback)
        if observer_inputs is not None:
            def observer_readback():
                report["complete_original_observer_inputs"] = observer_inputs.recheck()
            retain("original-observer-source-readback",observer_readback)
        if returned is not None:
            def retain_suite():
                nonlocal expected_suite
                expected_suite = base.encode(returned)
                fact = base.write(out/"suite-report.json",returned)
                saved,actual = base.whole(out/"suite-report.json")
                P.verify_serialized_return(base,expected_suite,saved,actual,fact,returned)
                report["complete_suite_report"] = fact
            retain("complete-suite-return",retain_suite)
        def retain_progress():
            path = out/("suite-progress.json" if reference else "native-adapter/suite-progress.json")
            if not path.exists():
                report["complete_suite_progress"] = dict(path=str(path),observed_absent=True)
                need(returned is None, "completed suite must have its full original progress")
                return
            saved,fact = base.whole(path)
            report["complete_suite_progress"] = dict(fact=fact,observed_absent=False)
            decode(saved)
            if returned is not None:
                raw,actual = base.whole(path,fact["identity"])
                P.verify_serialized_return(base,expected_suite,raw,actual,fact,returned)
        retain("complete-original-suite-progress",retain_progress)
        if reference:
            def retain_reference():
                path = out/"private-reference-custody/reference-inputs.json"
                if path.is_file():
                    raw,fact = base.whole(path)
                    value = decode(raw)
                    report["complete_original_reference_receipt"] = dict(fact=fact,value=value)
                    report["original_eleven_predicates_recomputed"] = (
                        value.get("original_eleven_checks_recomputed") is True
                        and value.get("full_installation_provenance_verified") is True
                        and type(value.get("checks")) is dict and len(value["checks"]) == 11
                        and all(type(item) is bool and item for item in value["checks"].values()))
            retain("complete-original-reference-custody",retain_reference)
        if registered is not None:
            def remove_modules():
                report["complete_removed_candidate_modules"] = stage.remove_candidate_modules(registered)
                report["isolated_candidate_modules_removed"] = True
            retain("complete-candidate-module-cleanup",remove_modules)
        def finish_inputs():
            report["complete_original_inputs_after"] = env["inputs"].finish()
        retain("all-original-and-copied-inputs",finish_inputs)
        report["primary_present"] = primary is not None
        report["complete_retention_errors"] = [dict(stage=label,exception=complete_error(error))
                                               for label,error in failures]
        if failures:
            report["status"] = "FAIL_COMPLETE_LOGICAL_CHILD_RETENTION"
        try:
            fact = base.write(out/"child-report.json",report)
            need(base.whole(out/"child-report.json")[1] == fact, "whole final child report readback")
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete final child report also failed: " + repr(error))
        if primary is None and failures:
            primary = failures[0][1]
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],backend=args.backend,side=report["side"],
        actual_Torch=reference,actual_native=not reference,original_recipes=plan["public_recipe_count"],
        paired_cases=plan["paired_case_count"],empty_Owner_checks=0 if reference else plan["native_empty_Owner_checks_per_child"],
        full_PyTorch_qualification=False),sort_keys=True),flush=True)


def validate_actual_child(P,base,custody,env,private,root,I,pin,S,copied,copy_fact,
                          modules,plan,originals,name,backend,side,directory,child_out,
                          receipt,argv,journal,wire,observer):
    raw,fact = base.whole(child_out/"child-report.json")
    report = decode(raw)
    need(report["schema"] == "heptatorch.public-logical.actual-finite-child.v1"
         and report["status"] == "PASS_COMPLETE_ACTUAL_FINITE_LOGICAL_CHILD"
         and report["fixture"] == pin and report["public_source_fixture"] == SOURCE
         and report["predicate_operation"] == I["operation"] and report["predicate_opcode"] == I["opcode"]
         and report["logical_family"] == I["family"]
         and report["backend"] == backend and report["side"] == side
         and report["plan"] == I["plan"] and report["suite"] == I["programs"]["suite"]
         and report["candidate"] == I["candidate"] and report["component"] == I["component"]
         and report["complete_driver_identity"] == {key:I["programs"]["driver"][key]
                                                    for key in ("bytes","sha256","blob_sha")}
         and report["actual_CPython"] is True and report["primary_present"] is False
         and report["complete_retention_errors"] == []
         and report["suite_entered"] is True and report["suite_returned"] is True,
         "complete source-bound actual child and its full local result")
    for field in ("classification_in_Python","Tensor_methods_simulated","canonical_installation_modified",
                  "candidate_installation_admitted","full_PyTorch_qualification",
                  "original485_qualification_transferred","source_only_qualification_transferred"):
        need(report[field] is False, "actual child scope " + field)
    suite_raw,suite_fact = base.whole(child_out/"suite-report.json")
    observed = decode(suite_raw)
    need(report["complete_suite_report"] == suite_fact,
         "complete actual suite return physical fact, with no summary substitution")
    modules["suite"].validate_operation(observed,plan,originals)
    modules["suite"].validate_suite(observed,plan,backend == "native")
    need(observed["original_case_sha256"] == originals["original_case_sha256"]
         and observed["original_recipe_source"] == plan["original_cases"]
         and observed["complete_original_observation_regions"] == originals["complete_original_regions"]
         and observed["source_predictions_used_as_oracle"] is False
         and observed["original485_qualification_transferred"] is False,
         "whole original literal recipes and original observation functions")
    expected = [(form,index,spec) for form in plan["call_forms"] for index,spec in originals["selected"]]
    for row,(form,index,spec) in zip(observed["paired"],expected):
        need(row["call_form"] == form and row["original_case_index"] == index
             and base.encode(row["spec"]) == base.encode(spec),
             "every complete original case recipe and actual public call form")
    progress_path = child_out/("suite-progress.json" if backend == "torch"
                               else "native-adapter/suite-progress.json")
    progress_raw,progress_fact = base.whole(progress_path)
    need(report["complete_suite_progress"] == dict(fact=progress_fact,observed_absent=False)
         and progress_raw == suite_raw and base.encode(decode(progress_raw)) == suite_raw,
         "entire original progress and saved return remain byte-identical")
    for path,physical in ((child_out/"child-report.json",fact),(child_out/"suite-report.json",suite_fact),
                          (progress_path,progress_fact)):
        env["inputs"].bind(path,physical["identity"])
    data_root = child_out/("reference-adapter" if backend == "torch" else "native-adapter")
    records = observed["complete_observed_blob_files"]
    need(type(records) is list and records, "complete actual logical/Storage file inventory")
    paths = set()
    for record in records:
        path = Path(record["path"])
        path.relative_to(data_root/"blobs")
        need(path not in paths and path.parent == data_root/"blobs"
             and path.name == record["identity"]["sha256"]+".bin",
             "exact unique observed-byte CAS path")
        paths.add(path)
        whole,current = base.whole(path,record["identity"])
        need(current == record, "complete actual observed-byte physical file remains unchanged")
        env["inputs"].bind(path,record["identity"])
    actual_paths = set()
    for path in (data_root/"blobs").iterdir():
        need(path.is_file() and not path.is_symlink(), "only actual regular observation files")
        actual_paths.add(path)
    need(actual_paths == paths, "no missing or undeclared complete observed-byte file")
    for row in observed["paired"]:
        for field in ("input","output","output_after_input_release"):
            if row[field] is not None:
                modules["suite"].read_observation(base,data_root,row[field])
    result = dict(child=fact,suite=suite_fact,progress=progress_fact,
                  complete_observed_blob_files=records)
    if backend == "torch":
        need(report["actual_Torch"] is True and report["actual_native"] is False
             and report["private_boundary"] == P.BOUNDARY
             and report["boundary_begin_returned"] is True and report["boundary_finish_returned"] is True
             and report["original_eleven_predicates_recomputed"] is True,
             "actual fixed Torch and all original eleven custody predicates")
        original = private.read(env,child_out,directory,receipt,argv,600)
        need(original["schema"] == "heptatorch.frontend.explicit-cache.complete-isolated-private-custody-readback.v2"
             and original["status"] == "PASS"
             and original["original_eleven_checks_unchanged"] is True
             and original["original_private_helper_unchanged"] is True
             and original["derived_private_boundary_version"] == 2
             and original["explicit_environment_updates"] == dict(P.EXPECTED_UPDATES,
                 TORCHINDUCTOR_CACHE_DIR=str(child_out/"torchinductor-cache"))
             and original["torchinductor_cache_directory"] ==
                 report["complete_boundary_binding"]["torchinductor_cache_directory"],
             "whole independent fixed wheel, process and cache custody")
        result["complete_original_reference"] = original
    else:
        binding = report["complete_actual_binding"]
        expected_source = {key:copied["candidate_profile"]["source"][key] for key in ("bytes","sha256")}
        need(report["actual_native"] is True and report["actual_Torch"] is False
             and report["original_Runtime_closed"] is True and report["original_dtype_closed"] is True
             and report["isolated_candidate_modules_removed"] is True
             and report["complete_candidate_copy"] == dict(fact=copy_fact,value=copied)
             and report["actual_native_image"] == binding["native"] == copied["candidate_profile"]["native"]
             and binding["source"] == expected_source and binding["cold_side"] == side
             and binding["public_source_fixture"] == SOURCE
             and binding["build_fixture"] == S["common_build_fixture"]
             and binding["source_construction"] == S["source_construction"]
             and binding["union_source_inputs"] == S["union_source_inputs"]
             and binding["public_runtime_component"] == S["runtime_loading_component"]
             and binding["actual_Runtime_constructor_returned"] is True
             and binding["source_only_qualification_transferred"] is False
             and binding["numerical_qualification_granted_by_admission"] is False,
             "same complete native admission and independent closed actual child")
        public = report["complete_public_binding"]
        need(public["status"] == "PASS_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
             and public["complete_initializer_executed"] is True
             and public["Runtime_load_replaced"] is False
             and public["manual_export_alias_assigned"] is False
             and public["caller_cleanup_namespace_extended"] is True
             and public["errors"] == [] and public["namespace_cleanup_errors"] == []
             and public["complete_initializer"]["identity"] ==
                 {key:S["programs"]["initializer"][key] for key in ("bytes","sha256","blob_sha")}
             and set(report["complete_removed_candidate_modules"]) ==
                 set(public["complete_import_namespace_names"])
             and public["original_absolute_imports_executed"] is True
             and public["sys_path_restored"] is True,
             "real complete initializer and unchanged original imports, all namespaces removed")
        result["complete_stopped_native_replay"] = modules["stopped_output_verifier"].verify(
            base,env,I,S,SOURCE,observed,report,child_out,side,copied,
            modules["predicate_native_adapter"],journal,wire,originals,observer)
        result["complete_actual_admission"] = report["complete_actual_admission"]
        result["complete_actual_binding"] = binding
        observer_rows = report["complete_original_observer_inputs"]
        need(type(observer_rows) is dict and observer_rows, "whole original observer input custody")
        common = custody.module(env,root/I["native_observer"]["common"]["path"],
                                "isfinite_original_observer_physical_"+side)
        for path,physical in observer_rows.items():
            need(common.regular(Path(path),physical["identity"])[1] == physical,
                 "each observer uses its exact original physical fact helper")
            env["inputs"].read(Path(path),physical["identity"])
    custody.recorded_inputs(env,report["complete_original_inputs_after"])
    return observed,result,data_root


def recheck_copy(base,env,copied,copy_fact):
    raw,fact = base.whole(copy_fact["path"],copy_fact["identity"])
    need(fact == copy_fact and decode(raw) == copied, "whole isolated package manifest remains unchanged")
    env["inputs"].bind(Path(copy_fact["path"]),copy_fact["identity"])
    for row in copied["complete_files"]:
        for key in ("complete_before","complete_after"):
            wanted = row[key]
            need(base.whole(wanted["path"],wanted["identity"])[1] == wanted,
                 "every original and current whole staged package file remains unchanged")
            env["inputs"].bind(Path(wanted["path"]),wanted["identity"])
    for row in copied["added_files"]:
        wanted = row["complete_after"]
        need(base.whole(wanted["path"],wanted["identity"])[1] == wanted,
             "whole actual qualifier, verifier and profile remain unchanged")
        env["inputs"].bind(Path(wanted["path"]),wanted["identity"])
    need(len(copied["complete_files"]) == 26 and len(copied["added_files"]) == 4,
         "all26 original package roles plus qualifier, verifier, profile and logical module")
    return dict(complete_original_roles=26,complete_additional_roles=4,
                canonical_installation_modified=False,all_complete_files_unchanged=True)


def collect(args):
    admitted()
    root = args.repository.absolute()
    I,pin,S = load(root,args)
    P = original(root)
    out = fresh(args.output)
    base,custody,env,private = P.boundary_environment(root,I,pin,"finite_collector",False)
    supervisor = P.module(root,P.ROLES["process"],"isfinite_original_bounded_supervisor")
    script = Path(__file__).resolve(strict=True)
    reference_python = args.python.absolute()
    need(reference_python.resolve(strict=True) == reference_python
         and reference_python.is_file() and not reference_python.is_symlink(),
         "actual complete original isolated reference interpreter")
    report = dict(schema="heptatorch.public-logical.actual-finite-collection.v1",
        status="ENTERED",fixture=pin,public_source_fixture=SOURCE,candidate=I["candidate"],
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],logical_family=I["family"],
        component=I["component"],plan=I["plan"],suite=I["programs"]["suite"],
        complete_driver_identity=identity(script.read_bytes()),
        complete_current_native_prerequisite=copy.deepcopy(CURRENT_PREREQUISITE),
        complete_initial_parent_context=copy.deepcopy(CURRENT_CONTEXT_PROOF),
        common_build_fixture=I["common_build_fixture"],complete_processes=[],
        complete_comparison_reports=[],complete_retention_errors=[],errors=[],
        actual_CPython=True,actual_Torch_in_collector=False,Tensor_methods_simulated=False,
        classification_in_Python=False,source_predictions_used_as_oracle=False,
        canonical_installation_modified=False,old_image_qualification_transferred=False,
        original485_qualification_transferred=False,full_domain_qualification=False,
        candidate_installation_admitted=False,original_private_eleven_checks_unchanged=True,
        original_supervisor=P.ROLES["process"],per_child_timeout_seconds=600,
        original_reference_environment_updates=dict(P.EXPECTED_UPDATES))
    primary = copied = copy_fact = None
    accepted = {}
    try:
        source_path = args.source_report.absolute()
        need(out.name == "qualification" and out.parent.name == args.family
             and out.parent.parent.name == args.operation
             and source_path.resolve(strict=True) == source_path
             and source_path == out.parent/"source-preflight/source-report.json",
             "same-job exact finite SOURCE output before all actual children")
        source_raw,source_fact = base.whole(source_path)
        checked = decode(source_raw)
        source_I = decode(fixed(root,checked["fixture"])[1])
        need(checked["fixture"]["path"] == PREFIX+"source-input.json"
             and checked["fixture"]["sha256"] == args.source_input_sha256
             and checked["schema"] == "heptatorch.public-logical.current-finite-collector-source.v1"
             and checked["status"] == "PASS_ACTUAL_CPYTHON_CURRENT_LOGICAL_COLLECTOR_SOURCE_ONLY"
             and checked["numeric_fixtures"][args.operation+"/"+args.family] == pin
             and checked["actual_CPython"] is True and checked["source_only"] is True
             and checked["composition_is_HELD"] is True
             and checked["complete_admitted_composition"] is None
             and checked["complete_expected_current_composition"] == admitted()
             and checked["current_native_context_executed"] is False
             and checked["passed_controls"] == len(checked["controls"]) == source_I["control_count"]
             and [row["name"] for row in checked["controls"]] == source_I["control_names"]
             and all(row["status"] == "PASS" and row["native_execution"] is False for row in checked["controls"])
             and checked["primary_present"] is False and checked["complete_retention_errors"] == []
             and checked["complete_file_count"] == len(source_I["files"])
             and checked["compiled"] == [row for row in source_I["files"] if row["path"].endswith(".py")]
             and checked["complete_python_count"] == len(checked["compiled"]),
             "whole current finite SOURCE, exact expected composition and every actual unadmitted source control")
        for field in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed",
                      "Tensor_constructed","Owner_constructed","source_predictions_used_as_oracle",
                      "numerical_qualification_claimed","old_ATen_qualification_transferred",
                      "full_domain_qualification"):
            need(checked[field] is False, "exact complete finite SOURCE boundary "+field)
        custody.recorded_inputs(env,checked["complete_original_inputs_after"])
        gate = verify_admission_source(base,custody,env,root,S,args.admission_source_report)
        report["complete_current_SOURCE"] = dict(fact=source_fact,admission_gate=gate,
                                                 controls=len(checked["controls"]))
        env["inputs"].bind(source_path,source_fact["identity"])
        stage = custody.module(env,root/S["programs"]["stage_package"]["path"],"isfinite_finite_actual_stage")
        copied,copy_fact = stage.stage_candidate(base,env,root,S,args,out,
            canonical_source_context=CURRENT_CONTEXT)
        report["complete_candidate_copy"] = dict(fact=copy_fact,value=copied)
        modules,plan,originals = helpers(root,I,base,custody,env)
        journal = custody.module(env,root/I["original_journal"]["path"],"isfinite_whole_original_journal")
        wire = custody.module(env,root/I["wire_protocol"]["path"],"isfinite_whole_original_wire")
        observer,observer_inputs = P.initialize_observer(root,I)
        for name,backend,side in (("torch","torch",None),("native-a","native","a"),("native-b","native","b")):
            directory = out/"processes"/name
            directory.mkdir(parents=True,exist_ok=False)
            child_out = out/"children"/name
            executable = reference_python if backend == "torch" else Path(sys.executable).resolve(strict=True)
            flags = ["-I","-B"] if backend == "torch" else ["-I","-S","-B"]
            argv = [str(executable),*flags,str(script),"child","--repository",str(root),
                    "--fixture-sha256",args.fixture_sha256,"--operation",args.operation,"--family",args.family,
                    "--backend",backend,"--output",str(child_out),
                    "--native-execution-input-sha256",args.native_execution_input_sha256,
                    "--native-repository",str(args.native_repository.absolute()),
                    "--build",str(args.build.absolute()),"--source",str(args.source.absolute()),
                    "--base-source",str(args.base_source.absolute()),
                    "--original-native",str(args.original_native.absolute()),
                    "--active-native-sha256",args.active_native_sha256]
            if side is not None:
                argv += ["--side",side,"--candidate-manifest",copy_fact["path"],
                         "--candidate-sha256",copy_fact["identity"]["sha256"]]
            context_flow = module(root, CURRENT_CONTEXT_FLOW, "whole_original_finite_spawn_context")
            argv += context_flow.context_arguments(CURRENT_CONTEXT_PROOF["shared"]["record"]["pin"],
                                                   CURRENT_CONTEXT["supervised_context"])
            command = context_flow.original_child_command(root, CURRENT_CONTEXT["supervised_context"], name)
            need(command["argv"] == argv and command["cwd"] == str(root) and command["role"] == name,
                 "every complete original child argument equals its actual parent-record template")
            row = dict(name=name,backend=backend,side=side,argv=argv,status="ENTERED")
            report["complete_processes"].append(row)
            receipt = None
            try:
                custody.process_intent(env,directory,argv,600)
                receipt = supervisor.execute(argv,directory,600,cwd=root)
                row["complete_original_supervisor"] = receipt
                available = P.preserve_child_outputs(base,directory,child_out,backend == "torch")
                row["complete_available_outputs"] = base.write(out/("available-outputs-"+name+".json"),available)
                row["complete_available_output_states"] = {
                    role:dict(state=value["state"],path=value["path"],
                              **({"complete_error":value["complete_error"]} if "complete_error" in value else {}))
                    for role,value in available.items()}
                row["complete_streams"] = P.verify_process(base,custody,env,directory,receipt,argv,root)
                need(all(value["state"] == "WHOLE_FILE_RETAINED" and "JSON_error" not in value
                         for value in available.values()),
                     "all original stopped child outputs retained before success validation")
                observed,readback,data_root = validate_actual_child(
                    P,base,custody,env,private,root,I,pin,S,copied,copy_fact,
                    modules,plan,originals,name,backend,side,directory,child_out,
                    receipt,argv,journal,wire,observer)
                row["complete_independent_child_readback"] = base.write(
                    out/("complete-child-readback-"+name+".json"),readback)
                accepted[name] = dict(suite=observed,readback=readback,data=data_root)
                row["status"] = "PASS_COMPLETE_ACTUAL_CHILD_AND_ALL_READBACK"
            except BaseException as error:
                row["status"] = "FAIL_ACTUAL_CHILD_OR_COMPLETE_READBACK"
                row["complete_error"] = complete_error(error)
                report["errors"].append(dict(process=name,complete_error=complete_error(error)))
            finally:
                if receipt is None or "complete_available_outputs" not in row:
                    try:
                        available = P.preserve_child_outputs(base,directory,child_out,backend == "torch")
                        target = out/("available-outputs-"+name+".json")
                        if not target.exists():
                            row["complete_available_outputs"] = base.write(target,available)
                        row["complete_available_output_states"] = {
                            role:dict(state=value["state"],path=value["path"])
                            for role,value in available.items()}
                    except BaseException as error:
                        report["complete_retention_errors"].append(
                            dict(process=name,stage="stopped-outputs",complete_error=complete_error(error)))
                try:
                    row["complete_process_result"] = base.write(out/("process-result-"+name+".json"),row)
                except BaseException as error:
                    report["complete_retention_errors"].append(
                        dict(process=name,stage="process-result",complete_error=complete_error(error)))
        need(set(accepted) == {"torch","native-a","native-b"} and report["errors"] == []
             and report["complete_retention_errors"] == [],
             "all three complete original supervised children and independent readbacks succeed")
        for name,left,right,cold in (("native-a-reference","native-a","torch",False),
                                    ("native-b-reference","native-b","torch",False),
                                    ("native-cold-consistency","native-a","native-b",True)):
            comparison = modules["suite"].compare_operation(base,accepted[left]["suite"],accepted[right]["suite"],
                accepted[left]["data"],accepted[right]["data"],plan,cold=cold)
            need(comparison["predicate_operation"] == I["operation"]
                 and comparison["predicate_opcode"] == I["opcode"]
                 and comparison["logical_family"] == I["family"]
                 and comparison["original_complete_byte_comparison_predicate_retained"] is True
                 and comparison["original_error_classifier_retained"] is True,
                 "exact operation/family, complete strict byte equality and original refusal classifier")
            comparison_fact = base.write(out/("comparison-"+name+".json"),comparison)
            saved,actual = base.whole(comparison_fact["path"])
            P.verify_serialized_return(base,base.encode(comparison),saved,actual,comparison_fact,comparison)
            report["complete_comparison_reports"].append(dict(name=name,file=comparison_fact,
                comparison_count=comparison["comparison_count"],status=comparison["status"],
                all_complete_strict_equal=all(row["equal"] for row in comparison["complete_comparisons"])))
        need(len(report["complete_comparison_reports"]) == 3
             and all(row["status"] == "PASS_COMPLETE_STRICT_PUBLIC_LOGICAL_COMPARISONS"
                     and row["comparison_count"] == plan["paired_case_count"] and row["all_complete_strict_equal"] is True
                     for row in report["complete_comparison_reports"]),
             "all complete actual native/Torch and native-cold comparisons retained without tolerance")
        native_bindings = [accepted[name]["readback"]["complete_actual_binding"] for name in ("native-a","native-b")]
        need([row["cold_side"] for row in native_bindings] == ["a","b"]
             and all(row["native"] == copied["candidate_profile"]["native"] for row in native_bindings)
             and all(row["public_source_fixture"] == SOURCE for row in native_bindings),
             "two distinct actual cold children use the same exactly admitted image and public sources")
        report["complete_actual_bindings"] = native_bindings
        report["actual_fixed_Torch_children"] = 1
        report["actual_native_children"] = 2
        report["actual_original_public_recipes_per_call_form"] = plan["public_recipe_count"]
        report["actual_public_call_forms"] = ["tensor","functional"]
        report["actual_native_reference_comparisons"] = plan["native_reference_comparisons"]
        report["actual_native_cold_consistency_checks"] = plan["native_cold_consistency_checks"]
        report["actual_complete_empty_Owner_checks"] = 2*plan["native_empty_Owner_checks_per_child"]
        report["actual_complete_native_checkpoint_replays"] = sum(accepted[name]["readback"]["complete_stopped_native_replay"]["complete_checkpoint_count"] for name in ("native-a","native-b"))
        report["complete_original_observer_inputs_after"] = observer_inputs.recheck()
        report["status"] = "PASS_FINITE_LOGICAL_WITH_ALL_ORIGINAL_CUSTODY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FINITE_LOGICAL_QUALIFICATION"
        report["complete_primary"] = complete_error(error)
    finally:
        if copied is not None:
            try:
                report["complete_package_retention"] = recheck_copy(base,env,copied,copy_fact)
            except BaseException as error:
                report["complete_retention_errors"].append(
                    dict(stage="complete-package-retention",complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("whole package retention also failed: " + repr(error))
        try:
            report["complete_original_inputs_after"] = env["inputs"].finish()
        except BaseException as error:
            report["complete_retention_errors"].append(dict(stage="complete-input-retention",complete_error=complete_error(error)))
            if primary is None:
                primary = error
            else:
                primary.add_note("complete input retention also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_FINITE_LOGICAL_QUALIFICATION"
        try:
            fact = base.write(out/"collection-report.json",report)
            need(base.whole(out/"collection-report.json")[1] == fact, "whole final collection result retained")
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("whole collection report retention also failed: " + repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],native_reference_comparisons=plan["native_reference_comparisons"],
        native_cold_consistency_checks=plan["native_cold_consistency_checks"],empty_Owner_checks=2*plan["native_empty_Owner_checks_per_child"],
        actual_native_children=2,actual_fixed_Torch_children=1,
        full_domain_qualification=False),sort_keys=True),flush=True)


def supervised_collect(args):
    admitted()
    flow = module(args.repository.absolute(), CURRENT_CONTEXT_FLOW,
                  "whole_current_finite_complete_context_postgate")
    try:
        returned = collect(args)
    except BaseException as primary:
        try:
            flow.finish_collection(args, CURRENT_CONTEXT["supervised_context"], original_failure=primary)
        except BaseException as error:
            primary.add_note("complete stopped parent-context retention also failed: " + repr(error))
        raise
    flow.finish_collection(args, CURRENT_CONTEXT["supervised_context"])
    return returned


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode",required=True)
    for mode in ("source","child","collect"):
        p = sub.add_parser(mode)
        p.add_argument("--repository",type=Path,required=True)
        p.add_argument("--fixture-sha256",required=True)
        p.add_argument("--output",type=Path,required=True)
        if mode != "source":
            p.add_argument("--operation",choices=tuple(OPERATIONS),required=True)
            p.add_argument("--family",choices=FAMILIES,required=True)
            p.add_argument("--native-execution-input-sha256",required=True)
            p.add_argument("--active-native-sha256",required=True)
            for name in ("native-repository","build","source","base-source","original-native"):
                p.add_argument("--"+name,type=Path,required=True)
        if mode == "child":
            p.add_argument("--parent-context-record", type=Path, required=True)
            p.add_argument("--parent-context-record-sha256", required=True)
            p.add_argument("--parent-context-request", type=Path, required=True)
            p.add_argument("--parent-context-request-sha256", required=True)
            p.add_argument("--backend",choices=("torch","native"),required=True)
            p.add_argument("--side",choices=("a","b"))
            p.add_argument("--candidate-manifest",type=Path)
            p.add_argument("--candidate-sha256")
        if mode == "collect":
            p.add_argument("--python",type=Path,required=True)
            p.add_argument("--source-report",type=Path,required=True)
            p.add_argument("--source-input-sha256",required=True)
            p.add_argument("--admission-source-report",type=Path,required=True)
            for name in ("dtype-a","dtype-b","dtype-package"):
                p.add_argument("--"+name,type=Path,required=True)
            p.add_argument("--installation",dest="dtype_installation",type=Path,required=True)
            p.add_argument("--qualification",dest="dtype_qualification",type=Path,required=True)
    args = parser.parse_args(argv)
    need(not sys.flags.optimize, "all original assertions remain active")
    if args.mode == "source":
        return source(args)
    bind_current_activation(args)
    admitted()
    if args.mode == "child":
        need((args.backend == "torch" and args.side is None and args.candidate_manifest is None) or
             (args.backend == "native" and args.side in ("a","b") and args.candidate_manifest is not None
              and type(args.candidate_sha256) is str), "exact actual child side and package manifest")
        return child(args)
    return supervised_collect(args)


if __name__ == "__main__":
    main()
