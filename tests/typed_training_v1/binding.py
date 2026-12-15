"""Admit the complete 2210 build through the unchanged native44 build reader."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/unified_autograd_recorded_v1/run.py"
ORIGINAL_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
SOURCE = "d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58"
IMAGE = "3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def admit(directory, expected_report_sha, inputs):
    directory = Path(directory).resolve(strict=True)
    inputs.read(Path(__file__).resolve())
    raw = inputs.read(ORIGINAL, dict(sha256=ORIGINAL_SHA))
    spec = importlib.util.spec_from_file_location("training2210_original_build_reader", ORIGINAL)
    original = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = original
    exec(compile(raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), original.__dict__)
    need(original.LINKER_SHA == OLD_LINKER, "unchanged original build reader and old tool identity")
    report_raw = inputs.read(directory / "build.json", dict(sha256=expected_report_sha))
    report = json.loads(report_raw)
    derivation = report["linker_image16_derivation"]
    need(report["functions"] == 2210 and report["units_planned"] == 40
         and report["limits"]["image_bytes"] == 16777216
         and report["limits"]["link_bytes"] == 33554432
         and report["limits"]["stack_bytes"] == 8388608
         and derivation["selected_linker_sha256"] == LINKER
         and derivation["selected_image_bytes"] == 16777216
         and derivation["complete_original_source_inverse"]
         and derivation["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],
         "explicit reproduced image16 derivation and original build predicates")
    original.LINKER_SHA = LINKER
    proof = original.bind_build(inputs, directory / "heptatorch", SOURCE, IMAGE)
    need(proof["functions"] == 2210 and proof["units"] == 40
         and proof["compiler_linker_processes"] == 41
         and all(p["stderr_bytes"] == 0 for p in report["processes"]),
         "forty cold compilation units and the complete clean link")
    application = inputs.json(directory.parent / "report.json")
    need(application["status"] == "PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY"
         and application["native"] == proof["native"]
         and application["functions"] == 2210 and application["units"] == 40
         and application["all_declared_source_inverses_passed"]
         and application["all_reported_inputs_rechecked_after_final_build"],
         "complete typed-training construction and cold-build result")
    for spelling, pin in application["inputs"].items():
        inputs.read(Path(spelling), pin)
    for pin in application["child_reports"].values():
        inputs.read(Path(pin["path"]), {key: pin[key] for key in ("bytes", "sha256")})
    inputs.recheck()
    return dict(schema="heptatorch.typed-training.complete-build-admission.v1",
                status="PASS_COMPLETE_2210_COLD_BUILD_ADMISSION",
                source_sha256=SOURCE, native_sha256=IMAGE, functions=2210, units=40,
                build_report=identity(report_raw), original_reader=identity(raw),
                original_reader_functions_unchanged=True, previous_linker_sha256=OLD_LINKER,
                selected_linker_sha256=LINKER, complete_original_native44_build_predicates_executed=True,
                image16_derivation_checked=True, all_declared_inputs_rechecked=True,
                native_executed=False, numerical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False, build=proof)
