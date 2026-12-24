"""Same-job joint cold-image admission and original truth79 readback.
This adapter never substitutes an earlier native image or executes a historical qualification.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import types

SUPPORT = {"path":"continuation/truth_owner_readonly_successor_v1/native-workflow-v1/workflow_support.py","blob_sha":"a63925e27c6fa022302ea50958321b21b3ba41e5","bytes":7426,"sha256":"02fab6c5786b8a075fea23467e397870960cbf271a328960b17f7250ef07a47d"}
PREFIX = "continuation/current_core_joint_repairs_v1/truth79-native-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")

def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed truth workflow support")
    F = types.ModuleType("truth_readonly_workflow_support")
    F.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), F.__dict__)
    C, root = F.bootstrap(args.repository)
    C.physical(path, SUPPORT)
    return C, F, root


def local(C, F, root, pin, name):
    value = F.load(C, root, pin, name)
    sys.modules.pop(name, None)
    return value


def bind(C, F, root, args, role, program):
    C.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual joint truth79 x86-64 process")
    path = Path(args.input)
    C.need(path == root / PREFIX / "workflow-input.json", "exact joint truth79 input path")
    raw, own = C.physical(path)
    C.need(C.identity(raw)["sha256"] == args.input_sha256, "complete caller-bound joint truth input")
    W = C.decode(raw)
    C.need(W["schema"] == "heptatorch.current-core.joint-truth79.workflow-input.v1"
           and W["self_path"] == PREFIX + "workflow-input.json", "exact successor workflow schema")
    registry, compiled = {}, []
    for pin in W["files"]:
        C.checked_pin(pin)
        C.need(pin["path"] not in registry, "unique complete joint truth dependency")
        body, fact = C.physical(root / pin["path"], pin)
        registry[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    C.need(len(registry) == W["complete_input_files"]
           and len(compiled) == W["complete_python_files"]
           and sum(pin["bytes"] for pin in W["files"]) == W["full_file_bytes"],
           "complete exact current input and compilation roster")
    for pin in list(W["programs"].values()) + list(W["inputs"].values()) + [W["parser_derivation"]]:
        C.need(pin == registry.get(pin["path"]), "every current role has its exact complete fixed identity")
    C.need(W["programs"][role]["path"] == str(Path(program).absolute().relative_to(root)),
           "actual fixed joint truth entry")
    C.need(W["programs"]["original_support"] == SUPPORT
           and W["public_fields"] == list(PUBLIC_FIELDS)
           and W["phase_deadlines"] == {"source": 600, "native": 2040},
           "original public context and unchanged bounded truth phase deadlines")
    public = {key: os.environ[key] for key in PUBLIC_FIELDS}
    C.need(all(type(v) is str and v and "\0" not in v for v in public.values())
           and public["GITHUB_ACTIONS"] == "true"
           and public["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and public["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and public["GITHUB_JOB"] == "joint-cold"
           and public["GITHUB_WORKFLOW"] == W["workflow_name"]
           and len(public["GITHUB_SHA"]) == 40
           and all(c in "0123456789abcdef" for c in public["GITHUB_SHA"])
           and public["GITHUB_RUN_ID"].isdigit() and public["GITHUB_RUN_ATTEMPT"].isdigit(),
           "actual same authorized joint job context")
    scope = Path(args.scope)
    workspace, temporary = Path(public["GITHUB_WORKSPACE"]), Path(public["RUNNER_TEMP"])
    retained = workspace / ".joint-cold-retained"
    for item in (root, retained, scope, temporary):
        C.need(item.is_absolute() and item.resolve(strict=True) == item and item.is_dir()
               and not any(p.is_symlink() for p in (item, *item.parents)), "canonical actual job roots")
    C.need(root == workspace / ".joint-cold-current"
           and scope.parent == temporary
           and scope.name == "heptatorch-joint-repairs-cold-" + public["GITHUB_RUN_ID"] + "-" + public["GITHUB_RUN_ATTEMPT"]
           and not scope.is_relative_to(workspace), "original joint checkout and evidence scope")
    C.need(C.physical(root / ".git/HEAD")[0] == (public["GITHUB_SHA"] + "\n").encode()
           and C.physical(retained / ".git/HEAD")[0] == (W["retained_commit"] + "\n").encode(),
           "current and immutable retained detached heads")
    context = C.decode(C.physical(scope / "current-job.json")[0])
    C.need(context == public, "whole original joint producer context equals this actual process context")
    workflow, workflow_fact = C.physical(root / W["workflow_path"])
    C.need(workflow == W["workflow_template"].replace("@JOINT_TRUTH_INPUT_SHA256@", args.input_sha256).encode(),
           "whole actual workflow and exact current fixed input")
    JW = F.document(C, root, W["inputs"]["joint_workflow"])
    C.need(JW["schema"] == "heptatorch.current-core.joint-cold-workflow-input.v1"
           and JW["programs"]["runner"] == W["programs"]["joint_runner"]
           and JW["core_program"] == W["programs"]["joint_core"]
           and JW["core_input"] == W["inputs"]["joint_source"]
           and JW["cold_input"] == W["inputs"]["joint_cold"]
           and JW["programs"]["outer"] == W["programs"]["outer"]
           and JW["programs"]["phase_reader"] == W["programs"]["phase_reader"]
           and JW["retained_commit"] == W["retained_commit"],
           "unchanged complete joint SOURCE and two-cold contract")
    for pin in JW["files"]:
        C.need(registry.get(pin["path"]) == pin, "every original joint dependency retained unchanged")
    Tpin = W["inputs"]["truth"]
    actual_root, T, truth_input = C.load_inputs(root, root / Tpin["path"], Tpin["sha256"])
    C.need(actual_root == root and Tpin == W["original_truth_input"]
           and W["original_truth_client14"] == T["client"]
           and len(T["client"]) == 14, "all original truth79 client bytes and case input")
    return W, own, public, compiled, scope, JW, T, truth_input, workflow_fact


def read_joint(C, F, root, W, scope, public):
    JW = F.document(C, root, W["inputs"]["joint_workflow"])
    J = local(C, F, root, W["programs"]["joint_runner"], "truth79_original_joint_controller")
    A = local(C, F, root, W["programs"]["joint_core"], "truth79_original_joint_core")
    R = local(C, F, root, W["programs"]["phase_reader"], "truth79_original_phase_reader")
    S = local(C, F, root, W["programs"]["outer"], "truth79_original_outer_reader")
    custody = A.Custody()
    I = A.decode(custody.read(root / W["inputs"]["joint_source"]["path"], W["inputs"]["joint_source"]))
    executable = Path(sys.executable).resolve(strict=True)
    context_raw, context_fact = C.physical(scope / "current-job.json")
    C.need(C.decode(context_raw) == public, "complete actual original producer context")
    raw, fact = C.physical(scope / "workflow-report.json", track=False)
    report = C.decode(raw)
    C.need(report["schema"] == "heptatorch.current-core.joint-repairs.actual-source-two-cold.v1"
           and report["status"] == "PASS_ACTUAL_FOUR_REPAIR_SOURCE_AND_TWO_COLD_ONLY"
           and report.get("primary") is None and report.get("retention_error") is None
           and report["actual_context"] == public
           and report["complete_same_job_SOURCE"] is True
           and report["complete_same_job_two_cold"] is True
           and report["actual_HIA_compilation"] is True
           and report["physical_relocation_verification"] is True
           and report["actual_HIA_execution"] is False and report["actual_Torch"] is False
           and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False,
           "whole original same-job SOURCE and two-cold result without transferred numeric qualification")
    C.need(set(report["phases"]) == set(report["phase_intents"]) == {"recovery", "apply", "cold"},
           "three exact original joint phases")
    expected_argv = {
        "recovery": [str(executable), "-I", "-S", "-B",
            str(root / JW["recovery_programs"]["recover"]["path"]),
            "--repository", str(root), "--input", str(root / JW["recovery_input"]["path"]),
            "--input-sha256", JW["recovery_input"]["sha256"],
            "--retained-root", str(Path(public["GITHUB_WORKSPACE"]) / ".joint-cold-retained"),
            "--output", str(scope / "recovered")],
        "apply": [str(executable), "-I", "-S", "-B", str(root / JW["core_program"]["path"]),
            "--repository", str(root), "--input", str(root / JW["core_input"]["path"]),
            "--input-sha256", JW["core_input"]["sha256"],
            "--source", str(scope / "recovered/source70"),
            "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")],
        "cold": [str(executable), "-I", "-S", "-B", str(root / JW["programs"]["cold"]["path"]), "run",
            "--repository", str(root), "--input", str(root / JW["cold_input"]["path"]),
            "--input-sha256", JW["cold_input"]["sha256"], "--repair", str(scope / "repair"),
            "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
            "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
            "--output", str(scope / "two-cold")]}
    C.need(report["complete_compiled_python"] == [p for p in JW["files"] if p["path"].endswith(".py")]
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True,
           "complete original joint compilation and custody statements")
    for name in ("recovery", "apply", "cold"):
        saved, intent = report["phases"][name], report["phase_intents"][name]
        C.need(intent["argv"] == expected_argv[name], "independently reconstructed exact original phase argv")
        C.need(intent["directory"] == str(scope / (name + "-process"))
               and intent["seconds"] == JW["deadlines_seconds"][name],
               "exact original bounded phase location and deadline")
        repeated = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"],
                             intent["seconds"], saved["value"], {0})
        C.need(A.same(repeated, saved), "whole original process-tree receipt and both complete streams")
    recovery = J.recovered_source(A, custody, R, scope)
    C.need(A.same(recovery, report["complete_original_recovery"]), "complete original86 remains bound")
    source = J.read_source(A, custody, R, root, scope, JW, I)
    cold = J.read_cold(A, custody, R, root, scope, JW, I, executable)
    source_raw, source_fact = C.physical(scope / "complete-source-readback.json", track=False)
    cold_raw, cold_fact = C.physical(scope / "complete-cold-readback.json", track=False)
    C.need(A.same(C.decode(source_raw), source) and A.same(C.decode(cold_raw), cold),
           "whole original source and both cold readbacks reconstructed without a summary substitute")
    C.need(report["complete_source_readback"] == {"path": source_fact["path"], **source_fact["identity"]}
           and report["complete_cold_readback"] == {"path": cold_fact["path"], **cold_fact["identity"]},
           "original controller names the exact complete readback files")
    selected = cold["complete_cold_builds"][0]["products"]["heptatorch"]
    C.need(selected["path"] == str(scope / "two-cold/cold-a/native/heptatorch"),
           "only this job's first freshly rebuilt joint image")
    image_raw, image_fact = C.physical(Path(selected["path"]), selected)
    C.need(image_raw.startswith(b"\x7fELF"), "complete verified current joint executable")
    custody.stable()
    return {"schema": "heptatorch.current-core.joint-truth79.complete-cold-admission.v1",
            "status": "PASS_COMPLETE_SAME_JOB_JOINT_COLD_ADMISSION_ONLY",
            "actual_public_job": public, "context_record": context_fact,
            "joint_workflow_input": W["inputs"]["joint_workflow"],
            "joint_source_input": W["inputs"]["joint_source"],
            "joint_cold_input": W["inputs"]["joint_cold"],
            "original_joint_controller_report": fact,
            "complete_original_source_readback": source_fact,
            "complete_original_cold_readback": cold_fact,
            "complete_source_report": C.physical(scope / "repair/REPORT.json", track=False)[1],
            "complete_cold_report": C.physical(scope / "two-cold/REPORT.json", track=False)[1],
            "image": selected, "image_fact": image_fact,
            "two53_original_tool_processes": 106, "products_each": 56,
            "original_unchanged_objects_each": 48, "physical_external_relocations_each": 22177,
            "all_original_joint_SOURCE_controls_reexecuted": True,
            "original_numeric_qualification_transferred": False}


def read_source(C, F, root, W, scope, directory, public):
    E = local(C, F, root, W["programs"]["reader"], "truth79_original_source_reader")
    actual = E.read_source(C, F, root, W, directory, public)
    before = actual["value"]["complete_joint_admission_before"]
    after = actual["value"]["complete_joint_admission_after"]
    current = read_joint(C, F, root, W, scope, public)
    C.need(before == after == current, "complete original joint image unchanged across actual truth SOURCE")
    return {"original_source": actual, "complete_joint_admission": current}


def read_native(C, F, root, W, scope, directory, public):
    E = local(C, F, root, W["programs"]["reader"], "truth79_original_native_reader")
    joint = read_joint(C, F, root, W, scope, public)
    image_pin = joint["image"]
    Tpin, T = W["inputs"]["truth"], F.document(C, root, W["inputs"]["truth"])
    suite = E.local_module(C, root, W["programs"]["suite"], "truth79_original_stopped_suite")
    owner = E.local_module(C, root, T["owner_observer"], "truth79_original_stopped_owner")
    proof = E.truth_native(C, root, Tpin, T, directory, suite, owner,
                           {key: image_pin[key] for key in ("bytes", "sha256")}, public)
    report = proof["value"]
    facts = E.current_source_receipts(C, root, W, report["all_fixed_inputs_after"], report["workflow_input"])
    C.need(report["actual_public_job"] == public
           and report["original_truth_input"] == Tpin
           and report["original_truth_client14"] == T["client"]
           and report["complete_compiled_python"] == [p for p in W["files"] if p["path"].endswith(".py")]
           and facts.get(image_pin["path"]) == report["actual_native_image"] == joint["image_fact"],
           "all current fixed source receipts and original truth14 bind the actual joint image")
    C.need(report["native_image_modified"] is True
           and report["native_image_recompiled_here"] is False
           and report["original_image_identity_used_as_acceptance"] is False
           and report["original_native_functions_called_unchanged"] is True
           and report["current_suite"] == W["programs"]["suite"]
           and report["image_source_contract"] == joint["complete_cold_report"]
           and report["current_source_repair"] == joint["complete_source_report"]
           and report["current_two_cold_image"] == image_pin
           and report["complete_joint_admission_before"] == report["complete_joint_admission_after"] == joint,
           "whole original truth79 is admitted against this same-job jointly repaired two-cold image")
    for case in proof["complete_case_readbacks"]:
        rows = [row["record"] for row in case["complete_original_owners"]["captures"]]
        C.need(all(type(row["live"]) is int and row["live"] == 1 for row in rows)
               and len({(rows[i]["pointer"], rows[i]["length"], rows[i]["live"])
                        for i in (1, 2, 3, 4)}) == 1,
               "all original truth/item/metadata whole Owner pointer length and live values preserved")
    return {"original_truth_native": proof, "complete_joint_admission": joint}
