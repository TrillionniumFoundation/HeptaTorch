#!/usr/bin/env python3
"""Original506 plus experimental GC86; fixed references and unchanged public native gates."""
import argparse
import concurrent.futures
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import time
import traceback
import types

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-saved-native-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")
LIMIT = 64 << 20
SCHEMA = "heptatorch.operator-inputs-empty-page-saved.actual-native-workflow.v1"
PASS = "PASS_ACTUAL_EXPERIMENTAL_GC_INPUTS35_48_NONE28_46_DTYPE168_TWO_COLD"
FAIL = "FAIL_ACTUAL_EXPERIMENTAL_GC_SAVED_NATIVE_WORKFLOW_PRESERVED"
FIXED = json.loads(r'''{
  "core": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/apply_composition.py",
    "blob_sha": "a1a464aaa2e2fa5659f19322154ff4c657f185fd",
    "bytes": 54180,
    "sha256": "07841833b073147e000528c4d04b6f269e82c523a17c0e901c4dccae516cb552"
  },
  "core_input": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/input.json",
    "blob_sha": "f3cf0ab802a5118393ce709b29a5aca54dc428b8",
    "bytes": 93170,
    "sha256": "bdcd53cba4fe0b385c93253ae487888f384ca72019704d6d027e0f7f61bd34e0"
  },
  "admission": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/admission.py",
    "blob_sha": "ea922a9501f36c11ebb6dd97db4db0e3e707feb9",
    "bytes": 53158,
    "sha256": "11236d7bc5f5e43097943efc93cc6a2f85b15d226ffba94b0ae439212b2c9b9c"
  },
  "admission_input": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/input.json",
    "blob_sha": "db835c1d53bbc307af428e53227f6ba52f65a374",
    "bytes": 101642,
    "sha256": "6d1d1240fa12147e4a5b4a65b478e7adc4ab903eda3133beea7fac207eb1d7bb"
  },
  "complete_runtime_closure": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/complete-runtime-closure.json",
    "blob_sha": "f94916685e6f7c677c5703a6d46bdadf04f7473e",
    "bytes": 155527,
    "sha256": "502a8f20126e864975848bae8effa66ede4f577f8733a829a7a39dadab2bbb28"
  },
  "cold_workflow_input": {
    "blob_sha": "d2143a08f69679decc3eb1365a11e8cd1e83a6a3",
    "bytes": 170467,
    "path": "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/workflow-input.json",
    "sha256": "ec61d65ad0c7e7cc3823d043bc8e5363e17318591726f30c53531a45573707e4"
  },
  "cold_parent": {
    "blob_sha": "ded88e5e298c7fe4eae292cf5fce08874e8d787f",
    "bytes": 76284,
    "path": "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/run_two_cold.py",
    "sha256": "73ea358c2b4098647ccdb70e76cfc08bce5eda8cef776f0263df0998f17c8a8f"
  },
  "inputs_parent": {
    "path": "continuation/public_backward_inputs_v1/reachable-blocks-v1/native-workflow-v1/run_native.py",
    "blob_sha": "c736bf3d690641496bb8439002aced707aa6b773",
    "bytes": 47626,
    "sha256": "148e4306456f39fb8397c359de23fb2feedb796277576b596df8679927bceece"
  },
  "inputs_workflow_input": {
    "path": "continuation/public_backward_inputs_v1/reachable-blocks-v1/native-workflow-v1/workflow-input.json",
    "blob_sha": "3a9bee3896fd24733f47e90c691070c5ed2a4d74",
    "bytes": 133488,
    "sha256": "a1ca2b339bfc856f069fcfde5a461cefb629c60602200425616e8efc25b4af09"
  },
  "dtype_parent": {
    "path": "continuation/dtype_cast_unit_binding_v1/native-workflow-v1/run_native.py",
    "blob_sha": "e2707ca332871e58e43beb71e258e388a954c006",
    "bytes": 148928,
    "sha256": "5f35c7c907b9b453a456d92141fc3f69dc4458a9228a694de25427a3cd2299ce"
  },
  "dtype_workflow_input": {
    "path": "continuation/dtype_cast_unit_binding_v1/native-workflow-v1/workflow-input.json",
    "blob_sha": "42c3aab79932cda643e8dba9a0b52c24513e3ce4",
    "bytes": 223218,
    "sha256": "87bdfa26f714324c8cc5e7fe451934ba07d954dd820336054471c5890010f10a"
  },
  "inputs_worker": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/inputs/native_backward_inputs.py",
    "blob_sha": "7028721153cb091e24d15c7ff02f778e62ffb89a",
    "bytes": 77994,
    "sha256": "1de62bdf0d0793e5dfe8509749026bab5a1bfce17e9078758b3d2ad88a435ca2"
  },
  "inputs_input": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/inputs/native-input.json",
    "blob_sha": "747e4774221ea6ee02d7cf3131600485732ae5f6",
    "bytes": 7289,
    "sha256": "452f16d6557cafb4194548b4fe91045459e67c3ad833ff49a697a21188cd3d01"
  },
  "dtype_worker": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/dtype/native_public_to.py",
    "blob_sha": "095b66a885c3ce366eb527b949553e93ba267f7c",
    "bytes": 98772,
    "sha256": "8b4ee47bbcc605cafab1df174c9362027fb47daa1894e44854d829cdbfae60b1"
  },
  "dtype_input": {
    "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/dtype/native-input.json",
    "blob_sha": "893e16ebaf3a3ee3242f3025305d612652524fbb",
    "bytes": 14190,
    "sha256": "d1a4f1c6e07068989d36c829597bd68bc01a169c915424b40e0433d292b0fb14"
  },
  "cold_input": {
    "blob_sha": "6de4b6ba095809796a6ead8fbe8f3e36548e73a3",
    "bytes": 99319,
    "path": "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/cold-input.json",
    "sha256": "2df53ab9756b11c1e8e848b2245f6c9eaa240739dedf3a6c460e9f5dac81934e"
  },
  "native_predecessor_workflow": {
    "blob_sha": "9d65f9c03dd2bacaf07c2e0af3c6287619218ee5",
    "bytes": 561451,
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/workflow-input.json",
    "sha256": "3a5cd40684fbe41f4449f44c4c7d8881ace88cc493074e625317c2a235cf05dd"
  }
}''')

def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run_phase(A, custody, S, R, W, root, argv, directory, seconds,
              allowed=(0,), *, base_environment=False, empty_stderr=True, shell=False):
    require(not directory.exists() and directory.parent.is_dir(), "fresh complete phase directory")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 SOURCE/native worker600")
        pin = W["programs"]["supervisor"]
        original = module(custody.read(root / pin["path"], pin), root / pin["path"], "_expanded_original_BASE3")
        directory.mkdir(mode=0o700)
        with (directory / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)
        require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "original complete BASE3 stdout mirror")
    elif shell:
        require(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
                "one unchanged complete fixed-wheel preparation")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    else:
        require(seconds in (600, 2040), "bounded source, recovery, cold and reference phases")
        returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    return R.stopped(A, custody, S, directory, argv, seconds, returned, set(allowed), empty_stderr)


def bind_numeric(A, custody, root, W):
    require(W["phase_deadlines_seconds"] == {
        "reference_source":600,"native_source":600,"reference_prepare":2040,
        "actual_reference_each":2040,"native_each":600}
        and W["native_images"] == 2
        and W["numeric_population"] == dict(original_None_refusals_each=2,
            original_None_cases_each=28,original_None_attempts_each=46,
            inputs_cases_each=35,inputs_attempts_each=48,inputs_steps_each=57),
        "both complete public populations and unchanged individual deadlines")
    registry = {pin["path"]:pin for pin in W["files"]}
    np,ni = W["native_program"],W["native_input"]
    N = module(custody.read(root/np["path"],np,1<<20),root/np["path"],"inputs_complete_native_gate")
    native_input = A.decode(custody.read(root/ni["path"],ni,1<<20))
    require(A.same(native_input["programs"]["native"],np)
            and A.same(native_input["dependencies"],N.FIXED)
            and A.same(N.FIXED["core"],W["core_program"])
            and A.same(N.FIXED["core_input"],W["core_input"]),
            "whole collector binds exactly this ordered SOURCE and both references")
    require(set(W["reference_families"]) == {"none","inputs"},
            "exact two complete fixed reference families")
    references = {}
    for role,prefix,cases,attempts in (("none","none_",28,46),("inputs","",35,48)):
        item=W["reference_families"][role]
        require(set(item)=={"program","input","cases","case_count","backward_attempts"}
                and item["case_count"]==cases and item["backward_attempts"]==attempts
                and A.same(item["program"],N.FIXED[prefix+"reference"])
                and A.same(item["input"],N.FIXED[prefix+"reference_input"])
                and A.same(item["cases"],N.FIXED[prefix+"cases"]),
                "all complete fixed same-job reference identities")
        FI=A.decode(custody.read(root/item["input"]["path"],item["input"],1<<20))
        require(A.same(FI["programs"]["reference"],item["program"])
                and A.same(FI["cases"],item["cases"])
                and FI["case_count"]==cases and FI["backward_attempts"]==attempts
                and FI["reference_children"]==1 and FI["child_deadline_seconds"]==600,
                "same complete original reference parent and child contract")
        references[role]=FI
    def pins(value):
        if type(value) is dict:
            if set(value)=={"path","blob_sha","bytes","sha256"}:
                yield value
            else:
                for child in value.values():
                    yield from pins(child)
        elif type(value) is list:
            for child in value:
                yield from pins(child)
    for value in (native_input,*references.values()):
        for pin in pins(value):
            require(A.same(registry.get(pin["path"]),pin),
                    "every transitive current native/reference input pin is present whole")
    custody.stable()
    return N,native_input



