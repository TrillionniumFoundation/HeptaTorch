#!/usr/bin/env python3
"""Own4005 same-run complete SOURCE admission; never grants native qualification."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8bf5c465f79e37dbd39cf3a7908e12d696e727f304b6c54fc03c22f0302cbec2":
    raise ValueError("complete own4005 common source")
C = types.ModuleType("unified4005_same_run_source_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
ACTIVE_FIELDS = ("native_execution_enabled", "actual_source_qualification", "status")
ACTIVE_STATUS = "AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED"
SOURCE_STATUS = "PASS_COMPLETE_MSE_SCALAR_BROADCAST_SOURCE_ONLY"


def require_identity(raw, expected):
    C.need(C.identity(raw) == {key: expected[key] for key in ("bytes", "sha256")},
           "whole fixed byte identity")
    if "blob_sha" in expected:
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        C.need(actual == expected["blob_sha"], "whole fixed Git blob identity")
    return raw


def bind_checkout_layout(config, commit, workspace, active_root, inputs):
    expected = dict(schema="heptatorch.training4005.canonical-legacy-workspace.v1",
        canonical_workspace="GITHUB_WORKSPACE",
        legacy_commit="670904d2fa16aa29a18d986ae4f2b7d1a0842bf4",
        active_relative=".native-active", public_relative=".frontend",
        upstream_relative="upstream", runtime_outputs_fixed_before_build=True,
        legacy_reader_unchanged=True)
    C.need(config["checkout_layout"] == expected
           and config["active_repository"] == "GITHUB_WORKSPACE/.native-active"
           and config["upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548"
           and re.fullmatch(r"[0-9a-f]{40}", commit) is not None,
           "complete fixed checkout-role declaration")
    workspace = Path(workspace)
    C.need(workspace.is_absolute() and workspace.resolve(strict=True) == workspace
           and workspace.is_dir() and not workspace.is_symlink(),
           "actual unchanged canonical GITHUB_WORKSPACE")
    active = C.relative(workspace, expected["active_relative"])
    public = C.relative(workspace, expected["public_relative"])
    upstream = C.relative(workspace, expected["upstream_relative"])
    C.need(Path(active_root) == active
           and active.resolve(strict=True) == active
           and public.resolve(strict=True) == public
           and upstream.resolve(strict=True) == upstream
           and len({workspace, active, public, upstream}) == 4,
           "fixed distinct final roots before SOURCE or native construction")
    roots = {"legacy": (workspace, expected["legacy_commit"]),
             "active_native": (active, commit), "immutable_public": (public, commit),
             "upstream": (upstream, config["upstream_commit"])}
    rows = {}
    for role, (root, wanted) in roots.items():
        git = root / ".git"
        C.need(root.is_dir() and git.is_dir() and not git.is_symlink(),
               "actual checkout Git directory: " + role)
        raw = inputs.bind(C.relative(root, ".git/HEAD"))
        C.need(raw == (wanted + "\n").encode("ascii"),
               "exact complete detached checkout HEAD: " + role)
        rows[role] = dict(root=str(root), commit=wanted, detached_HEAD=C.identity(raw))
    return dict(schema=expected["schema"], roots=rows,
        canonical_workspace_unchanged=True, native_outputs_moved=False)


def current_context(config, commit, scope, inputs):
    C.need(re.fullmatch(r"[0-9a-f]{40}", commit) is not None
           and os.environ.get("GITHUB_ACTIONS") == "true"
           and os.environ.get("GITHUB_SHA") == commit
           and os.environ.get("GITHUB_REPOSITORY") == config["repository"]
           and os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]
           and os.environ.get("GITHUB_JOB") == "native"
           and os.environ.get("GITHUB_REF") in config["allowed_refs"],
           "one explicitly bound current GitHub job and commit")
    run_id, attempt = os.environ.get("GITHUB_RUN_ID", ""), os.environ.get("GITHUB_RUN_ATTEMPT", "")
    C.need(re.fullmatch(r"[1-9][0-9]*", run_id) is not None
           and re.fullmatch(r"[1-9][0-9]*", attempt) is not None,
           "complete current run and attempt identities")
    layout = bind_checkout_layout(config, commit, Path(os.environ["GITHUB_WORKSPACE"]),
                                  C.ROOT, inputs)
    head = inputs.bind(C.relative(C.ROOT, ".git/HEAD"))
    C.need(head == (commit + "\n").encode("ascii"), "exact detached current checkout HEAD")
    expected = C.relative(C.ROOT, "build/unified4005-scalar-native/" + run_id + "-" + attempt)
    C.need(scope == expected and scope.absolute() == scope and scope.resolve() == scope,
           "fresh same-run scope under the bound repository")
    return dict(repository=config["repository"], workflow=config["workflow_name"],
        ref=os.environ["GITHUB_REF"], job="native", run_id=run_id, run_attempt=attempt,
        head_sha=commit, detached_HEAD=C.identity(head),
        relative_scope=scope.relative_to(C.ROOT).as_posix(), checkout_layout=layout)

def derive_active(template_raw, expected_template, context, report_pin):
    require_identity(template_raw, expected_template)
    template = C.decode(template_raw)
    C.need(C.encode(template) == template_raw
           and template["schema"] == "heptatorch.main3908.unified-f64-mse-scalar-broadcast-native.v1"
           and template["native_execution_enabled"] is False
           and template["actual_source_qualification"] is None
           and template["actual_native_image"] is None
           and template["native_qualification"] is None
           and template["status"] == "SOURCE_TEMPLATE_OWN4005_SCALAR_BROADCAST_IMAGE_REQUIRED",
           "complete original disabled own4005 template")
    C.need(type(context) is dict
           and re.fullmatch(r"[0-9a-f]{40}", context["head_sha"]) is not None
           and re.fullmatch(r"[1-9][0-9]*", context["run_id"]) is not None
           and re.fullmatch(r"[1-9][0-9]*", context["run_attempt"]) is not None,
           "complete same-run context")
    required_scope = "build/unified4005-scalar-native/" + context["run_id"] + "-" + context["run_attempt"]
    C.need(context["relative_scope"] == required_scope
           and set(report_pin) == {"path", "bytes", "sha256"}
           and report_pin["path"] == required_scope + "/source/current/source-report.json"
           and type(report_pin["bytes"]) is int and report_pin["bytes"] > 0
           and re.fullmatch(r"[0-9a-f]{64}", report_pin["sha256"]) is not None,
           "one whole actual report in this exact new run scope")
    qualification = dict(schema="heptatorch.mse4005.scalar-broadcast-actual-source-qualification.v1",
        status="PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY",
        publication=context["head_sha"], source_publication=context["head_sha"],
        candidate_source=template["candidate_source"],
        complete_source_report=dict(report_pin), same_run=dict(context),
        native_qualification_granted=False)
    active = C.decode(template_raw)
    active.update(native_execution_enabled=True, actual_source_qualification=qualification,
                  status=ACTIVE_STATUS)
    changed = [name for name in active if active[name] != template[name]]
    C.need(set(changed) == set(ACTIVE_FIELDS) and len(changed) == 3
           and set(active) == set(template), "only the three explicit active contract fields")
    active_raw = C.encode(active)
    restored = C.decode(active_raw)
    for name in ACTIVE_FIELDS:
        restored[name] = template[name]
    C.need(C.encode(restored) == template_raw, "whole native template inverse")
    return active_raw, qualification


def bind_config(args, inputs):
    raw = inputs.bind(HERE / "toolchain-workspace-contract.json", args.toolchain_contract_sha256)
    config = C.decode(raw)
    C.need(config["schema"] == "heptatorch.training-unified.fresh-toolchain.v1"
           and config["native_image_qualification_transferred"] is False
           and config["candidate_source"]["bytes"] == 13271231
           and config["candidate_source"]["sha256"] ==
               "2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e",
           "complete own4005 job/toolchain configuration")
    original_raw = inputs.bind(HERE / "toolchain-contract.json",
                               config["original_fresh_toolchain_contract"])
    require_identity(original_raw, config["original_fresh_toolchain_contract"])
    original = C.decode(original_raw)
    extra = {"original_fresh_toolchain_contract", "checkout_layout"}
    C.need(set(config) == set(original) | extra
           and original["active_repository"] == "GITHUB_WORKSPACE"
           and config["active_repository"] == "GITHUB_WORKSPACE/.native-active",
           "explicit canonical legacy and separate current-native checkout")
    restored = C.decode(raw)
    for name in ("activation_controller", "activation_controls", "active_repository"):
        restored[name] = original[name]
    for name in extra:
        del restored[name]
    C.need(C.encode(restored) == original_raw,
           "whole original fresh-toolchain contract inverse")
    inputs.bind(Path(__file__), config["activation_controller"])
    return config, raw

def original_source(config, template, scope, output, inputs, report):
    source_pin, checker_pin = template["source_contract"], template["source_checker"]
    C.need(source_pin == config["source_contract"]
           and checker_pin == config["source_checker"],
           "one complete source contract and original checker")
    source = C.decode(inputs.bind(C.relative(C.ROOT, source_pin["path"]), source_pin))
    checker = inputs.module(C.relative(C.ROOT, checker_pin["path"]), checker_pin,
                            "unified4005_actual_source_checker")
    checker.validate_contract(source)
    destination = scope / "source/current"
    destination.mkdir(parents=True, exist_ok=False)
    attempt = dict(status="ENTERED_ONCE", checker=checker_pin,
        source_contract=source_pin, original_return_captured=False)
    report["original_SOURCE_attempt"] = attempt
    try:
        returned = checker.run(destination)
    except BaseException as primary:
        attempt.update(status="ORIGINAL_SOURCE_RAISED",
            original_error=dict(module=type(primary).__module__, name=type(primary).__qualname__,
                representation=repr(primary), complete_traceback=traceback.format_exc()))
        try:
            raw = inputs.bind(destination / "source-report.json")
            C.write_bytes(output / "original-SOURCE-failure-report.json", raw)
            attempt["complete_original_failure_report"] = C.identity(raw)
        except BaseException as secondary:
            attempt["failure_report_capture_secondary"] = dict(
                module=type(secondary).__module__, name=type(secondary).__qualname__,
                representation=repr(secondary), complete_traceback=traceback.format_exc())
        raise
    attempt["original_return"] = returned
    attempt["original_return_captured"] = True
    C.write(output / "complete-original-SOURCE-return.json", returned)
    raw = inputs.bind(destination / "source-report.json")
    C.write_bytes(output / "complete-original-SOURCE-report.json", raw)
    attempt["complete_original_report"] = C.identity(raw)
    value = C.decode(raw)
    C.need(returned is None and C.encode(value) == raw,
           "original None return and canonical full report captured before validation")
    binder = lambda pin: inputs.bind(C.relative(C.ROOT, pin["path"]), pin)
    validated = checker.validate_complete_source_report(value, source, binder)
    C.need(validated is True and value["status"] == SOURCE_STATUS
           and value["actual_CPython_SOURCE"] is True
           and value["source"] == config["candidate_source"]
           and all(value[name] is False for name in ("actual_compiler", "actual_linker",
               "actual_native", "actual_Torch", "actual_qualification_inherited"))
           and value["native_image"] is None and value["actual_native_qualification"] == "HOLD"
           and value["complete_inputs"] == value["complete_inputs_after"]
           and "complete_failure" not in value,
           "complete actual SOURCE only; never image or numeric qualification")
    attempt.update(status="PASS_COMPLETE_ORIGINAL_SOURCE", complete_validation_return=validated)
    return dict(path=(destination / "source-report.json").relative_to(C.ROOT).as_posix(),
                **C.identity(raw))


def immutable_recheck_except(inputs, changed_path):
    result = {}
    for name, before in inputs.rows.items():
        if Path(name) == changed_path:
            continue
        unused, after = C.regular(Path(name), before["identity"])
        C.need(after == before, "every non-mutated complete input remains physically unchanged")
        result[name] = after
    return result


def activate(args, config, config_raw, context, scope, output, inputs, report):
    template_pin = config["native_template"]
    C.need(args.contract_sha256 == template_pin["sha256"], "exact frozen template CLI")
    template = C.contract(args.contract_sha256, inputs)
    template_path = HERE / "contract.json"
    template_raw = inputs.bind(template_path, template_pin)
    require_identity(template_raw, template_pin)
    C.need(template["candidate_source"] == config["candidate_source"]
           and template["tools"] == config["native_tools"], "own image and original fixed tools")
    C.write_bytes(output / "native-template.before.json", template_raw)
    report_pin = original_source(config, template, scope, output, inputs, report)
    active_raw, qualification = derive_active(template_raw, template_pin, context, report_pin)
    report["qualification"] = qualification
    report["complete_inputs_before_mutation"] = inputs.recheck()
    C.write_bytes(output / "native-contract.after.json", active_raw)
    C.write(output / "source-qualification.json", qualification)
    inverse = dict(schema="heptatorch.unified4005.active-template-inverse.v1",
        before=C.identity(template_raw), after=C.identity(active_raw),
        changed_fields=list(ACTIVE_FIELDS), whole_original_template_restored=True,
        native_qualification_granted=False, actual_image=None)
    C.write(output / "native-contract-inverse.json", inverse)
    staged = HERE / ("contract.active-" + context["run_id"] + "-" + context["run_attempt"] + ".pending")
    C.need(not staged.exists() and not staged.is_symlink(), "fresh one-use contract staging path")
    current, before = C.regular(template_path, template_pin)
    C.need(current == template_raw, "complete unchanged template immediately before replacement")
    C.write_bytes(staged, active_raw, stat.S_IMODE(before["physical"]["mode"]))
    report["working_contract_replacement_attempted"] = True
    C.write(output / "contract-replacement-intent.json", dict(
        path=str(template_path), staged=str(staged), before=C.identity(template_raw),
        after=C.identity(active_raw), context=context, changed_fields=list(ACTIVE_FIELDS)))
    os.replace(staged, template_path)
    fd = os.open(HERE, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    reread, fact = C.regular(template_path, C.identity(active_raw))
    C.need(reread == active_raw, "complete active native contract readback")
    expected_again, qualification_again = derive_active(template_raw, template_pin, context, report_pin)
    C.need(expected_again == reread and qualification_again == qualification,
           "complete three-field transition after physical replacement")
    report["complete_inputs_after_except_exact_native_contract"] = immutable_recheck_except(
        inputs, template_path)
    report.update(status="PASS_ACTUAL4005_SOURCE_BOUND_ACTIVE_TEMPLATE_ONLY",
        active_contract=fact, immutable_template=template_pin,
        source_report=report_pin, working_contract_replacement_complete=True,
        native_execution_permission_only=True, native_qualification_granted=False,
        actual_native_image=None)
    C.write(output / "active-contract-identity.json", dict(path=str(template_path),
        identity=C.identity(reread), complete_physical_fact=fact,
        status=report["status"], context=context, native_qualification_granted=False))


def verify_prepared(args, config, config_raw, context, scope, output, inputs, report):
    activation = scope / "activation"
    prior = C.decode(inputs.bind(activation / "result.json"))
    C.need(prior["status"] == "PASS_ACTUAL4005_SOURCE_BOUND_ACTIVE_TEMPLATE_ONLY"
           and prior["context"] == context and prior["native_qualification_granted"] is False
           and prior["working_contract_replacement_complete"] is True,
           "complete earlier same-run SOURCE activation")
    template_raw = inputs.bind(activation / "native-template.before.json", config["native_template"])
    report_pin = prior["source_report"]
    inputs.bind(C.relative(C.ROOT, report_pin["path"]), report_pin)
    wanted, qualification = derive_active(template_raw, config["native_template"], context, report_pin)
    spec = C.contract(args.contract_sha256, inputs)
    active_raw = inputs.bind(HERE / "contract.json", C.identity(wanted))
    C.need(active_raw == wanted and spec["actual_source_qualification"] == qualification
           and prior["qualification"] == qualification,
           "complete same-run active bytes and exact immutable template inverse")
    build = inputs.module(HERE / "build.py", spec["local_inputs"]["build.py"],
                          "unified4005_original_native_build_admission")
    returned = build.source_admission(spec, scope / "prepared-source", inputs)
    C.write(output / "complete-original-source-admission-return.json", returned)
    report["complete_original_source_admission_return"] = returned
    C.need(type(returned) is dict and returned == qualification
           and returned["native_qualification_granted"] is False,
           "original source_admission returns one exact qualification dict")
    report.update(status="PASS_ORIGINAL4005_SOURCE_ADMISSION_BEFORE_COMPILER",
        complete_inputs_after=inputs.recheck(), native_qualification_granted=False,
        actual_compiler=False, actual_native=False, actual_image=None)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--phase", choices=("activate", "prepared"), required=True)
    p.add_argument("--contract-sha256", required=True)
    p.add_argument("--toolchain-contract-sha256", required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--scope", type=Path, required=True)
    args = p.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython"
           and sys.version_info[:2] == (3,12) and sys.flags.isolated
           and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "actual isolated CPython3.12 -I -S -B with assertions")
    inputs = C.Inputs()
    config, config_raw = bind_config(args, inputs)
    scope = args.scope.absolute()
    context = current_context(config, args.commit, scope, inputs)
    if args.phase == "activate":
        C.need(not scope.exists(), "never reuse an attempted native workflow scope")
        scope.mkdir(parents=True, exist_ok=False)
        output = scope / "activation"
    else:
        C.need(scope.is_dir(), "same-run scope already exists")
        output = scope / "pre-native-source-admission"
    output.mkdir(exist_ok=False)
    report = dict(schema="heptatorch.unified4005.same-run-source-activation.v1",
        status="ENTERED_ONCE", phase=args.phase, context=context,
        toolchain_contract=C.identity(config_raw), source_contract=config["source_contract"],
        working_contract_replacement_attempted=False, working_contract_replacement_complete=False,
        actual_compiler=False, actual_native=False, actual_Torch=False,
        native_qualification_granted=False, actual_image=None)
    C.write(output / "invocation.json", dict(argv=list(sys.argv), phase=args.phase,
        context=context, toolchain_contract=C.identity(config_raw), no_prior_scope_reused=True))
    primary = None
    try:
        if args.phase == "activate":
            activate(args, config, config_raw, context, scope, output, inputs, report)
        else:
            verify_prepared(args, config, config_raw, context, scope, output, inputs, report)
    except BaseException as error:
        primary = error
        report.update(status="FAIL", complete_error=dict(module=type(error).__module__,
            name=type(error).__qualname__, representation=repr(error),
            complete_traceback=traceback.format_exc()))
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "result.json", report)
        except BaseException as secondary:
            if primary is None:
                raise
            primary.add_note("complete SOURCE terminal persistence also failed: " + repr(secondary))
    print(C.encode(dict(status=report["status"], phase=args.phase,
        actual_native=False, native_qualification_granted=False)).decode(), end="")


if __name__ == "__main__":
    main()
