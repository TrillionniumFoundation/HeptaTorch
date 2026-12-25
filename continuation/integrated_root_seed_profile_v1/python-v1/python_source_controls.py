"""Finite SOURCE controls for exact optional-profile import and factory wiring."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types

FIXED = {
    "program": {
        "path": "continuation/integrated_root_seed_profile_v1/python-v1/python/heptatorch_integrated/_client.py",
        "blob_sha": "f5ba8ceb601d71f069a5a81d7da8e21d1a43d163",
        "bytes": 11454,
        "sha256": "ea329469c28da60641c63e47bac2757925d41812d05e98b6c531d50c28d45fa2"
    },
    "legacy_import": {
        "path": "continuation/client14_canonical_import_v1/source_controls.py",
        "blob_sha": "23b4d3f74af733b532ef3af165b53b3fb39f3a9d",
        "bytes": 23993,
        "sha256": "5b72f8db46bc8dd4f3c6c58e0021bb0b83f27e894023f1b3aac5ac58427f442c"
    },
    "client14": {
        "heptatorch/__init__.py": {
            "path": "continuation/integrated_operator_profile_v1/client14/heptatorch/__init__.py",
            "blob_sha": "cf6a5b7327f9c61e23ba789facee8a7d0911d253",
            "bytes": 3025,
            "sha256": "db42f0e405b6ade7d4bff4b62e44ea9564b94dd5e548581da6a6e5a5dd7c6b51"
        },
        "heptatorch/_functional.py": {
            "blob_sha": "df7f870f28cce8ab072b0f9da2e503a61827a28f",
            "bytes": 26059,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional.py",
            "sha256": "c6ca8c4d77a85b2c25e63ce3e6a2c2a436018ef449dc3f51c217b93aa7b2b808"
        },
        "heptatorch/_functional_binary.py": {
            "path": "continuation/integrated_operator_profile_v1/client14/heptatorch/_functional_binary.py",
            "blob_sha": "ca1124156f47d4abc83c2af0c5fab2c7fe71db8d",
            "bytes": 11150,
            "sha256": "cbeaf4175b18b08c49f1feb6c3985596e1c44ef82e1c7e88f822c5d605d77adb"
        },
        "heptatorch/_functional_complex.py": {
            "blob_sha": "42bd25fe42a686ba0227b9e52d700283e67512b7",
            "bytes": 268,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_complex.py",
            "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
        },
        "heptatorch/_functional_ops.py": {
            "blob_sha": "9e5ef46c7ecfb26fadbed4af88571104e045ccc4",
            "bytes": 2555,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_ops.py",
            "sha256": "6547e2d5f48723dd3477b53b2dba2806e986dc46ac1e068aebfa3ed646d0b596"
        },
        "heptatorch/_functional_partition.py": {
            "blob_sha": "11bb36134d9affab334c7e3965add88bfba4702d",
            "bytes": 9086,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_partition.py",
            "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
        },
        "heptatorch/_functional_selection.py": {
            "blob_sha": "ea4df2b900530e54069ed24039d9c033a3487f68",
            "bytes": 733,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_selection.py",
            "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
        },
        "heptatorch/_grad_mode.py": {
            "blob_sha": "a6002b6d68be32c868acb140fa27bcf0741aa4a4",
            "bytes": 3980,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_grad_mode.py",
            "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
        },
        "heptatorch/_hooks.py": {
            "blob_sha": "8dfe4a180fe653e78dff0f0116c9e2231dbb0f64",
            "bytes": 1834,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_hooks.py",
            "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
        },
        "heptatorch/_native.py": {
            "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
            "bytes": 18703,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_native.py",
            "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
        },
        "heptatorch/_rankn.py": {
            "blob_sha": "d43de76314d811e90ee8cd112bb307d76c476314",
            "bytes": 6836,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_rankn.py",
            "sha256": "a898c511701c600de05c141974bc6386c42543faf6866fd1b2e3b557b7ead1df"
        },
        "heptatorch/_tensor.py": {
            "path": "continuation/integrated_operator_profile_v1/client14/heptatorch/_tensor.py",
            "blob_sha": "969a3e87445d9ee1a396a077fecb08543ab1993e",
            "bytes": 116051,
            "sha256": "3a70ab9115b29a1f76c8c93900784de63c18a996d54edfcb1f7b57e174359192"
        },
        "heptatorch/nn.py": {
            "blob_sha": "0be2614fd937a8e7e8a0db0b4f0607d44687d975",
            "bytes": 66100,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/nn.py",
            "sha256": "d122cd65a82c3768fa5ed08bb90af889934dd70cb68de7fe58fb163c1d17e34d"
        },
        "heptatorch/optim.py": {
            "blob_sha": "5c777e5190e4a192703359b38607cef0645eccf2",
            "bytes": 20596,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/optim.py",
            "sha256": "18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e"
        }
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def run_source(repository, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1,
         "actual CPython 3.12 -I -S -B SOURCE entry")
    repository = Path(repository).resolve(strict=True)
    output = Path(output).resolve(strict=False)
    need(not output.exists(), "fresh loader SOURCE output directory")
    inputs = []
    def read(pin):
        path = repository / pin["path"]
        raw = path.read_bytes()
        need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "whole fixed SOURCE input " + pin["path"])
        inputs.append(dict(path=str(path), **identity(raw)))
        return raw
    program = read(FIXED["program"])
    legacy = read(FIXED["legacy_import"]).decode("utf-8")
    raw14 = {name: read(pin) for name, pin in FIXED["client14"].items()}
    module = types.ModuleType("_operator_profile_loader_source")
    module.__file__ = str(repository / FIXED["program"]["path"])
    need(module.__name__ not in sys.modules, "fresh loader SOURCE module")
    sys.modules[module.__name__] = module
    records = []
    def check(name, condition, **facts):
        need(condition, name)
        records.append(dict(case=name, outcome="accepted", **facts))
    def reject(name, expected, operation, fragment=None):
        try:
            operation()
        except BaseException as error:
            need(type(error) is expected and (fragment is None or fragment in str(error)),
                 "exact expected SOURCE refusal " + name)
            records.append(dict(case=name, outcome="rejected",
                                error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("missing expected SOURCE refusal " + name)
    default_before = {key: value for key, value in sys.modules.items()
                      if key in ("heptatorch", "torch")
                      or key.startswith(("heptatorch.", "torch."))}
    sentinels = {}
    for name in ("heptatorch", "torch"):
        if name not in sys.modules:
            sentinel = types.ModuleType(name)
            sentinels[name] = sentinel
            sys.modules[name] = sentinel
    defaults = {key: value for key, value in sys.modules.items()
                if key in ("heptatorch", "torch")
                or key.startswith(("heptatorch.", "torch."))}
    namespaces_before = {key for key in sys.modules
                         if key.startswith("_heptatorch_operator_profile_")}
    try:
        exec(compile(program, module.__file__, "exec", dont_inherit=True, optimize=0),
             module.__dict__)
        sources = module.checked_client_sources(raw14)
        check("all14-whole-sources-and-compilation", sources == raw14, count=14)
        start = legacy.index("def verify_imported_client_modules(")
        end = legacy.index("def existing_bodies(", start)
        check("original-two-complete-import-functions-preserved",
              program.decode("utf-8").count(legacy[start:end]) == 1)
        missing = dict(raw14)
        del missing["heptatorch/optim.py"]
        reject("missing-client-file", ValueError,
               lambda: module.checked_client_sources(missing),
               "all fourteen fixed profile client sources")
        changed = dict(raw14)
        changed["heptatorch/_tensor.py"] += b"\n"
        reject("changed-whole-client-file", ValueError,
               lambda: module.checked_client_sources(changed),
               "whole fixed profile client heptatorch/_tensor.py")
        binary = dict(path="/source-only-not-an-executable", **identity(b"SOURCE fixture"))
        qualification = dict(full_PyTorch_qualification=False, native_numeric_qualification=False)
        events = []
        class FakeSession:
            def __init__(self, *args, **kwargs):
                self.index = len(events)
                self.arguments = (args, kwargs)
                events.append(("open", self.index))
            def __exit__(self, kind, error, traceback):
                events.append(("close", self.index, None if kind is None else kind.__name__))
                return False
        with module.open_checked_client(raw14, "/source-only-client14", binary, qualification) as first:
            package = first.api
            expected = {package.__name__ if name == "heptatorch/__init__.py"
                        else package.__name__ + "." + name[len("heptatorch/"):-3]
                        for name in raw14}
            mapping = {name: None for name in expected}
            registry = module.verify_imported_client_modules(mapping, package, package.__name__)
            check("exact14-canonical-and-one-original-alias",
                  registry["canonical_module_count"] == 14
                  and registry["alias_count"] == 1 and registry["registry_name_count"] == 15,
                  canonical_module_count=registry["canonical_module_count"],
                  alias_count=registry["alias_count"], registry_name_count=registry["registry_name_count"])
            check("default-module-identities-unchanged",
                  all(sys.modules.get(key) is value for key, value in defaults.items()))
            with module.open_checked_client(raw14, "/source-only-client14", binary, qualification) as second:
                check("two-profile-namespaces-remain-distinct",
                      first.api is not second.api and first.api.Tensor is not second.api.Tensor
                      and first.api.DType is not second.api.DType
                      and first.api.nn.functional is not second.api.nn.functional)
            reject("undeclared-client-module", ImportError,
                   lambda: importlib.import_module(package.__name__ + ".undeclared"),
                   "undeclared client source")
            alias = package.__name__ + ".nn.functional"
            original_alias = sys.modules[alias]
            sys.modules[alias] = types.ModuleType(alias)
            try:
                reject("wrong-alias-object", ValueError,
                       lambda: module.verify_imported_client_modules(mapping, package, package.__name__),
                       "only original nn.functional alias")
            finally:
                sys.modules[alias] = original_alias
            extra = package.__name__ + ".unexpected"
            sys.modules[extra] = types.ModuleType(extra)
            try:
                reject("extra-private-module", ValueError,
                       lambda: module.verify_imported_client_modules(mapping, package, package.__name__),
                       "exactly all14 client modules imported")
            finally:
                del sys.modules[extra]
            package.TensorSession = FakeSession
            a = first.session()
            b = first.session(timeout=2.5, trace_directory="/source-only-trace",
                              deterministic_algorithms=True, fill_uninitialized_memory=False)
            check("factory-forces-complete-profile-binary-and-hash",
                  a.arguments == ((binary["path"],), dict(
                      expected_sha256=binary["sha256"], timeout=120, trace_directory=None,
                      deterministic_algorithms=False, fill_uninitialized_memory=True))
                  and b.arguments == ((binary["path"],), dict(
                      expected_sha256=binary["sha256"], timeout=2.5,
                      trace_directory="/source-only-trace", deterministic_algorithms=True,
                      fill_uninitialized_memory=False)))
            reject("factory-refuses-binary-override", TypeError,
                   lambda: first.session(binary="/different"))
            reject("factory-refuses-hash-override", TypeError,
                   lambda: first.session(expected_sha256="0" * 64))
            exposed = first.qualification
            exposed["full_PyTorch_qualification"] = True
            check("qualification-copy-does-not-grant-new-qualification",
                  first.qualification == qualification)
        check("factory-owned-sessions-close-before-unload",
              events == [("open", 0), ("open", 1), ("close", 1, None), ("close", 0, None)]
              and not any(key == package.__name__ or key.startswith(package.__name__ + ".")
                          for key in sys.modules))
        reject("closed-factory-refuses-new-session", ValueError, lambda: first.session(),
               "profile context is closed")
        reject("closed-profile-refuses-api", ValueError, lambda: first.api,
               "profile context is closed")
        primary = RuntimeError("original body failure")
        cleanup = ValueError("source-only cleanup failure")
        cleanup_events = []
        class FailingCleanup:
            def __init__(self, *args, **kwargs):
                pass
            def __exit__(self, kind, error, traceback):
                cleanup_events.append((kind is RuntimeError, error is primary))
                raise cleanup
        try:
            with module.open_checked_client(raw14, "/source-only-client14", binary, qualification) as bound:
                bound.api.TensorSession = FailingCleanup
                bound.session()
                bound.session()
                raise primary
        except BaseException as error:
            check("body-exception-preserved-and-all-cleanups-attempted",
                  error is primary and cleanup_events == [(True, True), (True, True)]
                  and len(primary.__notes__) == 2)
        else:
            raise ValueError("body error was suppressed")
        try:
            with module.open_checked_client(raw14, "/source-only-client14", binary, qualification) as bound:
                bound.api.TensorSession = FailingCleanup
                bound.session()
        except BaseException as error:
            check("normal-exit-cleanup-error-is-not-suppressed", error is cleanup)
        else:
            raise ValueError("cleanup error was suppressed")
        constructor_error = RuntimeError("source-only constructor failure")
        class FailingConstructor:
            def __init__(self, *args, **kwargs):
                raise constructor_error
        try:
            with module.open_checked_client(raw14, "/source-only-client14", binary, qualification) as bound:
                bound.api.TensorSession = FailingConstructor
                bound.session()
        except BaseException as error:
            check("original-constructor-error-is-not-suppressed", error is constructor_error)
        else:
            raise ValueError("constructor error was suppressed")
        check("all-private-namespaces-unloaded-and-defaults-preserved",
              {key for key in sys.modules if key.startswith("_heptatorch_operator_profile_")}
              == namespaces_before
              and {key: value for key, value in sys.modules.items()
                   if key in ("heptatorch", "torch")
                   or key.startswith(("heptatorch.", "torch."))} == defaults)
        expected_names = [
            "all14-whole-sources-and-compilation",
            "original-two-complete-import-functions-preserved",
            "missing-client-file", "changed-whole-client-file",
            "exact14-canonical-and-one-original-alias",
            "default-module-identities-unchanged", "two-profile-namespaces-remain-distinct",
            "undeclared-client-module", "wrong-alias-object", "extra-private-module",
            "factory-forces-complete-profile-binary-and-hash",
            "factory-refuses-binary-override", "factory-refuses-hash-override",
            "qualification-copy-does-not-grant-new-qualification",
            "factory-owned-sessions-close-before-unload",
            "closed-factory-refuses-new-session", "closed-profile-refuses-api",
            "body-exception-preserved-and-all-cleanups-attempted",
            "normal-exit-cleanup-error-is-not-suppressed",
            "original-constructor-error-is-not-suppressed",
            "all-private-namespaces-unloaded-and-defaults-preserved"]
        need([row["case"] for row in records] == expected_names, "complete21 fixed SOURCE controls")
        report = dict(
            schema="heptatorch.integrated-operator-profile.python-loader-source.v1",
            status="PASS_COMPLETE_PROFILE_PYTHON_LOADER_SOURCE_ONLY",
            complete_inputs=inputs, controls=records, total=21,
            actual_CPython=True, source_only=True,
            session_constructor_stub_used_only_for_SOURCE=True,
            actual_profile_build_readback_executed=False,
            actual_HIA_execution=False, actual_Torch_execution=False,
            native_numeric_qualification=False, full_PyTorch_qualification=False)
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
        output.mkdir()
        (output / "report.json").write_bytes(raw)
        need((output / "report.json").read_bytes() == raw, "complete SOURCE report readback")
        return report
    finally:
        for name, sentinel in sentinels.items():
            need(sys.modules.get(name) is sentinel, "default sentinel preserved during cleanup")
            del sys.modules[name]
        need({key: value for key, value in sys.modules.items()
              if key in ("heptatorch", "torch")
              or key.startswith(("heptatorch.", "torch."))} == default_before,
             "complete original default-package registry restored")
        need(sys.modules.get(module.__name__) is module, "same SOURCE module")
        del sys.modules[module.__name__]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = run_source(args.repository, args.output)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
