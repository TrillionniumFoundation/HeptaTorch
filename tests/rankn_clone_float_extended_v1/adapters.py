"""Only rebind complete image and source/reference provenance of frozen controllers."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_controller_support", HERE / "support.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

ADAPTERS = {"core": "tests/rankn_float_complete_v1/adapters.py",
            "classify": "tests/rankn_float_half_regression_v1/adapters.py",
            "half": "tests/rankn_float_half_complete_v1/adapters.py"}


def inventory():
    paths = set(q.source_paths()) | {HERE / "pin_reference.py", HERE / "reference-pins.json"}
    return {str(p.relative_to(q.ROOT)): q.record(p) for p in sorted(paths)}


def retain(output, previous=None):
    current = inventory()
    q.need(previous is None or current == previous, "whole fixed native producer and observed pin set")
    for relative, identity in current.items():
        raw = q.read(q.ROOT / relative, identity["sha256"])
        destination = output / "producer" / relative
        if previous is None:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.open("xb").write(raw)
        else:
            q.need(q.read(destination) == raw, "entire retained original and successor producer file")
    return current


def binding(profile):
    q.need(profile == q.PROFILE, "one explicitly fixed complete clone1888 image")
    reader = q.binding()
    return types.SimpleNamespace(bind_build=q.bind, Inputs=reader.Inputs,
                                 document=reader.document, identity=reader.identity)


def scope(profile, family, mode=None):
    q.need(profile == q.PROFILE, "one explicit successor")
    return dict(schema="heptatorch.clone-float-extended.adapter.v1", standalone_profile=q.PROFILE,
        family=family, mode=mode, registered_profile=False,
        original_numerical_layout_resource_owner_replay_predicates_unchanged=True,
        original_reference_metadata_replaced_by_explicit_actual_private_custody=True,
        parent_native_acceptance_inherited=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def reference_context(family, root):
    entry = q.load(HERE / "pin_reference.py", "extended_actual_reference_pin_reader")
    report, original = entry.verify_selected(family, root)
    return report, original


def controller(kind, relative, family, reference_root):
    q.need(kind in ADAPTERS, "one frozen original controller family")
    before = inventory()
    custody, reference = reference_context(family, reference_root)
    wrapper = q.original(relative, "unchanged_extended_controller_" + kind)
    adapter = wrapper.a
    q.need(Path(adapter.__file__).resolve() == q.ROOT / ADAPTERS[kind], "expected entire original adapter")
    old_codes = {name:value.__code__ for name,value in vars(adapter).items() if isinstance(value, types.FunctionType)}
    old_inventory = adapter.inventory

    def combined_inventory():
        result = old_inventory()
        for path, value in inventory().items():
            expected = value["sha256"] if kind == "core" else value
            q.need(path not in result or result[path] == expected, "same complete original source identity")
            result[path] = expected
        return result

    def selected_scope(*args):
        if kind == "half":
            name, profile, mode = args
            return scope(profile, name, mode)
        profile, name = args
        return scope(profile, name)

    def actual_reference(*args):
        directory = args[-1]
        if directory is None:
            return None
        q.need(Path(directory).resolve(strict=True) == reference, "actual complete reference directory selected")
        after, actual = reference_context(family, reference_root)
        q.need(after == custody and actual == reference, "all complete reference/custody bytes unchanged")
        files = {name:q.record(reference / name) for name in custody["original_reference_files"]}
        q.need(files == custody["original_reference_files"], "whole exact fresh original reference set")
        return files if kind == "core" else dict(files=files, environment_sidecars={},
            explicit_private_custody=q.record(Path(reference_root) / "report.json"))

    adapter.binding = binding
    adapter.inventory = combined_inventory
    adapter.scope = selected_scope
    field = "fixed_reference" if kind == "core" else "reference_inventory"
    setattr(adapter, field, actual_reference)
    changed = {name for name,code in old_codes.items() if getattr(adapter,name).__code__ is not code}
    q.need(changed == {"binding", "inventory", "scope", field}, "only declared build/source/reference provenance delegations")
    q.need(inventory() == before, "whole original and new adapter source bytes unchanged")
    return wrapper, dict(original_controller=relative, original_adapter=ADAPTERS[kind],
        delegated_functions=sorted(changed), original_function_source_bytes_changed=False,
        numerical_layout_ownership_resource_callables_changed=False,
        original_source_inverse_complete=True, historical_reference_metadata_fabricated=False)
