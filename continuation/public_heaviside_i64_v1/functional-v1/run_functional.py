"""Run SOURCE19, the unchanged private Torch52 parent and the installed public52 entry.

An existing complete base-profile installation and original private reference
root are explicit inputs. This controller neither builds a different HIA image
nor substitutes a numerical model for Torch or the native executable.
"""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_heaviside_i64_v1/functional-v1/"
PHASES = (("source", 600), ("source-read", 600), ("reference", 2040), ("native", 600))
STATUS = "PASS_ACTUAL_INSTALLED_PUBLIC_HEAVISIDE52_FUNCTIONAL"
SCHEMA = "heptatorch.public-heaviside-i64.actual-functional-workflow.v1"


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    if input_path != root / PREFIX / "functional-input.json":
        raise ValueError("fixed entire functional input path")
    raw = input_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != input_sha256:
        raise ValueError("whole caller-bound functional input SHA256")
    declared = json.loads(raw)
    pin = declared["programs"]["native"]
    if pin["path"] != PREFIX + "native_heaviside.py":
        raise ValueError("exact fixed native entry path")
    path = root / pin["path"]
    body = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if actual != {key: pin[key] for key in actual}:
        raise ValueError("complete native entry identity")
    N = types.ModuleType("_public_heaviside_actual_native_entry")
    N.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), N.__dict__)
    A, custody, I, root, bodies, modules = N.bootstrap(root, input_path, input_sha256)
    own = I["programs"]["runner"]
    A.need(Path(__file__).absolute() == root / own["path"]
           and own["path"] == PREFIX + "run_functional.py"
           and A.same(declared, I), "entire actual parent and complete checked input")
    A.need(I["phase_seconds"] == {name: seconds for name, seconds in PHASES}
           and I["serial_phase_seconds"] == 3840,
           "fixed original per-phase limits with exact serial sum")
    return N, A, custody, I, root, bodies, modules


def commands(I, root, input_path, input_sha256, installation, reference_root, output, interpreter):
    def entry(role):
        return [interpreter, "-I", "-S", "-B", str(root / I["programs"][role]["path"])]
    sp = I["inputs"]["source"]
    source = ["--repository", str(root), "--input", str(root / sp["path"]),
              "--input-sha256", sp["sha256"], "--output", str(output / "source")]
    rp = I["inputs"]["reference"]
    reference = ["--repository", str(root), "--input", str(root / rp["path"]),
                 "--input-sha256", rp["sha256"], "--reference-root", str(reference_root),
                 "--output", str(output / "reference")]
    native = ["--repository", str(root), "--input", str(input_path),
              "--input-sha256", input_sha256, "--installation", str(installation),
              "--source-output", str(output / "source"),
              "--reference-output", str(output / "reference"), "--output", str(output / "native")]
    return {"source": entry("source") + ["--mode", "run"] + source,
            "source-read": entry("source") + ["--mode", "read"] + source,
            "reference": entry("reference") + ["run"] + reference,
            "native": entry("native") + ["run"] + native}


def stopped(A, custody, modules, directory, argv, seconds, returned=None):
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    saved = A.decode(raw)
    if returned is not None:
        A.need(A.same(saved, returned), "complete original returned and saved receipt")
    A.need("timed_out" not in saved and "execution_error" not in saved,
           "successful original supervisor omits timeout and execution error fields")
    B, S = modules["profile_reader"], modules["supervisor"]
    result = B.stopped(B.api(), custody, S, directory, argv, seconds, saved, {0}, False)
    A.need(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
           == custody.read(directory / "runner.stdout", limit=64 << 20),
           "entire original stdout mirror")
    return result


def execute_phase(A, custody, modules, directory, argv, seconds, root):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = modules["supervisor"].execute(
                argv, directory, seconds, cwd=root, mirror_stderr=False)
    frozen = A.decode(A.encode(returned))
    return stopped(A, custody, modules, directory, argv, seconds, frozen)


def source_read(A, custody, I, root, output):
    pin = I["inputs"]["source"]
    checked, SI, ip, bodies = A.bind_inputs(root, root / pin["path"], pin["sha256"], custody)
    A.need(checked == root, "same fixed SOURCE checkout")
    return A.read_source(root, SI, ip, custody, output / "source", bodies)


def reference_read(I, root, modules, output):
    pin = I["inputs"]["reference"]
    return modules["reference"].read_complete_reference(
        root, root / pin["path"], pin["sha256"], output / "reference")


def save_readback(A, output, name, value):
    raw = A.encode(value)
    A.json_report(output / name, value)
    return dict(path=name, **A.identity(raw))


