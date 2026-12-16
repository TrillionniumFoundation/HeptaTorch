"""Complete acquire2440 admission with the exact current60011 version-control migration and every original predicate."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/nested_options_int32_public_ad_acquire_v1/binding.py"
BINDING_SHA = "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
OWN_FILES = (
    "admission.py",
    "source-edits.json",
    "successor-edits.json",
    "clone-edits.json",
    "acquire-edits.json",
    "protocol-edits.json",
    "plan.py",
    "routing.py",
    "native.py",
    "replay.py",
    "check.py",
    "launch.py",
    "qualify.py",
    "negative.py",
    "README.md",
)
ORIGINAL_PINS = {
    "tests/f32_public_ad_interop_v2/admission.py": "43ab135ea25204ebf9572a99d09fdbfaaa4a980606661619c98c4d20c13e45bf",
    "tests/f32_public_ad_interop_v2/source-edits.json": "53dc843a3a84e8c298bffe197f398fba2976b1388d49a7a78f19ccd35a1499b5",
    "tests/f32_public_ad_interop_v2/plan.py": "0e68e9913aa8c1295d69406e78453251fee5a8bb459a2e370193db81adb9fa39",
    "tests/f32_public_ad_interop_v2/routing.py": "d61b16a1da9a9384e43a22553e10834ce60aa20b32bfbfbf4303f81a28219eb7",
    "tests/f32_public_ad_interop_v2/native.py": "7fbf7e8a31a6a104b1142bc22fb849777613446eb9a598f9d59291a0a1b79594",
    "tests/f32_public_ad_interop_v2/replay.py": "f435ed7fd612fcc9f071261d0332871e8702b7c24df9845a3a82025cc3541dea",
    "tests/f32_public_ad_interop_v2/check.py": "82ef018ac573bf86973ad01ecc19febf7a7e1fea843df7fca5d8a4c7bc8b6b34",
    "tests/f32_public_ad_interop_v2/launch.py": "2a2f6bde1ce1cef4659d664bf421ec9d6b10752cd784eca6709ab560e9b0a84c",
    "tests/f32_public_ad_interop_v2/qualify.py": "e231af56181705d8c21114d6366b131343618de0a387cea30bae04869f24c1dc",
    "tests/f32_public_ad_interop_v2/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/f32_public_ad_interop_v2/README.md": "e22f5c9cf6b78ed91ed9e9e07a54ed0f3c952bb4178ec2783a8e043e2f8694b9",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/triangle_owned_training_v1/reference_custody.py": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_triangle_autograd_v1/replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "tests/rankn_triangle_autograd_v1/resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "tests/rankn_triangle_autograd_v1/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/rankn_triangle_autograd_v1/observer.py": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
    "tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "tests/rankn_triangle_autograd_v1/reference.py": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
    "tests/rankn_triangle_autograd_v1/reference_rows.py": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751",
    "tests/nested_triangle_autograd_v1/admission.py": "31d13a064b4363b747d311bdc01dd7fb959df2f98961de269baf06f3cfab359f",
    "tests/nested_triangle_autograd_v1/derive.py": "d71313dddf25cf7ddfd189c3f4a4a27238f983e7835acf74a9a83b63470424f8",
    "tests/nested_triangle_autograd_v1/edits.json": "05ee6d9e090bcaf56a878c9391d816b8b377a1969b3e6dd8cf80d067015d8ac5",
    "tests/nested_triangle_autograd_v1/native.py": "38eebbf1df35170e28d36d57540dabf4b2b95e98b811ed0c9092b1843edb5787",
    "tests/nested_triangle_autograd_v1/replay.py": "71d721985f37addb2d223a473ad5ee36422d7429a6078c563e3a46810ed1c166",
    "tests/nested_triangle_autograd_v1/resources.py": "683d4ce9e36e01c371989532e15bdd7c23c52ba8beb4c31c2194f3166033e78a",
    "tests/nested_triangle_autograd_v1/negative.py": "40865b1d47f7b8d8f441d644e1f8837950225f9bfdc8e5e1c5354ba48f46f7f7",
    "tests/nested_triangle_autograd_v1/reference_custody.py": "e276a5cdb2ef7c04a1170bc8f9b872aaaf3f42eb554e641c9bbe9c03649235be",
    "tests/nested_triangle_autograd_v1/collect.py": "0c59031792823f3fe389a85a04fb3c6b0dbc6699b31b8061065adcc6458dc35c",
    "tests/nested_triangle_autograd_v1/launch.py": "469ea6bac388aea2183db5aecd78661a4c498e84b4fa41f36cabe5d881b8419c",
    "tests/nested_triangle_autograd_v1/qualify.py": "832d4df139af5f06fc117f2eae01d02274ad2a95b6c5b8174e865c8f4eea9d71",
    "tests/nested_triangle_autograd_v1/check.py": "cc4d46dc187196231dc9c84dda563fbd31d931b3e15fc2a367f29266cd3080ed",
    "tests/nested_triangle_autograd_v1/README.md": "3adf7c6a82eda081a880269efa2ad1d526b601ce62b23a599eaec7736779e8ec"
}


SUCCESSOR_PARENT = "tests/acquire2440_f32_public_ad_interop_v2"
SUCCESSOR_FILES = {
    "README.md": {
        "bytes": 3135,
        "sha256": "e642fb6a7f934f959cd214be28e64d1862784b3babe4041154d2b66a7788e1ab"
    },
    "acquire-edits.json": {
        "bytes": 179582,
        "sha256": "7586bc366eb3a178b385841a85d33c9ecf45b9dff90ccf317aa9d99f201d1e82"
    },
    "admission.py": {
        "bytes": 16351,
        "sha256": "80a454581dab4d9c2abf4eb48a662332df21e381664d537e7de70aba729ad3d8"
    },
    "check.py": {
        "bytes": 13024,
        "sha256": "6f76fd52b60c3762b8eff39007be92b39126d89ac8f5715755705cde748e0bdf"
    },
    "clone-edits.json": {
        "bytes": 49007,
        "sha256": "91be3ceffccb65b8ca3f2568b97a53d189febd75721d61eef5e046b4b79b98bf"
    },
    "launch.py": {
        "bytes": 5318,
        "sha256": "6be7c9dc9e6f56a381706ad6941b29902234e28d94c6d72fcb9118110e4caeaf"
    },
    "native.py": {
        "bytes": 8162,
        "sha256": "b34b0486ebfdabc70dc23d6f3eb073634014d8c2c116c9ac12ba0e694928895c"
    },
    "negative.py": {
        "bytes": 4521,
        "sha256": "a466978d1690d58ac24624a2b3cca3520e4fdff743519ad511123f35ff33dc07"
    },
    "plan.py": {
        "bytes": 4330,
        "sha256": "d6ec3231e24e5c6f682799a5eb4868ae48c6f6075126481ee29ec16ead0f3d22"
    },
    "qualify.py": {
        "bytes": 20038,
        "sha256": "5c7eb3e619d83fe5a914bd792b785a2e5aa55851ccf47164f00ba315bb2fdcae"
    },
    "replay.py": {
        "bytes": 9772,
        "sha256": "f6e80d9f4de66ea192000365ee146342c493bf68818510f62b64289f8d42a709"
    },
    "routing.py": {
        "bytes": 15809,
        "sha256": "dab31f964ff23209e123a7af7b14028b81f8dfa010476c82c7f4ad23c601a88d"
    },
    "source-edits.json": {
        "bytes": 32032,
        "sha256": "366d982b9c0e182b2411db608b73355aa40fcc327cb19fa8b5839908e1952f94"
    },
    "successor-edits.json": {
        "bytes": 67873,
        "sha256": "4e31c7ee8cf3642606c16592abcbc65e859f0495529d5e9c4c81876235a14584"
    }
}


def successor_source_proof():
    """Recover every byte of the frozen previous complete gate without executing it."""
    ledger_path = HERE / "protocol-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.acquire2440.protocol-control-gate-source-inverses.v1"
         and ledger["original_directory"] == SUCCESSOR_PARENT
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["files"]) == set(SUCCESSOR_FILES),
         "entire explicitly frozen previous and current gate source census")
    need(ledger["protocol_control_migration"] == json.loads("{\"schema\":\"heptatorch.acquire2440.60011-version-control-migration.v1\",\"original_control_label\":\"control:version\",\"original_request\":[60011,2,1,0],\"original_expected_status\":7,\"current_supported_request\":[60011,2,1,0],\"current_supported_request_status\":1,\"unsupported_request\":[60011,3,1,0],\"unsupported_request_status\":7,\"current_supported_label\":\"migration:60011-v2-missing-handle\",\"scope\":\"only the exact original control with no active graph trajectory and no previous migration\",\"physical_request_groups\":2,\"extra_physical_request_groups\":1,\"original_controls_body_unchanged\":true,\"physical_responses_projected\":false,\"original_failure_run\":49718597557}"),
         "the exact old unsupported-version premise and both current physical control requests")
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
    predecessor = load(ROOT / SUCCESSOR_PARENT / "admission.py",
        "acquire2440_protocol_control_complete_frozen_acquire_F32_admission", SUCCESSOR_FILES["admission.py"]["sha256"])
    previous_source_inverse = predecessor.successor_source_proof()
    need(ledger_path.read_bytes() == ledger_raw, "complete successor source ledger unchanged")
    return dict(schema="heptatorch.acquire2440.protocol-control-gate-source-inverses.v1",
        original_directory=SUCCESSOR_PARENT, current_directory=HERE.relative_to(ROOT).as_posix(),
        files=proofs, complete_file_count=len(proofs), complete_ledger=gate_identity(ledger_raw),
        all_original_source_bytes_recovered=True, numerical_qualification_transferred=False,
        complete_predecessor_gate_source_inverse=previous_source_inverse,
        explicit_protocol_control_migration=ledger["protocol_control_migration"],
        original_control_function_body_unchanged=True, physical_response_projection_used=False,
        native_executed=False, Torch_executed=False)


def need(ok, message):
    if not ok:
        raise ValueError("capacity2409 F32 admission: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete imported module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "imported module bytes remain unchanged")
    return module


def current_binding():
    return load(BINDING_PATH, "capacity2409_F32_original_complete_build_reader", BINDING_SHA)


def producer_paths():
    """Retain every predecessor plus every actual new comparison/custody producer."""
    return sorted({*(HERE / name for name in OWN_FILES),
                   *(ROOT / name for name in ORIGINAL_PINS),
                   *(ROOT / SUCCESSOR_PARENT / name for name in SUCCESSOR_FILES), BINDING_PATH})


def bind(binary, report_path):
    """Accept only application/candidate.json and the complete acquire2440 source, Owner support and cold pair."""
    source_inverse = successor_source_proof()
    binary = Path(binary).resolve(strict=True)
    report_path = Path(report_path).resolve(strict=True)
    need(report_path.name == "candidate.json", "explicit complete current candidate report")
    application = report_path.parent
    gate = current_binding()
    inputs = gate.Inputs()
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = ORIGINAL_PINS.get(relative)
        inputs.read(path, None if expected is None else dict(sha256=expected))
    inputs.read(BINDING_PATH, dict(sha256=BINDING_SHA))
    proof, inverse, actual_binary, cold = gate.admit_application(application, inputs)
    need(binary == actual_binary.resolve(strict=True) == application / "native/heptatorch",
         "same primary current native image; no old image/profile transfer")
    candidate = inputs.json(report_path)
    need(proof["functions"] == candidate["functions"] == 2440
         and proof["source_sha256"] == candidate["source_sha256"]
         and proof["native_sha256"] == candidate["native_sha256"]
         and proof["units"] == candidate["units"], "whole current source/build identity")
    need(inputs.read(binary, proof["artifacts"]["heptatorch"]).startswith(b"\x7fELF"),
         "complete actual native image bytes")
    inventory = inputs.recheck()
    return dict(
        functions=proof["functions"], native_sha256=proof["native_sha256"],
        source_sha256=proof["source_sha256"], units_planned=proof["units"],
        current_admission=dict(
            profile="nestedint32publicadacquire_2440", application=str(application),
            complete_gate_source_inverse=source_inverse,
            complete_current_candidate=gate.identity(gate.read(report_path)),
            complete_current_binding=gate.identity(gate.read(BINDING_PATH)),
            complete_current_source_admission=gate.identity(
                gate.read(application / "composed/source-admission.json")),
            full_build_proof_sha256=sha(canonical(proof)),
            full_source_and_reader_inverse_sha256=sha(canonical(inverse)),
            full_cold_pair_sha256=sha(canonical(cold)),
            complete_bound_input_count=len(inventory),
            complete_bound_inputs_sha256=sha(canonical(inventory)),
            complete_original_source_artifact_process_and_cold_pair_predicates=True,
            all_bound_inputs_unchanged=True, old_numerical_qualification_transferred=False))


def completed(receipt, directory, inputs):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "actual supervised process completed with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    need(inputs.read(directory / "runner.stderr") == b"", "empty successful process stderr")
    need(inputs.json(directory / "runner.json") == receipt, "entire actual supervisor receipt")
    return gate_identity(inputs.read(directory / "runner.json"))


def gate_identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))
