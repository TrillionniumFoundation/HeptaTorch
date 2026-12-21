#!/usr/bin/env python3
"""Finite SOURCE-only controls for the actual three-field activation function."""
import argparse
import copy
import hashlib
from pathlib import Path
import traceback
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "096ab3266bd5f92875cec6ed4be43b95dc64dbd52f1e69019433cfcf7b63792c":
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
        config = C.decode(inputs.bind(HERE/"toolchain-contract.json", a.toolchain_contract_sha256))
        inputs.bind(Path(__file__), config["activation_controls"])
        template_raw = inputs.bind(HERE/"contract.json", config["native_template"])
        A = inputs.module(HERE/"activate_source.py", config["activation_controller"],
                          "actual_unified4005_source_activation")
        report["complete_original_return"] = run(config, template_raw, A)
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
        controls=report["complete_original_return"]["controls"],actual_native=False)).decode(),end="")


if __name__ == "__main__":
    main()
