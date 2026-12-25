"""Exact client14 loading for the explicit operator-inputs GC profile.

This module performs no numerical work and starts no native process on import.
The factory retains the original TensorSession and NativeSession behavior.
"""
import contextlib
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import sys
import threading
import types
import uuid

PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
AFTER = {
    "heptatorch/__init__.py": {
        "blob_sha": "cf6a5b7327f9c61e23ba789facee8a7d0911d253",
        "bytes": 3025,
        "sha256": "db42f0e405b6ade7d4bff4b62e44ea9564b94dd5e548581da6a6e5a5dd7c6b51"
    },
    "heptatorch/_functional.py": {
        "blob_sha": "df7f870f28cce8ab072b0f9da2e503a61827a28f",
        "bytes": 26059,
        "sha256": "c6ca8c4d77a85b2c25e63ce3e6a2c2a436018ef449dc3f51c217b93aa7b2b808"
    },
    "heptatorch/_functional_binary.py": {
        "blob_sha": "ca1124156f47d4abc83c2af0c5fab2c7fe71db8d",
        "bytes": 11150,
        "sha256": "cbeaf4175b18b08c49f1feb6c3985596e1c44ef82e1c7e88f822c5d605d77adb"
    },
    "heptatorch/_functional_complex.py": {
        "blob_sha": "42bd25fe42a686ba0227b9e52d700283e67512b7",
        "bytes": 268,
        "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
    },
    "heptatorch/_functional_ops.py": {
        "blob_sha": "9e5ef46c7ecfb26fadbed4af88571104e045ccc4",
        "bytes": 2555,
        "sha256": "6547e2d5f48723dd3477b53b2dba2806e986dc46ac1e068aebfa3ed646d0b596"
    },
    "heptatorch/_functional_partition.py": {
        "blob_sha": "11bb36134d9affab334c7e3965add88bfba4702d",
        "bytes": 9086,
        "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
    },
    "heptatorch/_functional_selection.py": {
        "blob_sha": "ea4df2b900530e54069ed24039d9c033a3487f68",
        "bytes": 733,
        "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
    },
    "heptatorch/_grad_mode.py": {
        "blob_sha": "a6002b6d68be32c868acb140fa27bcf0741aa4a4",
        "bytes": 3980,
        "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
    },
    "heptatorch/_hooks.py": {
        "blob_sha": "8dfe4a180fe653e78dff0f0116c9e2231dbb0f64",
        "bytes": 1834,
        "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
    },
    "heptatorch/_native.py": {
        "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
        "bytes": 18703,
        "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
    },
    "heptatorch/_rankn.py": {
        "blob_sha": "d43de76314d811e90ee8cd112bb307d76c476314",
        "bytes": 6836,
        "sha256": "a898c511701c600de05c141974bc6386c42543faf6866fd1b2e3b557b7ead1df"
    },
    "heptatorch/_tensor.py": {
        "blob_sha": "969a3e87445d9ee1a396a077fecb08543ab1993e",
        "bytes": 116051,
        "sha256": "3a70ab9115b29a1f76c8c93900784de63c18a996d54edfcb1f7b57e174359192"
    },
    "heptatorch/nn.py": {
        "blob_sha": "0be2614fd937a8e7e8a0db0b4f0607d44687d975",
        "bytes": 66100,
        "sha256": "d122cd65a82c3768fa5ed08bb90af889934dd70cb68de7fe58fb163c1d17e34d"
    },
    "heptatorch/optim.py": {
        "blob_sha": "5c777e5190e4a192703359b38607cef0645eccf2",
        "bytes": 20596,
        "sha256": "18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e"
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def verify_imported_client_modules(mapping, package, package_name):
    """Require all fourteen source modules and the one original nn alias."""
    need(type(mapping) is dict and len(mapping) == 14,
         "exact complete client14 canonical module mapping")
    expected = {package_name if path == "heptatorch/__init__.py"
                else package_name + "." + path[len("heptatorch/"):-3].replace("/", ".")
                for path in AFTER}
    need(set(mapping) == expected, "exactly all14 declared canonical module names")
    alias = package_name + ".nn.functional"
    loaded = {name for name in sys.modules
              if name == package_name or name.startswith(package_name + ".")}
    need(loaded - {alias} == expected,
         "exactly all14 client modules imported")
    modules = {name: sys.modules[name] for name in expected}
    need(all(type(module) is types.ModuleType and module.__name__ == name
             for name, module in modules.items())
         and len({id(module) for module in modules.values()}) == 14,
         "fourteen distinct canonical source module objects")
    need(modules[package_name] is package
         and package.nn is modules[package_name + ".nn"]
         and alias in loaded
         and sys.modules[alias] is modules[package_name + "._functional"]
         and package.nn.functional is modules[package_name + "._functional"],
         "only original nn.functional alias bound to the canonical functional module")
    need(loaded == expected | {alias},
         "exact canonical module and original alias registry")
    return dict(canonical_modules=sorted(expected), aliases={
        alias: package_name + "._functional"}, canonical_module_count=14,
        alias_count=1, registry_name_count=15)


@contextlib.contextmanager
def import_client(raw14, root, package_name):
    """Import all original package bytes under an isolated package identity."""
    need(type(raw14) is dict and set(raw14) == set(AFTER), "exact complete client14 roster")
    need(package_name.isidentifier() and not any(
        key == package_name or key.startswith(package_name + ".") for key in sys.modules),
        "fresh isolated client package identity")
    mapping = {}
    for path, raw in raw14.items():
        need(type(raw) is bytes, "complete byte source")
        leaf = path[len("heptatorch/"):-3].replace("/", ".")
        name = package_name if leaf == "__init__" else package_name + "." + leaf
        mapping[name] = (path, raw, leaf == "__init__")
    class Loader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
        def find_spec(self, fullname, path=None, target=None):
            if fullname not in mapping:
                if fullname.startswith(package_name + "."):
                    raise ImportError("undeclared client source " + fullname)
                return None
            filename, raw, package = mapping[fullname]
            return importlib.util.spec_from_loader(fullname, self, is_package=package)
        def create_module(self, spec):
            return None
        def exec_module(self, module):
            path, raw, package = mapping[module.__name__]
            module.__file__ = str(Path(root) / path)
            if package:
                module.__path__ = [str(Path(root) / "heptatorch")]
            exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    loader = Loader()
    sys.meta_path.insert(0, loader)
    try:
        package = importlib.import_module(package_name)
        for name in mapping:
            importlib.import_module(name)
        verify_imported_client_modules(mapping, package, package_name)
        yield package
    finally:
        sys.meta_path.remove(loader)
        for name in tuple(sys.modules):
            if name == package_name or name.startswith(package_name + "."):
                del sys.modules[name]


def checked_client_sources(raw14):
    """Bind all fourteen complete byte strings before executing any of them."""
    need(type(raw14) is dict and set(raw14) == set(AFTER),
         "all fourteen fixed profile client sources")
    for name, pin in AFTER.items():
        need(type(raw14[name]) is bytes and identity(raw14[name]) == pin,
             "whole fixed profile client " + name)
        compile(raw14[name], name, "exec", dont_inherit=True, optimize=0)
    return dict(raw14)


class _BoundProfile:
    """A context-bound original client and its receipt-bound session factory."""

    def __init__(self, api, binary, qualification):
        need(type(binary) is dict and set(binary) == {"path", "blob_sha", "bytes", "sha256"},
             "complete selected profile binary identity")
        self._api = api
        self._binary = dict(binary)
        self._qualification = json.loads(json.dumps(qualification, allow_nan=False))
        self._sessions = []
        self._closed = False
        self._lock = threading.RLock()

    @property
    def api(self):
        with self._lock:
            need(not self._closed, "profile context is closed")
            return self._api

    @property
    def profile(self):
        return PROFILE

    @property
    def binary(self):
        return dict(self._binary)

    @property
    def qualification(self):
        return json.loads(json.dumps(self._qualification, allow_nan=False))

    def session(self, *, timeout=120, trace_directory=None,
                deterministic_algorithms=False, fill_uninitialized_memory=True):
        """Start the original TensorSession with this profile's fixed binary."""
        with self._lock:
            need(not self._closed, "profile context is closed")
            result = self._api.TensorSession(
                self._binary["path"], expected_sha256=self._binary["sha256"],
                timeout=timeout, trace_directory=trace_directory,
                deterministic_algorithms=deterministic_algorithms,
                fill_uninitialized_memory=fill_uninitialized_memory)
            self._sessions.append(result)
            return result

    def _finish(self, kind, error, traceback):
        with self._lock:
            if self._closed:
                return
            self._closed = True
            failures = []
            for session in reversed(self._sessions):
                try:
                    session.__exit__(kind, error, traceback)
                except BaseException as failure:
                    failures.append(failure)
            self._sessions.clear()
            if failures:
                if error is not None:
                    for failure in failures:
                        error.add_note("profile session cleanup: " + type(failure).__name__
                                       + ": " + str(failure))
                    return
                primary = failures[0]
                for failure in failures[1:]:
                    primary.add_note("additional profile session cleanup: "
                                     + type(failure).__name__ + ": " + str(failure))
                raise primary


@contextlib.contextmanager
def open_checked_client(raw14, client_root, binary, qualification):
    """Load exact client bytes after the caller's complete profile readback."""
    sources = checked_client_sources(raw14)
    package_name = "_heptatorch_operator_profile_" + uuid.uuid4().hex
    with import_client(sources, client_root, package_name) as api:
        bound = _BoundProfile(api, binary, qualification)
        try:
            yield bound
        except BaseException:
            bound._finish(*sys.exc_info())
            raise
        else:
            bound._finish(None, None, None)
