"""Complete clone2413 source, artifact and cold-pair admission for unchanged original906 AD gates."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/nested_options_int32_public_ad_clone_v1/binding.py"
BINDING_SHA = "1aed765acdf2806aeb95a170ad20a4b6746c3dc3499234b06e8e41fdfbc4b150"
OWN_FILES = (
    "admission.py", "derive.py", "edits.json", "native.py", "replay.py",
    "resources.py", "negative.py", "reference_custody.py", "collect.py",
    "launch.py", "qualify.py", "check.py", "README.md",
)
ORIGINAL_PINS = {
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
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751"
}


def need(ok, message):
    if not ok:
        raise ValueError("trianglecapacity2409 admission: " + message)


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
    return load(BINDING_PATH, "trianglecapacity2409_original_complete_build_reader", BINDING_SHA)


def producer_paths():
    """Retain every predecessor plus every actual new comparison/custody producer."""
    return sorted({*(HERE / name for name in OWN_FILES),
                   *(ROOT / name for name in ORIGINAL_PINS), BINDING_PATH})


def bind(binary, report_path):
    """Accept only application/candidate.json and its exact fully rebuilt2413 clone-reserve ELF."""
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
    need(proof["functions"] == candidate["functions"] == 2413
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
            profile="nestedint32publicadclone_2413", application=str(application),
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