def read_reference_source(A,custody,root,scope,W,role):
    item=W["reference_families"][role]
    R=module(custody.read(root/item["program"]["path"],item["program"],1<<20),
             root/item["program"]["path"],"inputs_plan_reference_"+role)
    K=module(custody.read(root/item["cases"]["path"],item["cases"],1<<20),
             root/item["cases"]["path"],"inputs_plan_cases_"+role)
    expected=A.decode(A.encode(R.source_controls(A,K,root,custody)))
    path=scope/("reference-"+role+"-source")/"report.json"
    raw=custody.read(path,limit=64<<20)
    require(A.same(A.decode(raw),expected)
            and expected["status"]=="PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY"
            and expected["case_count"]==item["case_count"]
            and expected["backward_attempts"]==item["backward_attempts"]
            and expected["actual_Torch_executed"] is False
            and expected["terminal_contract"]["status"]=="PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY"
            and expected["terminal_contract"]["control_count"]==16
            and expected["terminal_contract"]["rejected_mutations"]==14,
            "complete original plan and all16 original terminal controls re-read")
    return dict(report=dict(path=str(path),**A.identity(raw)),value=expected)



def read_native_source(A,custody,root,scope,W,N):
    modules={}
    for role in ("original_worker","cases"):
        pin=N.FIXED[role]
        modules[role]=module(custody.read(root/pin["path"],pin,1<<20),
                             root/pin["path"],"inputs_native_SOURCE_"+role)
    expected=A.decode(A.encode(N.source_controls(A,modules["original_worker"],modules["cases"])))
    path=scope/"native-source/report.json"
    raw=custody.read(path,limit=64<<20)
    require(A.same(A.decode(raw),expected)
            and expected["status"]=="PASS_COMPLETE_BACKWARD_INPUTS_NATIVE_FORMAT_SOURCE_ONLY"
            and expected["native_format_total"]==16
            and expected["complete_original_owner_diagnostic_controls"]["control_count"]==10
            and expected["case_count"]==35 and expected["all_steps"]==57
            and expected["backward_attempts"]==48
            and expected["actual_HIA"] is False and expected["actual_Torch"] is False,
            "all original10 Owner serialization and16 new packet controls, without native execution")
    return dict(report=dict(path=str(path),**A.identity(raw)),value=expected)



def current_reference(A,custody,root,scope,W,role):
    item=W["reference_families"][role]
    pin,ip=item["program"],item["input"]
    F=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_fixed_reference_"+role)
    value=F.read_complete_reference(str(root),str(root/ip["path"]),ip["sha256"],
        str(scope/"private-reference"),scope/("reference-"+role))
    require(value["status"]=="PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY"
            and value["family"]["case_count"]==item["case_count"]
            and value["family"]["backward_attempts"]==item["backward_attempts"]
            and value["actual_Torch_executed"] is True
            and value["actual_native_HIA"] is False
            and value["native_numeric_qualification"] is False,
            "all actual same-job original fixed-wheel observations and complete private custody")
    return value



def read_python(A, custody, root, retained, scope, W, input_sha256):
    pin = W["programs"]["syntax_preflight"]
    P = module(custody.read(root / pin["path"], pin), root / pin["path"],
               "union_complete_python_preflight")
    complete = P.read_complete(root, retained, root / PREFIX / "workflow-input.json",
                               input_sha256, scope)
    report = complete["value"]
    require(report["schema"] == "heptatorch.operator-inputs-empty-page-saved.native-python-preflight.v1"
            and report["status"] == "PASS_COMPLETE_FIXED_RUNTIME_PYTHON_COMPILE_ONLY"
            and report["actual_CPython_compilation"] is True
            and report["project_module_imports"] == 0
            and report["project_code_executed"] is False and report["pycache_written"] is False,
            "actual complete compilation before project imports")
    raw = custody.read(scope / "python-compile-report.json", complete["report"], 64 << 20)
    require(A.same(A.decode(raw), report)
            and custody.read(scope / "python-compile.exit") == b"0\n",
            "whole stopped Python compile report and successful original exit")
    stdout = A.decode(custody.read(scope / "python-compile.stdout", limit=64 << 20))
    require(A.same(stdout, dict(status=report["status"], report=complete["report"],
                actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                numeric_qualification=False))
            and custody.read(scope / "python-compile.stderr", limit=64 << 20) == b"",
            "complete preflight stdout and empty original stderr")
    return complete



def current_native(A,custody,root,scope,W,label,image,admission,references):
    pin,ip=W["native_program"],W["native_input"]
    N=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_actual_native_reader_"+label)
    I=A.decode(custody.read(root/ip["path"],ip,1<<20))
    binary_pin={key:image[key] for key in ("blob_sha","bytes","sha256")}
    value=N.read_native(A,custody,I,root,Path(image["path"]),binary_pin,references,
                       scope/("native-"+label),admission,producer_context="parent")
    require(value["status"]=="PASS_COMPLETE_STOPPED_BACKWARD_INPUTS35_48_AND_NONE28_46"
            and value["actual_native_HIA"] is True and value["native_numeric_qualification"] is True
            and value["full_PyTorch_qualification"] is False
            and value["no_process_started_by_reader"] is True,
            "all complete original and selected-input native gates independently re-read")
    stdout=A.decode(custody.read(scope/("native-"+label+"-process")/"runner.stdout",limit=64<<20))
    require(A.same(stdout,dict(status=value["status"],report=value["report"])),
            "actual native child returned the exact whole stopped report")
    return value



def current_failed_native(A,custody,root,scope,W,label,image,admission,references):
    pin,ip=W["native_program"],W["native_input"]
    N=module(custody.read(root/pin["path"],pin,1<<20),root/pin["path"],"inputs_failed_native_reader_"+label)
    I=A.decode(custody.read(root/ip["path"],ip,1<<20))
    value=N.read_failed_native(A,custody,I,root,Path(image["path"]),
        {key:image[key] for key in ("blob_sha","bytes","sha256")},references,
        scope/("native-"+label),admission,producer_context="parent")
    require(value["status"]=="FAIL_PRESERVED_ALL_STARTED_PHASES_STOPPED"
            and value["all_started_phases_stopped"] is True
            and value["safe_to_start_independent_next_image"] is True
            and value["native_numeric_qualification"] is False
            and value["full_PyTorch_qualification"] is False
            and value["no_process_started_by_reader"] is True,
            "complete failed image remains failed with exact stopped evidence")
    return value



def public_worker_module(A, custody, root, W):
    config = W["public"]["native"]
    pin = config["program"]
    U = module(custody.read(root / pin["path"], pin), root / pin["path"], "clone_public_native_entry")
    PA, pc, PI, pr, pm = U.bootstrap(root, root / config["input"]["path"], config["input"]["sha256"])
    require(A.same(PI["programs"]["worker"], pin)
            and A.same(PI["counts"], W["public"]["counts_per_image"]), "exact complete public native worker input")
    return U, PA, pc, PI, pr, pm



def public_result_values(A, result):
    execution = result["complete_execution"]
    require(len(execution["cases"]) == 168 and execution["actual_public_dtype_calls"] == 168
            and execution["actual_reference_source_case_count"] == 168
            and execution["same_dtype_python_identities"] == 42
            and execution["finite_domain_matches"] == 166
            and execution["unqualified_float_to_i64_observations"] == 2
            and execution["all_same_dtype_complete_Owners_preserved"] is True
            and execution["same_dtype_Owner_differences"] == []
            and execution["original147_fixture_creation_is_not_public_qualification"] is True,
            "all168 values/42 identities and their independently validated whole Owners")
    fields = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
              "numel", "logical_hex", "physical_hex"}
    cases = []
    stable_fields = ("same_dtype_python_identity", "same_dtype_complete_Owner_preserved",
        "portable_numeric_domain", "actual_result_equal_reference", "numeric_status",
        "out_of_domain_numeric_qualification", "record_first", "record_public_first",
        "record_public_end", "record_end", "full_input_owned_regions_unchanged",
        "converted_result_released", "source_released", "all_tensor_and_geometry_owners_released",
        "original147_fixture_creation_is_not_public_qualification", "conversion_kernel_dispatched",
        "observer_reads_issue_application_commands")
    for case in execution["cases"]:
        require(set(case["actual_input"]["metadata"]) == set(case["actual_result"]["metadata"])
                == set(case["complete_reference"]) == fields
                and case["full_input_owned_regions_unchanged"] is True
                and case["source_released"] is True
                and case["all_tensor_and_geometry_owners_released"] is True
                and case["out_of_domain_numeric_qualification"] is False,
                "all actual nine-field input/result/reference bytes and lifetime results")
        if case["portable_numeric_domain"]:
            require(case["actual_result_equal_reference"] is True,
                    "every portable-domain result matched its actual fixed reference")
        cases.append(dict(input=case["input"], actual_input=case["actual_input"]["metadata"],
            actual_result=case["actual_result"]["metadata"], complete_reference=case["complete_reference"],
            reference_actual_result=case["reference_actual_result"],
            complete_dispatch_kinds=[row["command_kind"] for row in case["complete_public_dispatch"]],
            **{key: case[key] for key in stable_fields}))
    return dict(schema="heptatorch.dtype-to.complete-public-result-values.v1",
        selected_ids=execution["selected_ids"], routes=execution["routes"], counts=execution["counts"],
        cases=cases, actual_public_dtype_calls=168, full_reference_case_count=168,
        finite_domain_matches=166, unqualified_float_to_i64_observations=2,
        per_process_opaque_handles_pointers_and_all_raw_Owners_separately_verified_and_retained=True)



