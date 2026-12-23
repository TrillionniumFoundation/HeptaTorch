"""Actual CPython tests of the complete copied public package import boundary.

No Runtime or native Tensor operation is executed. These controls use the same
physical package importer, unchanged initializer binder and cleanup functions as
the actual public native children.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def run(base, root, I, output, importer, remover, binder, extension, verifier, execute):
    base.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
              and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
              and __debug__, "actual isolated unoptimized CPython3.12 interface controls")
    output = output.absolute()
    base.need(not output.exists() and output.resolve() == output, "fresh actual interface control output")
    output.mkdir(parents=True)
    def read(pin):
        path = root / pin["path"]
        raw, fact = base.whole(path)
        base.need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
                  "whole actual interface source " + pin["path"])
        sources[str(path)] = fact
        return raw
    sources = {}
    report = dict(schema="heptatorch.f64.mean-ad.public-import-source-controls.v1",
                  status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
                  actual_HIA_compiler=False, controlled_cases=[],
                  complete_source_inputs=sources, complete_retention_errors=[],
                  copied_original_nn_and_optimizer_sources_unchanged=True,
                  manual_package_export_alias_assigned=False, numerical_qualification_claimed=False)
    primary = None
    try:
        report["complete_compiled_programs"] = []
        for role, pin in I["programs"].items():
            raw = read(pin)
            base.need(pin["path"].endswith(".py"), "every generated program is an explicit Python source")
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            report["complete_compiled_programs"].append(dict(role=role, source=pin))
        base.need(len(report["complete_compiled_programs"]) == len(I["programs"]),
                  "every complete fixed program compiled before actual package imports")
        component, original, runtime = verifier(root, I)
        report["complete_public_component"] = I["runtime_loading_component"]
        P = json.loads(read(I["public_contract"]))
        originals = {relative: read(pin) for relative, pin in P["installed_package"].items()}
        values = read(I["values_source"])
        initializer = read(I["programs"]["initializer"])
        adapter_raw = read(I["programs"]["native_adapter"])
        adapter = types.ModuleType("source_controls_original_native_adapter")
        adapter.__file__ = str(root / I["programs"]["native_adapter"]["path"])
        exec(compile(adapter_raw, adapter.__file__, "exec", dont_inherit=True, optimize=0), adapter.__dict__)
        for label in ("complete-public-import-a", "complete-public-import-b",
                      "wrong-complete-initializer-identity", "missing-original-optimizer-bridge",
                      "occupied-real-package-namespace"):
            directory = output / label
            directory.mkdir()
            copied, original_values = directory / "candidate", directory / "original-values"
            copied.mkdir()
            original_values.mkdir()
            for relative, raw in originals.items():
                if label == "missing-original-optimizer-bridge" and relative == "heptatorch_optimizer.py":
                    continue
                body = (runtime if relative == "heptatorch/tensors.py"
                        else initializer if relative == "heptatorch/__init__.py" else raw)
                base.write_bytes(copied / relative, body)
            base.write_bytes(copied / "heptatorch/values.py", values)
            base.write_bytes(original_values / "heptatorch/values.py", values)
            registered, binding = {}, {}
            row = dict(name=label, status="ENTERED", binding=binding,
                       complete_before_sys_path=list(sys.path))
            report["controlled_cases"].append(row)
            failure = None
            try:
                tensors = importer(base, I, copied, original_values, runtime, registered)
                if label == "occupied-real-package-namespace":
                    try:
                        importer(base, I, copied, original_values, runtime, {})
                    except ValueError as error:
                        row["expected_error"] = error_record(error)
                    else:
                        raise AssertionError("a second actual import must refuse an occupied real namespace")
                else:
                    selected = copy.deepcopy(I)
                    if label == "wrong-complete-initializer-identity":
                        selected["programs"]["initializer"]["sha256"] = "0" * 64
                    if label in ("wrong-complete-initializer-identity", "missing-original-optimizer-bridge"):
                        try:
                            execute(base, root, selected, tensors, registered, binder, binding)
                        except BaseException as error:
                            wanted = ValueError if label == "wrong-complete-initializer-identity" else ModuleNotFoundError
                            base.need(type(error) is wanted, "the exact actual import-boundary rejection")
                            row["expected_error"] = error_record(error)
                        else:
                            raise AssertionError("the controlled invalid actual package import must fail")
                        base.need(binding["complete_initializer_executed"] is False,
                                  "failed initializer is never reported as fully executed")
                    else:
                        package = execute(base, root, I, tensors, registered, binder, binding)
                        base.need(package.__name__ == package.__package__ == "heptatorch"
                                  and package.__spec__.name == "heptatorch"
                                  and package.mean is tensors.mean and package.Tensor is tensors.Tensor
                                  and package.nn.Tensor is tensors.Tensor
                                  and package.optim.SGD is sys.modules["heptatorch_optimizer"].SGD
                                  and binding["complete_initializer_executed"] is True
                                  and binding["manual_export_alias_assigned"] is False
                                  and binding["original_absolute_imports_executed"] is True,
                                  "real complete public initializer imports original nn and absolute optimizers")
                        row["actual_public_exports"] = list(package.__all__)
                        row["actual_call_form_interfaces"] = []
                        for form in ("tensor", "functional"):
                            actual_class = extension.native_api_class(adapter.NativeAPI, package, call_form=form)
                            base.need(actual_class.__bases__ == (adapter.NativeAPI,)
                                      and actual_class.public_mean_package is package
                                      and actual_class.public_mean_call_form == form,
                                      "both real public extension factories bind the original NativeAPI and real package")
                            row["actual_call_form_interfaces"].append(form)
                        try:
                            package.mean([1.0, 3.0])
                        except TypeError as error:
                            row["actual_functional_input_type_error"] = error_record(error)
                        else:
                            raise AssertionError("actual public package mean must reject a non-Tensor input")
                row["status"] = "PASS"
            except BaseException as error:
                failure = error
                row["status"] = "FAIL"
                row["complete_error"] = error_record(error)
                raise
            finally:
                try:
                    row["complete_removed_candidate_modules"] = remover(registered)
                    row["complete_after_sys_path"] = list(sys.path)
                    base.need(row["complete_after_sys_path"] == row["complete_before_sys_path"],
                              "all original interpreter paths restored after actual import")
                    base.need(not any(name in ("heptatorch", "heptatorch_optimizer")
                                      or name.startswith("heptatorch.") for name in sys.modules),
                              "every real candidate and absolute bridge namespace removed")
                    row["all_actual_candidate_namespaces_removed"] = True
                except BaseException as cleanup:
                    row["cleanup_error"] = error_record(cleanup)
                    if failure is not None:
                        failure.add_note("actual source import cleanup also failed: " + repr(cleanup))
                    else:
                        raise
        base.need(len(report["controlled_cases"]) == 5
                  and all(row["status"] == "PASS" for row in report["controlled_cases"]),
                  "five actual full-import, identity-refusal and exception-cleanup controls")
        for path, fact in sources.items():
            base.need(base.whole(path, fact["identity"])[1] == fact,
                      "every complete actual original source remains unchanged")
        report["status"] = "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
        report["complete_error"] = error_record(error)
        raise
    finally:
        report["primary_present"] = primary is not None
        try:
            fact = base.write(output / "source-interface-report.json", report)
            raw, saved = base.whole(output / "source-interface-report.json")
            base.need(saved == fact and json.loads(raw) == report, "complete actual source interface return")
        except BaseException as retention:
            report["complete_retention_errors"].append(error_record(retention))
            if primary is not None:
                primary.add_note("interface report retention also failed: " + repr(retention))
            else:
                raise
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.absolute()
    raw = args.fixture.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.fixture_sha256:
        raise ValueError("whole fixed public fixture")
    I = json.loads(raw)
    driver_pin = I["programs"]["driver"]
    driver_path = root / driver_pin["path"]
    body = driver_path.read_bytes()
    if identity(body) != {key: driver_pin[key] for key in ("bytes", "sha256", "blob_sha")}:
        raise ValueError("whole actual public driver")
    driver = types.ModuleType("public_mean_actual_source_interface_driver")
    driver.__file__ = str(driver_path)
    exec(compile(body, str(driver_path), "exec", dont_inherit=True, optimize=0), driver.__dict__)
    driver.fixed(root, I["programs"]["source_interfaces"])
    base = driver.module(root, I["original_roles"]["physical_common"], "public_source_actual_physical_common")
    unused, extension, plan, binder = driver.public_suite_modules(root, I)
    report = run(base, root, I, args.output, driver.import_candidate_modules,
                 driver.remove_candidate_modules, binder, extension,
                 driver.verify_component, driver.execute_public_package)
    driver.emit_complete_json("public-mean-actual-source-interface-report",
                              (json.dumps(report, sort_keys=True, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
