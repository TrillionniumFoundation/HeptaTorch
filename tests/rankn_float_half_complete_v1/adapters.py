"""Bind unchanged finite family controllers to the complete floating/half image."""
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG_SHA256 = "55a29a3d9053a86b26d014db42feda90f3bd3a1b4823e1645a5ae6a7be9047d1"
GENERIC = ROOT / "tests/rankn_float_integration_v1/build_binding.py"
GENERIC_SHA256 = "d951d79da69efb4667dd13017051281a9326cfb151e2ec470697da7195e42c6e"
REGISTRY = ROOT / "tools/current_runtime/rankn_current/build.py"


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def record(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=sha(raw))


def config():
    raw = (HERE / "pins.json").read_bytes()
    need(sha(raw) == CONFIG_SHA256, "exact frozen complete-image acceptance contract")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.rankn-float-half-complete.acceptance-pins.v1"
         and value["profile"] == "float_half_complete1646", "explicit successor scope")
    return value


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def inventory():
    need(__debug__, "assertions enabled")
    fixed = config()
    result = {}
    for family in fixed["families"].values():
        directory = ROOT / family["directory"]
        need({p.name for p in directory.glob("*.py")} == set(family["python_files"]),
             "entire original frozen controller inventory")
    for relative, expected in fixed["sources"].items():
        path = ROOT / relative
        need(path.resolve().is_relative_to(ROOT), "source belongs to repository")
        result[relative] = record(path)
        need(result[relative] == expected, "entire frozen source: " + relative)
    need(sha(GENERIC.read_bytes()) == GENERIC_SHA256, "unchanged complete generic build binder")
    need(sha(REGISTRY.read_bytes()) == fixed["registry_sha256"], "frozen registered complete profile")
    for path in sorted(HERE.glob("*.py")):
        result[str(path.relative_to(ROOT))] = record(path)
    result[str((HERE / "pins.json").relative_to(ROOT))] = record(HERE / "pins.json")
    return result


def family(name):
    value = config()["families"]
    need(name in value, "one explicit original test family")
    return value[name]


def reference_inventory(name, directory):
    if directory is None:
        return None
    directory = Path(directory).resolve(strict=True)
    result = {str(path.relative_to(directory)): record(path)
              for path in sorted(directory.rglob("*")) if path.is_file()}
    fixed = family(name)
    need(result == fixed["reference_files"], "entire fixed original reference directory")
    sidecars = {path: record(Path(path)) for path in fixed["reference_sidecars"]}
    need(sidecars == fixed["reference_sidecars"], "original complete-environment reference binding")
    return dict(files=result, environment_sidecars=sidecars)


def scope(name, profile, mode):
    need(profile == config()["profile"], "one explicit complete successor")
    return dict(schema="heptatorch.rankn-float-half-complete.adapter.v1",
                registered_profile=profile, family=name, mode=mode,
                profile_selection_only_delegated=True,
                original_semantic_reference_owner_and_replay_predicates_unchanged=True,
                inherited_parent_runtime_acceptance=False,
                full_pytorch_rewrite_complete=False)


def binding(profile):
    fixed = config()
    need(profile == fixed["profile"], "selected complete profile")
    need(sha(REGISTRY.read_bytes()) == fixed["registry_sha256"], "unchanged profile registry")
    generic = load(GENERIC, "fixed_float_half_complete_build_binder")

    def bind_build(report, binary):
        before = inventory()
        result = generic.bind_build(profile, report, binary)
        need(inventory() == before, "whole complete build-binder source unchanged")
        result.update(profile_registry_sha256=fixed["registry_sha256"],
                      successor_adapter_sha256=sha((HERE / "adapters.py").read_bytes()))
        return result

    return SimpleNamespace(bind_build=bind_build)


def selected(name, filename, profile):
    inventory()
    original_directory = ROOT / family(name)["directory"]
    need(filename in ("native.py", "replay.py", "controls.py"), "explicit original entry")
    original = load(original_directory / filename, "complete_" + name + "_" + filename.replace(".", "_"))
    loader = original.module
    checker = binding(profile)

    def selected_loader(path, label):
        if Path(path).resolve() == original_directory / "check_build.py":
            return checker
        return loader(path, label)

    original.module = selected_loader
    return original


def begin(name, reference=None):
    return dict(sources=inventory(), reference=reference_inventory(name, reference))


def retain(name, output, profile, mode, before, reference=None):
    need(begin(name, reference) == before, "all original and adapter source/reference bytes unchanged")
    inputs = json.loads((output / "inputs.json").read_text())
    report = json.loads((output / "report.json").read_text())
    need(inputs["build"] == report["build"], "single actual complete native image")
    need(report["native_executed"] is True and report["torch_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False, "finite actual native scope")
    for relative, expected in before["sources"].items():
        raw = (ROOT / relative).read_bytes()
        need(record(ROOT / relative) == expected, "unchanged original source at retention")
        target = output / "adapter-producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    receipt = dict(scope=scope(name, profile, mode), sources=before["sources"],
                   reference=before["reference"], build=report["build"],
                   original_inputs=record(output / "inputs.json"),
                   original_report=record(output / "report.json"))
    save(output / "adapter.json", receipt)
    verify(name, output, profile, mode, reference)
    return receipt


def verify(name, execution, profile, mode, reference=None):
    receipt = json.loads((execution / "adapter.json").read_text())
    need(receipt["scope"] == scope(name, profile, mode), "explicit unchanged finite adapter scope")
    need(receipt["sources"] == inventory(), "same complete original and successor source")
    for relative, expected in receipt["sources"].items():
        need(record(execution / "adapter-producer" / relative) == expected,
             "entire retained adapter producer: " + relative)
    need(receipt["original_inputs"] == record(execution / "inputs.json")
         and receipt["original_report"] == record(execution / "report.json"), "unchanged original native reports")
    report = json.loads((execution / "report.json").read_text())
    inputs = json.loads((execution / "inputs.json").read_text())
    need(report["build"] == inputs["build"] == receipt["build"], "one complete successor cold build")
    need(receipt["reference"] == reference_inventory(name, reference), "whole original fixed reference unchanged")
    return receipt


def replay_receipt(result, receipt):
    result = dict(result)
    result.update(successor_adapter=receipt["scope"], build=receipt["build"],
                  adapter_sources=receipt["sources"], fixed_reference=receipt["reference"])
    return result
