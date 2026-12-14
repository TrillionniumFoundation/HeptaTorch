"""Run unchanged classification predicates on a registered complete successor.

Only build-reader selection is adapted. Original input, numeric/layout,
rollback and physical replay functions execute from their pinned bytes.
Adapter provenance is retained separately from original execution reports.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_float_classify_v1"
GENERIC = ROOT / "tests/rankn_float_integration_v1/build_binding.py"
REGISTRY = ROOT / "tools/current_runtime/rankn_current/build.py"
REGISTRY_SHA = "db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca"
ORIGINAL_SHA = {
    "cases.py": "5c7df8f7b669763bf412fc399835db3f07c9530520f2e25a9a5acb284714aeb2",
    "check_build.py": "1b86804273f4301afdef45616fd35467939b8b7c191f72d14893c33a8924da04",
    "controls.py": "86f6648ee91288b1661f53ad90e280431347b0be393535d6203c07ec7424e831",
    "native.py": "97b405e71bfa90ad51a992e92f864394b903aacc392a08dd1f38b04dc6591def",
    "reference.py": "4711d4a06a3aa53c171959291d59673736f9958c453a2562439bc852872b7360",
    "replay.py": "6d5bed58ca8d9c5d2547c0b8284894a75529a5133d5274ff8d5e86fe23b39651",
}
FIXED = {
    "tests/rankn_float_integration_v1/build_binding.py": "d951d79da69efb4667dd13017051281a9326cfb151e2ec470697da7195e42c6e",
    "tests/rankn_float_arithmetic_v1/check_build.py": "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444",
    "tests/rankn_index_views/support.py": "5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c",
    "tools/current_runtime/rankn_current/build.py": REGISTRY_SHA,
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_record(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def inventory():
    need(__debug__, "assertions enabled")
    pins = json.loads((HERE / "pins.json").read_text())
    expected = dict(FIXED)
    expected.update({str((ORIGINAL / name).relative_to(ROOT)): digest
                     for name, digest in ORIGINAL_SHA.items()})
    need(all(pins.get(path) == digest for path, digest in expected.items()),
         "fixed original predicates, helpers and complete reader identities")
    need({p.name for p in ORIGINAL.glob("*.py")} == set(ORIGINAL_SHA),
         "exact frozen classification program inventory")
    result = {}
    for relative, digest in pins.items():
        path = ROOT / relative
        need(path.resolve().is_relative_to(ROOT), "source stays in repository")
        record = file_record(path)
        need(record["sha256"] == digest, "fixed source changed: " + relative)
        result[relative] = record
    for name in ("adapters.py", "classification.py", "controls.py", "pins.json"):
        path = HERE / name
        result[str(path.relative_to(ROOT))] = file_record(path)
    return result


def reference_inventory(reference):
    if reference is None:
        return None
    result = {str(path.relative_to(reference)): file_record(path)
              for path in sorted(reference.rglob("*")) if path.is_file()}
    need("report.json" in result and "observations.jsonl.gz" in result,
         "complete retained fixed Torch reference")
    return result


def scope(profile, family):
    return dict(schema="heptatorch.rankn-float-complete-classify.adapter.v1",
                registered_profile=profile, family=family,
                profile_selection_only_delegated=True,
                original_semantic_predicates_unchanged=True,
                inherited_parent_runtime_acceptance=False,
                full_pytorch_rewrite_complete=False)


def binding(profile):
    need(sha(REGISTRY.read_bytes()) == REGISTRY_SHA, "frozen final profile registry")
    generic = load(GENERIC, "classification_complete_build_binder")

    def bind_build(report, binary):
        before = inventory()
        result = generic.bind_build(profile, report, binary)
        need(inventory() == before, "complete binder sources unchanged")
        result.update(profile_registry_sha256=REGISTRY_SHA,
                      successor_adapter_sha256=sha((HERE / "adapters.py").read_bytes()))
        return result

    return SimpleNamespace(bind_build=bind_build)


def selected(name, profile):
    inventory()
    original = load(ORIGINAL / name, "classification_successor_" + name.replace(".", "_"))
    loader = original.module
    checker = binding(profile)

    def selected_loader(path, label):
        if Path(path).resolve() == ORIGINAL / "check_build.py":
            return checker
        return loader(path, label)

    original.module = selected_loader
    return original


def begin(reference=None):
    return dict(sources=inventory(), reference=reference_inventory(reference))


def retain(output, profile, family, before, reference=None):
    need(begin(reference) == before, "all adapter, original and reference bytes unchanged")
    inputs = json.loads((output / "inputs.json").read_text())
    report = json.loads((output / "report.json").read_text())
    need(inputs["build"] == report["build"], "one complete final-image identity")
    need(report["native_executed"] is True and report["torch_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False, "actual native finite scope")
    for relative, expected in before["sources"].items():
        raw = (ROOT / relative).read_bytes()
        need(file_record(ROOT / relative) == expected, "unchanged source at retention")
        destination = output / "adapter-producer" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    receipt = dict(scope=scope(profile, family), sources=before["sources"],
                   reference=before["reference"], build=report["build"],
                   original_inputs=file_record(output / "inputs.json"),
                   original_report=file_record(output / "report.json"))
    save(output / "adapter.json", receipt)
    verify(output, profile, family, reference)
    return receipt


def verify(execution, profile, family, reference=None):
    receipt = json.loads((execution / "adapter.json").read_text())
    need(receipt["scope"] == scope(profile, family), "explicit unchanged finite adapter scope")
    need(receipt["sources"] == inventory(), "same entire frozen adapter and producer source")
    for relative, expected in receipt["sources"].items():
        need(file_record(execution / "adapter-producer" / relative) == expected,
             "exact retained adapter producer: " + relative)
    need(receipt["original_inputs"] == file_record(execution / "inputs.json")
         and receipt["original_report"] == file_record(execution / "report.json"),
         "unchanged original native records")
    report = json.loads((execution / "report.json").read_text())
    inputs = json.loads((execution / "inputs.json").read_text())
    need(report["build"] == inputs["build"] == receipt["build"], "one final cold build")
    need(receipt["reference"] == reference_inventory(reference),
         "complete original fixed-reference directory unchanged")
    return receipt


def replay_receipt(result, receipt):
    result = dict(result)
    result.update(successor_adapter=receipt["scope"], build=receipt["build"],
                  adapter_sources=receipt["sources"], fixed_reference=receipt["reference"])
    return result
