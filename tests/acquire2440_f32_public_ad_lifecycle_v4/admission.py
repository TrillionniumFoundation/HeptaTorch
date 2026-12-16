"""Complete acquire2440 binding with the whole frozen720 matrix and explicit owned public references."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUCCESSOR_PARENT = "tests/clone2413_f32_public_ad_lifecycle_v3"
SUCCESSOR_FILES = {
    "admission.py": {
        "bytes": 20452,
        "sha256": "048f8d71642b14453856d82364254a554c8bde41d3ba755b4fafe67a2cca2807"
    },
    "cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "reference.py": {
        "bytes": 20207,
        "sha256": "7dc02019c02fe448f5edf5735ceda7ca707aa2eb424bece42032fe65cf0760da"
    },
    "reference_rows.py": {
        "bytes": 23887,
        "sha256": "15d1926e3e06a7ef30c896c21907d3819a3076f686a5d09d2d7afb2db5351412"
    },
    "observer.py": {
        "bytes": 5105,
        "sha256": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a"
    },
    "derive.py": {
        "bytes": 19440,
        "sha256": "29f3a9eab797954c00a06dac0c675c9c0faf72c13f321075a6145105daf7f391"
    },
    "source-edits.json": {
        "bytes": 63589,
        "sha256": "5974056305f13fa1b296dcafb9da4f867ee40b589dce594d64a5c15e654a424e"
    },
    "successor-edits.json": {
        "bytes": 184560,
        "sha256": "2504f48d85689e370bd54f57ed9c97f1934c226457c85332972aa0c439c60c5f"
    },
    "collect.py": {
        "bytes": 6357,
        "sha256": "c0cb6791864b3899011c38ab77816e6af3a1597a3d03ab5b3edd9f736f531007"
    },
    "reference_custody.py": {
        "bytes": 10286,
        "sha256": "d4a9706f3a1ef6eafbdfccae0b21ac7e8dfca8a175f2b248061d51eee45e5b53"
    },
    "lifecycle.py": {
        "bytes": 50589,
        "sha256": "17d5a0f580270148732037b57a4d70412f59e97d967470a1865822709ace11da"
    },
    "native.py": {
        "bytes": 8586,
        "sha256": "f3abeae63b03522ad41c1921fc70cf5849c4a9016f8632fbc661e218d4b00949"
    },
    "replay.py": {
        "bytes": 9482,
        "sha256": "fcf306bd41533682d6291efdd1d03326d741a2102a1883fb1934814f1684fcec"
    },
    "negative.py": {
        "bytes": 4520,
        "sha256": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4"
    },
    "check.py": {
        "bytes": 18376,
        "sha256": "fd5934023351bcaeef2efd42491aacae4e9c3cda4aa2f69e72c57d4172db2500"
    },
    "launch.py": {
        "bytes": 5411,
        "sha256": "a09321bd72d52d88a3fe3cf3722d4156dd0b99efbb54113e485cebdab6525a7b"
    },
    "qualify.py": {
        "bytes": 30577,
        "sha256": "7855b5666570c0bfbdcdec22d195c713c7164c75e49390be6a16f81c28c31d8d"
    },
    "README.md": {
        "bytes": 16825,
        "sha256": "e9906ee318acb921de8ca00222915ef42542ee119ef292ec671e852b5a4c0780"
    },
    "workspace-edits.json": {
        "bytes": 303569,
        "sha256": "36fa28e3a44f6fdf837f53c60daa00591677235d9983331452622bcf9347f41c"
    },
    "clone-edits.json": {
        "bytes": 176460,
        "sha256": "eac73dbc58ebc3b2f2c91f81b52e94df00f5aacfa351c5361921e0f919c5eb98"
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
CURRENT_CORE_PATH = ROOT / "tests/acquire2440_f32_public_ad_interop_v2/admission.py"
CURRENT_CORE_SHA = "80a454581dab4d9c2abf4eb48a662332df21e381664d537e7de70aba729ad3d8"
current_core = load(CURRENT_CORE_PATH, "clone2413_complete_F32_current_image_admission", CURRENT_CORE_SHA)
current_binding = current_core.current_binding
for _path, _sha in current_core.ORIGINAL_PINS.items():
    need(_path not in ORIGINAL_PINS or ORIGINAL_PINS[_path] == _sha,
         "all overlapping current and frozen predecessor identities agree")
    ORIGINAL_PINS[_path] = _sha
ORIGINAL_PINS[CURRENT_CORE_PATH.relative_to(ROOT).as_posix()] = CURRENT_CORE_SHA
ORIGINAL_PINS.update({(Path(CLONE_PARENT) / name).as_posix(): row["sha256"]
                      for name, row in CLONE_FILES.items()})

OWN_FILES = (*SUCCESSOR_FILES, "owned-edits.json")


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
    """Recover every frozen clone-v3 file and retain all original numerical and physical predicates."""
    ledger_path = HERE / "owned-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.acquire2440.f32-owned-v4.complete-gate-source-inverses.v1"
         and ledger["original_directory"] == SUCCESSOR_PARENT
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["files"]) == set(SUCCESSOR_FILES)
         and ledger["scope"] == dict(cases=720, actual_reference_backwards=4320,
             actual_native_backward_commits=4320, rolled_back_backward_requests=2160,
             complete_lifetime_phases=12960, original_version2_files_modified=False,
             original_version3_files_modified=False, original_exact_count3_retained=True,
             original_three_real_releases_retained=True, explicit_owned_references=True,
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
    return dict(schema="heptatorch.acquire2440.f32-owned-v4.complete-gate-source-inverses.v1",
        original_directory=SUCCESSOR_PARENT, current_directory=HERE.relative_to(ROOT).as_posix(),
        files=proofs, complete_file_count=len(proofs), complete_ledger=gate_identity(ledger_raw),
        all_original_source_bytes_recovered=True, original_version2_files_modified=False,
        complete_frozen_six_original_inverses=frozen_six, complete_older_gate_source_inverse=older,
        complete_clone_receiving_source_inverse=clone_source_proof(),
        numerical_qualification_transferred=False, native_executed=False, Torch_executed=False)


def clone_source_proof():
    """Execute the complete frozen clone receiving proof in its original physical namespace."""
    return core.clone_source_proof()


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
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle-admission.owned-v4",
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
