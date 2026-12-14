"""Bind unchanged complete Half entry bodies and explicit fresh metadata to clone1888."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
spec = importlib.util.spec_from_file_location("half_fresh_metadata_adapter", HERE / "reference_metadata.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
q = m.q
FAMILIES = ("half_compare", "half_classify", "half_unary")
HISTORICAL_UNARY_CONTROLS = {
    "tests/rankn_half_unary_v1/reports/controls.json": dict(bytes=4389, sha256="0f9f0054f4ef9dffd732d5672db3f06a8c093ce0334c6b047407c789dfbd22e9"),
    "tests/rankn_half_unary_v1/reports/controls-replay.json": dict(bytes=851, sha256="c4ea6d4dcc8c2beebb6fff4d369bc0205aa7d7319522f76dd501e84bce4351cc")}


def inventory():
    paths = set(q.source_paths()) | {BASE / "pin_reference.py", BASE / "reference-pins.json"}
    paths.update(HERE / name for name in ("reference_metadata.py", "pin_reference.py", "reference-pins.json",
                                        "adapters.py", "run.py", "matrix.py"))
    paths.update(q.ROOT / name for name in HISTORICAL_UNARY_CONTROLS)
    result = {str(p.relative_to(q.ROOT)):q.record(p) for p in sorted(paths)}
    q.need(all(result[name] == expected for name,expected in HISTORICAL_UNARY_CONTROLS.items()),
           "complete historical Half unary control census bytes only; no inherited acceptance")
    return result


def retain(output, expected=None):
    sources = inventory()
    q.need(expected is None or sources == expected, "complete original and new Half source identity")
    for name, identity in sources.items():
        raw = q.read(q.ROOT / name, identity["sha256"])
        path = output / "producer" / name
        if expected is None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.open("xb").write(raw)
        else:
            q.need(q.read(path) == raw, "entire retained Half original and successor producer")
    return sources


def reference_context(family, directory):
    pin = q.load(HERE / "pin_reference.py", "half_complete_fresh_observed_pin")
    return pin.verify_selected(family, directory)


def selected(family, mode, controls, reference_root):
    q.need(family in FAMILIES and mode in ("native", "replay"), "one complete original Half family and mode")
    native, proof, derived = m.selected_native(family, reference_root)
    original_directory = q.ROOT / q.frozen()["families"][family]["directory"]
    binder = types.SimpleNamespace(bind_build=q.bind)

    def delegate(value):
        loader = value.module
        codes = {name:item.__code__ for name,item in vars(value).items() if isinstance(item, types.FunctionType)}
        def selected_loader(path, label):
            resolved = Path(path).resolve()
            if resolved == original_directory / "check_build.py":
                return binder
            if value is not native and resolved == original_directory / "native.py":
                return native
            return loader(path, label)
        value.module = selected_loader
        q.need({name for name,code in codes.items() if getattr(value,name).__code__ is not code} == {"module"},
               "only original build/native dependency loader replaced; all execution bodies fixed")
        return value

    delegate(native)
    filename = "controls.py" if controls else "native.py" if mode == "native" else "replay.py"
    entry = native if filename == "native.py" else delegate(q.original(
        str((original_directory / filename).relative_to(q.ROOT)), "half_unchanged_entry_" + family + "_" + filename))
    return entry, dict(metadata_inverse=proof, original_entry=str((original_directory / filename).relative_to(q.ROOT)),
        dependency_delegation=["complete clone1888 build reader", "explicit metadata-only native reference reader"],
        original_entry_source_file_changed=False, original_main_execute_control_and_replay_bodies_unchanged=True,
        parent_native_acceptance_inherited=False, full_pytorch_rewrite_complete=False), derived


def check_result(family, mode, controls, value):
    q.need(value["native_executed"] == (mode == "native") and value["torch_executed"] is False
           and value["full_pytorch_rewrite_complete"] is False, "one original native execution or physical replay")
    if family != "half_unary":
        original = q.original("tests/rankn_half_unary_regression_v1/run.py", "half_unchanged_full_population_predicates")
        original.check_result(family + ("-controls" if controls else ""), mode, value)
    else:
        if controls:
            native_expected = q.document(q.read(q.ROOT / "tests/rankn_half_unary_v1/reports/controls.json"))
            replay_expected = q.document(q.read(q.ROOT / "tests/rankn_half_unary_v1/reports/controls-replay.json"))
            semantic = q.original("tests/rankn_half_unary_regression_v1/run.py", "half_control_census_semantic").semantic
            q.need(semantic(value["results"]) == semantic(native_expected["results"]) == semantic(replay_expected["results"]),
                   "all original Half unary refusals, retained views, real allocation failures and same-process recoveries")
            frames = value.get("frames", sum(x["frames"] for x in value.get("sessions", [])))
            owners = value.get("owner_observations", sum(x["owner_observations"] for x in value.get("sessions", [])))
            q.need(frames == replay_expected["frames"] == 210 and owners == replay_expected["owner_observations"] == 238,
                   "all original unary control frames and complete Owners")
            q.need(value["status"] == (native_expected if mode == "native" else replay_expected)["status"],
                   "complete original Half unary control status")
            if mode == "native":
                q.need(len(value["sessions"]) == 4, "all four actual unary control children")
        else:
            expected = q.frozen()["families"][family]
            q.need(all(value[key] == expected[key] for key in ("cases", "calls", "frames", "owner_observations")),
                   "entire unchanged original Half unary population and physical census")
            q.need(value["status"] == ("PASS_NATIVE_HALF_UNARY" if mode == "native" else "PASS_HALF_UNARY_PHYSICAL_REPLAY"),
                   "complete original Half unary status without smoke selection")
            if mode == "native":
                q.need(len(value["sessions"]) == expected["native_children"] and value["complete_fixed_population"] is True,
                       "all original Half unary native children and cases")
    if mode == "replay":
        q.need(value["all_original_frames_and_owners_consumed"] is True, "every retained original frame and complete Owner consumed")
    return True
