"""Complete clone2413 binding with every frozen capacity2409 v2/v3 numerical, Owner and source predicate."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUCCESSOR_PARENT = "tests/capacity_f32_public_ad_lifecycle_v2"
SUCCESSOR_FILES = {
    "admission.py": {
        "bytes": 8633,
        "sha256": "ccdc1630b42e74660b2a5f9251e775cf4758c97f0f97a89b5210e319bdf36f43"
    },
    "cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "reference.py": {
        "bytes": 20204,
        "sha256": "7330719619bfa60bc6b6c76490f874f6d1c71a8b2fe15557fd8c4ccf5b2f1865"
    },
    "reference_rows.py": {
        "bytes": 23884,
        "sha256": "3f650c16c8792148bd87e9de3c22cc4c0389a1486e49e33f89ccaadfbeddbefa"
    },
    "observer.py": {
        "bytes": 5105,
        "sha256": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a"
    },
    "derive.py": {
        "bytes": 19440,
        "sha256": "21c49c40bd3b0e52ae1e1a4eaa06fd5825497a1feaf44c826e41d8df2932522c"
    },
    "source-edits.json": {
        "bytes": 60862,
        "sha256": "d5ed1e2ba8d307255f7b5194449463984cdb0e39b6e9d291210ab6eb1e6e9132"
    },
    "successor-edits.json": {
        "bytes": 184560,
        "sha256": "2504f48d85689e370bd54f57ed9c97f1934c226457c85332972aa0c439c60c5f"
    },
    "collect.py": {
        "bytes": 6357,
        "sha256": "455a0251618558e28881f0dcf557845586746d2276de467d189a5bfd56ab494d"
    },
    "reference_custody.py": {
        "bytes": 10286,
        "sha256": "e426a8d6f7009b59b259460c75f28b1a1725e0b7d9219abcb5caf588935e8efc"
    },
    "lifecycle.py": {
        "bytes": 40417,
        "sha256": "428d446326e8e8cd722b67c2d19f8408b84c2086ecee3f363bbe6a1f87ec0f05"
    },
    "native.py": {
        "bytes": 8438,
        "sha256": "2bc772ee5b75e558afb5d9fab405059ff3ffa8adc34f90eec51da039499ea4f7"
    },
    "replay.py": {
        "bytes": 9482,
        "sha256": "ac778ee11a475800b5bacca391b5dc69d37c4cbe92e2b598f5b548c896d8e794"
    },
    "negative.py": {
        "bytes": 4520,
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4"
    },
    "check.py": {
        "bytes": 9442,
        "sha256": "3559d0c7b9900ef7b24b9e96d6af71631dd1278d3ad7e8d3ba0d94b10e170e53"
    },
    "launch.py": {
        "bytes": 5375,
        "sha256": "21fb88084ac14afcddc580d95644bb549bcb8f6abd9385304adb687ab02ff5e5"
    },
    "qualify.py": {
        "bytes": 23203,
        "sha256": "5f6f612d9e5f2398437093d6b79ba0bcf454eeb94e822c2d100f64cf79c89bd0"
    },
    "README.md": {
        "bytes": 11443,
        "sha256": "08ca59f04ff7aed881a55ec7478f38debfed434b4f226d0a1dbd9fae7f8661f6"
    }
}
CORE_PATH = ROOT / SUCCESSOR_PARENT / "admission.py"
CORE_SHA = SUCCESSOR_FILES["admission.py"]["sha256"]
_raw = CORE_PATH.read_bytes()
assert len(_raw) == SUCCESSOR_FILES["admission.py"]["bytes"] and hashlib.sha256(_raw).hexdigest() == CORE_SHA
_spec = importlib.util.spec_from_file_location("f32_workspace_v3_complete_frozen_lifecycle_admission", CORE_PATH)
core = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(CORE_PATH), "exec", dont_inherit=True, optimize=0), core.__dict__)
assert CORE_PATH.read_bytes() == _raw

need, sha, canonical, load = core.need, core.sha, core.canonical, core.load
current_binding, completed, gate_identity = core.current_binding, core.completed, core.gate_identity
ORIGINAL_PINS = dict(core.ORIGINAL_PINS)
ORIGINAL_PINS.update({(Path(SUCCESSOR_PARENT) / name).as_posix(): row["sha256"]
                      for name, row in SUCCESSOR_FILES.items()})

CLONE_PARENT = "tests/capacity_f32_public_ad_lifecycle_v3"
CLONE_FILES = {
    "admission.py": {
        "bytes": 10259,
        "sha256": "ff715c12a91b7aa4ddb9afd7024acf71d24cb76c82c4c6c89ac7bf1c3939e0df"
    },
    "cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "reference.py": {
        "bytes": 20204,
        "sha256": "85b705096aba074757649fc51f28863378ea68bf41c253349df1af7b9aad7493"
    },
    "reference_rows.py": {
        "bytes": 23884,
        "sha256": "d731cfc830f4d30617ee613ece1d22e5ed0b6e15e926b2118295868b1fcd691c"
    },
    "observer.py": {
        "bytes": 5105,
        "sha256": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a"
    },
    "derive.py": {
        "bytes": 19440,
        "sha256": "5f9c7313303ea7fc9f90bc0368c8ee5391db9fa7af0866e99783d9082ceb338a"
    },
    "source-edits.json": {
        "bytes": 62230,
        "sha256": "ca66b4e2476be9072409d7bec34ea4aab2a1391e8629ee5e9bf09b816fe44ef5"
    },
    "successor-edits.json": {
        "bytes": 184560,
        "sha256": "2504f48d85689e370bd54f57ed9c97f1934c226457c85332972aa0c439c60c5f"
    },
    "collect.py": {
        "bytes": 6357,
        "sha256": "18f38a797fb4b0c3fb3e019a6c6d33f630d2c747da49e467a57cd43cac0abe95"
    },
    "reference_custody.py": {
        "bytes": 10286,
        "sha256": "9c14d94d943b977781e58cc9fc19991264c587f25bc338081c47f24e6b4e9ad3"
    },
    "lifecycle.py": {
        "bytes": 46922,
        "sha256": "9ee1882c9aaf9a1b0d1c94ca5ffc0572ebf3a60d4a1ec062d9e520631f5f0527"
    },
    "native.py": {
        "bytes": 8513,
        "sha256": "82916bd98665a5db572958a98593ce43601239ee8a1c0b3c8ac3c130c6cc0a16"
    },
    "replay.py": {
        "bytes": 9482,
        "sha256": "8fdafd2b3a06cd73cda2169b0c44d166f8a9aa07a067f9ac353820f10dff6076"
    },
    "negative.py": {
        "bytes": 4520,
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4"
    },
    "check.py": {
        "bytes": 18381,
        "sha256": "b82d3ba856ced3989bd86a24b50f80a936397d6b32447a7c9c3fcadf20228f17"
    },
    "launch.py": {
        "bytes": 5414,
        "sha256": "6cba73e0851083be8e236cb3dada2aaf0332efeabb8685ab5acd38028570b2e0"
    },
    "qualify.py": {
        "bytes": 30580,
        "sha256": "4b3adaec2eb6ba8dc9ebeddf714267f361b1eb277e93c5c9bb5370463c2bf820"
    },
    "README.md": {
        "bytes": 13707,
        "sha256": "dcaab734679ee0e7f9703079f5f4b4daf2f60e8c8d510caa23c6c11d2bf29ad5"
    },
    "workspace-edits.json": {
        "bytes": 231130,
        "sha256": "1838ef3f4d6482e0850e6e2c48431870dc48f48fa09e10de98b43d340aa15b03"
    }
}
CURRENT_CORE_PATH = ROOT / "tests/clone2413_f32_public_ad_interop_v2/admission.py"
CURRENT_CORE_SHA = "dd6aa05fc06c7deace2da17327849e4310e8273aeee09e6cb529741c8a4ffb90"
current_core = load(CURRENT_CORE_PATH, "clone2413_complete_F32_current_image_admission", CURRENT_CORE_SHA)
current_binding = current_core.current_binding
for _path, _sha in current_core.ORIGINAL_PINS.items():
    need(_path not in ORIGINAL_PINS or ORIGINAL_PINS[_path] == _sha,
         "all overlapping current and frozen predecessor identities agree")
    ORIGINAL_PINS[_path] = _sha
ORIGINAL_PINS[CURRENT_CORE_PATH.relative_to(ROOT).as_posix()] = CURRENT_CORE_SHA
ORIGINAL_PINS.update({(Path(CLONE_PARENT) / name).as_posix(): row["sha256"]
                      for name, row in CLONE_FILES.items()})

OWN_FILES = (*SUCCESSOR_FILES, "workspace-edits.json", "clone-edits.json")


def definitions(raw):
    source = raw.decode()
    tree = ast.parse(source)
    compile(tree, "<complete-workspace-successor>", "exec", dont_inherit=True, optimize=0)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique complete top-level definition")
            result[node.name] = ast.get_source_segment(source, node)
    return result


def successor_source_proof():
    """Recover every byte of the frozen v2 gate and retain all its older proofs."""
    ledger_path = HERE / "workspace-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.f32-workspace-v3.complete-gate-source-inverses.v1"
         and ledger["original_directory"] == SUCCESSOR_PARENT
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["files"]) == set(SUCCESSOR_FILES)
         and ledger["scope"] == dict(cases=720, actual_reference_backwards=4320,
             actual_native_backward_commits=4320, rolled_back_backward_requests=2160,
             complete_lifetime_phases=12960, original_version2_files_modified=False,
             native_source_modified=False, numerical_qualification_transferred=False),
         "entire frozen v2 and current v3 source census with unchanged full population")
    proofs = {}
    for name, expected in SUCCESSOR_FILES.items():
        old_path, new_path = ROOT / SUCCESSOR_PARENT / name, HERE / name
        original, actual = old_path.read_bytes(), new_path.read_bytes()
        entry = ledger["files"][name]
        need(gate_identity(original) == expected == entry["original"],
             "all complete frozen v2 source bytes: " + name)
        current = original
        for edit in entry["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after
                 and before != after and type(count) is int and count > 0
                 and current.count(before) == count,
                 "every explicit complete source edit: " + name)
            current = current.replace(before, after)
        need(current == actual and gate_identity(current) == entry["derived"],
             "entire actual v3 file equals its complete derivation: " + name)
        inverse = current
        for edit in reversed(entry["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "unique full v3-to-v2 inverse: " + name)
            inverse = inverse.replace(after, before)
        need(inverse == original and old_path.read_bytes() == original and new_path.read_bytes() == actual,
             "every frozen v2 byte recovered and both complete files remain unchanged: " + name)
        unchanged = []
        if name.endswith(".py"):
            before, after = definitions(original), definitions(actual)
            changed, added = set(entry["changed_complete_definitions"]), set(entry["added_complete_definitions"])
            need(set(after) == set(before) | added and not set(before).intersection(added)
                 and {key for key in before if before[key] != after[key]} == changed,
                 "every whole original definition outside the explicit v3 scope remains byte-identical: " + name)
            unchanged = sorted(set(before) - changed)
        proofs[name] = dict(original=expected, current=gate_identity(actual),
            edits=len(entry["edits"]), complete_original_source_inverse=True,
            unchanged_complete_definitions=unchanged)
    original_derive = load(ROOT / SUCCESSOR_PARENT / "derive.py",
        "f32_workspace_v3_frozen_six_original_inverses", SUCCESSOR_FILES["derive.py"]["sha256"])
    frozen_six = original_derive.derive_all()
    older = core.successor_source_proof() if hasattr(core, "successor_source_proof") else None
    need(ledger_path.read_bytes() == ledger_raw, "complete workspace successor ledger unchanged")
    return dict(schema="heptatorch.f32-workspace-v3.complete-gate-source-inverses.v1",
        original_directory=SUCCESSOR_PARENT, current_directory=HERE.relative_to(ROOT).as_posix(),
        files=proofs, complete_file_count=len(proofs), complete_ledger=gate_identity(ledger_raw),
        all_original_source_bytes_recovered=True, original_version2_files_modified=False,
        complete_frozen_six_original_inverses=frozen_six, complete_older_gate_source_inverse=older,
        complete_clone_receiving_source_inverse=clone_source_proof(),
        numerical_qualification_transferred=False, native_executed=False, Torch_executed=False)


def clone_source_proof():
    """Recover all frozen workspace-v3 files and the complete unchanged v2 binding predicates."""
    ledger_path = HERE / "clone-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.clone2413.complete-F32-workspace-v3-source-inverses.v1"
         and ledger["original_directory"] == CLONE_PARENT
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["files"]) == set(CLONE_FILES),
         "all nineteen original workspace-v3 files have complete current inverses")
    proofs = {}
    for name, expected in CLONE_FILES.items():
        old_path, new_path = ROOT / CLONE_PARENT / name, HERE / name
        original, actual = old_path.read_bytes(), new_path.read_bytes()
        entry = ledger["files"][name]
        need(gate_identity(original) == expected == entry["original"],
             "entire frozen workspace-v3 source identity: " + name)
        current = original
        for edit in entry["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after
                 and before != after and type(count) is int and count > 0
                 and current.count(before) == count,
                 "each explicit complete clone receiving edit: " + name)
            current = current.replace(before, after)
        need(current == actual and gate_identity(actual) == entry["derived"],
             "all current receiving bytes equal the complete source derivation: " + name)
        inverse = actual
        for edit in reversed(entry["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "unique complete clone receiving inverse: " + name)
            inverse = inverse.replace(after, before)
        need(inverse == original and old_path.read_bytes() == original and new_path.read_bytes() == actual,
             "every frozen workspace-v3 byte recovered and both complete sources unchanged: " + name)
        unchanged = []
        if name.endswith(".py"):
            before, after = definitions(original), definitions(actual)
            changed, added = set(entry["changed_complete_definitions"]), set(entry["added_complete_definitions"])
            need(set(after) == set(before) | added and not set(before).intersection(added)
                 and {key for key in before if before[key] != after[key]} == changed,
                 "all complete numerical, Owner and physical predicate definitions outside source binding unchanged: " + name)
            unchanged = sorted(set(before) - changed)
        proofs[name] = dict(original=expected, current=gate_identity(actual),
            edits=len(entry["edits"]), complete_original_source_inverse=True,
            unchanged_complete_definitions=unchanged)
    bridge_entry = ledger["complete_v2_bind_inverse"]
    original_binding = definitions(CORE_PATH.read_bytes())["bind"].encode()
    actual_binding = definitions((HERE / "admission.py").read_bytes())["bind_predecessor"].encode()
    need(gate_identity(CORE_PATH.read_bytes()) == SUCCESSOR_FILES["admission.py"]
         and gate_identity(original_binding) == bridge_entry["original"],
         "complete frozen v2 admission and its entire original binding function")
    derived = original_binding
    for edit in bridge_entry["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(set(edit) == {"before", "after", "count"} and before and after and before != after
             and type(count) is int and count > 0 and derived.count(before) == count,
             "every explicit current-image binding scope edit")
        derived = derived.replace(before, after)
    need(derived == actual_binding and gate_identity(derived) == bridge_entry["derived"],
         "the entire actual current binding helper is the explicit complete v2 binding derivation")
    for edit in reversed(bridge_entry["edits"]):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(derived.count(after) == count, "unique complete original v2 binding inverse")
        derived = derived.replace(after, before)
    need(derived == original_binding, "all original source, producer inventory and cold-admission binding predicates recovered")
    previous = load(ROOT / CLONE_PARENT / "admission.py",
        "clone2413_frozen_complete_workspace_v3_admission", CLONE_FILES["admission.py"]["sha256"])
    previous_proof = previous.successor_source_proof()
    need(ledger_path.read_bytes() == ledger_raw, "entire clone workspace receiving ledger unchanged")
    return dict(schema=ledger["schema"], original_directory=CLONE_PARENT,
        current_directory=HERE.relative_to(ROOT).as_posix(), files=proofs,
        complete_file_count=len(proofs), complete_ledger=gate_identity(ledger_raw),
        complete_v2_binding_inverse=bridge_entry,
        complete_frozen_workspace_v3_source_inverse=previous_proof,
        all_original_source_bytes_recovered=True, numerical_qualification_transferred=False,
        native_executed=False, Torch_executed=False)


def producer_paths():
    return sorted({*core.producer_paths(), *current_core.producer_paths(), CORE_PATH, CURRENT_CORE_PATH,
                   *(HERE / name for name in OWN_FILES),
                   *(ROOT / SUCCESSOR_PARENT / name for name in SUCCESSOR_FILES),
                   *(ROOT / CLONE_PARENT / name for name in CLONE_FILES)})


def source_inventory(inputs):
    rows = {}
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = ORIGINAL_PINS.get(relative)
        raw = inputs.read(path, None if expected is None else dict(sha256=expected))
        rows[relative] = gate_identity(raw)
    return rows


def bind_predecessor(binary, candidate):
    """Keep the complete original current-image admission, then bind this entire new gate."""
    source_inverse = core.successor_source_proof()
    result = current_core.bind(binary, candidate)
    gate = current_binding()
    inputs = gate.Inputs()
    producers = core.source_inventory(inputs)
    inventory = inputs.recheck()
    result["lifecycle_admission"] = dict(
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle-admission.v1",
        complete_gate_source_inverse=source_inverse,
        complete_predecessor_admission=gate_identity(inputs.read(core.CORE_PATH, dict(sha256=core.CORE_SHA))),
        complete_producer_files=len(producers), complete_producer_identities=producers,
        complete_bound_input_count=len(inventory),
        complete_bound_inputs_sha256=sha(canonical(inventory)),
        complete_current_source_and_cold_pair_preserved=True,
        all_bound_inputs_unchanged=True, old_numerical_qualification_transferred=False)
    need(inputs.recheck() == inventory, "all complete lifecycle producers unchanged across admission")
    return result


def bind(binary, candidate):
    """Retain the entire frozen gate's cold/source admission before binding the complete v3 observer."""
    source_inverse = successor_source_proof()
    result = bind_predecessor(binary, candidate)
    frozen_lifecycle = result["lifecycle_admission"]
    gate = current_binding()
    inputs = gate.Inputs()
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result["lifecycle_admission"] = dict(
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle-admission.workspace-v3",
        complete_frozen_lifecycle_admission=frozen_lifecycle,
        complete_gate_source_inverse=source_inverse,
        complete_predecessor_admission=gate_identity(inputs.read(CORE_PATH, dict(sha256=CORE_SHA))),
        complete_producer_files=len(producers), complete_producer_identities=producers,
        complete_bound_input_count=len(inventory),
        complete_bound_inputs_sha256=sha(canonical(inventory)),
        complete_current_source_and_cold_pair_preserved=True,
        all_bound_inputs_unchanged=True, old_numerical_qualification_transferred=False)
    need(inputs.recheck() == inventory, "all complete v2 and v3 lifecycle producers unchanged across admission")
    return result
