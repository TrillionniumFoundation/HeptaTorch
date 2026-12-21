"""Load the original native dtype objects through a source-owned profile.

No native code runs on import. Binary identities come from the package's fixed
profile catalogue, not caller-supplied hashes. The installed catalogue starts
pending; the source-owned installer may activate a fresh installation only
after the complete original producer and independent reader have succeeded.
"""
from contextlib import contextmanager
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import sysconfig
import threading
from types import ModuleType

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_PROFILE = "public_dtype_object_v1"
_SPEC = dict(bytes=2492, sha256="aa99a804f7bda1634346fb54088757b341ee64143c8c7cd5b9fb837e806b6145")
_ADMITTER = {"bytes":15354,"sha256":"67b53d804ee7d8b854b92e8963f130374122986ca8779e7651d7ccd334136f1a"}
_PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
_SERIAL_LOCK = threading.RLock()
_MISSING = object()
_TOKEN = object()
__all__ = ("load_dtype", "pickle_context")


def _need(ok, message):
    if not ok:
        raise RuntimeError("HeptaTorch dtype profile: " + message)


def _identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def _whole(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    _need(path.is_file(), "an ordinary complete file is required")
    raw = path.read_bytes()
    after = path.stat()
    _need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
          for key in _PHYSICAL), "file changed while being read: " + str(path))
    fact = _identity(raw)
    _need(expected is None or fact == expected, "whole identity differs: " + str(path))
    return raw, dict(path=str(path), identity=fact,
        physical={key: getattr(after, key) for key in _PHYSICAL})


def _json(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            _need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda word: (_ for _ in ()).throw(ValueError("nonfinite JSON " + word)))


def _catalogue():
    _need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
          and sys.platform == "linux" and platform.machine() == "x86_64",
          "the fixed CPython 3.12 Linux x86_64 host profile is required")
    spec_raw, spec_file = _whole(_HERE / "profiles/dtype-spec.json", _SPEC)
    spec = _json(spec_raw)
    _need(spec["schema"] == "heptatorch.public.dtype-profile-spec.v1"
          and spec["profile"] == _PROFILE, "the fixed source-owned profile")
    raw, profile_file = _whole(_HERE / "profiles/public_dtype_object_v1.json")
    profile = _json(raw)
    _need(set(profile) == {"schema", "profile", "spec", "activation", "artifacts"}
          and profile["schema"] == "heptatorch.public.dtype-runtime-profile.v1"
          and profile["profile"] == _PROFILE and profile["spec"] == _SPEC,
          "the exact package-owned runtime profile")
    _need(profile["activation"] is not None and profile["artifacts"] is not None,
          "runtime is pending; install the source-owned qualified dtype runtime first")
    active = profile["activation"]
    _need(set(active) == {"schema", "source_commit", "admitter", "producer", "qualification",
              "complete_original_input_census", "both_cold_artifacts_equal",
              "original_producer_reexecuted_here", "native_source",
              "full_frontend_qualified", "original_success_reclassified"}
          and active["schema"] == "heptatorch.public.dtype-profile-activation.v1"
          and active["source_commit"] == spec["original_source_commit"]
          and active["admitter"] == _ADMITTER
          and active["native_source"] == spec["sources"]["tools/current_runtime/public_dtype_object_v1/exports.hepta"]
          and active["both_cold_artifacts_equal"] is True
          and active["original_producer_reexecuted_here"] is False
          and active["full_frontend_qualified"] is False
          and active["original_success_reclassified"] is False
          and type(active["complete_original_input_census"]) is int
          and active["complete_original_input_census"] > 0,
          "the fixed source-owned admission record")
    for key in ("producer", "qualification"):
        row = active[key]
        _need(set(row) == {"bytes", "sha256"} and type(row["bytes"]) is int
              and row["bytes"] > 0 and type(row["sha256"]) is str
              and len(row["sha256"]) == 64
              and all(word in "0123456789abcdef" for word in row["sha256"]),
              "the complete original " + key + " identity")
    _need(set(profile["artifacts"]) == set(spec["artifact_roles"]),
          "the complete three-file binary profile")
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    _need(type(suffix) is str and suffix.startswith(".") and suffix.endswith(".so")
          and "/" not in suffix and "\\" not in suffix, "the documented extension suffix")
    paths = dict(library=spec["library"],
        call_adapter="call-adapter/" + spec["adapter_modules"]["call_adapter"] + suffix,
        object_adapter="object-adapter/" + spec["adapter_modules"]["object_adapter"] + suffix)
    for role in spec["artifact_roles"]:
        row = profile["artifacts"][role]
        _need(set(row) == {"relative_path", "bytes", "sha256"} and row["relative_path"] == paths[role]
              and type(row["bytes"]) is int and row["bytes"] > 0
              and type(row["sha256"]) is str and len(row["sha256"]) == 64
              and all(word in "0123456789abcdef" for word in row["sha256"]),
              "the exact source-owned artifact role: " + role)
    return spec, profile, (spec_file, profile_file)


def _write_new(path, value):
    raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    _need(Path(path).read_bytes() == raw, "the complete public admission receipt was not retained")


