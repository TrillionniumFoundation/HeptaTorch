#!/usr/bin/env python3
"""Fresh finite public predicate qualification; original custody and full raw observations."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/predicate_public_extension_v1/native-qualification-v1/"
PARENT = json.loads(r'''{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/driver.py","blob_sha":"541787e82e4103c3467fb2c28f5e7843780e2551","bytes":108657,"sha256":"20a88f1a5d5d0bba74e8b5cb329a276aba307efb76e94ba3572b8e130cf591e2"}''')
SOURCE = json.loads(r'''{"path":"continuation/predicate_public_extension_v1/public-admission-v1/fixture-input.json","blob_sha":"aff599cbb03e787980d870c2bec458e2a0e3d2e6","bytes":272602,"sha256":"36ac9e8aad6eb491eeadc0b5dd486a322ffe3b26eef8cd56532b1bd0f17698f4"}''')
PROFILE = "public4019-predicate-extension-owner-candidate-v1"

OPERATIONS = dict((("isnan",120),("isinf",121),("isposinf",123),("isneginf",124),("signbit",126)))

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
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root.is_dir(), "one immutable canonical producer checkout")
    need(type(args.operation) is str and args.operation in OPERATIONS, "closed native operation argument")
    path = root / (PREFIX + args.operation + "/fixture-input.json")
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.fixture_sha256,
         "complete caller-bound finite numeric input")
    I = decode(raw)
    pin = dict(path=PREFIX + args.operation + "/fixture-input.json", **identity(raw))
    need(fixed(root,pin)[1] == raw
         and I["schema"] == "heptatorch.public-predicate-extension.finite-native-input.v1"
         and I["status"] == "PENDING_ACTUAL_FINITE_NATIVE_AND_TORCH"
         and I["operation"] == args.operation and I["opcode"] == OPERATIONS[args.operation]
         and I["plan"]["path"] == PREFIX + args.operation + "/finite-plan.json"
         and I["public_source_fixture"] == SOURCE
         and I["staging_parent_driver"] == PARENT
         and I["programs"]["driver"]["path"] == PREFIX + "driver.py"
         and fixed(root,I["programs"]["driver"])[1] ==
             Path(__file__).resolve(strict=True).read_bytes(),
         "exact actual finite driver and separate canonical SOURCE fixture")
    S = decode(fixed(root,SOURCE)[1])
    for key in ("candidate","component","runtime_loading_component","common_build_fixture",
                "source_construction","union_source_inputs","complete_core_unit_inputs",
                "owner_source","owner_component","profile_contract","public_contract",
                "values_source","public_binding","native_observer","original_journal",
                "fixed_reference","private_boundary","original_roles",
                "predicate_frontend_component","predicate_parent_fixture","predicate_source_input"):
        need(I[key] == S[key], "numeric and canonical complete role join " + key)
    for role in ("runtime_candidate","qualifier","package_verifier","initializer",
                 "stage_package","bind_public_package"):
        need(I["programs"][role] == S["programs"][role],
             "exact canonical actual execution program " + role)
    need(I["paired_cases_per_child"] == 158 and I["original_public_recipes"] == 79
         and I["native_reference_comparisons"] == 316
         and I["native_cold_consistency_checks"] == 158
         and I["native_empty_Owner_checks_per_child"] == 159
         and I["child_timeout_seconds"] == 600
         and I["native_children"] == 2 and I["reference_children"] == 1
         and I["original485_qualification_transferred"] is False
         and I["full_domain_qualification"] is False
         and I["canonical_installation_modified"] is False,
         "explicit finite populations and unchanged child deadline")
    return I,pin,S


def helpers(root,I,base,custody,env):
    modules = {}
    for role in ("suite","predicate_native_adapter","stopped_output_verifier"):
        modules[role] = custody.module(env,root/I["programs"][role]["path"],
                                      "isfinite_current_" + role)
    plan = decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))
    originals = modules["suite"].load_originals(
        lambda pin:env["inputs"].read(root/pin["path"],pin),plan)
    need(plan["operation"] == I["operation"] and plan["opcode"] == I["opcode"]
         and plan["paired_case_count"] == I["paired_cases_per_child"]
         and plan["native_reference_comparisons"] == I["native_reference_comparisons"]
         and plan["native_cold_consistency_checks"] == I["native_cold_consistency_checks"]
         and plan["native_empty_Owner_checks_per_child"] == I["native_empty_Owner_checks_per_child"],
         "same whole finite plan and actual suite population")
    return modules,plan,originals


def actual_binding(base,S,copied,runtime,side):
    proof = runtime._proof
    expected_source = {key:copied["candidate_profile"]["source"][key] for key in ("bytes","sha256")}
    need(runtime._spec["profile"] == PROFILE
         and proof["schema"] == "heptatorch.public-predicate-extension.complete-public-native-admission.v1"
         and proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
         and proof["fixture"] == SOURCE and proof["build_fixture"] == S["common_build_fixture"]
         and proof["source_construction"] == S["source_construction"]
         and proof["union_source_inputs"] == S["union_source_inputs"]
         and proof["public_runtime_component"] == S["runtime_loading_component"]
         and proof["isfinite_frontend_component"] == S["isfinite_frontend_component"]
         and proof["current_parent_fixture"] == S["current_parent_fixture"]
         and proof["predicate_frontend_component"] == S["predicate_frontend_component"]
         and proof["predicate_parent_fixture"] == S["predicate_parent_fixture"]
         and proof["predicate_extension_application_qualified"] is False
         and proof["current_HIA_units_changed"] is False
         and proof["isfinite_application_qualified"] is False
         and proof["actual_native_application"] is False and proof["actual_Torch"] is False
         and proof["old_image_qualification_transferred"] is False
         and proof["cold_side"] == side and proof["source"] == expected_source
         and proof["native"] == runtime._spec["native"] == copied["candidate_profile"]["native"]
         and proof["public_parent_routes_replayed"] == S["source_control_contract"]["whole_parent_route_roles"]
         and proof["original_Owner_source_unchanged"] is False
         and proof["exact_owner_successor_verified"] is True
         and proof["all63_predecessor_non_owner_units_unchanged"] is True
         and proof["owner_source"] == S["owner_source"]
         and proof["owner_component"] == S["owner_component"]
         and proof["complete_unit_inputs"] == S["complete_core_unit_inputs"],
         "complete exact current Runtime admission without numerical qualification transfer")
    return dict(source=expected_source,native=copy.deepcopy(runtime._spec["native"]),cold_side=side,
        public_source_fixture=SOURCE,build_fixture=S["common_build_fixture"],
        source_construction=S["source_construction"],union_source_inputs=S["union_source_inputs"],
        public_runtime_component=S["runtime_loading_component"],
        complete_admission_identity=identity(base.encode(proof)),
        actual_Runtime_constructor_returned=True,source_only_qualification_transferred=False,
        numerical_qualification_granted_by_admission=False)


def verify_admission_source(base,custody,env,root,S,path):
    path = path.absolute()
    need(path.resolve(strict=True) == path and path.is_file()
         and not path.is_relative_to(root), "same-job complete separate admission SOURCE report")
    raw,fact = base.whole(path)
    report = decode(raw)
    need(report["schema"] == "heptatorch.public-predicate-extension.admission-source-report.v1"
         and report["status"] == "PASS_ACTUAL_CPYTHON_PREDICATE_EXTENSION_ADMISSION_SOURCE_ONLY"
         and report["fixture"] == SOURCE and report["actual_CPython"] is True
         and report["source_only"] is True and report["primary_present"] is False
         and report["complete_retention_errors"] == []
         and report["all_complete_inputs_unchanged"] is True
         and report["exact_final_method_source_executed"] is True
         and report["manual_package_exports_assigned"] is False
         and report["source_transport_replies_are_explicit_fixtures"] is True,
         "complete current admission SOURCE result, never a stdout substitute")
    for field in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed",
                  "Tensor_constructed","Owner_constructed","numerical_qualification_claimed",
                  "old_image_qualification_transferred","full_PyTorch_qualification"):
        need(report[field] is False, "exact actual SOURCE-only boundary " + field)
    need(report["complete_file_count"] == len(S["files"]) == 601
         and report["complete_python_count"] == len(report["compiled"]) == 242
         and report["compiled"] == [pin for pin in S["files"] if pin["path"].endswith(".py")]
         and report["actual_original_import_controls"] == 5
         and report["additional_complete_package_imports"] == len(report["packages"]) == 2
         and report["exact_final_method_control_count"] == len(report["method_controls"]) == 150
         and report["new_admission_rejection_count"] == len(report["negative_controls"]) == 13
         and report["annotated_parent_pin_control_count"] == len(report["annotated_pin_positive_controls"]) == 7,
         "complete original admission program and exact current populations")
    original = report["complete_original_five_controls"]
    need(original["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
         and len(original["controlled_cases"]) == 5
         and all(row["status"] == "PASS" for row in original["controlled_cases"]),
         "all five complete original package import/rejection/cleanup controls")
    frontend = decode(env["inputs"].read(root/S["predicate_source_input"]["path"],S["predicate_source_input"]))
    need([row["name"] for row in report["method_controls"]] == frontend["method_source_control_names"]
         and all(row["status"] == "PASS" for row in report["method_controls"])
         and all(row["status"] == "REJECTED" and row["complete_error"] for row in report["negative_controls"])
         and len({row["name"] for row in report["negative_controls"]}) == 13
         and all(row["status"] == "PASS" for row in report["annotated_pin_positive_controls"])
         and len({row["name"] for row in report["annotated_pin_positive_controls"]}) == 7
         and report["complete_runtime_component"] == S["runtime_loading_component"]
         and report["whole_parent_routes"] == S["source_control_contract"]["whole_parent_route_roles"]
         and report["actual_staging_source_path_read"] == dict(source=SOURCE,status="PASS"),
         "complete current source-method, rejection, exact-parent and staging records")
    before,after = report["complete_inputs_before"],report["complete_inputs_after"]
    expected = {str(root/pin["path"]):pin for pin in S["files"]}
    need(before == after and set(after) == set(expected),
         "complete source inventory before/after with no missing physical role")
    source = custody.module(env,root/S["programs"]["source_controls"]["path"],
                            "isfinite_complete_admission_source_reader")
    for path,pin in expected.items():
        row = after[path]
        need(set(row) == {"pin","fact"} and row["pin"] == pin
             and source.whole(Path(path),pin)[1] == row["fact"],
             "actual admission physical fact uses its original three-identity reader")
        env["inputs"].read(Path(path),pin)
    env["inputs"].bind(Path(fact["path"]),fact["identity"])
    return dict(fact=fact,status=report["status"],fixture=SOURCE,
        complete_report_recomputed=True,complete_inputs=len(after),complete_Python=242,
        original_import_controls=5,additional_complete_package_imports=2,method_controls=150,
        admission_rejections=13,annotated_parent_controls=7,source_only=True,
        actual_native=False,actual_Torch=False,whole_parent_routes=report["whole_parent_routes"])


def program_source_routes(base,env,root,I):
    proof = decode(env["inputs"].read(root/I["program_derivation"]["path"],I["program_derivation"]))
    expected = {"actual_suite.py":"suite","native_adapter.py":"predicate_native_adapter",
                "verify_stopped_outputs.py":"stopped_output_verifier","driver.py":"driver",
                "emit_outputs.py":"emit_outputs"}
    need([route["role"] for route in proof["routes"]] == list(expected),
         "all five exact current numeric programs in fixed route order")
    checked = []
    for route in proof["routes"]:
        need(route["after"] == I["programs"][expected[route["role"]]]
             and route["whole_forward_inverse"] is True, "whole fixed program role")
        before = env["inputs"].read(root/route["before"]["path"],route["before"])
        after = env["inputs"].read(root/route["after"]["path"],route["after"])
        current = before
        for edit in route["edits"]:
            left,right = edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
            need(current.count(left) == 1 and current.find(left) == edit["offset_bytes"],
                 "exact complete numeric source forward literal")
            current = current.replace(left,right,1)
        need(current == after, "entire actual program is the fixed literal successor")
        for edit in reversed(route["edits"]):
            left,right = edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
            need(current.count(right) == 1, "unique entire numeric source inverse literal")
            current = current.replace(right,left,1)
        need(current == before, "the complete unchanged ancestor is restored")
        protected = route["protected_complete_definitions"]
        for item in protected:
            body = item["complete_body"].encode("utf-8")
            need(identity(body) == {key:item[key] for key in ("bytes","sha256","blob_sha")}
                 and before.count(body) == after.count(body) == 1,
                 "entire original source definition remains physically identical")
        checked.append(dict(role=route["role"],before=route["before"],after=route["after"],
                            whole_forward_inverse=True,protected_definitions=len(protected)))
    strict = proof["strict_comparison"]["whole_original"]
    need(strict["name"] == "compare_complete" and strict["bytes"] == 1930
         and strict["sha256"] == "86c273bd4842482836a7195c6121f753cbbb0069dfcc10d7cf6f764fdd8f1cd8"
         and any(row == strict for row in proof["routes"][0]["protected_complete_definitions"]),
         "entire exact original strict comparator remains present without a tolerance change")
    return dict(routes=checked,whole_original_comparator=strict,
                original_numeric_oracle_executed=False,source_only=True)


def adapter_source_route(base,custody,env,root,I):
    proof = decode(env["inputs"].read(root/I["adapter_derivation"]["path"],I["adapter_derivation"]))
    original = decode(env["inputs"].read(root/proof["original_derivation"]["path"],proof["original_derivation"]))
    need(proof["original_route"] == original and original["whole_forward_inverse"] is True
         and len(original["edits"]) == 4 and proof["whole_forward_inverse"] is True,
         "entire retained original four-edit finite adapter proof")
    extension = proof["extension_route"]
    need(extension["before"] == original["after"]
         and extension["after"] == I["programs"]["predicate_native_adapter"]
         and len(extension["edits"]) == 2,
         "only the new exact public profile and terminal binding extend the unchanged159-Owner adapter")
    retained = []
    for route in (original,extension):
        before = env["inputs"].read(root/route["before"]["path"],route["before"])
        after = env["inputs"].read(root/route["after"]["path"],route["after"])
        current = before
        for row in route["edits"]:
            left,right = row["before"].encode("utf-8"),row["after"].encode("utf-8")
            need(current.count(left) == 1 and current.find(left) == row["offset_bytes"],
                 "exact entire adapter forward literal")
            current = current.replace(left,right,1)
        need(current == after, "all literal edits produce the entire source-bound adapter")
        for row in reversed(route["edits"]):
            left,right = row["before"].encode("utf-8"),row["after"].encode("utf-8")
            need(current.count(right) == 1, "one entire inverse adapter literal")
            current = current.replace(right,left,1)
        need(current == before, "the complete original adapter is restored")
        retained.append(dict(before=route["before"],after=route["after"],
                             literal_edits=len(route["edits"]),whole_forward_inverse=True))
    return dict(routes=retained,whole_forward_inverse=True,original_four_empty_scope=4,
                current_empty_scope=159,original_whole_Owner_and_EOF_predicates_unchanged=True)


def source(args):
    root = args.repository.absolute()
    I,pin,S = load(root,args)
    P = original(root)
    out = fresh(args.output)
    base,custody,env,private = P.boundary_environment(root,I,pin,"finite_source",False)
    report = dict(schema="heptatorch.public-predicate-extension.finite-collector-source.v1",
        status="ENTERED",fixture=pin,public_source_fixture=SOURCE,actual_CPython=True,
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],
        source_only=True,actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        Runtime_constructed=False,Tensor_constructed=False,Owner_constructed=False,
        source_predictions_used_as_oracle=False,numerical_qualification_claimed=False,
        original485_qualification_transferred=False,full_domain_qualification=False,
        complete_retention_errors=[],controls=[],compiled=[])
    primary = None
    try:
        need(out.name == "source-preflight" and out.parent.name == args.operation
             and args.admission_source_report.absolute() == out.parent.parent/"admission-source/source-report.json",
             "fresh complete canonical admission SOURCE belongs to this exact execution")
        for source_pin in I["files"]:
            body = env["inputs"].read(root/source_pin["path"],source_pin)
            if source_pin["path"].endswith(".py"):
                compile(body,source_pin["path"],"exec",dont_inherit=True,optimize=0)
                report["compiled"].append(source_pin)
        M,plan,originals = helpers(root,I,base,custody,env)
        def positive(name,action):
            need(name not in {row["name"] for row in report["controls"]}, "unique real SOURCE control")
            row = dict(name=name,status="ENTERED",native_execution=False)
            report["controls"].append(row)
            row["details"] = action()
            row["status"] = "PASS"
        def negative(name,action):
            def reject():
                try:
                    action()
                except ValueError as error:
                    return dict(rejected=True,complete_error=complete_error(error))
                raise ValueError("finite SOURCE unexpectedly accepted " + name)
            positive(name,reject)
        def admission():
            result = verify_admission_source(base,custody,env,root,S,args.admission_source_report)
            report["complete_current_admission_SOURCE_gate"] = result
            gate = base.write(out/"admission-gate.json",result)
            need(base.whole(out/"admission-gate.json")[1] == gate, "whole small complete admission gate")
            report["complete_current_admission_gate_file"] = gate
            return result
        positive("whole-current-admission-SOURCE-report",admission)
        def recipes():
            selected = originals["selected"]
            rows = [dict(original_case_index=index,name=row["name"],
                         raw_input=identity(originals["cases"].raw_input(row)))
                    for index,row in selected]
            need(len(rows) == 79 and [row["name"] for row in rows] == plan["exact_original_names"]
                 and [form+":"+row["name"] for form in plan["call_forms"] for row in rows] ==
                     plan["expected_case_names"], "all exact original raw literal recipes and public forms")
            return dict(original_CASE_SHA256=originals["original_case_sha256"],complete_recipes=rows,
                        complete_original_regions=originals["complete_original_regions"],forms=2,
                        numeric_execution=False)
        positive("all79-original-literal-recipes-and158-public-forms",recipes)
        positive("complete-five-program-routes-and-original-adapter-ancestry",
                 lambda:dict(programs=program_source_routes(base,env,root,I),
                             adapter=adapter_source_route(base,custody,env,root,I)))
        controlled_proof = dict(schema="heptatorch.public-predicate-extension.complete-public-native-admission.v1",
            status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
            original_Owner_source_unchanged=False,exact_owner_successor_verified=True,
            all63_predecessor_non_owner_units_unchanged=True,owner_source=S["owner_source"],
            owner_component=S["owner_component"],complete_unit_inputs=S["complete_core_unit_inputs"])
        controlled_terminal = dict(owner_successor_profile=PROFILE,original_Owner_source_unchanged=False,
            owner_successor_source=S["owner_source"],owner_successor_component=S["owner_component"],
            owner_successor_complete_units=S["complete_core_unit_inputs"],
            complete_original_build_readback=controlled_proof)
        def admitted_controlled_profile():
            need(M["predicate_native_adapter"].verify_owner_successor_provenance(
                base,controlled_terminal,controlled_proof,PROFILE) is True,
                "actual imported current helper accepts exact explicitly controlled SOURCE dictionary")
            return dict(controlled_SOURCE_fixture=True,actual_Runtime=False,actual_Owner=False)
        positive("exact-current-profile-provenance-helper",admitted_controlled_profile)
        mutations = (
            ("old-profile",("owner_successor_profile",),"public4019-scalar-owner-repair-candidate-v1"),
            ("old-Owner-claim",("original_Owner_source_unchanged",),True),
            ("wrong-Owner-source",("owner_successor_source","sha256"),"0"*64),
            ("wrong-Owner-component",("owner_successor_component","sha256"),"0"*64),
            ("wrong-complete64-manifest",("owner_successor_complete_units","sha256"),"0"*64),
            ("old-admission-schema",("complete_original_build_readback","schema"),"old-source-only-schema"),
            ("wrong-complete-build-proof",("complete_original_build_readback","extra"),True),
            ("false-exact-Owner-proof",("complete_original_build_readback","exact_owner_successor_verified"),False))
        for name,keys,replacement in mutations:
            changed = copy.deepcopy(controlled_terminal)
            target = changed
            for key in keys[:-1]:
                target = target[key]
            target[keys[-1]] = replacement
            negative(name,lambda changed=changed:M["predicate_native_adapter"].verify_owner_successor_provenance(
                base,changed,controlled_proof,PROFILE))
        changed_plan = copy.deepcopy(plan)
        first = changed_plan["original_case_indices"][0]
        changed_plan["original_case_indices"][0] = 1 if first is None else first+1
        negative("changed-original-case-ordinal",
                 lambda:M["suite"].load_originals(lambda row:env["inputs"].read(root/row["path"],row),changed_plan))
        folder = out/"real-byte-controls"
        (folder/"blobs").mkdir(parents=True)
        observed = b"\x00\x01\xff\x80"
        fact = base.write_bytes(folder/"blobs"/(base.identity(observed)["sha256"]+".bin"),observed)
        row = dict(path="blobs/"+base.identity(observed)["sha256"]+".bin",**base.identity(observed))
        def observed_bytes():
            actual = M["suite"].read_observation(base,folder,dict(logical=row))
            need(actual == dict(logical=observed), "actual complete file bytes read without classification")
            return dict(file=fact,complete_bytes_equal=True,controlled_SOURCE_fixture=True)
        positive("actual-whole-observed-byte-file",observed_bytes)
        wrong = dict(row,sha256="0"*64)
        negative("wrong-observed-byte-identity",
                 lambda:M["suite"].read_observation(base,folder,dict(logical=wrong)))
        with Path(fact["path"]).open("wb") as stream:
            stream.write(b"\x00\x01\xfe\x80")
            stream.flush()
        negative("changed-actual-observed-byte-file",
                 lambda:M["suite"].read_observation(base,folder,dict(logical=row)))
        escaped = dict(row,path="../outside.bin")
        negative("out-of-scope-observed-byte-path",
                 lambda:M["suite"].read_observation(base,folder,dict(logical=escaped)))
        wire = custody.module(env,root/I["wire_protocol"]["path"],"predicate_actual_original_source_wire")
        positive("exact-operation-request-response-reader-controls",
                 lambda:M["stopped_output_verifier"].predicate_frame_source_controls(
                     wire,I["operation"],I["opcode"]))
        need(len(report["controls"]) == 18 and all(row["status"] == "PASS" for row in report["controls"]),
             "all18 complete actual SOURCE controls")
        need("torch" not in sys.modules and not any(
            name == "heptatorch" or name.startswith("heptatorch.") for name in sys.modules),
            "no Torch or candidate Runtime instantiated by finite SOURCE")
        report["passed_controls"] = 18
        report["complete_file_count"] = len(I["files"])
        report["complete_python_count"] = len(report["compiled"])
        report["status"] = "PASS_ACTUAL18_PREDICATE_COLLECTOR_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_PREDICATE_COLLECTOR_SOURCE"
        report["complete_primary"] = complete_error(error)
    finally:
        try:
            report["complete_original_inputs_after"] = env["inputs"].finish()
        except BaseException as error:
            report["complete_retention_errors"].append(complete_error(error))
            if primary is None:
                primary = error
            else:
                primary.add_note("complete SOURCE input readback also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_PREDICATE_COLLECTOR_SOURCE"
        try:
            fact = base.write(out/"source-report.json",report)
            need(base.whole(out/"source-report.json")[1] == fact, "whole complete finite SOURCE report")
            if primary is None:
                summary = dict(schema="heptatorch.public-predicate-extension.complete-source-gate.v1",
                    status=report["status"],complete_source_report=fact,fixture=pin,
                    public_source_fixture=SOURCE,source_only=True,actual_CPython=True,
                    predicate_operation=I["operation"],predicate_opcode=I["opcode"],
                    actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
                    Runtime_constructed=False,Tensor_constructed=False,Owner_constructed=False,
                    passed_controls=18,complete_file_count=report["complete_file_count"],
                    complete_python_count=report["complete_python_count"],
                    controls=[dict(name=row["name"],status=row["status"]) for row in report["controls"]],
                    complete_current_admission_SOURCE_gate=report["complete_current_admission_SOURCE_gate"],
                    all_complete_source_inputs_rechecked=True)
                base.write(out/"source-gate.json",summary)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("SOURCE report retention also failed: " + repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],source_only=True,actual_CPython=True,
        actual_native=False,actual_Torch=False,passed_controls=18,
        complete_current_admission_report_reverified=True,
        complete_files=report["complete_file_count"],compiled=report["complete_python_count"]),sort_keys=True))


def child(args):
    root = args.repository.absolute()
    I,pin,S = load(root,args)
    P = original(root)
    out = fresh(args.output)
    reference = args.backend == "torch"
    name = "torch" if reference else "native-" + args.side
    base,custody,env,private = P.boundary_environment(root,I,pin,name,reference)
    script = Path(__file__).resolve(strict=True)
    report = dict(schema="heptatorch.public-predicate-extension.actual-finite-child.v1",status="ENTERED",
        fixture=pin,public_source_fixture=SOURCE,backend=args.backend,
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],
        side=None if reference else args.side,plan=I["plan"],suite=I["programs"]["suite"],
        candidate=I["candidate"],component=I["component"],
        complete_driver_identity=identity(script.read_bytes()),actual_CPython=True,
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
                base,env,root,S,args.candidate_manifest.absolute(),args.candidate_sha256,registered)
            report["complete_candidate_copy"] = dict(fact=copy_fact,value=copied)
            binding = {}
            report["complete_public_binding"] = binding
            package = stage.execute_public_package(base,root,S,tensors,registered,binder,binding)
            need(getattr(package,args.operation) is getattr(tensors,args.operation)
                 and callable(getattr(tensors.Tensor,args.operation)),
                 "real package initializer exports both actual public forms")
            installed = copied["candidate_profile"]
            observer,observer_inputs = P.initialize_observer(root,I)
            report["native_Runtime_constructor_entered"] = True
            report["actual_native"] = None
            runtime = tensors.Runtime(Path(installed["build"]),
                dtype_runtime=Path(installed["dtype_runtime_directories"][0 if args.side == "a" else 1]),
                repository=Path(installed["native_repository"]),side=args.side,
                journal=out/"original-runtime")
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
        report["status"] = "PASS_COMPLETE_ACTUAL_FINITE_PREDICATE_CHILD"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_FINITE_PREDICATE_CHILD"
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
            report["status"] = "FAIL_COMPLETE_PREDICATE_CHILD_RETENTION"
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
        actual_Torch=reference,actual_native=not reference,original_recipes=79,
        paired_cases=158,empty_Owner_checks=0 if reference else 159,
        full_PyTorch_qualification=False),sort_keys=True),flush=True)


def validate_actual_child(P,base,custody,env,private,root,I,pin,S,copied,copy_fact,
                          modules,plan,originals,name,backend,side,directory,child_out,
                          receipt,argv,journal,wire,observer):
    raw,fact = base.whole(child_out/"child-report.json")
    report = decode(raw)
    need(report["schema"] == "heptatorch.public-predicate-extension.actual-finite-child.v1"
         and report["status"] == "PASS_COMPLETE_ACTUAL_FINITE_PREDICATE_CHILD"
         and report["fixture"] == pin and report["public_source_fixture"] == SOURCE
         and report["predicate_operation"] == I["operation"] and report["predicate_opcode"] == I["opcode"]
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
    return dict(complete_original_roles=26,complete_additional_roles=3,
                canonical_installation_modified=False,all_complete_files_unchanged=True)


def collect(args):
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
    report = dict(schema="heptatorch.public-predicate-extension.actual-finite-collection.v1",
        status="ENTERED",fixture=pin,public_source_fixture=SOURCE,candidate=I["candidate"],
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],
        component=I["component"],plan=I["plan"],suite=I["programs"]["suite"],
        complete_driver_identity=identity(script.read_bytes()),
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
        need(out.name == "qualification" and out.parent.name == args.operation
             and source_path.resolve(strict=True) == source_path
             and source_path == out.parent/"source-preflight/source-report.json",
             "same-job finite SOURCE program precedes every actual child")
        source_raw,source_fact = base.whole(source_path)
        checked = decode(source_raw)
        need(checked["schema"] == "heptatorch.public-predicate-extension.finite-collector-source.v1"
             and checked["status"] == "PASS_ACTUAL18_PREDICATE_COLLECTOR_SOURCE_ONLY"
             and checked["fixture"] == pin and checked["public_source_fixture"] == SOURCE
             and checked["predicate_operation"] == I["operation"] and checked["predicate_opcode"] == I["opcode"]
             and checked["actual_CPython"] is True and checked["source_only"] is True
             and checked["passed_controls"] == len(checked["controls"]) == 18
             and len({row["name"] for row in checked["controls"]}) == 18
             and all(row["status"] == "PASS" and row["native_execution"] is False for row in checked["controls"])
             and checked["primary_present"] is False and checked["complete_retention_errors"] == []
             and checked["complete_file_count"] == len(I["files"])
             and checked["compiled"] == [row for row in I["files"] if row["path"].endswith(".py")]
             and checked["complete_python_count"] == len(checked["compiled"]),
             "whole current finite collector SOURCE and complete actual controls")
        for field in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed",
                      "Tensor_constructed","Owner_constructed","source_predictions_used_as_oracle",
                      "numerical_qualification_claimed","original485_qualification_transferred",
                      "full_domain_qualification"):
            need(checked[field] is False, "exact current finite SOURCE scope " + field)
        custody.recorded_inputs(env,checked["complete_original_inputs_after"])
        gate = checked["complete_current_admission_SOURCE_gate"]
        fresh_gate = verify_admission_source(base,custody,env,root,S,Path(gate["fact"]["path"]))
        need(fresh_gate == gate, "whole original same-job canonical report reverified before native staging")
        gate_raw,gate_fact = base.whole(checked["complete_current_admission_gate_file"]["path"])
        need(gate_fact == checked["complete_current_admission_gate_file"] and decode(gate_raw) == gate,
             "whole small gate records every complete canonical verification")
        report["complete_current_SOURCE"] = dict(fact=source_fact,admission_gate=gate,controls=18)
        env["inputs"].bind(source_path,source_fact["identity"])
        stage = custody.module(env,root/S["programs"]["stage_package"]["path"],"isfinite_finite_actual_stage")
        copied,copy_fact = stage.stage_candidate(base,env,root,S,args,out)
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
                    "--fixture-sha256",args.fixture_sha256,"--operation",args.operation,
                    "--backend",backend,"--output",str(child_out)]
            if side is not None:
                argv += ["--side",side,"--candidate-manifest",copy_fact["path"],
                         "--candidate-sha256",copy_fact["identity"]["sha256"]]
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
                 and comparison["original_strict_comparator_unchanged"] is True,
                 "operation-bound whole original strict comparator")
            comparison_fact = base.write(out/("comparison-"+name+".json"),comparison)
            saved,actual = base.whole(comparison_fact["path"])
            P.verify_serialized_return(base,base.encode(comparison),saved,actual,comparison_fact,comparison)
            report["complete_comparison_reports"].append(dict(name=name,file=comparison_fact,
                comparison_count=comparison["comparison_count"],status=comparison["status"],
                all_complete_strict_equal=all(row["equal"] for row in comparison["complete_comparisons"])))
        need(len(report["complete_comparison_reports"]) == 3
             and all(row["status"] == "PASS_ALL158_COMPLETE_STRICT_PUBLIC_ISFINITE_COMPARISONS"
                     and row["comparison_count"] == 158 and row["all_complete_strict_equal"] is True
                     for row in report["complete_comparison_reports"]),
             "all316 actual native/Torch comparisons and158 native-cold checks retained without tolerance")
        native_bindings = [accepted[name]["readback"]["complete_actual_binding"] for name in ("native-a","native-b")]
        need([row["cold_side"] for row in native_bindings] == ["a","b"]
             and all(row["native"] == copied["candidate_profile"]["native"] for row in native_bindings)
             and all(row["public_source_fixture"] == SOURCE for row in native_bindings),
             "two distinct actual cold children use the same exactly admitted image and public sources")
        report["complete_actual_bindings"] = native_bindings
        report["actual_fixed_Torch_children"] = 1
        report["actual_native_children"] = 2
        report["actual_original_public_recipes_per_call_form"] = 79
        report["actual_public_call_forms"] = ["tensor","functional"]
        report["actual_native_reference_comparisons"] = 316
        report["actual_native_cold_consistency_checks"] = 158
        report["actual_complete_empty_Owner_checks"] = 318
        report["actual_complete_native_checkpoint_replays"] = 1582
        report["complete_original_observer_inputs_after"] = observer_inputs.recheck()
        report["status"] = "PASS_FINITE_PREDICATE316_AND158_COLD_WITH_ALL_ORIGINAL_CUSTODY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FINITE_PREDICATE_QUALIFICATION"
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
            report["status"] = "FAIL_FINITE_PREDICATE_QUALIFICATION"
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
    print(json.dumps(dict(status=report["status"],native_reference_comparisons=316,
        native_cold_consistency_checks=158,empty_Owner_checks=318,
        actual_native_children=2,actual_fixed_Torch_children=1,
        full_domain_qualification=False),sort_keys=True),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    modes = parser.add_subparsers(dest="mode",required=True)
    for mode in ("source","child","collect"):
        command = modes.add_parser(mode,allow_abbrev=False)
        command.add_argument("--repository",type=Path,required=True)
        command.add_argument("--fixture-sha256",required=True)
        command.add_argument("--operation",choices=tuple(OPERATIONS),required=True)
        command.add_argument("--output",type=Path,required=True)
        if mode == "source":
            command.add_argument("--admission-source-report",type=Path,required=True)
        if mode == "child":
            command.add_argument("--backend",choices=("torch","native"),required=True)
            command.add_argument("--side",choices=("a","b"))
            command.add_argument("--candidate-manifest",type=Path)
            command.add_argument("--candidate-sha256")
        if mode == "collect":
            command.add_argument("--python",type=Path,required=True)
            for name in ("dtype-package","dtype-installation","dtype-qualification",
                         "native-repository","build","source","base-source","original-native"):
                command.add_argument("--"+name,type=Path,required=True)
            command.add_argument("--active-native-sha256",required=True)
            command.add_argument("--source-report",type=Path,required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "actual unoptimized isolated CPython3.12")
    need(len(args.fixture_sha256) == 64 and all(c in "0123456789abcdef" for c in args.fixture_sha256),
         "exact full numeric fixture SHA256")
    if args.mode == "child":
        if args.backend == "native":
            need(sys.flags.no_site and args.side is not None and args.candidate_manifest is not None
                 and args.candidate_sha256 is not None, "complete isolated actual native arguments")
        else:
            need(not sys.flags.no_site and args.side is None and args.candidate_manifest is None
                 and args.candidate_sha256 is None, "reference uses its exact original site-enabled isolated process")
    else:
        need(sys.flags.no_site, "source and collector use original -I -S -B process boundary")
    {"source":source,"child":child,"collect":collect}[args.mode](args)


if __name__ == "__main__":
    main()
