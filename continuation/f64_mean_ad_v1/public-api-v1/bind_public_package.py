"""Execute the complete fixed installed initializer after candidate package admission.

The caller first verifies the complete candidate copy and all original files. This
helper changes no source pin or Runtime admission. Its namespace argument is the
same mutable module map the caller will remove during process cleanup.
"""
import hashlib
from pathlib import Path
import sys
import traceback


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(
                    type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))


def execute_public_initializer(base, tensors, namespace, expected, report):
    base.need(type(namespace) is dict and type(report) is dict and not report,
              "the real mutable candidate module map and a fresh public binding report")
    report.update(schema="heptatorch.f64.mean-ad.public-package-binding.v1",
                  status="ENTERED", errors=[], namespace_cleanup_errors=[],
                  complete_initializer_executed=False,
                  Runtime_load_replaced=False, manual_export_alias_assigned=False)
    primary = None
    prefix = tensors.__package__
    before_names = set(sys.modules)
    try:
        base.need(type(prefix) is str and prefix in namespace
                  and namespace[prefix + ".tensors"] is tensors,
                  "the actual admitted candidate tensors namespace")
        package = namespace[prefix]
        path = Path(tensors.__file__).with_name("__init__.py")
        base.need(path.is_absolute() and path.resolve(strict=True) == path
                  and Path(package.__file__) == path
                  and package.__name__ == prefix and package.__package__ == prefix
                  and package.tensors is tensors
                  and sys.modules.get(prefix) is package
                  and sys.modules.get(prefix + ".tensors") is tensors,
                  "the real copied package and its already loaded tensors module")
        wanted = {key: expected[key] for key in ("bytes", "sha256")}
        raw, fact = base.whole(path, wanted)
        observed = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                        blob_sha=hashlib.sha1(
                            b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())
        report["complete_initializer"] = dict(path=str(path), identity=observed, file=fact)
        base.need(observed == {key: expected[key] for key in
                               ("bytes", "sha256", "blob_sha")},
                  "all three identities of the complete public initializer")
        base.need("mean" not in package.__dict__,
                  "fresh package export before complete initializer execution")
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0),
             package.__dict__)
        report["complete_initializer_executed"] = True
        saved, after = base.whole(path, wanted)
        report["initializer_after_execution"] = after
        base.need(saved == raw and after == fact,
                  "the complete initializer remains physically unchanged")
        names = ("Runtime", "Tensor", "Generator", "NativeError", "tensor", "empty",
                 "mean", "manual_seed", "initial_seed", "get_rng_state_bytes",
                 "set_rng_state_bytes")
        base.need(type(package.__all__) is tuple
                  and all(name in package.__all__
                          and getattr(package, name) is getattr(tensors, name)
                          for name in names),
                  "real installed exports bind the actual candidate Tensor and functions")
        base.need(package.values is namespace[prefix + ".values"]
                  and package.nn.__name__ == prefix + ".nn"
                  and package.optim.__name__ == prefix + ".optim",
                  "the unchanged values, nn and optim relative imports execute")
        report["exports"] = list(package.__all__)
        report["mean_function"] = dict(module=package.mean.__module__,
                                      qualname=package.mean.__qualname__)
        report["status"] = "PASS_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
        return package
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
        report["errors"].append(error_record(error))
        raise
    finally:
        try:
            current = {name: value for name, value in tuple(sys.modules.items())
                       if name == prefix or name.startswith(prefix + ".")}
            namespace.update(current)
            report["complete_candidate_module_names"] = sorted(current)
            report["new_module_names"] = sorted(set(sys.modules) - before_names)
            report["caller_cleanup_namespace_extended"] = True
        except BaseException as cleanup:
            report["status"] = "FAIL_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
            report["namespace_cleanup_errors"].append(error_record(cleanup))
            if primary is not None:
                primary.add_note("Retaining the public package cleanup namespace failed: "
                                 + repr(cleanup))
            else:
                raise