def compare_public_candidates(A, public, W):
    require(set(public) == set(W["public"]["labels"]), "both complete actual candidate public readbacks")
    left = public_result_values(A, public["candidate-a"])
    right = public_result_values(A, public["candidate-b"])
    require(A.same(left, right), "both actual candidate processes match every complete public result byte and layout")
    return dict(schema="heptatorch.dtype-to.public-candidate-comparison.v1",
        status="PASS_BOTH_CANDIDATES_ALL168_PUBLIC_DTYPE_RESULTS_EQUAL",
        complete_values={"candidate-a": left, "candidate-b": right},
        complete_native_reports={label: {key: value["report"][key]
            for key in ("path", "blob_sha", "bytes", "sha256")} for label, value in public.items()},
        complete_results_equal=True, actual_public_calls_total=336, public_input_creation_qualified=False,
        finite166_defined_dtype_results_on_both_candidates=True, same42_identity_Owners_on_both_candidates=True, full_PyTorch_qualification=False)



def private_cache_modules(A,custody,root,W):
    result=[]
    for role in ("program","shared_source"):
        pin=W["private_cache"][role]
        result.append(module(custody.read(root/pin["path"],pin),root/pin["path"],
                             "_clone_cache_"+role))
    return result



def read_private_cache_source(A,custody,root,scope,W):
    V,K=private_cache_modules(A,custody,root,W)
    successor=V.verify(A,custody,root)
    observed=K.read_source(A,custody,root,scope/"private-cache-source")
    frozen=A.decode(A.encode(observed))
    require(frozen["value"]["schema"]=="heptatorch.private-reference.explicit-cache-source.v1"
            and frozen["value"]["status"]=="PASS_ACTUAL_PRIVATE_CACHE_DECLARATION_SOURCE_ONLY"
            and all(frozen["value"][key]==value for key,value in W["private_cache"]["source_counts"].items())
            and frozen["actual_Torch"] is frozen["actual_HIA"] is frozen["native_qualification"] is False,
            "complete actual24 physical/synthetic cache SOURCE observations without numeric qualification")
    return dict(schema="heptatorch.canonical-bool-clone.private-cache-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_PRIVATE_CACHE_SOURCE_ONLY",
                complete_successor=successor,complete_shared_cache_SOURCE=frozen,
                actual_CPython=True,actual_Torch=False,actual_HIA=False,qualification=False)




def reference_execution_evidence(A, custody, scope):
    path = scope / "reference/reference-report.json"
    if not path.is_file():
        return dict(report=None, actual_Torch_reference=None, reason="no complete parent report retained")
    raw = custody.read(path, limit=64 << 20)
    report = A.decode(raw)
    records = report.get("child_execution_evidence")
    require(type(records) is list, "complete original child execution record list")
    values = []
    for record in records:
        value = record["actual_Torch_executed"]
        require(value is None or type(value) is bool, "original child execution tri-state")
        values.append(value)
    actual = True if any(value is True for value in values) else (
        None if not values or any(value is None for value in values) else False)
    return dict(report=dict(path=str(path), **A.identity(raw)),
                actual_Torch_reference=actual, complete_child_execution_evidence=records,
                original_parent_execution_flag=report.get("actual_Torch_reference"))




def read_public_worker(A, custody, root, scope, W, label, invocation):
    require(label in W["public"]["labels"], "only the two candidate public runs")
    U, PA, pc, PI, pr, pm = public_worker_module(A, custody, root, W)
    returned = U.read_public_dtype(PA, pc, PI, pr, pm, invocation, scope / "public-workers" / label,
                                  producer_context="parent")
    frozen = A.decode(A.encode(returned))
    require(frozen["status"] == "PASS_COMPLETE_STOPPED_DTYPE168_PUBLIC_READBACK"
            and frozen["finite_defined_dtype_numeric_qualification"] is True
            and frozen["full_reference_case_count"] == 168
            and frozen["public_input_creation_qualified"] is False
            and frozen["cold_binary_derivation_proved_here"] is False,
            "complete exact public readback outer object and actual original168 reference")
    expected = dict(status=frozen["status"],
        report={key: frozen["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=True, actual_Torch_rerun=False,
        finite_defined_dtype_numeric_qualification=True,
        public_input_creation_qualified=False, full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "public-worker-processes" / label / "runner.stdout",
                                        limit=64 << 20)), expected),
            "entire actual public worker stdout identifies original REPORT inside complete readback")
    return frozen



def read_dtype_reference(A, custody, F, root, scope, W):
    config = W["reference"]
    result = F.read_complete_reference(root, root / config["input"]["path"],
                                       config["input"]["sha256"], scope / "reference")
    require(result["status"] == "PASS_COMPLETE_STOPPED_DTYPE168_TORCH_REFERENCE_ONLY",
            "entire fixed actual168 private reference completed")
    raw = custody.read(scope / "reference/reference-report.json", limit=64 << 20)
    expected = dict(status=F.PARENT_PASS,
                    report=dict(path=str(scope / "reference/reference-report.json"), **A.identity(raw)))
    require(A.same(A.decode(custody.read(scope / "reference-process/runner.stdout", limit=64 << 20)), expected),
            "complete original actual reference parent stdout")
    return A.decode(A.encode(result))




def native_protocols(A, custody, root, W):
    """Select unchanged existing helpers with explicit worker-only producer successors."""
    original_inputs = A.decode(custody.read(root / FIXED["inputs_workflow_input"]["path"],
                                            FIXED["inputs_workflow_input"], LIMIT))
    original_dtype = A.decode(custody.read(root / FIXED["dtype_workflow_input"]["path"],
                                           FIXED["dtype_workflow_input"], LIMIT))
    inputs = dict(original_inputs, files=W["files"], file_count=W["file_count"],
                  python_count=W["python_count"], full_file_bytes=W["full_file_bytes"],
                  native_program=FIXED["inputs_worker"], native_input=FIXED["inputs_input"])
    public = dict(original_dtype["public"])
    public["native"] = dict(public["native"], program=FIXED["dtype_worker"], input=FIXED["dtype_input"])
    dtype = dict(original_dtype, files=W["files"], file_count=W["file_count"],
                 python_count=W["python_count"], full_file_bytes=W["full_file_bytes"], public=public)
    require(A.same(W["population"]["inputs"], original_inputs["numeric_population"])
            and A.same(W["population"]["dtype"], original_dtype["public"]["counts_per_image"])
            and W["population"]["independent_cold_images"] == 2,
            "both complete original public workloads, with no cases or Owner gates removed")
    require(A.same(W["reference_families"], original_inputs["reference_families"])
            and A.same(W["dtype_reference"], original_dtype["reference"])
            and A.same(W["private_cache"], original_dtype["private_cache"])
            and A.same(W["reference_dependency_contract"], original_dtype["base_workflow"])
            and A.same(W["programs"]["reference_dependencies"],
                       original_dtype["programs"]["reference_dependencies"])
            and A.same(W["programs"]["prepare_reference"],
                       original_inputs["programs"]["prepare_reference"])
            and A.same(W["programs"]["prepare_reference"],
                       original_dtype["programs"]["prepare_reference"]),
            "three original independent references and one unchanged preparation closure")
    for key in ("outer", "phase_reader", "supervisor", "original_emitter"):
        require(A.same(W["programs"][key], original_inputs["programs"][key])
                and A.same(W["programs"][key], original_dtype["programs"][key]),
                "complete original process/helper bytes remain fixed: " + key)
    require(A.same(W["native_protocol_derivation"], dict(
        inputs_changed_fields=["files","file_count","python_count","full_file_bytes","native_program","native_input"],
        dtype_changed_fields=["files","file_count","python_count","full_file_bytes","public"],
        dtype_public_changed_fields=["native"],
        dtype_public_native_changed_fields=["program","input"],
        original_parents_executed_as_whole_workflows=False,
        preserved_helper_bodies_used_in_this_independent_caller=True)),
        "explicit complete original helper argument derivation")
    return inputs, dtype