def load_dtype(runtime, *, receipts, profile=_PROFILE):
    """Return the original native namespace; values retain its native owner.

    runtime is one original cold directory. receipts may be a new directory
    or an existing directory with none of this load's three journal names.
    The additional public admission is a sibling named <receipts>.public-loader.json,
    preserving the original exact inventory inside each lifetime directory.
    No image or adapter hash may be supplied by the caller.
    """
    _need(profile == _PROFILE, "unknown source-owned dtype profile")
    spec, selected, catalogue_files = _catalogue()
    runtime = Path(runtime).resolve(strict=True)
    _need(runtime.is_dir(), "the complete original cold directory is required")
    observed = list(catalogue_files)
    source_bytes = {}
    for relative, expected in spec["sources"].items():
        raw, fact = _whole(_ROOT / relative, expected)
        source_bytes[relative] = raw
        observed.append(fact)
    paths = {}
    for role, row in selected["artifacts"].items():
        path = runtime / row["relative_path"]
        _need(path.resolve(strict=True).is_relative_to(runtime),
              "a binary role escaped its admitted runtime directory")
        _, fact = _whole(path, {key: row[key] for key in ("bytes", "sha256")})
        paths[role] = Path(fact["path"])
        observed.append(fact)
    receipts = Path(receipts).absolute()
    _need(receipts == receipts.resolve(), "a canonical receipt directory is required")
    receipts.mkdir(parents=True, exist_ok=True)
    _need(receipts.is_dir(), "receipt directory")
    names = ("native-calls.raw", "object-calls.raw", "native-close.json")
    admission = receipts.with_name(receipts.name + ".public-loader.json")
    _need(all(not (receipts / name).exists() for name in names) and not admission.exists(),
          "each native load requires fresh complete journal and admission paths")
    path = _ROOT / "tools/public_dtype_object_v1/bridge.py"
    definition = importlib.util.spec_from_file_location("heptatorch_original_dtype_bridge", path)
    bridge = importlib.util.module_from_spec(definition)
    exec(compile(source_bytes["tools/public_dtype_object_v1/bridge.py"], str(path),
        "exec", dont_inherit=True, optimize=0), bridge.__dict__)
    namespace = None
    try:
        namespace = bridge.load(paths["library"],
            sha256=selected["artifacts"]["library"]["sha256"],
            call_adapter=paths["call_adapter"],
            call_adapter_sha256=selected["artifacts"]["call_adapter"]["sha256"],
            object_adapter=paths["object_adapter"],
            object_adapter_sha256=selected["artifacts"]["object_adapter"]["sha256"],
            trace=receipts / "native-calls.raw", object_trace=receipts / "object-calls.raw",
            close_report=receipts / "native-close.json")
        _need(type(namespace) is ModuleType and namespace.__name__ == "torch"
              and namespace.dtype.__module__ == "torch"
              and not namespace._native._closed, "the original live C-API context")
        for fact in observed:
            _, current = _whole(fact["path"], fact["identity"])
            _need(current == fact, "complete source or binary custody changed during loading")
        namespace._heptatorch_profile_token = _TOKEN
        _write_new(admission, dict(
            schema="heptatorch.public.dtype-load.v1", status="LOADED_SOURCE_OWNED_NATIVE_DTYPE_PROFILE",
            profile=_PROFILE, profile_file=catalogue_files[1], source_spec=_SPEC,
            original_bridge_unchanged=True, returned_original_namespace=True,
            native_owner_not_cached_globally=True, caller_hashes_accepted=False,
            runtime=str(runtime), receipts=str(receipts), complete_inputs=observed,
            binary_roles={role: dict(path=str(paths[role]),
                identity={key: selected["artifacts"][role][key] for key in ("bytes", "sha256")})
                for role in spec["artifact_roles"]},
            process=dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv)),
            actual_native_library_loaded=True, adapter_transport_is_CPython=True,
            dtype_decisions_remain_HIA=True, complete_frontend_qualified=False,
            pickle_context_entered=False, registry_changed=False))
        return namespace
    except BaseException:
        if namespace is not None and not namespace._native._closed:
            namespace._native.close()
        raise


@contextmanager
def pickle_context(namespace):
    """Temporarily resolve the original torch reduction names.

    This explicit main-thread scope accepts only this loader's live namespace
    and an absent or identical torch module entry. It does not replace an
    installed Torch module, register a custom reducer, or change dtype objects.
    Use ordinary pickle.dumps and pickle.loads inside the scope.
    """
    _need(threading.current_thread() is threading.main_thread(),
          "pickle resolution requires an explicit main-thread scope")
    _need(type(namespace) is ModuleType
          and getattr(namespace, "_heptatorch_profile_token", None) is _TOKEN
          and namespace.__name__ == "torch" and namespace.dtype.__module__ == "torch"
          and not namespace._native._closed, "one still-live native namespace from this loader")
    with _SERIAL_LOCK:
        previous = sys.modules.get("torch", _MISSING)
        _need(previous is _MISSING or previous is namespace,
              "pickle resolution cannot replace an unrelated Torch module")
        try:
            sys.modules["torch"] = namespace
            yield namespace
        finally:
            if previous is _MISSING:
                sys.modules.pop("torch", None)
            else:
                sys.modules["torch"] = previous
