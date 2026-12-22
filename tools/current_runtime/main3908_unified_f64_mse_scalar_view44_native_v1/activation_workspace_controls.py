#!/usr/bin/env python3
"""Finite SOURCE-only controls for the actual three-field activation function."""
import argparse
import copy
import hashlib
import tempfile
from pathlib import Path
import traceback
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("whole own4005 common")
C = types.ModuleType("unified4005_activation_controls_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def full_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                **C.identity(raw))


def run(config, template_raw, A):
    rows = []
    context = dict(repository="TrillionniumFoundation/HeptaTorch",
        workflow=config["workflow_name"], ref=config["allowed_refs"][0],
        job="native", run_id="901", run_attempt="2", head_sha="a"*40,
        detached_HEAD=dict(bytes=41, sha256="b"*64),
        relative_scope="build/unified4005-scalar-native/901-2")
    report_pin = dict(path="build/unified4005-scalar-native/901-2/source/current/source-report.json",
                      bytes=123, sha256="c"*64)
    template_pin = config["native_template"]
    template = C.decode(template_raw)

    def check(ok, name):
        C.need(ok, name)
        rows.append(dict(name=name, classification="NON_NATIVE_SOURCE_CONTROL", passed=True))

    def rejected(name, callback):
        try:
            callback()
        except ValueError as error:
            rows.append(dict(name=name, classification="NON_NATIVE_SOURCE_CONTROL",
                rejected=True, complete_error=dict(module=type(error).__module__,
                    name=type(error).__qualname__, representation=repr(error),
                    complete_traceback=traceback.format_exc())))
        else:
            raise ValueError("control unexpectedly admitted: " + name)

    active_raw, q = A.derive_active(template_raw, template_pin, context, report_pin)
    active = C.decode(active_raw)
    check(set(active) == set(template) and
          {name for name in active if active[name] != template[name]} == set(A.ACTIVE_FIELDS),
          "only native enabled/source qualification/status change")
    check(active["status"] == A.ACTIVE_STATUS and active["native_execution_enabled"] is True,
          "explicit new SOURCE activation permission")
    check(active["actual_native_image"] is None and active["native_qualification"] is None
          and q["native_qualification_granted"] is False,
          "permission never grants image qualification")
    restored = C.decode(active_raw)
    for name in A.ACTIVE_FIELDS:
        restored[name] = template[name]
    check(C.encode(restored) == template_raw, "entire exact template inverse")
    check(q["publication"] == q["source_publication"] == context["head_sha"]
          and q["same_run"] == context and q["complete_source_report"] == report_pin,
          "complete same-run source reference")
    check(q["candidate_source"] == template["candidate_source"]
          and active["actual_source_qualification"] == q
          and C.decode(template_raw) == template, "source identity and no mutation of input")
    again = A.derive_active(template_raw, template_pin, context, report_pin)
    check(again == (active_raw,q), "deterministic complete transition result")
    rejected("complete template whitespace changes its bound identity",
        lambda: A.derive_active(template_raw+b"\n", template_pin, context, report_pin))

    def changed_template(field, value):
        changed = C.decode(template_raw)
        changed[field] = value
        raw = C.encode(changed)
        return A.derive_active(raw, full_identity(raw), context, report_pin)
    rejected("already active template", lambda: changed_template("native_execution_enabled", True))
    rejected("old non-null source qualification", lambda: changed_template("actual_source_qualification", {}))
    rejected("old native image", lambda: changed_template("actual_native_image", dict(bytes=1,sha256="d"*64)))
    rejected("old native qualification", lambda: changed_template("native_qualification", {}))
    rejected("wrong image schema", lambda: changed_template("schema", "heptatorch.unified3991.native.v1"))
    rejected("wrong pending status", lambda: changed_template("status", A.ACTIVE_STATUS))
    noncanonical = C.encode(template).rstrip(b"\n")
    rejected("noncanonical complete template", lambda: A.derive_active(
        noncanonical, full_identity(noncanonical), context, report_pin))

    def changed_context(field, value):
        changed = copy.deepcopy(context)
        changed[field] = value
        return A.derive_active(template_raw, template_pin, changed, report_pin)
    rejected("invalid commit", lambda: changed_context("head_sha", "A"*40))
    rejected("zero run identity", lambda: changed_context("run_id", "0"))
    rejected("invalid attempt", lambda: changed_context("run_attempt", "2\ninjected"))
    rejected("other scope", lambda: changed_context("relative_scope", "build/unified4005-scalar-native/901-1"))

    def changed_report(field, value):
        changed = dict(report_pin)
        changed[field] = value
        return A.derive_active(template_raw, template_pin, context, changed)
    rejected("another run report", lambda: changed_report("path", "build/unified4005-scalar-native/900-2/source/current/source-report.json"))
    rejected("absolute report path", lambda: changed_report("path", "/tmp/source-report.json"))
    rejected("extra report identity key", lambda: changed_report("blob_sha", "d"*40))
    rejected("boolean byte count", lambda: changed_report("bytes", True))
    rejected("empty whole report", lambda: changed_report("bytes", 0))
    rejected("noncanonical report digest", lambda: changed_report("sha256", "C"*64))
    C.need(len(rows) == 25, "fixed finite activation control population")
    return dict(schema="heptatorch.unified4005.activation-transition-controls.v1",
        status="PASS_SOURCE_ONLY_ACTIVATION_TRANSITION_CONTROLS",
        complete_cases=rows, controls=len(rows),
        template=full_identity(template_raw), complete_modeled_active_identity=full_identity(active_raw),
        model_context=context, model_report_identity=report_pin,
        model_only=True, actual_SOURCE_report_received=False,
        actual_active_contract_written=False, actual_compiler=False, actual_native=False,
        actual_Torch=False, native_qualification_granted=False)


def run_workspace_controls(config, A, output_parent):
    """Exercise the actual root binder with explicit NON_NATIVE filesystem fixtures."""
    rows = []
    commit = "a" * 40

    def check(ok, name):
        C.need(ok, name)
        rows.append(dict(name=name, classification="NON_NATIVE_CHECKOUT_FIXTURE", passed=True))

    def rejected(name, callback):
        try:
            callback()
        except ValueError as error:
            rows.append(dict(name=name, classification="NON_NATIVE_CHECKOUT_FIXTURE",
                rejected=True, complete_error=dict(module=type(error).__module__,
                    name=type(error).__qualname__, representation=repr(error),
                    complete_traceback=traceback.format_exc())))
        else:
            raise ValueError("checkout control unexpectedly admitted: " + name)

    with tempfile.TemporaryDirectory(prefix="training4005-layout-", dir=output_parent) as temporary:
        workspace = Path(temporary).resolve(strict=True)
        roles = {"legacy": (workspace, config["checkout_layout"]["legacy_commit"]),
                 "active_native": (workspace/".native-active", commit),
                 "immutable_public": (workspace/".frontend", commit),
                 "upstream": (workspace/"upstream", config["upstream_commit"])}
        for root, head in roles.values():
            (root/".git").mkdir(parents=True)
            (root/".git/HEAD").write_bytes((head+"\n").encode("ascii"))
        active = roles["active_native"][0]

        def invoke(changed=None, actual_active=None, actual_workspace=None):
            return A.bind_checkout_layout(config if changed is None else changed, commit,
                workspace if actual_workspace is None else actual_workspace,
                active if actual_active is None else actual_active, C.Inputs())

        inputs = C.Inputs()
        value = A.bind_checkout_layout(config, commit, workspace, active, inputs)
        check(set(value["roots"]) == set(roles) and all(
            value["roots"][role] == dict(root=str(root), commit=head,
                detached_HEAD=C.identity((head+"\n").encode("ascii")))
            for role, (root, head) in roles.items()),
            "four exact detached checkout roles")
        check(value["canonical_workspace_unchanged"] is True
              and value["native_outputs_moved"] is False
              and inputs.recheck() == inputs.rows,
              "actual binder reads whole heads without mutating them")
        rejected("public checkout cannot be the native root",
                 lambda: invoke(actual_active=workspace/".frontend"))
        rejected("canonical legacy root cannot be the native root",
                 lambda: invoke(actual_active=workspace))
        for role, (root, wanted) in roles.items():
            path = root/".git/HEAD"
            before = path.read_bytes()
            path.write_bytes(("b"*40+"\n").encode("ascii"))
            try:
                rejected("stale complete detached HEAD: "+role, invoke)
            finally:
                path.write_bytes(before)
        backup = workspace/".native-real"
        active.rename(backup)
        active.symlink_to(backup, target_is_directory=True)
        try:
            rejected("symlinked active repository", invoke)
        finally:
            active.unlink()
            backup.rename(active)
        alias = workspace/"workspace-alias"
        alias.symlink_to(workspace, target_is_directory=True)
        try:
            rejected("workspace alias cannot replace canonical path",
                     lambda: invoke(actual_workspace=alias))
        finally:
            alias.unlink()
        changed = copy.deepcopy(config)
        changed["checkout_layout"]["public_relative"] = ".native-active/.frontend"
        rejected("nested or changed public root declaration", lambda: invoke(changed=changed))
        changed = copy.deepcopy(config)
        changed["active_repository"] = "GITHUB_WORKSPACE"
        rejected("historical in-place activation declaration", lambda: invoke(changed=changed))
    C.need(len(rows) == 12, "fixed twelve checkout-root controls")
    return dict(schema="heptatorch.training4005.checkout-root-controls.v1",
        status="PASS_NON_NATIVE_ACTUAL_ROOT_BINDER_CONTROLS", controls=len(rows),
        complete_cases=rows, actual_checkout_or_Git_execution=False,
        actual_SOURCE_report_received=False, actual_native=False, actual_Torch=False)


def run_config_controls(config_raw, A, output_parent, config_name):
    """Exercise the actual binder with whole config files and the existing identity reader."""
    original = C.decode(config_raw)
    C.need(C.encode(original) == config_raw, "complete canonical configuration control basis")
    root = output_parent / ("config-controls-" + Path(config_name).stem)
    C.need(not root.exists() and not root.is_symlink(), "fresh complete configuration control scope")
    root.mkdir(parents=True, exist_ok=False)
    actual_path = (A.HERE / config_name).resolve(strict=True)
    rows = []

    def execute(name, changed, expected_error=None, wrong_bound_hash=False):
        raw = C.encode(changed)
        path = root / (name + ".json")
        C.write_bytes(path, raw)
        case_inputs = C.Inputs()
        class RoutedInputs:
            def __init__(self):
                self.configuration_reads = 0
            def bind(self, candidate, expected=None):
                if Path(candidate).resolve(strict=True) == actual_path:
                    self.configuration_reads += 1
                    return case_inputs.bind(path, expected)
                return case_inputs.bind(candidate, expected)
        routed = RoutedInputs()
        digest = C.identity(raw)["sha256"]
        if wrong_bound_hash:
            digest = ("0" if digest[0] != "0" else "1") + digest[1:]
        args = types.SimpleNamespace(toolchain_contract_sha256=digest)
        row = dict(name=name, classification="NON_NATIVE_ACTUAL_CONFIG_BINDER_FILE_IO_CONTROL",
            complete_input=full_identity(raw), actual_function="bind_config")
        try:
            returned, returned_raw = A.bind_config(args, routed)
        except ValueError as error:
            C.need(expected_error is not None and str(error) == expected_error,
                   "configuration control rejected at the intended complete predicate")
            row.update(rejected=True, expected_error=expected_error,
                complete_error=dict(module=type(error).__module__, name=type(error).__qualname__,
                    representation=repr(error), complete_traceback=traceback.format_exc()))
        else:
            C.need(expected_error is None, "configuration control unexpectedly admitted: " + name)
            C.need(returned == changed and returned_raw == raw,
                   "entire actual current configuration binder return")
            row.update(passed=True, complete_return_identity=full_identity(returned_raw))
        C.need(routed.configuration_reads == 1, "one complete actual configuration read")
        row["complete_inputs"] = case_inputs.rows
        row["complete_inputs_after"] = case_inputs.recheck()
        rows.append(row)

    guard = "complete own4005 job/toolchain configuration"
    execute("current-complete-configuration", copy.deepcopy(original))
    changed = copy.deepcopy(original)
    changed["candidate_source"]["bytes"] += 1
    execute("wrong-source-byte-count", changed, guard)
    changed = copy.deepcopy(original)
    digest = changed["candidate_source"]["sha256"]
    changed["candidate_source"]["sha256"] = ("0" if digest[0] != "0" else "1") + digest[1:]
    execute("wrong-source-digest", changed, guard)
    for name, pair in (
        ("old-R5-source-pair", dict(bytes=13317010,
            sha256="043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb")),
        ("old-R7-source-pair", dict(bytes=13317100,
            sha256="be4e137f02607c316b6b38cf9beda9d53a08656d416e997639a3e35c0c98490c"))):
        changed = copy.deepcopy(original)
        changed["candidate_source"] = pair
        execute(name, changed, guard)
    changed = copy.deepcopy(original)
    changed["schema"] = "heptatorch.unrelated-configuration.v1"
    execute("wrong-configuration-schema", changed, guard)
    changed = copy.deepcopy(original)
    changed["native_image_qualification_transferred"] = True
    execute("transferred-native-qualification", changed, guard)
    changed = copy.deepcopy(original)
    changed["activation_controller"]["bytes"] += 1
    execute("wrong-controller-whole-identity", changed, "complete expected byte identity")
    execute("wrong-bound-configuration-hash", copy.deepcopy(original), "exact expected SHA-256", True)
    C.need(len(rows) == 9, "fixed nine actual configuration binder file IO controls")
    C.need(sum(row.get("passed", False) for row in rows) == 1
           and sum(row.get("rejected", False) for row in rows) == 8,
           "one actual current configuration and eight complete refusals")
    return dict(schema="heptatorch.view-audit-scratch.actual-config-binder-controls.v1",
        status="PASS_ACTUAL_CONFIG_BINDER_FILE_IO_CONTROLS_ONLY",
        complete_original_configuration=full_identity(config_raw), configuration_name=config_name,
        controls=len(rows), complete_cases=rows, actual_configuration_binder_executed=True,
        actual_SOURCE_report_received=False, actual_active_contract_written=False,
        actual_compiler=False, actual_native=False, actual_Torch=False,
        native_qualification_granted=False)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--toolchain-contract-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh finite SOURCE control output")
    inputs = C.Inputs()
    report = dict(schema="heptatorch.unified4005.activation-controls-execution.v1",
        status="FAIL", actual_compiler=False, actual_native=False, actual_Torch=False)
    primary = None
    try:
        config_raw = inputs.bind(HERE/"toolchain-workspace-contract.json", a.toolchain_contract_sha256)
        config = C.decode(config_raw)
        inputs.bind(Path(__file__), config["activation_controls"])
        template_raw = inputs.bind(HERE/"contract.json", config["native_template"])
        A = inputs.module(HERE/"activate_source_workspace.py", config["activation_controller"],
                          "actual_unified4005_source_activation")
        checked, checked_raw = A.bind_config(a, inputs)
        C.need(checked == config and checked_raw == config_raw, "actual complete layout-config inverse")
        report["complete_original_return"] = run(config, template_raw, A)
        output.parent.mkdir(parents=True, exist_ok=True)
        report["complete_workspace_control_return"] = run_workspace_controls(config, A, output.parent)
        report["complete_configuration_control_return"] = run_config_controls(
            config_raw, A, output.parent, "toolchain-workspace-contract.json")
        report["complete_inputs_after"] = inputs.recheck()
        report["status"] = "PASS_FINITE_SOURCE_ACTIVATION_CONTROLS"
    except BaseException as error:
        primary = error
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output,report)
        except BaseException as secondary:
            if primary is None:
                raise
            primary.add_note("finite control result persistence also failed: "+repr(secondary))
    print(C.encode(dict(status=report["status"],
        controls=report["complete_original_return"]["controls"],
        configuration_controls=report["complete_configuration_control_return"]["controls"],
        checkout_controls=report["complete_workspace_control_return"]["controls"],
        actual_native=False)).decode(),end="")


if __name__ == "__main__":
    main()