def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0 and os.uname().sysname == "Linux"
            and os.uname().machine == "x86_64", "actual isolated CPython3.12 x86 native parent")
    root, retained, cold_scope, scope = (Path(getattr(args, name)) for name in
                                       ("repository", "retained_root", "cold_scope", "scope"))
    for path in (root, retained, cold_scope, scope):
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir()
                and not any(part.is_symlink() for part in (path, *path.parents)),
                "complete canonical actual repository and evidence roots")
    context = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    require(all(type(value) is str and value and "\0" not in value for value in context.values())
            and context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
            and context["GITHUB_JOB"] == "operator-inputs-union-cold",
            "the exact original actual producer job and all ten public fields")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    suffix = context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
    require(Path.cwd() == root and root == workspace / ".operator-inputs-union-cold-current"
            and retained == workspace / ".operator-inputs-union-cold-retained"
            and cold_scope == temporary / ("heptatorch-operator-inputs-union-cold-" + suffix)
            and scope == temporary / ("heptatorch-operator-inputs-empty-page-native-" + suffix)
            and scope != cold_scope and not scope.is_relative_to(cold_scope)
            and not cold_scope.is_relative_to(scope) and not scope.is_relative_to(workspace),
            "old cold evidence and new native evidence have disjoint exact same-job roots")
    require(set(path.name for path in scope.iterdir()) <= {
        "python-compile.stdout","python-compile.stderr","python-compile.exit",
        "python-compile-report.json","workflow.stdout","workflow.stderr"},
        "fresh native evidence contains only its complete early Python preflight")
    input_path = Path(args.input)
    require(input_path == root / PREFIX / "workflow-input.json", "fixed new whole workflow input")
    raw = input_path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow bytes")
    pin = FIXED["core"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha","bytes","sha256")},
            "entire original unified core utility before import")
    A = module(body, root / pin["path"], "unified_native_exact_source_utility")
    custody = A.Custody()
    W = A.decode(custody.read(input_path, limit=LIMIT))
    require(W["schema"] == "heptatorch.operator-inputs-empty-page-saved.native-workflow-input.v1"
            and A.same(W["fixed"], FIXED)
            and A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["original_numeric_qualification_transferred"] is False
            and W["known_GC_release_blocker_pending"] is True
            and W["experimental_GC_candidate"] is True
            and W["compatibility_qualification"] is False,
            "new caller is an explicit experimental GC and Saved-binding successor")
    closure = A.decode(custody.read(root / FIXED["complete_runtime_closure"]["path"],
                                    FIXED["complete_runtime_closure"], LIMIT))
    expected = {pin["path"]: pin for pin in closure["files"]}
    require(len(expected) == 554 and closure["file_count"] == 554
            and closure["python_count"] == 278 and closure["bytes"] == 46570364
            and closure["all_original529_runtime_files_retained"] is True,
            "all554 current dual-domain admission files include every original529")
    predecessor = A.decode(custody.read(root / FIXED["native_predecessor_workflow"]["path"],
                                        FIXED["native_predecessor_workflow"], LIMIT))
    require(predecessor["file_count"] == 533 and predecessor["python_count"] == 271
            and predecessor["full_file_bytes"] == 44500791,
            "complete frozen original unified native workflow")
    for pin in predecessor["files"]:
        require(pin["path"] not in expected or A.same(expected[pin["path"]], pin),
                "shared predecessor and current runtime files have identical whole identities")
        expected[pin["path"]] = pin
    require(A.same(W["phase_limits"], predecessor["phase_limits"])
            and A.same(W["envelope"], predecessor["envelope"])
            and A.same(W["population"], predecessor["population"])
            and A.same(W["budgets"], predecessor["budgets"])
            and W["console"]["roles"][:len(predecessor["console"]["roles"])]
                == predecessor["console"]["roles"],
            "all original workloads, deadlines, limits and911 ordered role records retained")
    extras = [FIXED["complete_runtime_closure"], FIXED["native_predecessor_workflow"]] + [
        W["programs"][key] for key in ("runner","syntax_preflight","emit")]
    for pin in extras:
        require(pin["path"] not in expected, "one new whole file at each independent caller path")
        expected[pin["path"]] = pin
    require(A.same(W["files"], [expected[name] for name in sorted(expected)])
            and type(W["file_count"]) is int and W["file_count"] == len(expected)
            and type(W["python_count"]) is int
            and W["python_count"] == sum(name.endswith(".py") for name in expected)
            and type(W["full_file_bytes"]) is int
            and W["full_file_bytes"] == sum(pin["bytes"] for pin in expected.values()),
            "the exact current554 and prior533 union plus both whole manifests and three new programs")
    compiled = []
    for pin in W["files"]:
        body = custody.read(A.relative(root, pin["path"]), pin, LIMIT)
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"]
            and W["programs"]["runner"]["path"] == PREFIX + "run_native.py",
            "the actual complete new parent source")
    old = A.decode(custody.read(root / FIXED["cold_workflow_input"]["path"],
                                FIXED["cold_workflow_input"], LIMIT))
    for key in ("retained_commit","retained_tree","retained_files","recovery_input",
                "recovery_programs","recovery_program_files","public_context_fields"):
        require(A.same(W[key], old[key]), "original recovery/source contract: " + key)
    require(A.same(W["original_cold_execution"], old["execution"])
            and A.same(W["original_cold_programs"], old["programs"])
            and A.same(W["original_cold_deadlines"], old["deadlines_seconds"])
            and A.same(W["original_cold_stage_deadlines"], old["stage_deadlines_seconds"])
            and A.same(W["original_cold_gate"], old["cold_gate"]),
            "the complete frozen experimental four-phase producer and two-cold limits remain independent")
    J = A.decode(custody.read(root / FIXED["cold_input"]["path"], FIXED["cold_input"], LIMIT))
    require(A.same(old["cold_input"], FIXED["cold_input"])
            and A.same(W["experimental_cold_internal"], dict(
                production_run_seconds=J["production_run_seconds"],
                production_read_seconds=J["production_read_seconds"],
                builder_seconds=J["builder_seconds"], cold_count=J["cold_count"],
                maximum_nested_child_seconds=J["maximum_nested_child_seconds"],
                cold_outer_seconds=J["cold_outer_seconds"], counted_inside_original_cold_phase=True))
            and W["experimental_cold_internal"] == dict(production_run_seconds=600,
                production_read_seconds=600, builder_seconds=330, cold_count=2,
                maximum_nested_child_seconds=1860, cold_outer_seconds=2040,
                counted_inside_original_cold_phase=True)
            and 600 + 600 + 2 * 330 == 1860 < 2040
            and A.same(W["original_fixed_runtime"], predecessor["fixed_runtime"])
            and A.same(W["original_runtime_counts"], predecessor["runtime_counts"])
            and A.same(W["fixed_runtime"], J["candidate_runtime"])
            and A.same(W["runtime_counts"], J["runtime_counts"])
            and W["external_source_call_sites"] == J["external_source_call_sites"] == 22463
            and W["module_count"] == J["units_each"] == 53
            and W["source_outputs"] == 506 and W["experimental_source_outputs"] == 86,
            "original506 and new86 remain distinct; GC run/read and both builders fit one original2040 phase")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
            and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "actual detached current and fixed retained heads")
    for pin in W["retained_files"]:
        custody.read(A.relative(retained, pin["path"]), pin, LIMIT)
    for key in ("outer","phase_reader","supervisor","original_emitter"):
        require(A.same(W["programs"][key], old["programs"][key]),
                "the same original supervisor/reader/emitter: " + key)
    pin = W["programs"]["outer"]
    S = module(custody.read(root / pin["path"], pin), root / pin["path"], "unified_native_outer")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "unchanged actual public parent environment; children retain their original BASE3")
    pin = W["programs"]["phase_reader"]
    R = module(custody.read(root / pin["path"], pin), root / pin["path"], "unified_native_phase_reader")
    pin = FIXED["admission"]
    M = module(custody.read(root / pin["path"], pin), root / pin["path"], "unified_native_shared_admission")
    require(A.same(W["phase_limits"], dict(source_each=600, private_prepare=2040,
        reference_parent_each=2040, original_private_child_each=600, native_each=600,
        source_child_count=5, reference_parent_count=3, reference_parallelism=3, native_child_count=4))
        and A.same(W["envelope"], dict(original_cold_four_phases_seconds=8160,
        native_source_five_phases_seconds=3000, private_prepare_seconds=2040,
        parallel_reference_group_seconds=2040, native_four_phases_seconds=2400,
        maximum_declared_phase_wall_seconds=17640, job_minutes=360,
        original_cold_step_minutes=150, native_step_minutes=180,
        remaining_job_minutes=30, total_reserved_nonphase_seconds=3960,
        individual_deadlines_extended=False, phase_retries=0)),
        "explicit whole-job worst-case phase sum and separate finite cleanup/IO reserve")
    require(W["execution"] == dict(job="operator-inputs-union-cold", runner="ubuntu-24.04",
        architecture="x86_64", current_checkout=".operator-inputs-union-cold-current",
        retained_checkout=".operator-inputs-union-cold-retained",
        cold_scope_basename="heptatorch-operator-inputs-union-cold",
        native_scope_basename="heptatorch-operator-inputs-empty-page-native",
        job_minutes=360, original_cold_step_minutes=150, native_step_minutes=180)
        and W["console"]["one_shared_budget_bytes"] == 2 << 20,
        "exact new finite job wrapper and one shared original console budget")
    require(A.same(W["workflow_step_minutes"], dict(current_checkout=5, retained_checkout=5,
        allocate_scopes=1, complete_python_preflight=5, original_source_and_cold=150,
        native_references_and_workers=180, one_bounded_emitter=5, complete_artifact_retention=9))
        and sum(W["workflow_step_minutes"].values()) == 360,
        "all explicit step maxima fit the finite job including setup and retention")
    IP, DP = native_protocols(A, custody, root, W)
    N, native_input = bind_numeric(A, custody, root, IP)
    pin = FIXED["dtype_input"]
    DI = A.decode(custody.read(root / pin["path"], pin, LIMIT))
    require(A.same(DI["programs"]["worker"], FIXED["dtype_worker"])
            and A.same(DI["counts"], W["population"]["dtype"])
            and A.same(DI["fixed"]["shared_admission"], FIXED["admission"])
            and A.same(DI["fixed"]["shared_input"], FIXED["admission_input"])
            and A.same(native_input["dependencies"]["shared_admission"], FIXED["admission"])
            and A.same(native_input["dependencies"]["shared_input"], FIXED["admission_input"]),
            "both exact workers bind this same complete source/cold admission")
    require(A.same(W["saved_status_binding"], dict(
                program=native_input["dependencies"]["original_worker"],
                input=native_input["dependencies"]["none_native_input"]))
            and A.same(W["experimental_source_program"], M.FIXED["production"])
            and A.same(W["experimental_source_input"], M.FIXED["production_input"]),
            "only the None provider changes Saved status; new GC producer is independently fixed")
    preflight = read_python(A, custody, root, retained, scope, W, args.input_sha256)
    exe = Path(sys.executable).resolve(strict=True)
    custody.read(exe, limit=LIMIT)
    custody.stable()
    return A, custody, S, R, M, N, root, retained, cold_scope, scope, W, IP, DP, context, exe, compiled, preflight