def validate_stdout(A, modules, label, stdout, checked, previous):
    if label in ("source", "source-read"):
        A.need(stdout == dict(status=checked["value"]["status"],
            report={key: checked[key] for key in ("path", "blob_sha", "bytes", "sha256")},
            source_controls=19, client_files=14, qualification=A.QUALIFICATION),
            "complete actual SOURCE19 child stdout")
        if label == "source-read":
            A.need(A.same(stdout, previous["source"]), "independent SOURCE run/read stdout equal")
        return
    if label == "reference":
        fact = checked["report"]["fact"]
        A.need(stdout == dict(status=modules["reference"].PARENT_PASS,
               report=dict(path=fact["path"], **fact["identity"])),
               "whole original Torch52 parent report and stdout")
        return
    A.need(label == "native" and stdout == dict(
        status=checked["status"], report=checked["original_report"],
        cases=52, primary_calls=104, reference_successes=100, shape_refusals=4,
        continuations=4, native_operations=108, full_PyTorch_qualification=False),
        "complete actual native52 public function/method stdout")


def read_functional(repository, input_path, input_sha256, installation, reference_root, output):
    N, A, custody, I, root, bodies, modules = bootstrap(repository, input_path, input_sha256)
    output, installation, reference_root = (Path(value).absolute()
                                             for value in (output, installation, reference_root))
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == SCHEMA and report["status"] == STATUS
           and report["primary_failure"] is None and report["retention_errors"] == []
           and report["actual_SOURCE19"] is True and report["actual_Torch52"] is True
           and report["actual_native_public52"] is True
           and report["full_PyTorch_qualification"] is False
           and report["historical_qualification_transferred"] is False
           and report["installation"] == str(installation)
           and report["reference_root"] == str(reference_root)
           and report["repository"] == str(root)
           and A.same(report["input"], dict(path=str(Path(input_path).absolute()),
               **A.identity(custody.read(Path(input_path).absolute())))),
           "complete successful same-run finite functional report")
    interpreter = report["interpreter"]
    custody.read(Path(interpreter["path"]), interpreter, 32 << 20)
    argv = commands(I, root, Path(input_path).absolute(), input_sha256,
                    installation, reference_root, output, interpreter["path"])
    A.need([row["label"] for row in report["phases"]] == [name for name, _ in PHASES],
           "all four bounded phases in exact original order")
    previous = {}
    current = {}
    for row, (label, seconds) in zip(report["phases"], PHASES):
        A.need(row["seconds"] == seconds and row["argv"] == argv[label] and row["status"] == "PASS",
               "same exact child argv, timeout and completion")
        terminal = stopped(A, custody, modules, output / "stages" / label, argv[label], seconds)
        A.need(A.same(terminal, row["terminal"]), "entire stopped child return replays")
        stdout = A.decode(custody.read(output / "stages" / label / "runner.stdout", limit=64 << 20))
        if label in ("source", "source-read"):
            checked = source_read(A, custody, I, root, output)
        elif label == "reference":
            checked = reference_read(I, root, modules, output)
        else:
            checked = N.read_native(root, input_path, input_sha256, installation,
                                     output / "source", output / "reference", output / "native")
        validate_stdout(A, modules, label, stdout, checked, previous)
        A.need(A.same(row["stdout"], stdout), "full frozen child stdout")
        previous[label] = stdout
        current["source" if label == "source-read" else label] = checked
    A.need([pin["path"] for pin in report["readbacks"]] ==
           ["source-readback.json", "reference-readback.json", "native-readback.json"],
           "three complete stopped readback artifacts")
    for pin, role in zip(report["readbacks"], ("source", "reference", "native")):
        actual = custody.read(output / pin["path"], pin, 64 << 20)
        A.need(actual == A.encode(current[role]), "whole stopped readback value and original bytes")
    with N.installed_variant(A, custody, I, installation) as V:
        variant = V.read_variant(installation, source_profile=N.PROFILE, client_variant=N.VARIANT)
    for pin in report["variant_admissions"]:
        A.need(pin["path"] in ("variant-before.json", "variant-after.json"),
               "only two full profile admission snapshots")
        raw_variant = custody.read(output / pin["path"], pin, 64 << 20)
        A.need(raw_variant == A.encode(variant), "whole installed source and two-cold profile stayed unchanged")
    A.need([pin["path"] for pin in report["variant_admissions"]] ==
           ["variant-before.json", "variant-after.json"], "both original profile snapshots retained")
    pins = report["artifacts"]
    A.need([pin["path"] for pin in pins] == sorted({pin["path"] for pin in pins})
           and A.inventory(output) == sorted(["REPORT.json"] + [pin["path"] for pin in pins]),
           "complete exact same-run output inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    custody.stable()
    return dict(schema="heptatorch.public-heaviside-i64.complete-functional-readback.v1",
        status="PASS_COMPLETE_STOPPED_HEAVISIDE52_FUNCTIONAL_WORKFLOW",
        report=dict(path=str(output / "REPORT.json"), **A.identity(raw)),
        source_profile=N.PROFILE, client_variant=N.VARIANT, binary=variant["binary"],
        source19=True, actual_reference_cases=52, native_cases=52, primary_calls=104,
        reference_successes=100, shape_refusals=4, continuations=4, native_operations=108,
        complete_readbacks=report["readbacks"], complete_output_files=pins,
        original_source_version_equivalence_qualified=False, full_PyTorch_qualification=False,
        new_Torch_execution=False, new_HIA_execution=False)


def run_functional(repository, input_path, input_sha256, installation, reference_root, output):
    N, A, custody, I, root, bodies, modules = bootstrap(repository, input_path, input_sha256)
    installation, reference_root, output = (Path(value).absolute()
                                             for value in (installation, reference_root, output))
    for path in (installation, reference_root, output.parent):
        A.no_links(path)
        A.need(path.is_dir() and path.resolve(strict=True) == path, "existing canonical functional input root")
    A.need(not output.exists() and not output.is_symlink(), "fresh finite functional output")
    for other in (root, installation, reference_root):
        A.need(output != other and not output.is_relative_to(other) and not other.is_relative_to(output),
               "outputs remain separate from the original source, installation and private preparation")
    output.mkdir(mode=0o700)
    (output / "stages").mkdir(mode=0o700)
    interpreter = Path(sys.executable).resolve(strict=True)
    ip = dict(path=str(Path(input_path).absolute()), **A.identity(custody.read(Path(input_path).absolute())))
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", primary_failure=None, retention_errors=[],
        repository=str(root), input=ip, installation=str(installation), reference_root=str(reference_root),
        interpreter=dict(path=str(interpreter), **A.identity(custody.read(interpreter, limit=32 << 20))),
        phases=[], readbacks=[], variant_admissions=[],
        actual_SOURCE19=False, actual_Torch52=False, actual_native_public52=False,
        full_PyTorch_qualification=False, historical_qualification_transferred=False)
    primary, previous = None, {}
    try:
        with N.installed_variant(A, custody, I, installation) as V:
            initial = V.read_variant(installation, source_profile=N.PROFILE, client_variant=N.VARIANT)
        report["variant_admissions"].append(save_readback(A, output, "variant-before.json", initial))
        argv = commands(I, root, Path(input_path).absolute(), input_sha256,
                        installation, reference_root, output, str(interpreter))
        for label, seconds in PHASES:
            row = dict(label=label, seconds=seconds, argv=argv[label], status="RUNNING")
            report["phases"].append(row)
            if label == "reference":
                report["actual_Torch52"] = None
            if label == "native":
                report["actual_native_public52"] = None
            row["terminal"] = execute_phase(A, custody, modules, output / "stages" / label,
                                             argv[label], seconds, root)
            stdout = A.decode(custody.read(output / "stages" / label / "runner.stdout", limit=64 << 20))
            if label in ("source", "source-read"):
                checked = source_read(A, custody, I, root, output)
            elif label == "reference":
                checked = reference_read(I, root, modules, output)
            else:
                checked = N.read_native(root, input_path, input_sha256, installation,
                                        output / "source", output / "reference", output / "native")
            validate_stdout(A, modules, label, stdout, checked, previous)
            row.update(status="PASS", stdout=stdout)
            previous[label] = stdout
            if label == "source-read":
                report["readbacks"].append(save_readback(A, output, "source-readback.json", checked))
                report["actual_SOURCE19"] = True
            elif label == "reference":
                report["readbacks"].append(save_readback(A, output, "reference-readback.json", checked))
                report["actual_Torch52"] = True
            elif label == "native":
                report["readbacks"].append(save_readback(A, output, "native-readback.json", checked))
                report["actual_native_public52"] = True
        with N.installed_variant(A, custody, I, installation) as V:
            after = V.read_variant(installation, source_profile=N.PROFILE, client_variant=N.VARIANT)
        A.need(A.same(initial, after), "entire installed source, two-cold binary and fourteen clients unchanged")
        report["variant_admissions"].append(save_readback(A, output, "variant-after.json", after))
        custody.stable()
        report["status"] = STATUS
    except BaseException as error:
        primary = error
        report.update(status="FAIL_INSTALLED_PUBLIC_HEAVISIDE_FUNCTIONAL_WORKFLOW",
            primary_failure=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    finally:
        try:
            report["artifacts"] = modules["public_support"].artifact_manifest(A, custody, output)
        except BaseException as error:
            report["retention_errors"].append(dict(type=type(error).__name__, message=str(error),
                                                   traceback=traceback.format_exc()))
            report["status"] = "FAIL_INSTALLED_PUBLIC_HEAVISIDE_FUNCTIONAL_WORKFLOW"
            if primary is None:
                primary = error
        A.json_report(output / "REPORT.json", report)
    if primary is not None:
        raise primary
    return read_functional(root, input_path, input_sha256, installation, reference_root, output)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("mode", choices=("run", "read"))
    for key in ("repository", "input", "input-sha256", "installation", "reference-root", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    function = run_functional if args.mode == "run" else read_functional
    result = function(args.repository, args.input, args.input_sha256,
                      args.installation, args.reference_root, args.output)
    print(json.dumps(dict(status=result["status"], report=result["report"],
        source19=True, reference_cases=52, native_cases=52, primary_calls=104,
        continuations=4, full_PyTorch_qualification=False),
        sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
