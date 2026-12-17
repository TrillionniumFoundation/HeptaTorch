"""Execute entire original I64 programs with an explicit complete-legacy-session2487 admission."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILIES = {"all": "rankn_i64_reduce", "dim": "rankn_i64_dim_reduce", "multi": "rankn_i64_multi_reduce"}
ENTRIES = {"native": "qualify.py", "replay": "replay.py", "resources": "resources.py",
           "resources-replay": "replay_resources.py", "controls": "controls.py",
           "controls-replay": "controls_replay.py"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def program(family, entry, context):
    source = load(HERE / "sources.py", "complete_I64_source_admission")
    proof = source.check()
    path = ROOT / "tests" / FAMILIES[family] / ENTRIES[entry]
    key = family + "-" + entry
    raw, derivation = source.virtual(key) if key in proof["original_I64_virtual_entries"] else (
        path.read_bytes(), dict(path=str(path.relative_to(ROOT)), original=source.fact(path),
                               derived=source.fact(path), edits=[], complete_original_source_inverse=True))
    def bind_build(report, binary):
        view = context["bind_build"](report, binary)
        if family in ("dim", "multi"):
            view = dict(binding_source_sha256=source.fact(HERE / "build_binding.py")["sha256"],
                        binding_schema="heptatorch.rankn60016.complete-legacy-session2487.original-I64." + family + ".v1",
                        **view)
        return view
    receiver = types.SimpleNamespace(bind_build=bind_build)
    module = types.ModuleType("complete_legacy_session2487_original_" + family + "_" + entry.replace("-", "_"))
    module.__file__ = str(path)
    module.__package__ = None
    module.__dict__.update(_receiving_binder=receiver,
        _receiving_dim_qualifier=lambda: program("dim", "native", context)[0])
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    if family == "dim" and entry == "native":
        module.binder = receiver
    functions = source.live_body(module, raw, path)
    return module, dict(path=str(path.relative_to(ROOT)), complete_source=source.identity(raw),
                        derivation=derivation, complete_callable_CodeTypes=functions,
                        current_binding=source.fact(HERE / "build_binding.py"),
                        binding_projection_fields=10 if family == "all" else 12,
                        unchanged_original_numerical_Owner_resource_bodies=True,
                        dim_native_global_binder_substitution=(family == "dim" and entry == "native"))