def read_dtype_source(A, custody, root, scope, W):
    U, PA, pc, PI, pr, pm = public_worker_module(A, custody, root, W)
    controls = U.source_controls(PA, pc, pm, pr)
    require(A.same(A.decode(custody.read(scope / "public-native-source-process/runner.stdout", limit=LIMIT)), controls)
            and controls["total"] == 24 and controls["positive"] == 10 and controls["negative"] == 14
            and controls["complete_owner_carrier_roster_SOURCE"]["total"] == 3
            and controls["complete_cast_unit_binding_SOURCE"]["status"]
                == "PASS_COMPLETE_CAST_UNIT_BINDING_SOURCE_ONLY"
            and controls["complete_cast_unit_binding_SOURCE"]["total"] == 10
            and controls["complete_cast_unit_binding_SOURCE"]["positive"] == 1
            and controls["complete_cast_unit_binding_SOURCE"]["negative"] == 9
            and controls["complete_cast_unit_binding_SOURCE"]["complete_original_functions"] == 20
            and controls["complete_cast_unit_binding_SOURCE"]["complete_owner_units"] == 6,
            "all original public1337/7/10 and24 protocol/3 Owner/10 cast binding controls")
    pc.stable()
    return A.decode(A.encode(controls))


def read_dtype_reference_source(A, custody, root, scope, W):
    config = W["reference"]
    pin = config["program"]
    F = module(custody.read(root / pin["path"], pin), root / pin["path"], "unified_dtype_reference_source")
    RA, rc, RI, rr, parent, modules, bodies, selection = F.bootstrap(
        root, root / config["input"]["path"], config["input"]["sha256"])
    expected = dict(schema="heptatorch.dtype-to168.reference-source.v1",
        status="PASS_COMPLETE_DTYPE168_REFERENCE_SOURCE_ONLY", declared_case_count=168,
        actual_reference_attempts=168, actual_plan=F.case_plan(RA, parent, modules, selection),
        fixed_dependencies=RI["dependencies"], layout_source_controls=modules["layout_source_controls"],
        actual_CPython_source_execution=True, actual_Torch=False, actual_HIA=False, qualification=False)
    require(A.same(A.decode(custody.read(scope / "reference-source-process/runner.stdout", limit=LIMIT)), expected),
            "whole actual fixed168 reference SOURCE stdout")
    rc.stable()
    return A.decode(A.encode(expected))


def read_reference_dependencies(A, custody, root, W):
    pin = W["reference_dependency_contract"]
    base = A.decode(custody.read(root / pin["path"], pin, LIMIT))
    registry = {pin["path"]: pin for pin in W["files"]}
    require(all(A.same(registry.get(pin["path"]), pin) for pin in base["files"]),
            "every original79 reference-preparation dependency remains whole")
    pin = W["programs"]["reference_dependencies"]
    D = module(custody.read(root / pin["path"], pin), root / pin["path"], "unified_original_reference_closure")
    value = D.source_controls(A, custody, root, base)
    require(value["status"] == "PASS_COMPLETE_REFERENCE_DEPENDENCY_SOURCE_ONLY"
            and len(value["complete_repository_files"]) == 16
            and value["control_total"] == 2 and value["positive"] == 1 and value["negative"] == 1
            and value["actual_Torch"] is False and value["native_numeric_qualification"] is False,
            "entire original16 preparation closure and both real dynamic-import SOURCE paths")
    return A.decode(A.encode(value))


def compare_inputs(A, left, right, population):
    first, second = left["complete_numerical_observations"], right["complete_numerical_observations"]
    require(A.same(first, second) and len(first["original_None_before"]) == 2
            and len(first["original_None_after"]) == 28 and len(first["selected_inputs"]) == 35
            and sum(len(row["steps"]) for row in first["selected_inputs"]) == 57,
            "all complete original two refusals/None28/inputs35 and57 steps match across images")
    return dict(schema="heptatorch.current-operator-inputs-union.inputs-comparison.v1",
        status="PASS_BOTH_EXPERIMENTAL_GC_IMAGES_ALL_ORIGINAL_INPUTS_AND_NONE_VALUES",
        population=population, complete_numerical_observations=first,
        both_whole_comparable_values_equal=True, all57_step_states_per_image_preserved=True,
        original_None_regressions_complete=True, all_Owner_and_transport_originals_retained=True,
        exact_error_text_between_Torch_and_HIA_qualified=False,
        actual_HIA=True, actual_Torch=True, native_numeric_qualification=True,
        full_PyTorch_qualification=False)


