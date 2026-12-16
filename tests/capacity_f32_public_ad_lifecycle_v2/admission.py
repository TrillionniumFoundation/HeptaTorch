"""Complete capacity2409 cold-pair admission and all unchanged720 lifetime predecessor producers."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE_PATH = ROOT / "tests/capacity_f32_public_ad_interop_v2/admission.py"
CORE_SHA = "f2517ca3b8681f1b56b27699964b4e77de0e16ad50b45fc5220be2880f4828ec"
_raw = CORE_PATH.read_bytes()
assert hashlib.sha256(_raw).hexdigest() == CORE_SHA
_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_complete_admission", CORE_PATH)
core = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(CORE_PATH), "exec", dont_inherit=True, optimize=0), core.__dict__)
assert CORE_PATH.read_bytes() == _raw

need, sha, canonical, load = core.need, core.sha, core.canonical, core.load
current_binding, completed, gate_identity = core.current_binding, core.completed, core.gate_identity

SUCCESSOR_PARENT = "tests/f32_public_ad_lifecycle_v2"
SUCCESSOR_FILES = {
    "admission.py": {
        "bytes": 2788,
        "sha256": "3b1fd781edf824bc21d2bcdf994599e90dd7c152666821764cabe193fe6ae46f"
    },
    "cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "reference.py": {
        "bytes": 20177,
        "sha256": "4d8109d02f59a01cf124584e60904b1149a81f91a15cfbdffad117a8862e285b"
    },
    "reference_rows.py": {
        "bytes": 23857,
        "sha256": "396a58fc0c324b5d246406a48529dfc3d5d35db7d75e5cde47205767651d3f0b"
    },
    "observer.py": {
        "bytes": 5105,
        "sha256": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a"
    },
    "derive.py": {
        "bytes": 19440,
        "sha256": "2a90a12e0bd2cb76b313d4d1d0cba174c195fb15a5e905a5a53f5e2ddff53cde"
    },
    "source-edits.json": {
        "bytes": 59529,
        "sha256": "311d4e156f6bd59cc666f71ada45debdddbe3a3a2ce4c6050154d157ace57078"
    },
    "collect.py": {
        "bytes": 6357,
        "sha256": "2713d6f025441fd1d74868e29b776fbeaa6de7abc379191f781113ec3b6d63ca"
    },
    "reference_custody.py": {
        "bytes": 10286,
        "sha256": "d29f4c8ab37b3b7f535a432381237359ca5ee5b1408705aceb69c5ba97f887b9"
    },
    "lifecycle.py": {
        "bytes": 37034,
        "sha256": "e6986c1ed53d23a6f519e5f02e596914e6c80b01f01b7053a22a5a730b612589"
    },
    "native.py": {
        "bytes": 8429,
        "sha256": "e1625444d5b6cb7aeecbf5aba0f6bb1e419b83ddd3ab23872403ea9a0df34a0a"
    },
    "replay.py": {
        "bytes": 9473,
        "sha256": "14451cf84be3bcf38e7463d4363626d7069a0ea7a28a97f52f226d20a727f09f"
    },
    "negative.py": {
        "bytes": 4520,
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4"
    },
    "check.py": {
        "bytes": 9310,
        "sha256": "2d3638224a03db4f6ac00f71a4a01b173eacd6919c9250fa9e2eb9dfcede35dd"
    },
    "launch.py": {
        "bytes": 5366,
        "sha256": "a82977ee6e0bc13cd62c62bb65c93f44ebf92dc402615873a912a433d1b500b7"
    },
    "qualify.py": {
        "bytes": 23082,
        "sha256": "e1004dd9efe2ccfa0cb4c3a0435b7f3763c514878e14d4b20330d79062a2b049"
    },
    "README.md": {
        "bytes": 8749,
        "sha256": "a1bb8adc1473afb7d626536facd577c80e66224238781c832cd2e39c6609d552"
    }
}

ORIGINAL_PINS = dict(core.ORIGINAL_PINS)
ORIGINAL_PINS.update({(Path(SUCCESSOR_PARENT) / name).as_posix(): row["sha256"]
                      for name, row in SUCCESSOR_FILES.items()})
ORIGINAL_PINS[CORE_PATH.relative_to(ROOT).as_posix()] = CORE_SHA
OWN_FILES = (
    "admission.py",
    "cases.py",
    "reference.py",
    "reference_rows.py",
    "observer.py",
    "derive.py",
    "source-edits.json",
    "successor-edits.json",
    "collect.py",
    "reference_custody.py",
    "lifecycle.py",
    "native.py",
    "replay.py",
    "negative.py",
    "check.py",
    "launch.py",
    "qualify.py",
    "README.md",
)


def successor_source_proof():
    """Recover every byte of the frozen previous complete gate without executing it."""
    ledger_path = HERE / "successor-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.capacity2409.complete-F32-gate-source-inverses.v1"
         and ledger["original_directory"] == SUCCESSOR_PARENT
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["files"]) == set(SUCCESSOR_FILES),
         "entire explicitly frozen previous and current gate source census")
    proofs = {}
    for name, expected in SUCCESSOR_FILES.items():
        old_path, new_path = ROOT / SUCCESSOR_PARENT / name, HERE / name
        original, actual = old_path.read_bytes(), new_path.read_bytes()
        entry = ledger["files"][name]
        need(gate_identity(original) == expected == entry["original"],
             "all complete frozen previous gate bytes: " + name)
        current = original
        for edit in entry["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after
                 and before != after and type(count) is int and count > 0
                 and current.count(before) == count,
                 "every explicit complete source edit: " + name)
            current = current.replace(before, after)
        need(current == actual and gate_identity(current) == entry["derived"],
             "entire actual current gate equals its complete derivation: " + name)
        inverse = current
        for edit in reversed(entry["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "unique complete source inverse: " + name)
            inverse = inverse.replace(after, before)
        need(inverse == original and old_path.read_bytes() == original and new_path.read_bytes() == actual,
             "every previous source byte recovered and both whole files remain unchanged: " + name)
        if name.endswith(".py"):
            compile(current, str(new_path), "exec", dont_inherit=True, optimize=0)
        proofs[name] = dict(original=expected, current=gate_identity(actual),
                           edits=len(entry["edits"]), complete_original_source_inverse=True)
    need(ledger_path.read_bytes() == ledger_raw, "complete successor source ledger unchanged")
    return dict(schema="heptatorch.capacity2409.complete-F32-gate-source-inverses.v1",
        original_directory=SUCCESSOR_PARENT, current_directory=HERE.relative_to(ROOT).as_posix(),
        files=proofs, complete_file_count=len(proofs), complete_ledger=gate_identity(ledger_raw),
        all_original_source_bytes_recovered=True, numerical_qualification_transferred=False,
        complete_predecessor_gate_source_inverse=core.successor_source_proof(),
        native_executed=False, Torch_executed=False)


def producer_paths():
    return sorted({*core.producer_paths(), CORE_PATH, *(HERE / name for name in OWN_FILES),
                   *(ROOT / SUCCESSOR_PARENT / name for name in SUCCESSOR_FILES)})


def source_inventory(inputs):
    rows = {}
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = ORIGINAL_PINS.get(relative)
        raw = inputs.read(path, None if expected is None else dict(sha256=expected))
        rows[relative] = gate_identity(raw)
    return rows


def bind(binary, candidate):
    """Keep the complete original current-image admission, then bind this entire new gate."""
    source_inverse = successor_source_proof()
    result = core.bind(binary, candidate)
    gate = current_binding()
    inputs = gate.Inputs()
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result["lifecycle_admission"] = dict(
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle-admission.v1",
        complete_gate_source_inverse=source_inverse,
        complete_predecessor_admission=gate_identity(inputs.read(CORE_PATH, dict(sha256=CORE_SHA))),
        complete_producer_files=len(producers), complete_producer_identities=producers,
        complete_bound_input_count=len(inventory),
        complete_bound_inputs_sha256=sha(canonical(inventory)),
        complete_current_source_and_cold_pair_preserved=True,
        all_bound_inputs_unchanged=True, old_numerical_qualification_transferred=False)
    need(inputs.recheck() == inventory, "all complete lifecycle producers unchanged across admission")
    return result