def retain_original_report(A, custody, path):
    path = Path(path)
    if not path.is_file():
        return None
    raw = custody.read(path, limit=LIMIT)
    value = A.decode(raw)
    require(type(value) is dict, "complete original report remains a JSON object")
    return dict(report=dict(path=str(path), **A.identity(raw)), value=value)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","input","input-sha256","retained-root","cold-scope","scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, M, N, root, retained, cold_scope, scope, W, IP, DP, context, exe, compiled, preflight = bootstrap(args)
    main_thread = threading.get_ident()
    put = lambda path, value: A.put_complete_report(path, A.encode(value))
    freeze = lambda value: A.decode(A.encode(value))
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "complete original ten public parent fields retained")
    dtype_scope = scope / "dtype"
    dtype_scope.mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", actual_context=context,
        context_record=context_pin, complete_compiled_python=compiled,
        complete_prior_python_preflight=preflight["report"],
        fixed_runtime=W["fixed_runtime"], runtime_counts=W["runtime_counts"],
        population=W["population"], envelope=W["envelope"], phases={}, phase_intents={},
        phase_failures={}, phase_custody={}, readbacks={}, parent_admission_reads=[],
        reference_completion_order=[], reference_failures={}, native_failures=[],
        primary_failure=None, retention_failures=[], comparisons={},
        actual_reference_states=dict(none=False, inputs=False, dtype=False),
        actual_native_states={"inputs-a":False,"inputs-b":False,"dtype-candidate-a":False,"dtype-candidate-b":False},
        complete_same_job_SOURCE_and_two_cold=False, complete_required_SOURCE=False,
        all_started_new_parent_processes_stopped=False,
        every_started_child_followed_by_complete_parent_admission=False,
        complete_three_reference_families=False, complete_four_native_runs=False,
        actual_CPython_SOURCE=True, actual_HIA_compilation=False, actual_HIA_execution=False,
        actual_Torch_reference_execution=False, native_numeric_qualification=False,
        finite166_dtype_numeric_qualification=False, full_PyTorch_qualification=False,
        original_numeric_qualification_transferred=False, all_original_limits_unchanged=True,
        known_GC_release_blocker_pending=True, experimental_GC_candidate=True,
        compatibility_qualification=False, experimental_source_outputs=86,
        original_source_outputs=506, saved_status_binding=W["saved_status_binding"])
    originals, admission, initial_admission, images = {}, None, None, None
    reference_results, reference_values = {}, {}
    inputs_results, failed_inputs, dtype_results, dtype_invocations = {}, {}, {}, {}
    source_values = {}
    unsafe_to_start = False

    def describe(error):
        return dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())

    def failure(name, error, *, retention=False, original=None):
        item = original if original is not None else describe(error)
        require(type(item) is dict, "whole original failure description")
        if report["primary_failure"] is None:
            report["primary_failure"] = dict(phase=name, **item)
        if retention:
            report["retention_failures"].append(dict(phase=name, **item))
        return item

    def keep(name, value):
        current = freeze(value)
        require(name not in report["readbacks"], "one complete immutable result per readback name")
        report["readbacks"][name] = put(scope / ("readback-" + name + ".json"), current)
        return current

    def parent_after(name, stop_proven):
        require(threading.get_ident() == main_thread, "only the main thread records complete parent admission reads")
        observed = freeze(M.read_admission(root, root / FIXED["admission_input"]["path"],
            FIXED["admission_input"]["sha256"], cold_scope, scope / "shared-admission"))
        require(A.same(observed, initial_admission), "all original source/cold/three-client-domain evidence unchanged after child")
        ordinal = len(report["parent_admission_reads"])
        pin = put(scope / ("admission-after-" + name + ".json"), observed)
        report["parent_admission_reads"].append(dict(ordinal=ordinal, completed_phase=name,
            complete_child_stop_proven=stop_proven, complete_parent_readback=pin,
            same_complete_original_admission=True, actual_main_thread=True))
        return observed

    def intent(name, argv, directory, seconds, base=False, shell=False):
        require(name not in report["phase_intents"], "every new child starts at most once without retry")
        value = dict(argv=argv, directory=str(directory), seconds=seconds,
                     allowed=[0,1], empty_stderr=False, base_environment=base, shell=shell)
        report["phase_intents"][name] = value
        put(scope / ("intent-" + name + ".json"), value)
        return value

    def execute_one(name, argv, directory, seconds, *, base=False, shell=False):
        nonlocal unsafe_to_start
        require(not unsafe_to_start, "a prior incomplete stop or changed producer prevents any new child")
        intent(name, argv, directory, seconds, base, shell)
        error = None
        try:
            value = run_phase(A, custody, S, R, W, root, argv, directory, seconds,
                              (0,1), base_environment=base, shell=shell, empty_stderr=False)
            report["phases"][name] = value
        except BaseException as caught:
            error = caught
            report["phase_failures"][name] = describe(caught)
            unsafe_to_start = True
        try:
            parent_after(name, name in report["phases"])
        except BaseException as caught:
            unsafe_to_start = True
            failure(name + "-parent-admission", caught, retention=True)
            if error is None:
                error = caught
        if error is not None:
            raise error
        return report["phases"][name]

    def normal(terminal):
        require(terminal["value"]["exit_code"] == 0 and terminal["value"]["stderr_bytes"] == 0,
                "original success requires exit0 and the entire original empty stderr stream")

    def reference_job(role):
        if role == "dtype":
            item, area = DP["reference"], dtype_scope
            process = area / "reference-process"
            output = area / "reference"
        else:
            item, area = IP["reference_families"][role], scope
            process = area / ("reference-" + role + "-process")
            output = area / ("reference-" + role)
        pin, ip = item["program"], item["input"]
        argv = [str(exe),"-I","-S","-B",str(root / pin["path"]),"run",
            "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"],
            "--reference-root",str(scope / "private-reference"),"--output",str(output)]
        return argv, process

    def supervise_reference(role, argv, directory):
        # Only original public-parent supervision runs in a worker thread.
        # BASE3 execute()/redirect_stdout and all admission reads stay on the main thread.
        local = A.Custody()
        value, error, retention = None, None, []
        try:
            value = run_phase(A, local, S, R, W, root, argv, directory, 2040,
                              (0,1), base_environment=False, shell=False, empty_stderr=False)
        except BaseException as caught:
            error = describe(caught)
        finally:
            try:
                local.stable()
            except BaseException as caught:
                retention.append(describe(caught))
                if error is None:
                    error = retention[-1]
        return dict(role=role, terminal=value, error=error, retention_failures=retention,
                    complete_phase_custody=local.files)

    try:
        ip = FIXED["admission_input"]
        initial_admission = freeze(M.run_admission(root, root / ip["path"], ip["sha256"],
                                                   cold_scope, scope / "shared-admission"))
        require(A.same(M.read_admission(root, root / ip["path"], ip["sha256"],
                                      cold_scope, scope / "shared-admission"), initial_admission),
                "initial complete original506 and experimental86 producer read repeats unchanged")
        keep("initial-shared-admission", initial_admission)
        original = initial_admission["value"]
        require(original["source_outputs"] == 506 and original["module_count"] == 53
                and original["experimental_source_outputs"] == 86
                and original["combined_source_outputs"] == 592
                and original["original_external_source_call_sites"] == 22398
                and original["external_source_call_sites"] == 22463
                and A.same(original["original_runtime"], W["original_fixed_runtime"])
                and A.same(original["original_runtime_counts"], W["original_runtime_counts"])
                and A.same(original["experimental_SOURCE_program"], W["experimental_source_program"])
                and A.same(original["experimental_SOURCE_input"], W["experimental_source_input"])
                and A.same(original["runtime_counts"], W["runtime_counts"])
                and A.same(original["final_runtime"], W["fixed_runtime"])
                and original["all108_original_tool_processes_stopped"] is True
                and original["all114_complete_products_read"] is True
                and original["original_source_object_expectations"] == 46
                and original["all45_original_object_sources_exact"] is True
                and original["experimental_GC_candidate"] is True
                and original["compatibility_qualification"] is False
                and original["all14_limits_unchanged"] is True,
                "actual same-job original506, experimental86 and both complete53-module GC images")
        report["complete_same_job_SOURCE_and_two_cold"] = True
        report["actual_HIA_compilation"] = True
        images = original["observed_images"]
        require(set(images) == {"cold-a","cold-b"}
                and all(images["cold-a"][key] == images["cold-b"][key] for key in ("blob_sha","bytes","sha256")),
                "the two complete independent cold image identities agree")
        report["observed_images"] = images
        fact = initial_admission["report"]
        admission = dict(path=fact["path"], pin={key:fact[key] for key in ("blob_sha","bytes","sha256")})

        for role in ("none","inputs"):
            item = IP["reference_families"][role]
            pin, ip = item["program"], item["input"]
            name = "reference-" + role + "-source"
            normal(execute_one(name,[str(exe),"-I","-S","-B",str(root / pin["path"]),"source",
                "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"],
                "--output",str(scope / name)], scope / (name + "-process"),600,base=True))
            value = read_reference_source(A,custody,root,scope,IP,role)
            expected = dict(status=value["value"]["status"], report=value["report"],
                            case_count=item["case_count"], backward_attempts=item["backward_attempts"])
            require(A.same(A.decode(custody.read(scope / (name + "-process") / "runner.stdout",limit=LIMIT)), expected),
                    "whole original reference SOURCE stdout")
            source_values[name] = keep(name,value)
        pin, ip = IP["native_program"], IP["native_input"]
        normal(execute_one("native-inputs-source",[str(exe),"-I","-S","-B",str(root / pin["path"]),"source",
            "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"],
            "--output",str(scope / "native-source")],scope / "native-source-process",600,base=True))
        value = read_native_source(A,custody,root,scope,IP,N)
        require(A.same(A.decode(custody.read(scope / "native-source-process/runner.stdout",limit=LIMIT)),
                       dict(status=value["value"]["status"],report=value["report"],native_format_total=16)),
                "whole original inputs-native SOURCE stdout")
        source_values["native-inputs-source"] = keep("native-inputs-source",value)
        item = DP["reference"]
        pin, ip = item["program"], item["input"]
        normal(execute_one("reference-dtype-source",[str(exe),"-I","-S","-B",str(root / pin["path"]),"source",
            "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"]],
            dtype_scope / "reference-source-process",600,base=True))
        source_values["reference-dtype-source"] = keep("reference-dtype-source",
            read_dtype_reference_source(A,custody,root,dtype_scope,DP))
        item = DP["public"]["native"]
        pin, ip = item["program"], item["input"]
        normal(execute_one("native-dtype-source",[str(exe),"-I","-S","-B",str(root / pin["path"]),"source",
            "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"]],
            dtype_scope / "public-native-source-process",600,base=True))
        source_values["native-dtype-source"] = keep("native-dtype-source",
            read_dtype_source(A,custody,root,dtype_scope,DP))
        source_values["reference-dependencies"] = keep("reference-dependencies",
            read_reference_dependencies(A,custody,root,W))
        V,K = private_cache_modules(A,custody,root,DP)
        successor = V.verify(A,custody,root)
        cache_run = freeze(K.run_source(A,custody,root,scope / "private-cache-source"))
        require(A.same(K.read_source(A,custody,root,scope / "private-cache-source"), cache_run),
                "all24 original private-cache SOURCE groups and stopped readback")
        source_values["private-cache"] = keep("private-cache",
            read_private_cache_source(A,custody,root,scope,DP))
        require(A.same(source_values["private-cache"]["complete_successor"], successor)
                and A.same(source_values["private-cache"]["complete_shared_cache_SOURCE"], cache_run),
                "entire explicit-cache derivation and actual SOURCE output remain equal")
        report["complete_required_SOURCE"] = True
        pin = W["programs"]["prepare_reference"]
        normal(execute_one("reference-prepare",
            ["/bin/bash",str(root / pin["path"]),str(root),str(scope / "private-reference")],
            scope / "reference-prepare-process",2040,shell=True))

        futures = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=3, thread_name_prefix="fixed-reference-parent") as pool:
            try:
                for role in ("none","inputs","dtype"):
                    argv, directory = reference_job(role)
                    name = "reference-" + role
                    intent(name,argv,directory,2040)
                    report["actual_reference_states"][role] = None
                    futures[pool.submit(supervise_reference,role,argv,directory)] = role
            except BaseException as caught:
                failure("reference-submission",caught)
                unsafe_to_start = True
            # The pool is never abandoned: even submission/readback failure waits
            # for every already-started original supervisor, with no retry/cancel.
            for future in concurrent.futures.as_completed(futures):
                role, result = futures[future], None
                name = "reference-" + role
                try:
                    result = future.result()
                    require(result["role"] == role, "one separate exact reference completion")
                    for file_name, evidence in result["complete_phase_custody"].items():
                        custody.read(Path(file_name), evidence["identity"], LIMIT)
                        require(A.same(custody.files[file_name], evidence),
                                "each thread's whole phase files and nine fields read on main thread")
                    report["phase_custody"][name] = result["complete_phase_custody"]
                    if result["terminal"] is not None:
                        report["phases"][name] = result["terminal"]
                    if result["error"] is not None:
                        report["phase_failures"][name] = result["error"]
                        report["reference_failures"][role] = result["error"]
                        failure(name,ValueError("original reference supervision failed"),
                                original=result["error"])
                        unsafe_to_start = True
                    for item in result["retention_failures"]:
                        report["retention_failures"].append(dict(phase=name,**item))
                except BaseException as caught:
                    report["reference_failures"][role] = describe(caught)
                    failure(name,caught)
                    unsafe_to_start = True
                finally:
                    report["reference_completion_order"].append(role)
                    try:
                        parent_after(name, name in report["phases"])
                    except BaseException as caught:
                        failure(name + "-parent-admission",caught,retention=True)
                        unsafe_to_start = True
                if name not in report["phases"] or role in report["reference_failures"]:
                    continue
                try:
                    normal(report["phases"][name])
                    if role == "dtype":
                        pin = DP["reference"]["program"]
                        F = module(custody.read(root / pin["path"],pin),root / pin["path"],
                                   "unified_dtype_actual_reference")
                        value = read_dtype_reference(A,custody,F,root,dtype_scope,DP)
                        reference_values[role] = dict(directory=str(dtype_scope / "reference"),
                            complete_reference_file=value["complete_family_file"]["pin"])
                    else:
                        value = current_reference(A,custody,root,scope,IP,role)
                        path = scope / ("reference-" + role) / "report.json"
                        raw = custody.read(path,limit=LIMIT)
                        expected = dict(status=A.decode(raw)["status"],
                            report=dict(path=str(path),**A.identity(raw)))
                        require(A.same(A.decode(custody.read(scope / (name + "-process") / "runner.stdout",limit=LIMIT)), expected),
                                "whole actual backward reference parent stdout")
                        path = scope / ("reference-" + role) / "reference.json"
                        reference_values[role] = dict(path=str(path),
                            pin=A.identity(custody.read(path,limit=LIMIT)))
                    reference_results[role] = keep(name,value)
                    report["actual_reference_states"][role] = True
                except BaseException as caught:
                    report["reference_failures"][role] = describe(caught)
                    failure(name,caught)
        report["complete_three_reference_families"] = set(reference_results) == {"none","inputs","dtype"}
        require(set(futures.values()) == {"none","inputs","dtype"}
                and len(report["reference_completion_order"]) == 3
                and set(report["reference_completion_order"]) == {"none","inputs","dtype"},
                "all three independent reference parents finished before native scheduling")
        if unsafe_to_start:
            raise ValueError("complete original reference stops and producer readbacks are required before any native child")

        (dtype_scope / "public-workers").mkdir(mode=0o700)
        (dtype_scope / "public-worker-processes").mkdir(mode=0o700)
        references = {role:reference_values[role] for role in ("none","inputs") if role in reference_values}
        for image_label, short, dtype_label in (("cold-a","a","candidate-a"),("cold-b","b","candidate-b")):
            image = images[image_label]
            if {"none","inputs"} <= set(reference_results):
                name = "native-inputs-" + short
                report["actual_native_states"]["inputs-" + short] = None
                try:
                    pin, ip = IP["native_program"], IP["native_input"]
                    terminal = execute_one(name,[str(exe),"-I","-S","-B",str(root / pin["path"]),"run",
                        "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"],
                        "--binary",image["path"],"--binary-pin",json.dumps(
                            {key:image[key] for key in ("blob_sha","bytes","sha256")},sort_keys=True),
                        "--references",json.dumps(references,sort_keys=True),
                        "--client-admission",json.dumps(admission,sort_keys=True),
                        "--output",str(scope / ("native-" + short))],
                        scope / ("native-" + short + "-process"),600,base=True)
                    normal(terminal)
                    inputs_results[short] = keep(name,current_native(
                        A,custody,root,scope,IP,short,image,admission,references))
                    report["actual_native_states"]["inputs-" + short] = True
                except BaseException as caught:
                    item = dict(family="inputs-and-None",image=image_label,failure=describe(caught),
                        original_gates_remain_failed=True,complete_outer_stop_proven=name in report["phases"])
                    if name in report["phases"]:
                        item["complete_original_outer_stop"] = keep(name + "-failed-parent-stop",report["phases"][name])
                        try:
                            failed_inputs[short] = keep(name + "-failed",current_failed_native(
                                A,custody,root,scope,IP,short,image,admission,references))
                            item["complete_failed_worker_readback"] = report["readbacks"][name + "-failed"]
                            item["original_worker_failure"] = failed_inputs[short]["primary_failure"]
                        except BaseException as read_error:
                            item["failed_worker_readback_error"] = describe(read_error)
                    report["native_failures"].append(item)
                    failure(name,caught,original=item.get("original_worker_failure",item["failure"]))
            else:
                report.setdefault("unstarted_native_due_to_failed_reference",[]).append(
                    dict(family="inputs-and-None",image=image_label,required=["none","inputs"]))
            if unsafe_to_start:
                break
            if "dtype" in reference_results:
                name = "native-dtype-" + dtype_label
                report["actual_native_states"]["dtype-" + dtype_label] = None
                invocation = dict(schema="heptatorch.dtype-to.public.native-invocation.v1",binary=image,
                    source_admission=admission,client_admission=admission,
                    reference_directory=str(dtype_scope / "reference"))
                invocation_path = dtype_scope / ("invocation-" + dtype_label + ".json")
                invocation_pin = put(invocation_path,invocation)
                dtype_invocations[dtype_label] = invocation
                try:
                    pin, ip = DP["public"]["native"]["program"],DP["public"]["native"]["input"]
                    terminal = execute_one(name,[str(exe),"-I","-S","-B",str(root / pin["path"]),"run",
                        "--repository",str(root),"--input",str(root / ip["path"]),"--input-sha256",ip["sha256"],
                        "--invocation",str(invocation_path),"--invocation-sha256",invocation_pin["sha256"],
                        "--output",str(dtype_scope / "public-workers" / dtype_label)],
                        dtype_scope / "public-worker-processes" / dtype_label,600,base=True)
                    normal(terminal)
                    dtype_results[dtype_label] = keep(name,read_public_worker(
                        A,custody,root,dtype_scope,DP,dtype_label,invocation))
                    report["actual_native_states"]["dtype-" + dtype_label] = True
                except BaseException as caught:
                    item = dict(family="dtype",image=image_label,failure=describe(caught),
                        original_gates_remain_failed=True,complete_outer_stop_proven=name in report["phases"])
                    path = dtype_scope / "public-workers" / dtype_label / "REPORT.json"
                    try:
                        whole = retain_original_report(A,custody,path)
                        if whole is not None:
                            item["whole_original_failed_report"] = whole["report"]
                            if whole["value"].get("primary_failure") is not None:
                                item["original_worker_failure"] = whole["value"]["primary_failure"]
                    except BaseException as read_error:
                        item["failed_original_report_read_error"] = describe(read_error)
                    report["native_failures"].append(item)
                    failure(name,caught,original=item.get("original_worker_failure",item["failure"]))
            else:
                report.setdefault("unstarted_native_due_to_failed_reference",[]).append(
                    dict(family="dtype",image=image_label,required=["dtype"]))
            if unsafe_to_start:
                break

        if set(inputs_results) == {"a","b"}:
            comparison = compare_inputs(A,inputs_results["a"],inputs_results["b"],W["population"]["inputs"])
            report["comparisons"]["inputs-and-None"] = put(scope / "inputs-comparison.json",comparison)
        if set(dtype_results) == {"candidate-a","candidate-b"}:
            comparison = compare_public_candidates(A,dtype_results,DP)
            report["comparisons"]["dtype"] = put(scope / "dtype-comparison.json",comparison)

        for role in ("none","inputs"):
            require(A.same(read_reference_source(A,custody,root,scope,IP,role),
                           source_values["reference-" + role + "-source"]),
                    "both complete original reference SOURCE outputs remain unchanged")
        require(A.same(read_native_source(A,custody,root,scope,IP,N),source_values["native-inputs-source"])
                and A.same(read_dtype_reference_source(A,custody,root,dtype_scope,DP),
                           source_values["reference-dtype-source"])
                and A.same(read_dtype_source(A,custody,root,dtype_scope,DP),source_values["native-dtype-source"])
                and A.same(read_reference_dependencies(A,custody,root,W),source_values["reference-dependencies"])
                and A.same(read_private_cache_source(A,custody,root,scope,DP),source_values["private-cache"]),
                "all actual original SOURCE controls and original dependencies repeated whole")
        for role,value in reference_results.items():
            if role == "dtype":
                pin = DP["reference"]["program"]
                F = module(custody.read(root / pin["path"],pin),root / pin["path"],"unified_dtype_final_reference")
                repeated = read_dtype_reference(A,custody,F,root,dtype_scope,DP)
            else:
                repeated = current_reference(A,custody,root,scope,IP,role)
            require(A.same(repeated,value),"all complete reference outputs/private provenance repeat after all native children stop")
        for short,value in inputs_results.items():
            require(A.same(current_native(A,custody,root,scope,IP,short,
                images["cold-" + short],admission,references),value),
                "whole final inputs/None parent reader repeats with explicit parent producer context")
        for short,value in failed_inputs.items():
            require(A.same(current_failed_native(A,custody,root,scope,IP,short,
                images["cold-" + short],admission,references),value),
                "whole failed inputs/None phase evidence repeats without erasing original failure")
        for label,value in dtype_results.items():
            require(A.same(read_public_worker(A,custody,root,dtype_scope,DP,label,
                dtype_invocations[label]),value),
                "whole final dtype parent reader repeats with explicit parent producer context")
        require(A.same(read_python(A,custody,root,retained,scope,W,args.input_sha256),preflight),
                "complete initial Python/retained preflight repeats unchanged")
        final_admission = freeze(M.read_admission(root,root / FIXED["admission_input"]["path"],
            FIXED["admission_input"]["sha256"],cold_scope,scope / "shared-admission"))
        require(A.same(final_admission,initial_admission),"complete original producer repeats after all work")
        keep("final-shared-admission",final_admission)
        stopped = {}
        for name,item in report["phase_intents"].items():
            require(name in report["phases"],"every started required child has its original complete stopped receipt")
            value = R.stopped(A,custody,S,Path(item["directory"]),item["argv"],item["seconds"],
                report["phases"][name]["value"],set(item["allowed"]),item["empty_stderr"])
            require(A.same(value,report["phases"][name]),"all original terminal bytes/EOF/PID identities repeat unchanged")
            stopped[name] = value
        report["all_started_new_parent_processes_stopped"] = True
        completed = [row["completed_phase"] for row in report["parent_admission_reads"]]
        require(len(completed) == len(report["phase_intents"]) and len(set(completed)) == len(completed)
                and set(completed) == set(report["phase_intents"])
                and all(row["complete_child_stop_proven"] for row in report["parent_admission_reads"]),
                "every one of the actual source/reference/native child stops has its full main-thread producer read")
        report["every_started_child_followed_by_complete_parent_admission"] = True
        report["complete_stopped_new_workflow"] = put(scope / "complete-stopped-new-workflow.json",
            dict(schema="heptatorch.operator-inputs-empty-page-saved.complete-stopped-native-workflow.v1",
                complete_phases=stopped, complete_parent_admission_reads=report["parent_admission_reads"],
                complete_reference_completion_order=report["reference_completion_order"],
                complete_readbacks=report["readbacks"], original_cold_evidence=initial_admission["report"],
                all_original_limits_unchanged=True, all_declared_attempts_without_retry=True,
                native_numeric_qualification=False, full_PyTorch_qualification=False))
        expected = {"reference-none-source","reference-inputs-source","native-inputs-source",
            "reference-dtype-source","native-dtype-source","reference-prepare",
            "reference-none","reference-inputs","reference-dtype",
            "native-inputs-a","native-inputs-b","native-dtype-candidate-a","native-dtype-candidate-b"}
        require(set(report["phase_intents"]) == set(report["phases"]) == expected
                and report["complete_three_reference_families"]
                and set(inputs_results) == {"a","b"} and set(dtype_results) == {"candidate-a","candidate-b"}
                and report["primary_failure"] is None and not report["retention_failures"],
                "all original workloads and all complete stopped gates are necessary for new qualification")
        report["complete_four_native_runs"] = True
        report["native_numeric_qualification"] = True
        report["finite166_dtype_numeric_qualification"] = True
        report["status"] = PASS
    except BaseException as caught:
        failure("workflow",caught)
    finally:
        # Retain actual execution evidence independently of numerical acceptance.
        for role in ("none","inputs"):
            path = scope / ("reference-" + role) / "report.json"
            try:
                observed = retain_original_report(A,custody,path)
                if observed is not None:
                    flag = observed["value"]["actual_Torch_executed"]
                    require(flag is None or type(flag) is bool,"original actual reference three-state evidence")
                    report["actual_reference_states"][role] = flag
                    report.setdefault("retained_reference_reports",{})[role] = observed["report"]
            except BaseException as caught:
                failure("retain-reference-" + role,caught,retention=True)
        try:
            if (dtype_scope / "reference/reference-report.json").is_file():
                observed = reference_execution_evidence(A,custody,dtype_scope)
                report["actual_reference_states"]["dtype"] = observed["actual_Torch_reference"]
                report.setdefault("retained_reference_reports",{})["dtype"] = observed
        except BaseException as caught:
            failure("retain-reference-dtype",caught,retention=True)
        for short in ("a","b"):
            try:
                observed = retain_original_report(A,custody,scope / ("native-" + short) / "report.json")
                if observed is not None:
                    flag = observed["value"]["actual_native_HIA"]
                    require(type(flag) is bool,"original whole selected-input native execution evidence")
                    report["actual_native_states"]["inputs-" + short] = flag
                    report.setdefault("retained_native_reports",{})["inputs-" + short] = observed["report"]
            except BaseException as caught:
                failure("retain-inputs-" + short,caught,retention=True)
        for label in ("candidate-a","candidate-b"):
            try:
                observed = retain_original_report(A,custody,dtype_scope / "public-workers" / label / "REPORT.json")
                if observed is not None:
                    flag = observed["value"]["actual_HIA_execution"]
                    require(flag is None or type(flag) is bool,"original whole dtype native execution evidence")
                    report["actual_native_states"]["dtype-" + label] = flag
                    report.setdefault("retained_native_reports",{})["dtype-" + label] = observed["report"]
            except BaseException as caught:
                failure("retain-dtype-" + label,caught,retention=True)
        for key,states in (("actual_Torch_reference_execution",report["actual_reference_states"]),
                           ("actual_HIA_execution",report["actual_native_states"])):
            report[key] = (True if any(value is True for value in states.values()) else
                           None if any(value is None for value in states.values()) else False)
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as caught:
            failure("final-custody",caught,retention=True)
        if report["primary_failure"] is not None or report["retention_failures"] or report["status"] != PASS:
            report["status"] = FAIL
            report["native_numeric_qualification"] = False
            report["finite166_dtype_numeric_qualification"] = False
            if report["primary_failure"] is not None:
                put(scope / "FAILURE.json",report["primary_failure"])
        pin = put(scope / "workflow-report.json",report)
        summary = dict(schema="heptatorch.operator-inputs-empty-page-saved.native-workflow-summary.v1",
            status=report["status"], report=pin, primary_failure=report["primary_failure"],
            retention_failures=report["retention_failures"], population=report["population"],
            fixed_runtime=report["fixed_runtime"], runtime_counts=report["runtime_counts"],
            phases_intended=list(report["phase_intents"]), phases_stopped=list(report["phases"]),
            reference_completion_order=report["reference_completion_order"],
            reference_failures=report["reference_failures"], native_failures=report["native_failures"],
            parent_admission_reads=report["parent_admission_reads"],
            complete_same_job_SOURCE_and_two_cold=report["complete_same_job_SOURCE_and_two_cold"],
            complete_required_SOURCE=report["complete_required_SOURCE"],
            complete_three_reference_families=report["complete_three_reference_families"],
            complete_four_native_runs=report["complete_four_native_runs"],
            all_started_new_parent_processes_stopped=report["all_started_new_parent_processes_stopped"],
            every_started_child_followed_by_complete_parent_admission=
                report["every_started_child_followed_by_complete_parent_admission"],
            actual_reference_states=report["actual_reference_states"],
            actual_native_states=report["actual_native_states"],
            actual_CPython_SOURCE=report["actual_CPython_SOURCE"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_HIA_execution=report["actual_HIA_execution"],
            actual_Torch_reference_execution=report["actual_Torch_reference_execution"],
            native_numeric_qualification=report["native_numeric_qualification"],
            finite166_dtype_numeric_qualification=report["finite166_dtype_numeric_qualification"],
            full_PyTorch_qualification=False, known_GC_release_blocker_pending=True,
            experimental_GC_candidate=True, compatibility_qualification=False,
            original_source_outputs=506, experimental_source_outputs=86,
            saved_status_binding=W["saved_status_binding"])
        put(scope / "workflow-summary.json",summary)
        print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return 0 if report["status"] == PASS else 1


if __name__ == "__main__":
    raise SystemExit(main())
